# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline stdio smoke test; run with an installed JSON language server on PATH."""

import json
import os
import subprocess
import tempfile
from pathlib import Path
from queue import Empty, Queue
from threading import Thread
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]
SERVER = "vscode-json-language-server"
WIN_NPM = SERVER + ".cmd"
WIN_EXE = SERVER + ".exe"
TIMEOUT = 10


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def check_manifest():
    path = ROOT / "cle2ment.json-lsp" / "plugin.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    contributes = manifest["contributes"]
    settings = [
        setting
        for setting in contributes["settings"]
        if setting["key"] == "windowsServer"
    ]
    require(
        len(settings) == 1
        and settings[0]["type"] == "choice"
        and settings[0]["options"] == ["", SERVER]
        and settings[0]["default"] == "",
        f"Unexpected windowsServer choices or default: {settings!r}",
    )
    permissions = manifest["permissions"]
    require(
        len(permissions) == 2
        and all(
            {"kind": "process", "command": name} in permissions
            for name in (SERVER, WIN_NPM)
        ),
        f"Unexpected process permissions: {permissions!r}",
    )
    requirements = manifest["requires"]
    require(
        len(requirements) == 1
        and requirements[0]["program"] == "${setting:windowsServer}"
        and requirements[0]["fallback"] == {"windows": WIN_NPM, "default": SERVER},
        f"Unexpected program requirement: {requirements!r}",
    )

    entries = contributes["languageServers"]
    expected = [
        {
            "language": language,
            "command": command,
            "args": ["--stdio"],
            "platforms": platforms,
            "localBin": ["node_modules/.bin"],
            **condition,
        }
        for language in ("json", "jsonc")
        for command, platforms, condition in (
            (WIN_NPM, ["windows"], {"when": {"settings": {"windowsServer": ""}}}),
            (WIN_EXE, ["windows"], {"when": {"settings": {"windowsServer": SERVER}}}),
            (SERVER, ["linux", "macos"], {}),
        )
    ]
    require(
        len(entries) == len(expected) and all(entry in entries for entry in expected),
        f"Unexpected language server contributions: {entries!r}",
    )
    print(
        "manifest: json/jsonc; Windows default .cmd, standalone .exe; Linux/macOS bare"
    )


def start_server(workspace):
    # Launch only the hard-coded command, never values read from the manifest.
    windows = os.name == "nt"
    name = WIN_NPM if windows else SERVER
    search_dirs = []
    for entry in os.get_exec_path():
        directory = Path(entry)
        if directory.is_absolute() and not directory.resolve().is_relative_to(ROOT):
            search_dirs.append(directory)
    for directory in search_dirs:
        executable = directory / name
        if (
            not executable.resolve().is_relative_to(ROOT)
            and executable.is_file()
            and (windows or os.access(executable, os.X_OK))
        ):
            break
    else:
        raise FileNotFoundError(f"{name} was not found on PATH outside the repository")

    env = dict(os.environ, PATH=os.pathsep.join(map(str, search_dirs)))
    pipes = {
        "cwd": workspace,
        "stdin": subprocess.PIPE,
        "stdout": subprocess.PIPE,
        "env": env,
    }
    if windows:
        cmd = Path(os.environ["SystemRoot"]) / "System32" / "cmd.exe"
        env["WINC_SMOKE_NPM_CMD"] = str(executable)
        return subprocess.Popen(
            f'"{cmd}" /d /s /v:off /c ""%WINC_SMOKE_NPM_CMD%" --stdio"',
            executable=cmd,
            **pipes,
        )
    return subprocess.Popen([executable, "--stdio"], **pipes)


