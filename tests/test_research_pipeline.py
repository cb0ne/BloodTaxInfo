"""Synthetic transport and schema fixtures. No network access is required."""

import json
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import Mock, patch

from research_pipeline.analysis import baseline_findings, baseline_report, spearman
from research_pipeline.capture import capture, digest, read_archive, request_plan, write_json
from research_pipeline.datasets import baseline_datasets, json_pointer, normalize_ppo, write_bundle

HOST = "api.example.test"
PLAN = {
    "hosts": [HOST],
    "requests": [
        {"id": "metadata", "url": f"https://{HOST}/sample/catalog"},
        {
            "id": "statistics",
            "url": f"https://{HOST}/sample/results",
            "params": {"format": "test-only", "filter": ["one", "two"]},
        },
    ],
}
PAYLOADS = {
    "metadata": {
        "factions": [{"identifier": 18, "title": "Example faction"}],
        "slates": [{"identifier": "example-slate", "title": "Example rules"}],
    },
    "statistics": {
        "results": [{
            "faction": 18, "slate": "example-slate", "raw": 52, "adjusted": 0.51,
            "low": 0.41, "high": 0.59, "rank": 2, "n": 40, "pick": None,
        }]
    },
}
MAPPING = {
    "methodology_version": "fixture-only",
    "datasets": [
        {
            "dataset": "ppo_factions", "request": "metadata", "records": "/factions",
            "fields": {"faction_id": "/identifier", "name": "/title"},
        },
        {
            "dataset": "ppo_dataslates", "request": "metadata", "records": "/slates",
            "fields": {"dataslate_id": "/identifier", "name": "/title"},
        },
        {
            "dataset": "ppo_competitive", "request": "statistics", "records": "/results",
            "fields": {
                "faction_id": "/faction", "dataslate_id": "/slate", "raw_win_rate": "/raw",
                "bayesian_estimate": "/adjusted", "uncertainty_lower": "/low",
                "uncertainty_upper": "/high", "composite_rank": "/rank", "matches": "/n",
                "pick_rate": "/pick",
            },
            "percent_fields": ["raw_win_rate"],
        },
    ],
}


def fixture_archive(path, stats=None):
    _, requests = request_plan(PLAN)
    responses = []
    for item in requests:
        request_id = item["id"]
        value = PAYLOADS[request_id] if request_id != "statistics" or stats is None else stats
        raw = json.dumps(value).encode()
        (path / (request_id + ".json")).write_bytes(raw)
        responses.append({
            "id": request_id, "final_url": item["url"], "retrieved_at": "2026-12-09T00:00:00+00:00",
            "sha256": digest(raw),
        })
    write_json(path / "manifest.json", {"archive_version": 1, "requests": requests, "responses": responses})


class CaptureTests(unittest.TestCase):
    def test_capture_and_use_cached_responses(self):
        calls = []

        @contextmanager
        def fake_open(request, timeout):
            calls.append(request.full_url)
            payload = PAYLOADS["metadata" if len(calls) == 1 else "statistics"]
            yield Mock(url=request.full_url, read=Mock(return_value=json.dumps(payload).encode()))

        with tempfile.TemporaryDirectory() as temp:
            archive = Path(temp) / "run"
            with (
                patch("research_pipeline.capture.build_opener") as opener,
                patch("research_pipeline.capture.time.sleep") as sleep,
            ):
                opener.return_value.open.side_effect = fake_open
                manifest, created = capture(PLAN, archive)
                self.assertTrue(created)
                self.assertEqual(len(calls), 2)
                self.assertIn("filter=one&filter=two", calls[1])
                sleep.assert_called_once_with(2.0)
                self.assertEqual(capture(PLAN, archive), (manifest, False))
                self.assertEqual(len(calls), 2)
            self.assertEqual(read_archive(archive)[1], PAYLOADS)

    def test_partial_fetch_leaves_no_archive(self):
        @contextmanager
        def invalid_response(request, timeout):
            yield Mock(url=request.full_url, read=Mock(return_value=b"<html>"))

        with tempfile.TemporaryDirectory() as temp:
            archive = Path(temp) / "run"
            with patch("research_pipeline.capture.build_opener") as opener:
                opener.return_value.open.side_effect = invalid_response
                with self.assertRaises(json.JSONDecodeError):
                    capture(PLAN, archive)
            self.assertFalse(archive.exists())

    def test_reject_undeclared_host_and_inline_query(self):
        for url in ("http://api.example.test/test", "https://another.example.test/test",
                    "https://user@api.example.test/test", "https://api.example.test/test?secret=True"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                request_plan({"hosts": [HOST], "requests": [{"id": "fake", "url": url}]})

    def test_detect_corrupt_archive(self):
        with tempfile.TemporaryDirectory() as temp:
            archive = Path(temp)
            fixture_archive(archive)
            (archive / "statistics.json").write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "checksum"):
                read_archive(archive)


