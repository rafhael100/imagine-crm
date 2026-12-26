#!/usr/bin/env python3
"""F251: read-only classification of a private CRM update candidate.

This tool has NO side effects, NO deployment credentials, and cannot approve
or perform release. It only checks that the committed diff between a verified
published baseline and candidate is within a narrow reviewed scope. Actual
promotion still needs full CI, server-side backup, TLS/BasicAuth, reviewer
credentials, rollback check and an authorized operator.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SHA = re.compile(r"\A[a-f0-9]{40}\Z")

# Positive allowlist for this PARTICULAR private review. Unknown paths,
# renames and deletions always block the candidate: no guesses or wildcards.
SCOPE = {
    ".github/workflows/ci-crm-aia-f248-private.yml": "ci_evidence",
    ".github/workflows/ci-private-crm-journey.yml": "ci_evidence",
    ".github/workflows/ci-private-crm-release-preflight.yml": "ci_evidence",
    "app/Homologation/Controller.php": "private_runtime_review",
    "app/Homologation/OpportunityScenario.php": "private_runtime_review",
    "app/Homologation/PrivateHeaders.php": "private_runtime_review",
    "app/Support/Synthetic/AgentsSignedIngressCandidate.php": "synthetic_only",
    "docs/operations/private-complete-journey.md": "documentation",
    "resources/views/crm-marketing-home.blade.php": "private_runtime_review",
    "resources/views/crm-private-journey.blade.php": "private_runtime_review",
    "scripts/ops/test-private-crm-browser.cjs": "ci_evidence",
    "scripts/ops/test-private-crm-http.py": "ci_evidence",
    "scripts/ops/update-private-crm-marketing.py": "operator_script_review",
    "scripts/ops/private-crm-release-preflight.py": "operator_script_review",
    "scripts/ops/test-private-crm-release-preflight.py": "ci_evidence",
    "tests/Feature/AgentsPrivateIngressCandidateTest.php": "ci_evidence",
    "tests/Unit/OpportunityScenarioTest.php": "ci_evidence",
    "scripts/ops/private-crm-upgrade-f252.py": "operator_script_review",
    "scripts/ops/test-private-crm-upgrade-f252.py": "ci_evidence",
    ".github/workflows/ci-private-crm-upgrade-f252.yml": "ci_evidence",
    "scripts/ops/private-crm-f253-canary.py": "operator_script_review",
    "scripts/ops/test-private-crm-f253-canary.py": "ci_evidence",
    ".github/workflows/ci-private-crm-f253-canary.yml": "ci_evidence",
}


# #677 is an indivisible candidate for manual review only. A different source,
# missing file or unknown path remains blocked. No deployment rights are issued.
JOURNEYS_677 = {
    "app/Homologation/Controller.php": "4171d45d569fbffb6bd8864151d521c85ccd9ab0288afa8dd57bdf216ccc2ea4",
    "app/Homologation/Workspace.php": "d2071afcb8510219113280968ac4e0eb7e2c6c53b16e0cbd48e271d977a950f6",
    "app/Homologation/GuidedJourneys.php": "a638781d742fef7ea46472e1565e2e1ea23ec3e50c732aab87d383a6687b3205",
    "app/Homologation/JourneyCatalog.php": "42b9e4af7b79f78338763a62115b9adf4da9f53d03051ad7dedd31ba72e80aae",
    "resources/views/crm-private-journey.blade.php": "f956654e5e3fc51bd052c63c5133ed07e64a90ab4c6aea2dde7fdf0d9c9fb66a",
    "resources/views/crm-guided-journeys.blade.php": "be2aba45a6c67094bac3f7dd0f5c6d2854c2de995b823eb560387ce0baef9042",
    "tests/Journeys/README.md": "4470f70d63ae3a9b486bae81e444c8aeab27cef8a1459bd086297cdbdf39ada1",
    "tests/Journeys/catalog.php": "1cc5dd4020572ba8f5bb491c5d02b384d853e6848037eb32ef81cb5797d5bb3b",
    "tests/Journeys/flow.php": "256bfe8e33de56e6d276bf65b009541536547fd81a4cd82344ae1b78c9b66eb1",
    "tests/Journeys/isolated.sh": "e1194f2e5d5c38401a8e04f982e76ae49492d05baf0333bafcf2b09d13928843",
    "tests/Journeys/layout.py": "de606bdb492d8eec1c3dfef575300b39ee5b66cef3cdcf7eb0a23a1d97677943",
    "tests/Journeys/resultados.txt": "7f2c84ef16e6e98d0e6d1c0ec55944a84de461184f8c6749791de7108e9e9230",
}


def classify(changes: list[tuple[str, str]]) -> dict:
    """Pure, fail-closed policy; no JSON response is a deployment approval."""
    blocked = []
    inspected = []
    seen = set()
    scope = dict(SCOPE)
    if any(p in JOURNEYS_677 and p not in SCOPE for _, p in changes):
        paths = {p for _, p in changes}
        for name, expected in JOURNEYS_677.items():
            source = ROOT / name
            if (name not in paths or source.is_symlink() or not source.is_file()
                    or hashlib.sha256(source.read_bytes()).hexdigest() != expected):
                blocked.append("incomplete_or_changed_journeys_677")
                break
        else:
            for name in JOURNEYS_677:
                scope[name] = "ci_evidence" if name.startswith("tests/") else "private_runtime_review"
    for status, path in changes:
        if (status not in ("A", "M") or not isinstance(path, str)
                or path not in scope or path in seen):
            blocked.append(path)
            continue
        seen.add(path)
        inspected.append({
            "file": path, "git_status": status, "class": scope[path],
        })
    runtime = sorted(x["file"] for x in inspected
                     if x["class"] == "private_runtime_review")
    if not changes or not runtime:
        blocked.append("missing_expected_private_application_change")

    return {
        "status": "BLOCKED" if blocked else "MANUAL_REVIEW_REQUIRED",
        "files_changed": len(changes),
        "reviewed_scope": inspected,
        "runtime_review_files": runtime,
        "blocked": sorted(set(blocked)),
        "deploy_approved": False,
        "no_deploy_executed": True,
        "requires": [
            "all exact-head CI checks including F248/F249/F250, F251, F252 and private E2E",
            "independent security and operational review",
            "protected existing VPS revision and rollback snapshot",
            "encrypted tested backup and restore",
            "preserved TLS, BasicAuth, and other project hosts",
            "operator-run promotion with immediate post-release verification",
        ],
    }


def git(*args: str) -> str:
    return subprocess.check_output(
        ["git", *args], cwd=ROOT, stderr=subprocess.DEVNULL, text=True,
    ).strip()


def main(args: list[str]) -> int:
    if len(args) != 2 or not all(SHA.fullmatch(s) for s in args):
        print("Usage: private-crm-release-preflight.py <published-sha> <candidate-sha>",
              file=sys.stderr)
        return 2
    published, candidate = args
    if git("rev-parse", "HEAD") != candidate:
        print("BLOCKED: the checked-out revision is not the candidate.", file=sys.stderr)
        return 1
    if subprocess.run(["git", "merge-base", "--is-ancestor", published, candidate],
                      cwd=ROOT, stdout=subprocess.DEVNULL,
                      stderr=subprocess.DEVNULL).returncode != 0:
        print("BLOCKED: published SHA is not a candidate ancestor.", file=sys.stderr)
        return 1
    if subprocess.run(["git", "diff", "--quiet", "HEAD"], cwd=ROOT,
                      stdout=subprocess.DEVNULL,
                      stderr=subprocess.DEVNULL).returncode != 0:
        print("BLOCKED: uncommitted tracked changes.", file=sys.stderr)
        return 1
    lines = git("diff", "--name-status", "--no-renames",
                published + ".." + candidate).splitlines()
    entries = []
    for line in lines:
        parts = line.split("\t")
        if len(parts) != 2:
            print("BLOCKED: unexpected git status record.", file=sys.stderr)
            return 1
        entries.append((parts[0], parts[1]))
    result = classify(entries)
    result["published_sha"] = published
    result["candidate_sha"] = candidate
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
    return 0 if result["status"] == "MANUAL_REVIEW_REQUIRED" else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
