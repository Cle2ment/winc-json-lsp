# JSON(C) · JSON / JSONC language support for Winc

<p align="center"><a href="README.md">简体中文</a> · <a href="README.en.md">English</a> · <a href="README.fr.md">Français</a></p>

JSON(C) provides syntax diagnostics, JSON Schema validation, completion, hover documentation, and 13 code snippets for Winc. It uses the standalone `vscode-json-language-server` and does not require VS Code to be installed.

[Plugin registry entry](https://github.com/DEEIX-AI/winc-registry/blob/main/plugins/cle2ment.json-lsp.toml) · [Download ZIP](https://github.com/Cle2ment/winc-json-lsp/releases/latest) · [Submit an issue](https://github.com/Cle2ment/winc-json-lsp/issues/new/choose)

User guides: [简体中文](plugins/cle2ment.json-lsp/README.zh-CN.md) · [English](plugins/cle2ment.json-lsp/README.md) · [繁體中文](plugins/cle2ment.json-lsp/README.zh-Hant.md)

## Installation

1. Search for `cle2ment.json-lsp` in the plugin marketplace of Winc 0.3.798 or later. Alternatively, download the plugin ZIP from [GitHub Releases](https://github.com/Cle2ment/winc-json-lsp/releases/latest) (do not choose `Source code`), then select that file in "Settings → Plugins → Add Plugin".
2. Enable the plugin and review and approve the required program permissions. Winc searches for `node_modules/.bin` upward from the language server root, then searches `PATH`. Only approve programs in trusted projects.
3. **Skip this step if a server is already available.** If the server is missing locally, install Node.js and npm first, then click "Install" and confirm the global installation. Winc will search for the server again after installation succeeds. For remote projects, or when you do not want to grant the plugin npm permissions, run the following manually on the target host:

   ```sh
   npm install --global --ignore-scripts --no-audit --no-fund vscode-langservers-extracted@4.10.0
   ```

   This package contains multiple language servers and may replace existing global versions. The plugin does not install automatically when opening or saving files. Restart Winc after manually modifying `PATH`.

On Windows, the plugin uses npm’s `.cmd` launcher by default. If you only have a standalone `.exe`, set “Windows language server entry point” to `Windows (.exe)` in the plugin settings. No npm installation is needed in that case. On macOS and Linux, the command has no extension.

You can also install from the Git URL `https://github.com/Cle2ment/winc-json-lsp`. During development, register `plugins/cle2ment.json-lsp/` as a development plugin and do not load the installed version at the same time.

**Switching from custom commands:** Winc's `lsp.commands.json` and `lsp.commands.jsonc` settings take precedence over plugin commands. Back them up first, then remove only the keys you want to hand over to the plugin. Do not change them to empty arrays, as that disables language services. To roll back, disable the plugin and restore the backup. If the old commands associate schemas by filename, read the association instructions in the user guide above before switching.

## Verify in Winc

Save the following content as `demo.json` and `demo.jsonc` respectively, and confirm that the latter's language is `JSON with Comments`. Only the former should report a comment error.

```jsonc
{
  // JSONC
  "enabled": true
}
```

Then replace `demo.json` with the following content. When online, `name` should indicate that its type must be a string. Hover over the key name to view its description, and try completing `scripts` on a new line inside the object.

```json
{
  "$schema": "https://www.schemastore.org/package.json",
  "name": 42
}
```

## Local checks

Requires Winc 0.3.798 or later, Python 3.9+, and the default language server in `PATH` (`.cmd` on Windows). Run the following checks from the repository root; they do not generate an installation package:

```sh
winc plugin check plugins/cle2ment.json-lsp
python -B -m unittest discover -s tests
```

The tests verify the manifest, snippets, translations, and stdio protocol. They do not execute installation commands and cannot replace Winc UI and permission testing. On Windows, if `winc` does not show results, you can use `& "$env:LOCALAPPDATA\Programs\winc\winc.exe"` in PowerShell instead of `winc`.

## Contributing

Questions, issue reports, translation improvements, and code contributions are welcome in Chinese or English. Please read the [contributing guide](CONTRIBUTING.md) and [code of conduct](CODE_OF_CONDUCT.md) first. The target branch for PRs is `master`. To report a security vulnerability, use [private reporting](https://github.com/Cle2ment/winc-json-lsp/security/advisories/new) and do not publicly disclose reproduction details; see the [security policy](SECURITY.md) for details.

## Release

PRs and pushes to the `master` branch only run checks. For a release, update the plugin's `plugin.json` version and `CHANGELOG.md` via a PR. After merging and syncing the main branch, push a signed tag matching the manifest version for that commit.

The [release workflow](.github/workflows/release.yml) verifies the version and runs tests, packages the plugin in a temporary directory on the runner, and attaches the ZIP to the GitHub Release. Do not generate or store ZIP files in the repository root. To re-release an existing version, manually run the workflow on `master` and enter the tag name; the workflow uses the source code at that tag and does not overwrite an existing attachment with the same name.

After cross-repository permissions are configured, a successful release automatically submits an update PR to [Winc Registry](https://github.com/DEEIX-AI/winc-registry). The marketplace index is updated only after official review and merging. See the [contributing guide](CONTRIBUTING.md) for configuration and retry instructions.

## License

Copyright © 2026 Cle2ment and JSON(C) contributors.

This project is licensed under the [GNU General Public License version 3 or any later version](LICENSE) (`GPL-3.0-or-later`), without warranty. Winc and the independently installed language server are not distributed with the plugin and are subject to their own licenses.

References: [Winc Plugin Manual §18](https://winc.si/zh-cn/manual/plugins/) · [Manifest Schema](https://winc.si/schema/plugin.schema.json) · [Standalone language server](https://github.com/hrsh7th/vscode-langservers-extracted)
