# SPDX-License-Identifier: GPL-3.0-or-later
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tools import translate


class RequestTranslationTests(unittest.TestCase):
    def setUp(self):
        self.source = {
            "locales": {"plugin.name": "JSON(C)"},
            "readme": '# JSON(C)\n\n```json\n{"name": "JSON(C)"}\n```\n',
        }
        self.enter_mock(translate.os, "environ", {"DEEPSEEK_API_KEY": "fake-key"})
        self.https = self.enter_mock(translate.http.client, "HTTPSConnection")
        self.sleep = self.enter_mock(translate.time, "sleep")
        self.connection = self.https.return_value
        self.response = self.connection.getresponse.return_value
        self.response.status = 200

    def enter_mock(self, owner, name, replacement=mock.DEFAULT):
        patcher = mock.patch.object(owner, name, replacement)
        self.addCleanup(patcher.stop)
        return patcher.start()

    @staticmethod
    def completion(content, finish_reason="stop"):
        choice = {"finish_reason": finish_reason, "message": {"content": content}}
        return json.dumps({"choices": [choice]}).encode()

    def test_json_request_retries_blank_content_and_restores_code(self):
        def read_completion():
            method, path, body, headers = self.connection.request.call_args.args
            self.assertEqual((method, path), ("POST", "/chat/completions"))
            self.assertEqual(headers["Authorization"], "Bearer fake-key")
            payload = json.loads(body)
            self.assertEqual(payload["model"], "deepseek-flash")
            self.assertEqual(payload["response_format"], {"type": "json_object"})
            content = payload["messages"][1]["content"]
            readme = json.loads(content)["readme"]
            self.assertIn("@@CODE_0@@", readme)
            self.assertNotIn("```", readme)
            if self.response.read.call_count == 1:
                return self.completion(" \n ")
            return self.completion(content)

        self.response.read.side_effect = read_completion

        result = translate.request_translation("en-US", self.source)

        self.assertIsInstance(result, str)
        self.assertEqual(json.loads(result), self.source)
        self.assertEqual(self.connection.request.call_count, 2)
        self.sleep.assert_called_once()

    def test_rejects_length_finish_reason_without_retry(self):
        self.response.read.return_value = self.completion(
            json.dumps(self.source), "length"
        )

        with self.assertRaisesRegex(ValueError, "Incomplete translation"):
            translate.request_translation("en-US", self.source)

        self.connection.request.assert_called_once()
        self.sleep.assert_not_called()

    def test_rejects_http_401_without_retry(self):
        self.response.status = 401

        with self.assertRaisesRegex(RuntimeError, "HTTP 401"):
            translate.request_translation("en-US", self.source)

        self.connection.request.assert_called_once()
        self.response.read.assert_not_called()
        self.sleep.assert_not_called()


class TranslateTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.plugin = self.root / "cle2ment.json-lsp"
        self.locales = self.plugin / "locales"
        self.locales.mkdir(parents=True)
        self.locale_source = self.locales / "zh-CN.json"
        self.readme_source = self.plugin / "README.zh-CN.md"
        self.source = {
            "locales": {"plugin.name": "JSON(C)", "x": "简体中文 ${file}"},
            "readme": "# JSON(C)\n\n简体中文 `demo.json` [帮助](https://example.test/)\n\n"
            "```json\n{}\n```\n",
        }
        self.locale_source.write_text(
            json.dumps(self.source["locales"]), encoding="utf-8"
        )
        self.readme_source.write_text(self.source["readme"], encoding="utf-8")

    def translation(self, text="English"):
        return {
            "locales": {"plugin.name": "JSON(C)", "x": f"{text} ${{file}}"},
            "readme": self.source["readme"]
            .replace("简体中文", text)
            .replace("帮助", "Help"),
        }

    def test_writes_all_target_mappings_without_changing_sources(self):
        originals = {
            path: path.read_bytes() for path in (self.locale_source, self.readme_source)
        }
        targets = {
            "en-US": ("README.md", self.translation()),
            "zh-Hant": ("README.zh-Hant.md", self.translation("繁體中文")),
            "fr-FR": ("README.fr-FR.md", self.translation("Français")),
        }

        def request(locale, source):
            self.assertEqual(source, self.source)
            return json.dumps(targets[locale][1])

        translate.translate(self.plugin, list(targets), request)

        for locale, (readme, expected) in targets.items():
            with self.subTest(locale=locale):
                locale_text = (self.locales / f"{locale}.json").read_text(
                    encoding="utf-8"
                )
                self.assertEqual(json.loads(locale_text), expected["locales"])
                self.assertEqual(
                    (self.plugin / readme).read_text(encoding="utf-8"),
                    expected["readme"],
                )
        for path, content in originals.items():
            self.assertEqual(path.read_bytes(), content)

    def test_rejects_invalid_responses(self):
        valid = json.dumps(self.translation())
        cases = {
            "wrong key": valid.replace('"x":', '"extra":'),
            "non-string value": valid.replace('"English ${file}"', "123"),
            "duplicate key": valid.replace('"x":', '"x": "wrong", "x":'),
            "placeholder": valid.replace("${file}", "${path}"),
            "brand": valid.replace("JSON(C)", "Json(c)", 1),
            "code block": valid.replace("{}", "[]"),
            "inline code": valid.replace("`demo.json`", "`other.json`"),
            "link destination": valid.replace(
                "https://example.test/", "https://other.test/"
            ),
            "empty": "",
            "non-JSON": "not JSON",
        }
        for case, response in cases.items():
            with self.subTest(case=case), self.assertRaises(ValueError):
                translate.translate(
                    self.plugin, ["en-US"], mock.Mock(return_value=response)
                )

    def test_later_failure_does_not_write_any_target(self):
        existing = self.plugin / "README.md"
        existing.write_bytes(b"previous translation\n")
        before = {
            path: path.read_bytes() for path in self.plugin.rglob("*") if path.is_file()
        }
        requested = []

        def request(locale, source):
            requested.append(locale)
            return json.dumps(self.translation()) if locale == "en-US" else ""

        with self.assertRaises(ValueError):
            translate.translate(self.plugin, ["en-US", "fr-FR"], request)

        self.assertEqual(requested, ["en-US", "fr-FR"])
        after = {
            path: path.read_bytes() for path in self.plugin.rglob("*") if path.is_file()
        }
        self.assertEqual(after, before)

    def test_load_targets(self):
        path = self.root / "targets.json"
        valid = ["en-US", "zh-Hant", "fr-FR"]
        path.write_text(json.dumps(valid), encoding="utf-8")
        self.assertEqual(translate.load_targets(path), valid)

        for targets in (
            ["en-US", "en-US"],
            ["zh-CN"],
            ["../escape"],
            [r"..\escape"],
            ["/tmp"],
        ):
            with self.subTest(targets=targets):
                path.write_text(json.dumps(targets), encoding="utf-8")
                with self.assertRaises(ValueError):
                    translate.load_targets(path)