class DatasetTests(unittest.TestCase):
    def test_separate_metrics_provenance_and_missingness(self):
        with tempfile.TemporaryDirectory() as temp:
            archive = Path(temp)
            fixture_archive(archive)
            data = normalize_ppo(archive, MAPPING)
            result = data["ppo_competitive"][0]
            self.assertEqual(result["faction_id"], "18")
            self.assertEqual(result["dataslate_id"], "example-slate")
            self.assertEqual(result["raw_win_rate"], 0.52)
            self.assertEqual(result["bayesian_estimate"], 0.51)
            self.assertEqual(result["composite_rank"], 2)
            self.assertEqual(result["matches"], 40)
            self.assertIsNone(result["pick_rate"])
            source = next(row for row in data["ppo_provenance"] if row["id"] == result["source_id"])
            self.assertEqual(source["params"], PLAN["requests"][1]["params"])
            self.assertEqual(source["methodology_version"], "fixture-only")
            self.assertIn("Eric Basham", source["attribution"])
            self.assertEqual(source["retrieved_at"], result["retrieved_at"])
            self.assertEqual(data["ppo_matchups"], [])
            self.assertNotIn("team_id", result)

    def test_schema_drift_duplicate_invalid_and_orphan_rows_are_rejected(self):
        row = PAYLOADS["statistics"]["results"][0]
        variants = [
            ([{**row, "faction": 99}], ValueError, "unknown faction"),
            ([row, row], ValueError, "duplicate record"),
            ([{**row, "low": 0.9}], ValueError, "out of order"),
            ([{**row, "raw": 104}], ValueError, "invalid raw_win_rate"),
            ([{key: value for key, value in row.items() if key != "high"}], KeyError, "high"),
        ]
        for rows, error, expected in variants:
            with self.subTest(expected=expected), tempfile.TemporaryDirectory() as temp:
                archive = Path(temp)
                fixture_archive(archive, {"results": rows})
                with self.assertRaisesRegex(error, expected):
                    normalize_ppo(archive, MAPPING)

    def test_normalized_bundle_keeps_previous_observations(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "dated-snapshot"
            data = baseline_datasets()
            write_bundle(output, data)
            original = (output / "historical_worlds.json").read_bytes()
            with self.assertRaises(FileExistsError):
                write_bundle(output, {})
            self.assertEqual((output / "historical_worlds.json").read_bytes(), original)

    def test_json_pointer_unescapes_keys_and_indexes_lists(self):
        self.assertEqual(json_pointer({"a/b": [{"~": 4}]}, "/a~1b/0/~0"), 4)
        with self.assertRaisesRegex(ValueError, "array index"):
            json_pointer([4], "/-1")


class BaselineTests(unittest.TestCase):
    def test_baseline_preserves_population_and_reproduces_v06_statistics(self):
        data = baseline_datasets()
        self.assertEqual(len(data["teams"]), 36)
        self.assertEqual(len(data["historical_worlds"]), 33)
        self.assertEqual(len(data["community_tiers"]), 33)
        self.assertEqual(len(data["modelling_burden"]), 36)
        self.assertEqual(len(data["eligibility_and_rotation"]), 36)
        self.assertTrue(all(row["status"] == "projected" for row in data["eligibility_and_rotation"]))
        self.assertEqual(len(data["kit_and_acquisition_requirements"]), 36)
        self.assertEqual(data["historical_change_events"][0]["status"], "projected")

        result = baseline_findings(data)
        self.assertEqual((result["factions"], result["entrants"], result["qualifiers"]), (33, 296, 32))
        all_factions = result["spearman"]["All Worlds factions"]
        for name, expected in {"Burden · win rate": -0.02, "Burden · Q3 overall": 0.05, "Q3 overall · win rate": -0.21}.items():
            n, rho = all_factions[name]
            self.assertEqual(n, 33)
            self.assertEqual(round(rho, 2), expected)
        self.assertEqual(result["availability_notes"], 9)
        self.assertIn("contains no PPO estimates", baseline_report(result))

    def test_spearman_uses_tied_ranks_without_filling_missing_values(self):
        self.assertEqual(spearman([(3, 3), (3, 3), (2, 2), (1, 1), (0, None)]), (4, 1))
        self.assertEqual(spearman([(3, 3), (3, 2), (3, 1)]), (3, None))
        self.assertEqual(spearman([(3, 3), (2, 2), (1, None)]), (2, None))


if __name__ == "__main__":
    unittest.main()
