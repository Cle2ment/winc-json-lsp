# SPDX-License-Identifier: GPL-3.0-or-later
"""Verify Winc's launcher declarations and JSON/JSONC behavior over stdio."""

import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from queue import Empty, Queue
from threading import Thread
from time import monotonic

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
PLUGIN = REPOSITORY_ROOT / "plugins" / "cle2ment.json-lsp"
SERVER_COMMAND = "vscode-json-language-server"
INSTALL_ARGS = [
    "install",
    "--global",
    "--ignore-scripts",
    "--no-audit",
    "--no-fund",
    "vscode-langservers-extracted@4.10.0",
]
WINDOWS_NPM_LAUNCHER = SERVER_COMMAND + ".cmd"
WINDOWS_EXECUTABLE = SERVER_COMMAND + ".exe"
TIMEOUT_SECONDS = 10


class PluginManifestTests(unittest.TestCase):
    def setUp(self):
        manifest_path = PLUGIN / "plugin.json"
        self.manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    def test_registry_package_and_translations(self):
        self.assertEqual(self.manifest["winc"], ">=0.3.798")
        self.assertEqual(self.manifest["id"], PLUGIN.name)
        self.assertEqual(self.manifest["manifestVersion"], 1)
        self.assertEqual(self.manifest["type"], "declarative")
        self.assertNotIn("main", self.manifest)
        self.assertEqual(self.manifest["license"], "GPL-3.0-or-later")
        self.assertEqual(
            (PLUGIN / "LICENSE").read_bytes(),
            (REPOSITORY_ROOT / "LICENSE").read_bytes(),
        )
        keys = set(re.findall(r"%([\w.-]+)%", json.dumps(self.manifest)))
        locales = {path.stem for path in (PLUGIN / "locales").glob("*.json")}
        self.assertTrue({"en-US", "zh-CN", "zh-Hant"} <= locales)
        for locale in sorted(locales):
            with self.subTest(locale=locale):
                path = PLUGIN / "locales" / f"{locale}.json"
                table = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(set(table), keys)
                self.assertEqual(table["plugin.name"], "JSON(C)")
                self.assertTrue(all(value.strip() for value in table.values()))
                self.assertIn(INSTALL_ARGS[-1], table["install.confirm"])
                doc = "README.md" if locale == "en-US" else f"README.{locale}.md"
                self.assertTrue((PLUGIN / doc).read_text(encoding="utf-8").strip())

    def test_installer_is_explicit_local_and_pinned(self):
        (installer,) = self.manifest["contributes"]["commands"]
        self.assertEqual(installer["id"], self.manifest["requires"][0]["install"])
        self.assertEqual(installer["command"], {"windows": "npm.cmd", "default": "npm"})
        self.assertEqual(installer["args"], INSTALL_ARGS)
        self.assertIs(installer["shell"], False)
        self.assertEqual(installer["confirm"], "%install.confirm%")
        self.assertEqual(installer["cwd"], "${plugin:dir}")
        self.assertNotIn("runOnSave", installer)
        self.assertEqual(
            installer["when"], {"remote": False, "settings": {"windowsServer": ""}}
        )

    def test_snippet_defaults_expand_to_json(self):
        self.assertCountEqual(
            self.manifest["contributes"]["snippets"],
            [
                {"language": lang, "path": "snippets/schemas.json"}
                for lang in ("json", "jsonc")
            ],
        )
        path = PLUGIN / "snippets/schemas.json"
        snippets = json.loads(path.read_text(encoding="utf-8"))
        prefixes = set()
        for snippet in snippets.values():
            prefix = snippet["prefix"]
            with self.subTest(prefix=prefix):
                self.assertNotIn(prefix, prefixes)
                prefixes.add(prefix)
                body = snippet["body"]
                text = "\n".join(body) if isinstance(body, list) else body
                self.assertEqual(text.count("$0"), 1)
                self.assertIn(r"\$schema", text)
                # All placeholders here have plain, non-nested defaults.
                text = re.sub(r"\$\{\d+:([^{}]*)\}", r"\1", text)
                text = text.replace("$0", "").replace(r"\$", "$")
                if prefix.startswith("schema"):
                    text = "{" + text + "}"
                self.assertTrue(
                    json.loads(text)["$schema"].startswith(("https://", "./"))
                )
        self.assertTrue({"json-schema", "json-tsconfig", "json-package"} <= prefixes)

    def test_windows_launcher_defaults_to_npm_with_standalone_option(self):
        launcher_settings = [
            setting
            for setting in self.manifest["contributes"]["settings"]
            if setting["key"] == "windowsServer"
        ]
        self.assertEqual(len(launcher_settings), 1)
        launcher = launcher_settings[0]
        self.assertEqual(launcher["type"], "choice")
        self.assertEqual(launcher["options"], ["", SERVER_COMMAND])
        self.assertEqual(launcher["default"], "")

    def test_permissions_cover_only_server_and_pinned_installer(self):
        self.assertCountEqual(
            self.manifest["permissions"],
            [
                {"kind": "process", "command": SERVER_COMMAND},
                {"kind": "process", "command": WINDOWS_NPM_LAUNCHER},
                {"kind": "process", "command": "npm", "args": INSTALL_ARGS},
                {"kind": "process", "command": "npm.cmd", "args": INSTALL_ARGS},
            ],
        )

    def test_required_program_uses_platform_specific_fallbacks(self):
        requirements = self.manifest["requires"]
        self.assertEqual(len(requirements), 1)
        self.assertEqual(requirements[0]["program"], "${setting:windowsServer}")
        self.assertEqual(
            requirements[0]["fallback"],
            {"windows": WINDOWS_NPM_LAUNCHER, "default": SERVER_COMMAND},
        )

    def test_json_and_jsonc_register_stdio_launchers_for_each_platform(self):
        launchers = [
            {
                "command": WINDOWS_NPM_LAUNCHER,
                "platforms": ["windows"],
                "when": {"settings": {"windowsServer": ""}},
            },
            {
                "command": WINDOWS_EXECUTABLE,
                "platforms": ["windows"],
                "when": {"settings": {"windowsServer": SERVER_COMMAND}},
            },
            {"command": SERVER_COMMAND, "platforms": ["linux", "macos"]},
        ]
        expected_servers = [
            {
                "language": language,
                "args": ["--stdio"],
                "localBin": ["node_modules/.bin"],
                **launcher,
            }
            for language in ("json", "jsonc")
            for launcher in launchers
        ]
        self.assertCountEqual(
            self.manifest["contributes"]["languageServers"], expected_servers
        )


