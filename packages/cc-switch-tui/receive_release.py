#!/usr/bin/env python3
"""Validate an immutable, data-only release request and dispatch this tap's updater."""

import base64
import json
import os
import re
import subprocess
import urllib.request
from pathlib import Path

REPO = "zydo/homebrew-tap"
SOURCE = "zydo/cc-switch-tui"
REQUEST_PATH = ".github/release-requests/cc-switch-tui.json"
PREFIX = "refs/heads/release/cc-switch-tui/v"
ROOT = Path(__file__).resolve().parents[2]


def api(path, method="GET", data=None):
    command = ["gh", "api", "--method", method, f"repos/{REPO}/{path}"]
    if data is not None:
        command += ["--input", "-"]
    output = subprocess.check_output(
        command, input=json.dumps(data).encode() if data is not None else None
    )
    return json.loads(output) if output.strip() else None


def source_api(path):
    request = urllib.request.Request(
        f"https://api.github.com/repos/{SOURCE}/{path}",
        headers={"User-Agent": "release-handoff"},
    )
    if token := os.environ.get("GH_TOKEN"):
        request.add_unredirected_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=30) as response:
        raw = response.read(2 * 1024 * 1024 + 1)
    if len(raw) > 2 * 1024 * 1024:
        raise ValueError("Source response exceeds limit")
    return json.loads(raw)


def version_tuple(value):
    if not re.fullmatch(r"\d+\.\d+\.\d+", value):
        raise ValueError("Only stable versions can update the tap")
    return tuple(map(int, value.split(".")))


def receive(ref, sha):
    if os.environ.get("GH_REPO", REPO) != REPO or not ref.startswith(PREFIX):
        raise ValueError("Unexpected repository or request ref")
    version = ref[len(PREFIX) :]
    version_tuple(version)
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ValueError("Invalid request SHA")
    commit = api(f"commits/{sha}?per_page=100")
    files = commit.get("files", [])
    if (
        len(commit.get("parents", [])) != 1
        or len(files) != 1
        or files[0]["filename"] != REQUEST_PATH
        or files[0]["status"] not in ("added", "modified")
    ):
        raise ValueError("Request commit must change exactly one data file")
    blob = api(f"contents/{REQUEST_PATH}?ref={sha}")
    raw = base64.b64decode(blob["content"], validate=False)
    if len(raw) > 4096:
        raise ValueError("Request is too large")
    request = json.loads(raw)
    if (
        set(request) != {"version", "source_sha", "release_id", "tap_base_sha", "nonce"}
        or request["version"] != version
    ):
        raise ValueError("Unexpected request schema")
    if not re.fullmatch(r"[0-9a-f]{40}", request["source_sha"]) or not re.fullmatch(
        r"[0-9a-f]{40}", request["tap_base_sha"]
    ):
        raise ValueError("Invalid source/base SHA")
    if (
        type(request["release_id"]) is not int
        or request["release_id"] <= 0
        or type(request["nonce"]) is not int
    ):
        raise ValueError("Invalid release identity")
    # The branch may contain repeated request-only commits. Its declared base
    # must still be an ancestor of trusted main, and the full diff is data-only.
    comparison = api(f"compare/{request['tap_base_sha']}...{sha}")
    if comparison.get("merge_base_commit", {}).get("sha") != request[
        "tap_base_sha"
    ] or {f["filename"] for f in comparison.get("files", [])} != {REQUEST_PATH}:
        raise ValueError("Request branch contains non-data changes")
    current = api("git/ref/heads/main")["object"]["sha"]
    ancestry = api(f"compare/{request['tap_base_sha']}...{current}")
    if ancestry.get("merge_base_commit", {}).get("sha") != request["tap_base_sha"]:
        raise ValueError("Request does not derive from trusted main")
    release = source_api(f"releases/tags/v{version}")
    if (
        release["id"] != request["release_id"]
        or release["tag_name"] != f"v{version}"
        or release["draft"]
        or release["prerelease"]
    ):
        raise ValueError("Release is not the requested published stable release")
    target = source_api(f"git/ref/tags/v{version}")["object"]
    for _ in range(4):
        if target["type"] == "commit":
            break
        if target["type"] != "tag":
            raise ValueError("Unsupported tag object")
        target = source_api(f"git/tags/{target['sha']}")["object"]
    if target["type"] != "commit" or target["sha"] != request["source_sha"]:
        raise ValueError("Source tag commit mismatch")
    latest = source_api("releases/latest")
    if latest["id"] != release["id"]:
        print("Skip non-latest stable release")
        return False
    formula = (ROOT / "Formula/cc-switch-tui.rb").read_text()
    installed = re.search(r'^  version "([0-9.]+)"$', formula, re.M)
    if installed and version_tuple(installed[1]) >= version_tuple(version):
        print("Formula already at this or a newer stable release")
        return False
    prs = api("pulls?state=open&per_page=100")
    for proposal in prs:
        head = proposal["head"]
        if head.get("repo", {}).get("full_name") != REPO or not head["ref"].startswith(
            f"formula/cc-switch-tui-{version}-"
        ):
            continue
        checks = api(
            "actions/workflows/test-formula.yml/runs?event=workflow_dispatch&per_page=100"
        )["workflow_runs"]
        if any(
            run["head_sha"] == head["sha"]
            and (run["status"] != "completed" or run.get("conclusion") == "success")
            for run in checks
        ):
            print("Existing formula proposal already has successful or pending checks")
            return False
        api(
            "actions/workflows/test-formula.yml/dispatches",
            method="POST",
            data={"ref": head["ref"]},
        )
        print("Dispatched missing formula proposal checks")
        return True
    runs = api(
        "actions/workflows/update-formula.yml/runs?event=workflow_dispatch&per_page=100"
    )["workflow_runs"]
    if any(
        r.get("display_title") == f"Update cc-switch-tui formula to {version}"
        and r["status"] != "completed"
        for r in runs
    ):
        print("Formula updater already queued/running")
        return False
    api(
        "actions/workflows/update-formula.yml/dispatches",
        method="POST",
        data={"ref": "main", "inputs": {"version": version}},
    )
    print(f"Automatically dispatched protected formula update for {version}")
    return True


if __name__ == "__main__":
    receive(os.environ["RELEASE_REQUEST_REF"], os.environ["RELEASE_REQUEST_SHA"])
