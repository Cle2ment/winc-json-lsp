# SPDX-License-Identifier: GPL-3.0-or-later
import json
import os
import unittest
from unittest.mock import patch

from tools import publish_translations as publish


class TranslationPublishingTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, {
            "GITHUB_REPOSITORY": "example/plugin",
            "GITHUB_REPOSITORY_OWNER": "example",
            "GH_TOKEN": "bot-token",
            "TRANSLATION_PAT": "pat-token",
        }, clear=True)
        env.start()
        self.addCleanup(env.stop)
        self.calls = []
        self.responses = {
            "git/commits/base": {"tree": {"sha": "original"}},
            "git/trees": {"sha": "translated"},
            "git/commits": {"sha": "signed", "verification": {"verified": True}},
            "git/ref/heads/master": {"object": {"sha": "base"}},
            "git/matching-refs/heads/automation/readme-translations": [],
            "git/refs": {},
            "pulls?state=open&base=master&head=example:automation/readme-translations": [],
            "pulls": {"html_url": "new"},
        }
        gh = patch.object(publish.subprocess, "check_output", side_effect=self.request)
        gh.start()
        self.addCleanup(gh.stop)

    def request(self, cmd, *, input, env):
        self.assertEqual(cmd[:2], ["gh", "api"])
        endpoint = cmd[2].removeprefix("repos/example/plugin/")
        self.assertNotIn("TRANSLATION_PAT", env)
        if input:
            self.assertEqual(cmd[3:], ["--method", cmd[4], "--input", "-"])
            expected = "bot-token" if endpoint in ("git/trees", "git/commits") else "pat-token"
            self.assertEqual(env["GH_TOKEN"], expected)
            self.calls.append((endpoint, cmd[4], json.loads(input)))
        return json.dumps(self.responses[endpoint]).encode()

    def test_new_pr_signs_only_translations_and_publishes_as_pat_owner(self):
        with patch("builtins.print"):
            publish.publish("readme", "base")
        tree, commit, ref, pr = self.calls
        self.assertEqual(tree[2]["base_tree"], "original")
        self.assertEqual(
            [item["path"] for item in tree[2]["tree"]],
            ["README.en.md", "README.fr.md"],
        )
        self.assertEqual(commit[2]["parents"], ["base"])
        self.assertEqual(set(commit[2]), {"tree", "parents", "message"})
        self.assertEqual(ref, ("git/refs", "POST", {
            "ref": "refs/heads/automation/readme-translations", "sha": "signed",
        }))
        self.assertEqual(pr[:2], ("pulls", "POST"))
        self.assertEqual(pr[2]["base"], "master")
        self.assertEqual(pr[2]["head"], "automation/readme-translations")

    def test_existing_pr_uses_pat_for_synchronize_without_opening_a_duplicate(self):
        branch = "automation/plugin-translations"
        self.responses.update({
            f"git/matching-refs/heads/{branch}": [{"ref": f"refs/heads/{branch}"}],
            f"git/refs/heads/{branch}": {},
            f"pulls?state=open&base=master&head=example:{branch}": [{"number": 5}],
            "pulls/5": {"html_url": "existing"},
        })
        with patch("builtins.print"), patch.object(publish, "load_targets", return_value=["en-US"]):
            publish.publish("plugin", "base")
        tree, _, ref, pr = self.calls
        self.assertEqual(
            [item["path"] for item in tree[2]["tree"]],
            ["plugins/cle2ment.json-lsp/README.md", "plugins/cle2ment.json-lsp/locales/en-US.json"],
        )
        self.assertEqual(ref[:2], (f"git/refs/heads/{branch}", "PATCH"))
        self.assertEqual(ref[2]["sha"], "signed")
        self.assertEqual(pr[:2], ("pulls/5", "PATCH"))

    def test_no_changes_leave_branches_alone(self):
        self.responses["git/trees"]["sha"] = "original"
        with patch("builtins.print"):
            publish.publish("readme", "base")
        self.assertEqual([call[0] for call in self.calls], ["git/trees"])

    def test_unverified_commit_or_outdated_source_cannot_move_ref(self):
        for endpoint, response in (
            ("git/commits", {"verification": {"verified": False}}),
            ("git/ref/heads/master", {"object": {"sha": "new"}}),
        ):
            with self.subTest(endpoint=endpoint), patch.dict(self.responses, {endpoint: response}):
                self.calls.clear()
                with self.assertRaises(RuntimeError):
                    publish.publish("readme", "base")
                self.assertEqual([call[0] for call in self.calls], ["git/trees", "git/commits"])