def start_json_language_server(workspace):
    # Launch only the hard-coded command, never values read from the manifest.
    is_windows = os.name == "nt"
    command = WINDOWS_NPM_LAUNCHER if is_windows else SERVER_COMMAND
    search_directories = []
    for entry in os.get_exec_path():
        directory = Path(entry)
        if directory.is_absolute() and not directory.resolve().is_relative_to(
            REPOSITORY_ROOT
        ):
            search_directories.append(directory)
    for directory in search_directories:
        executable = directory / command
        if (
            not executable.resolve().is_relative_to(REPOSITORY_ROOT)
            and executable.is_file()
            and (is_windows or os.access(executable, os.X_OK))
        ):
            break
    else:
        raise FileNotFoundError(
            f"{command} was not found on PATH outside the repository"
        )

    environment = dict(os.environ, PATH=os.pathsep.join(map(str, search_directories)))
    if is_windows:
        command_shell = Path(os.environ["SystemRoot"]) / "System32" / "cmd.exe"
        environment["WINC_JSON_SERVER_CMD"] = str(executable)
        arguments = (
            f'"{command_shell}" /d /s /v:off /c ""%WINC_JSON_SERVER_CMD%" --stdio"'
        )
    else:
        command_shell = None
        arguments = [executable, "--stdio"]

    return subprocess.Popen(
        arguments,
        executable=command_shell,
        cwd=workspace,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        env=environment,
    )


class StdioLspClient:
    def __init__(self, process):
        self.process = process
        self.inbox = Queue()
        self.request_id = 0
        Thread(target=self.read_server_messages, daemon=True).start()

    def read_server_messages(self):
        try:
            with self.process.stdout as stream:
                while True:
                    headers = {}
                    while (line := stream.readline()) != b"\r\n":
                        if not line:
                            raise EOFError("server closed stdout")
                        name, value = line.split(b":", 1)
                        headers[name.lower()] = value.strip()
                    size = int(headers[b"content-length"])
                    payload = stream.read(size)
                    if len(payload) != size:
                        raise EOFError("incomplete LSP frame")
                    self.inbox.put(json.loads(payload))
        except (EOFError, KeyError, OSError, OverflowError, ValueError) as error:
            self.inbox.put(error)

    def send(self, **message):
        payload = json.dumps(dict(jsonrpc="2.0", **message)).encode("utf-8")
        self.process.stdin.write(
            f"Content-Length: {len(payload)}\r\n\r\n".encode() + payload
        )
        self.process.stdin.flush()

    def request(self, method, params=None):
        self.request_id += 1
        self.send(
            id=self.request_id,
            method=method,
            **({"params": params} if params is not None else {}),
        )
        deadline = monotonic() + TIMEOUT_SECONDS
        while True:
            remaining = deadline - monotonic()
            try:
                if remaining <= 0:
                    raise Empty
                reply = self.inbox.get(timeout=remaining)
            except Empty:
                raise TimeoutError(
                    f"{method}: no response in {TIMEOUT_SECONDS}s"
                ) from None
            if isinstance(reply, Exception):
                raise reply
            if "method" in reply:
                if "id" in reply:
                    # In particular, do not fetch any vscode/content requests.
                    self.send(
                        id=reply["id"],
                        error={"code": -32601, "message": "Method not implemented"},
                    )
                continue
            if reply.get("id") == self.request_id:
                if "error" in reply:
                    raise AssertionError(f"{method}: {reply['error']}")
                return reply["result"]

    def open_document(self, path, language, text):
        path.write_text(text, encoding="utf-8")
        document = {"uri": path.as_uri()}
        self.send(
            method="textDocument/didOpen",
            params={
                "textDocument": dict(
                    document, languageId=language, version=1, text=text
                )
            },
        )
        return {"textDocument": document}

    def request_diagnostics(self, document):
        report = self.request("textDocument/diagnostic", document)
        if report["kind"] != "full":
            raise AssertionError(f"Expected a full diagnostic report: {report!r}")
        return report["items"]

    def initialize(self, workspace):
        workspace_uri = workspace.as_uri()
        result = self.request(
            "initialize",
            {
                "processId": os.getpid(),
                "rootUri": workspace_uri,
                "workspaceFolders": [{"uri": workspace_uri, "name": workspace.name}],
                "initializationOptions": {"handledSchemaProtocols": ["file"]},
                "capabilities": {
                    "textDocument": {
                        "completion": {"completionItem": {"snippetSupport": True}},
                        "diagnostic": {},
                    }
                },
            },
        )
        self.send(method="initialized", params={})
        # An empty didChangeConfiguration disables validation in this server.
        return result["capabilities"]


