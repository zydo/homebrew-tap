#!/usr/bin/env python3
import base64
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location(
    "receiver", Path(__file__).with_name("receive_release.py")
)
receiver = importlib.util.module_from_spec(spec)
spec.loader.exec_module(receiver)
BASE, HEAD, MAIN, SOURCE = "a" * 40, "b" * 40, "c" * 40, "d" * 40


class ReceiveTests(unittest.TestCase):
    def evaluate(
        self,
        *,
        changed=None,
        source_commit=SOURCE,
        latest=7,
        draft=False,
        current="",
        existing=False,
        running=False,
        proposal_checked=False,
    ):
        data = {
            "version": "0.1.0",
            "source_sha": SOURCE,
            "release_id": 7,
            "tap_base_sha": BASE,
            "nonce": 1,
        }
        writes = []

        def api(path, method="GET", data=None):
            if method == "POST":
                writes.append((path, data))
                return None
            if path.startswith("commits/"):
                return {
                    "parents": [{"sha": BASE}],
                    "files": changed
                    or [{"filename": receiver.REQUEST_PATH, "status": "added"}],
                }
            if path.startswith("contents/"):
                return {
                    "content": base64.b64encode(json.dumps(request).encode()).decode()
                }
            if path.startswith("compare/"):
                return {
                    "merge_base_commit": {"sha": BASE},
                    "files": changed or [{"filename": receiver.REQUEST_PATH}],
                }
            if path == "git/ref/heads/main":
                return {"object": {"sha": MAIN}}
            if path.startswith("pulls?"):
                return (
                    [
                        {
                            "head": {
                                "ref": "formula/cc-switch-tui-0.1.0-123",
                                "sha": HEAD,
                                "repo": {"full_name": receiver.REPO},
                            }
                        }
                    ]
                    if existing
                    else []
                )
            if path.startswith("actions/workflows/test-formula"):
                return {
                    "workflow_runs": [
                        {
                            "head_sha": HEAD,
                            "status": "completed",
                            "conclusion": "success",
                        }
                    ]
                    if proposal_checked
                    else []
                }
            if path.startswith("actions/workflows/"):
                return {
                    "workflow_runs": [
                        {
                            "display_title": "Update cc-switch-tui formula to 0.1.0",
                            "status": "in_progress",
                        }
                    ]
                    if running
                    else []
                }
            raise AssertionError(path)

        def public(path):
            if path == "releases/latest":
                return {"id": latest}
            if path.startswith("git/ref/tags/"):
                return {"object": {"type": "commit", "sha": source_commit}}
            return {"id": 7, "tag_name": "v0.1.0", "draft": draft, "prerelease": False}

        request = data
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Formula").mkdir()
            (root / "Formula/cc-switch-tui.rb").write_text(
                f'  version "{current}"\n' if current else 'head "fixture"\n'
            )
            with (
                patch.object(receiver, "ROOT", root),
                patch.object(receiver, "api", side_effect=api),
                patch.object(receiver, "source_api", side_effect=public),
                patch.dict(os.environ, {"GH_REPO": receiver.REPO}),
            ):
                result = receiver.receive(receiver.PREFIX + "0.1.0", HEAD)
        return result, writes

    def test_valid_published_release_dispatches_own_updater(self):
        result, writes = self.evaluate()
        self.assertTrue(result)
        self.assertEqual(
            writes,
            [
                (
                    "actions/workflows/update-formula.yml/dispatches",
                    {"ref": "main", "inputs": {"version": "0.1.0"}},
                )
            ],
        )

    def test_code_changes_wrong_tag_commit_and_drafts_fail_closed(self):
        for kwargs in [
            {
                "changed": [
                    {"filename": "Formula/cc-switch-tui.rb", "status": "modified"}
                ]
            },
            {"source_commit": "e" * 40},
            {"draft": True},
        ]:
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.evaluate(**kwargs)

    def test_idempotence_and_no_downgrades(self):
        for kwargs in [
            {"latest": 8},
            {"current": "0.1.0"},
            {"current": "0.2.0"},
            {"existing": True, "proposal_checked": True},
            {"running": True},
        ]:
            with self.subTest(kwargs=kwargs):
                result, writes = self.evaluate(**kwargs)
                self.assertFalse(result)
                self.assertEqual(writes, [])

    def test_retry_dispatches_checks_for_pr_created_before_a_dispatch_failure(self):
        result, writes = self.evaluate(existing=True)
        self.assertTrue(result)
        self.assertEqual(
            writes,
            [
                (
                    "actions/workflows/test-formula.yml/dispatches",
                    {"ref": "formula/cc-switch-tui-0.1.0-123"},
                )
            ],
        )

    def test_nonstable_or_unexpected_refs_are_rejected(self):
        for ref in [
            "refs/heads/main",
            receiver.PREFIX + "0.1.0-rc1",
            receiver.PREFIX + "../main",
        ]:
            with self.subTest(ref=ref), self.assertRaises(ValueError):
                receiver.receive(ref, HEAD)


if __name__ == "__main__":
    unittest.main()