class Lsp:
    def __init__(self, process):
        self.process = process
        self.inbox = Queue()
        self.request_id = 0
        Thread(target=self.read_frames, daemon=True).start()

    def read_frames(self):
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
        deadline = monotonic() + TIMEOUT
        while True:
            remaining = deadline - monotonic()
            try:
                if remaining <= 0:
                    raise Empty
                reply = self.inbox.get(timeout=remaining)
            except Empty:
                raise TimeoutError(f"{method}: no response in {TIMEOUT}s") from None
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
                require("error" not in reply, f"{method}: {reply.get('error')}")
                return reply["result"]

    def open(self, path, language, text):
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

    def diagnostics(self, document):
        report = self.request("textDocument/diagnostic", document)
        require(
            report["kind"] == "full", f"Expected a full diagnostic report: {report!r}"
        )
        return report["items"]


def exercise(lsp, workspace):
    uri = workspace.as_uri()
    result = lsp.request(
        "initialize",
        {
            "processId": os.getpid(),
            "rootUri": uri,
            "workspaceFolders": [{"uri": uri, "name": "smoke"}],
            "initializationOptions": {"handledSchemaProtocols": ["file"]},
            "capabilities": {
                "textDocument": {
                    "completion": {"completionItem": {"snippetSupport": True}},
                    "diagnostic": {},
                }
            },
        },
    )
    for provider in ("diagnosticProvider", "completionProvider", "hoverProvider"):
        require(
            result["capabilities"].get(provider),
            f"Missing server capability: {provider}",
        )
    lsp.send(method="initialized", params={})
    # An empty didChangeConfiguration disables validation in this server.

    commented = '{\n  // allowed only in JSONC\n  "ok": true\n}\n'
    strict = lsp.diagnostics(lsp.open(workspace / "strict.json", "json", commented))
    loose = lsp.diagnostics(lsp.open(workspace / "loose.jsonc", "jsonc", commented))
    require(
        any("comment" in item["message"].lower() for item in strict),
        f"JSON: {strict!r}",
    )
    require(not loose, f"JSONC: {loose!r}")
    print(f"comments: JSON {len(strict)} diagnostic(s); JSONC {len(loose)}")

    prop = "smokeName"
    description = "Property documentation from the local smoke schema"
    schema = workspace / "smoke.schema.json"
    schema.write_text(
        json.dumps(
            {
                "type": "object",
                "properties": {prop: {"type": "string", "description": description}},
            }
        ),
        encoding="utf-8",
    )
    start = '{\n  "$schema": "./smoke.schema.json",\n'
    typed = lsp.open(workspace / "typed.json", "json", start + f'  "{prop}": 42\n}}\n')
    items = lsp.diagnostics(typed)
    require(
        any(
            item["range"]["start"]["line"] == 2 and "string" in item["message"].lower()
            for item in items
        ),
        f"Missing local schema type diagnostic: {items!r}",
    )

    to_complete = lsp.open(workspace / "completion.json", "json", start + "  \n}\n")
    completions = lsp.request(
        "textDocument/completion",
        dict(to_complete, position={"line": 2, "character": 2}),
    )
    choices = (
        completions["items"] if isinstance(completions, dict) else completions or []
    )
    require(
        any(item["label"] == prop for item in choices),
        f"Missing completion: {choices!r}",
    )
    hover = lsp.request(
        "textDocument/hover", dict(typed, position={"line": 2, "character": 4})
    )
    require(
        hover and description in json.dumps(hover["contents"]),
        f"Missing schema hover: {hover!r}",
    )
    print(f"local $schema: string type diagnostic, {prop} completion and hover")


def main():
    check_manifest()
    with tempfile.TemporaryDirectory(prefix=".json-lsp-smoke-", dir=ROOT) as directory:
        workspace = Path(directory)
        process = start_server(workspace)
        try:
            lsp = Lsp(process)
            exercise(lsp, workspace)
            require(lsp.request("shutdown") is None, "Expected a null shutdown result")
            lsp.send(method="exit")
            status = process.wait(timeout=TIMEOUT)
            require(status == 0, f"Server exit status: {status}")
        finally:
            try:
                process.stdin.close()
            finally:
                if process.poll() is None:
                    process.kill()
                    process.wait(timeout=TIMEOUT)
    print("shutdown/exit: 0")


if __name__ == "__main__":
    main()
