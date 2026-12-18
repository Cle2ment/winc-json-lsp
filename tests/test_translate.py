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

    def test_readme_request_masks_and_restores_indented_code(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "README.md"
            body = "1. 安装\n\n   ```sh\n   echo 安装\n   ```\n"
            navigation = translate.README_NAVIGATION
            source.write_text(f"# 标题\n\n{navigation}\n\n{body}", encoding="utf-8")

            def read_completion():
                payload = json.loads(self.connection.request.call_args.args[2])
                prompt = payload["messages"][0]["content"]
                self.assertIn(
                    "en-US" if self.response.read.call_count == 1 else "fr-FR", prompt
                )
                self.assertNotIn("locales", prompt)
                request = json.loads(payload["messages"][1]["content"])
                self.assertEqual(
                    request, {"readme": "# 标题\n\n1. 安装\n\n@@CODE_0@@\n"}
                )
                title = "# Title" if self.response.read.call_count == 1 else "# Titre"
                return self.completion(
                    json.dumps({"readme": request["readme"].replace("# 标题", title)})
                )

            self.response.read.side_effect = read_completion
            translate.translate_readme(root, translate.request_translation)

            for name, title in (
                ("README.en.md", "# Title"),
                ("README.fr.md", "# Titre"),
            ):
                self.assertEqual(
                    (root / name).read_text(encoding="utf-8"),
                    f"{title}\n\n{navigation}\n\n{body}",
                )

    def test_readme_request_rejects_marker_moved_into_prose(self):
        self.response.read.return_value = self.completion(
            json.dumps({"readme": "# Title\n\nRun @@CODE_0@@\n"})
        )
        with self.assertRaisesRegex(ValueError, "marker is not on its own line"):
            translate.request_translation(
                "en-US", {"readme": "# 标题\n\n   ```sh\n   echo 安装\n   ```\n"}
            )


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


class TranslateReadmeTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.navigation = (
            '<p align="center"><a href="README.md">简体中文</a> · '
            '<a href="README.en.md">English</a> · <a href="README.fr.md">Français</a></p>'
        )
        self.title = "# JSON(C) · 指南"
        self.body = (
            "## 指南\n\n"
            "1. 阅读[指南](docs/guide.md)，再使用 `demo.json`。\n\n"
            "   ```sh\n   echo example\n   ```\n"
        )
        self.original = f"{self.title}\n\n{self.navigation}\n\n{self.body}"
        self.markdown = f"{self.title}\n\n{self.body}"
        self.source = self.root / "README.md"
        self.source.write_text(self.original, encoding="utf-8")

    def test_checked_in_readmes_place_navigation_below_h1(self):
        for name in ("README.md", "README.en.md", "README.fr.md"):
            with self.subTest(readme=name):
                lines = (translate.ROOT / name).read_text(encoding="utf-8").splitlines()
                self.assertRegex(lines[0], r"^# \S")
                self.assertEqual(lines[1:4], ["", self.navigation, ""])
                self.assertTrue(lines[4].strip())
                self.assertEqual(lines.count(self.navigation), 1)

    def test_readme_targets_keep_header_and_sources(self):
        plugin = self.root / "plugins" / "cle2ment.json-lsp" / "locales" / "zh-CN.json"
        plugin.parent.mkdir(parents=True)
        plugin.write_bytes(b"{}\n")
        translated = {"en-US": "Guide", "fr-FR": "Documentation"}

        def request(locale, source):
            self.assertEqual(source, {"readme": self.markdown})
            return json.dumps(
                {"readme": self.markdown.replace("指南", translated[locale])}
            )

        mock_request = mock.Mock(side_effect=request)
        translate.translate_readme(self.root, mock_request)

        self.assertEqual(
            [call.args[0] for call in mock_request.call_args_list], ["en-US", "fr-FR"]
        )
        self.assertEqual(
            set(self.root.iterdir()),
            {
                self.source,
                self.root / "README.en.md",
                self.root / "README.fr.md",
                self.root / "plugins",
            },
        )
        for name, locale in (("README.en.md", "en-US"), ("README.fr.md", "fr-FR")):
            self.assertEqual(
                (self.root / name).read_text(encoding="utf-8"),
                self.original.replace("指南", translated[locale]),
            )
        self.assertEqual(self.source.read_text(encoding="utf-8"), self.original)
        self.assertEqual(tuple(plugin.parent.iterdir()), (plugin,))
        self.assertEqual(plugin.read_bytes(), b"{}\n")

    def test_rejects_bad_source_header_before_request(self):
        for invalid in (
            f"{self.navigation}\n\n{self.markdown}",
            self.original.replace("\n\n", "\n", 1),
            self.original.replace("# JSON(C)", "## JSON(C)", 1),
            self.original.replace(self.navigation, self.navigation + "\n"),
            self.original.replace(
                self.navigation, self.navigation.replace("English", "EN")
            ),
        ):
            with self.subTest(invalid=invalid):
                self.source.write_text(invalid, encoding="utf-8")
                request = mock.Mock()
                with self.assertRaisesRegex(ValueError, "language navigation"):
                    translate.translate_readme(self.root, request)
                request.assert_not_called()

    def test_invalid_second_translation_does_not_write_either_target(self):
        english, french = (
            self.root / name for name in ("README.en.md", "README.fr.md")
        )
        english.write_bytes(b"old English\n")
        french.write_bytes(b"old French\n")
        valid = self.markdown.replace("指南", "Guide")
        for invalid in (
            {"readme": valid, "locales": {}},
            {"readme": "\n" + valid},
            {"readme": "Introduction\n\n" + valid},
            {"readme": valid.replace("# JSON(C) · Guide", "# ###", 1)},
            {"readme": valid.replace("# JSON(C) · Guide", "## JSON(C) · Guide", 1)},
            {"readme": valid.replace("\n\n", f"\n\n{self.navigation}\n\n", 1)},
            {"readme": valid.replace("## Guide", "### Guide")},
            {"readme": valid.replace("   ```", "```")},
            {"readme": valid.replace("echo example", "echo other")},
            {"readme": valid.replace("`demo.json`", "`other.json`")},
            {"readme": valid.replace("docs/guide.md", "docs/other.md")},
            {"readme": valid.replace("[Guide]", "![Guide]")},
            {"readme": valid + '\n<a href="other.md">Other</a>\n'},
            {"readme": valid + '\n<img src="other.png">\n'},
            {"readme": valid + "\n@@CODE_1@@\n"},
        ):
            with self.subTest(invalid=invalid):
                request = mock.Mock(
                    side_effect=[json.dumps({"readme": valid}), json.dumps(invalid)]
                )
                with self.assertRaises(ValueError):
                    translate.translate_readme(self.root, request)
                self.assertEqual(request.call_count, 2)
                self.assertEqual(english.read_bytes(), b"old English\n")
                self.assertEqual(french.read_bytes(), b"old French\n")

    def test_cli_dispatches_plugin_by_default_and_readme_on_flag(self):
        self.addCleanup(mock.patch.stopall)
        mock.patch.dict(translate.os.environ, {"DEEPSEEK_API_KEY": "fake-key"}).start()
        targets = mock.patch.object(
            translate, "load_targets", return_value=["en-US"]
        ).start()
        plugin = mock.patch.object(translate, "translate").start()
        readme = mock.patch.object(translate, "translate_readme").start()
        translate.main(["--readme"])
        readme.assert_called_once_with(translate.ROOT, translate.request_translation)
        targets.assert_not_called()
        plugin.assert_not_called()

        translate.main([])
        targets.assert_called_once_with(translate.TARGETS)
        plugin.assert_called_once_with(
            translate.PLUGIN, ["en-US"], translate.request_translation
        )