class JsonLanguageServerTests(unittest.TestCase):
    COMMENTED_DOCUMENT = '{\n  // allowed only in JSONC\n  "enabled": true\n}\n'
    PROJECT_NAME_DESCRIPTION = "Project display name"

    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="json-language-server-")
        self.addCleanup(directory.cleanup)
        self.workspace = Path(directory.name)
        self.process = start_json_language_server(self.workspace)
        self.addCleanup(self.stop_remaining_server_process)
        self.addCleanup(self.process.stdin.close)
        self.client = StdioLspClient(self.process)
        self.capabilities = self.client.initialize(self.workspace)

    def tearDown(self):
        self.assertIsNone(self.client.request("shutdown"))
        self.client.send(method="exit")
        self.assertEqual(self.process.wait(timeout=TIMEOUT_SECONDS), 0)

    def stop_remaining_server_process(self):
        if self.process.poll() is None:
            self.process.kill()
            self.process.wait(timeout=TIMEOUT_SECONDS)

    def test_server_advertises_diagnostics_completion_and_hover(self):
        for provider in ("diagnosticProvider", "completionProvider", "hoverProvider"):
            self.assertTrue(self.capabilities.get(provider), provider)

    def test_json_reports_line_comments(self):
        document = self.client.open_document(
            self.workspace / "comments.json", "json", self.COMMENTED_DOCUMENT
        )
        diagnostics = self.client.request_diagnostics(document)
        self.assertTrue(
            any("comment" in item["message"].lower() for item in diagnostics),
            diagnostics,
        )

    def test_jsonc_accepts_line_comments(self):
        document = self.client.open_document(
            self.workspace / "comments.jsonc", "jsonc", self.COMMENTED_DOCUMENT
        )
        self.assertEqual(self.client.request_diagnostics(document), [])

    def open_project_with_local_schema(self, property_line):
        schema = {
            "type": "object",
            "properties": {
                "projectName": {
                    "type": "string",
                    "description": self.PROJECT_NAME_DESCRIPTION,
                }
            },
        }
        schema_path = self.workspace / "project.schema.json"
        schema_path.write_text(json.dumps(schema), encoding="utf-8")
        document_text = (
            f'{{\n  "$schema": "./project.schema.json",\n  {property_line}\n}}\n'
        )
        return self.client.open_document(
            self.workspace / "project.json", "json", document_text
        )

    def test_local_schema_reports_number_instead_of_string(self):
        document = self.open_project_with_local_schema('"projectName": 42')
        diagnostics = self.client.request_diagnostics(document)
        self.assertTrue(
            any(
                item["range"]["start"]["line"] == 2
                and "string" in item["message"].lower()
                for item in diagnostics
            ),
            diagnostics,
        )

    def test_completion_suggests_local_schema_property(self):
        document = self.open_project_with_local_schema("")
        completions = self.client.request(
            "textDocument/completion",
            dict(document, position={"line": 2, "character": 2}),
        )
        items = completions["items"] if isinstance(completions, dict) else completions
        self.assertIn("projectName", [item["label"] for item in items or []])

    def test_hover_shows_local_schema_property_description(self):
        document = self.open_project_with_local_schema('"projectName": "Example"')
        hover = self.client.request(
            "textDocument/hover",
            dict(document, position={"line": 2, "character": 4}),
        )
        self.assertIsNotNone(hover)
        self.assertIn(self.PROJECT_NAME_DESCRIPTION, json.dumps(hover["contents"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
