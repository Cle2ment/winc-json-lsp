# SPDX-License-Identifier: GPL-3.0-or-later

import base64
import json
import sys
import unittest
from unittest.mock import patch

from tools import update_registry as registry

TAG = "v1.1.2"
COMMIT = "b" * 40
BASE = "c" * 40
BRANCH = f"automation/{registry.PLUGIN}-{TAG}"
TEXT = f"""repository = "Cle2ment/winc-json-lsp"
owner_id = 88412363
repository_id = 1500182129
path = "plugins/cle2ment.json-lsp"
version = "1.1.1"
commit = "{"a" * 40}"

# Credits stay intact.
[[authors]]
name = "Cle2ment"
github = "Cle2ment"
"""
UPDATED = TEXT.replace("1.1.1", "1.1.2").replace("a" * 40, COMMIT)


@unittest.skipUnless(
    sys.version_info >= (3, 11), "Registry automation uses Python 3.11+ on Ubuntu"
)
class RegistryTests(unittest.TestCase):
    def setUp(self):
        output = patch("builtins.print")
        output.start()
        self.addCleanup(output.stop)
        self.writes = []
        self.responses = {
            (registry.SOURCE, f"releases/tags/{TAG}"): {
                "draft": False,
                "prerelease": False,
                "tag_name": TAG,
            },
            (registry.SOURCE, f"commits/{TAG}"): {"sha": COMMIT},
            (registry.SOURCE, f"compare/{COMMIT}...master"): {"status": "ahead"},
            (registry.REGISTRY, "commits/main"): {"sha": BASE},
            (registry.FORK, ""): {"parent": {"full_name": registry.REGISTRY}},
            (
                registry.REGISTRY,
                f"pulls?state=all&base=main&head=Cle2ment:{BRANCH}",
            ): [],
            (registry.FORK, f"git/matching-refs/heads/{BRANCH}"): [],
            (registry.REGISTRY, f"compare/{BASE}...Cle2ment:{BRANCH}"): {
                "ahead_by": 1,
                "files": [{"filename": registry.PATH}],
            },
        }
        self.manifest = {
            "id": registry.PLUGIN,
            "version": TAG[1:],
            "winc": ">=0.3.798",
            "permissions": [{"kind": "process", "command": "npm.cmd"}],
            "contributes": {
                "languageServers": [{"command": "server", "args": ["--stdio"]}]
            },
        }
        self.file(
            registry.SOURCE,
            "plugins/cle2ment.json-lsp/plugin.json",
            COMMIT,
            json.dumps(self.manifest),
        )
        self.file(registry.REGISTRY, registry.PATH, BASE, TEXT)
        self.file(registry.FORK, registry.PATH, BRANCH, UPDATED)
        api = patch.object(registry, "api", side_effect=self.request)
        api.start()
        self.addCleanup(api.stop)

    def file(self, repo, path, ref, text):
        self.responses[repo, f"contents/{path}?ref={ref}"] = {
            "content": base64.b64encode(text.encode()).decode(),
            "sha": "blob",
        }

    def request(self, repo, path, method="GET", **data):
        if method == "GET":
            return self.responses[repo, path]
        self.writes.append((repo, path, method, data))
        return {"html_url": "https://example.org/pull/1"}

    def test_only_update_two_fields_on_fork_then_submit(self):
        registry.update(TAG, COMMIT)
        ref, change, pr = self.writes
        self.assertEqual(
            ref,
            (
                registry.FORK,
                "git/refs",
                "POST",
                {"ref": f"refs/heads/{BRANCH}", "sha": BASE},
            ),
        )
        self.assertEqual(
            change[:3], (registry.FORK, f"contents/{registry.PATH}", "PUT")
        )
        self.assertEqual(change[3]["branch"], BRANCH)
        self.assertEqual(change[3]["sha"], "blob")
        self.assertEqual(base64.b64decode(change[3]["content"]).decode(), UPDATED)
        self.assertEqual(pr[:3], (registry.REGISTRY, "pulls", "POST"))
        self.assertEqual(pr[3]["base"], "main")
        self.assertEqual(pr[3]["head"], f"Cle2ment:{BRANCH}")
        for expected in (COMMIT, "server --stdio", "npm.cmd", "1.1.1", "1.1.2"):
            self.assertIn(expected, pr[3]["body"])

    def test_dry_run_and_duplicate_pr_do_not_write(self):
        registry.update(TAG, COMMIT, dry_run=True)
        self.responses[
            registry.REGISTRY, f"pulls?state=all&base=main&head=Cle2ment:{BRANCH}"
        ] = [{"html_url": "https://example.org/pull/1"}]
        registry.update(TAG, COMMIT)
        self.assertFalse(self.writes)

    def test_retry_never_overwrites_branch_or_submits_extra_files(self):
        self.responses[registry.FORK, f"git/matching-refs/heads/{BRANCH}"] = [
            {"ref": f"refs/heads/{BRANCH}", "object": {"sha": "existing"}}
        ]
        files = self.responses[
            registry.REGISTRY, f"compare/{BASE}...Cle2ment:{BRANCH}"
        ]["files"]
        files.append({"filename": "index.json"})
        with self.assertRaises(ValueError):
            registry.update(TAG, COMMIT)
        self.assertFalse(self.writes)
        files.pop()
        registry.update(TAG, COMMIT)
        self.assertEqual([call[1] for call in self.writes], ["pulls"])

    def test_same_or_newer_registered_version_is_left_alone(self):
        for text in (UPDATED, TEXT.replace("1.1.1", "1.1.10")):
            self.file(registry.REGISTRY, registry.PATH, BASE, text)
            registry.update(TAG, COMMIT)
        self.assertFalse(self.writes)

    def test_reject_changed_identity_conflicting_commit_and_block(self):
        for text in (
            TEXT.replace("88412363", "1"),
            TEXT.replace("1.1.1", "1.1.2"),
            'status = "blocked"\n' + TEXT,
            f'blocked_commits = ["{COMMIT}"]\n' + TEXT,
        ):
            self.file(registry.REGISTRY, registry.PATH, BASE, text)
            with self.assertRaises(ValueError):
                registry.update(TAG, COMMIT)
        self.assertFalse(self.writes)

    def test_refuse_invalid_or_unpublished_sources(self):
        for endpoint, change in (
            (f"releases/tags/{TAG}", {"draft": True}),
            (f"releases/tags/{TAG}", {"prerelease": True}),
            (f"commits/{TAG}", {"sha": "moved"}),
            (f"compare/{COMMIT}...master", {"status": "diverged"}),
        ):
            with (
                patch.dict(self.responses[registry.SOURCE, endpoint], change),
                self.assertRaises(ValueError),
            ):
                registry.update(TAG, COMMIT)
        with self.assertRaises(ValueError):
            registry.update("v1.1.2-rc.1", COMMIT)
        self.assertFalse(self.writes)
