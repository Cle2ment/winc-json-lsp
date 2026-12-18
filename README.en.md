# JSON(C) · JSON and JSONC support for Winc

<p align="center"><a href="README.md">简体中文</a> · <a href="README.en.md">English</a> · <a href="README.fr.md">Français</a></p>

JSON(C) adds syntax diagnostics, JSON Schema validation, completion, hover help and 13 snippets to Winc. It runs the standalone `vscode-json-language-server`. You don’t need VS Code.

[Marketplace registration](https://github.com/DEEIX-AI/winc-registry/blob/main/plugins/cle2ment.json-lsp.toml) · [Download ZIP](https://github.com/Cle2ment/winc-json-lsp/releases/latest) · [Open an issue](https://github.com/Cle2ment/winc-json-lsp/issues/new/choose)

User guides: [简体中文](plugins/cle2ment.json-lsp/README.zh-CN.md) · [English](plugins/cle2ment.json-lsp/README.md) · [繁體中文](plugins/cle2ment.json-lsp/README.zh-Hant.md)

## Installation

1. In Winc 0.3.798 or later, search the plugin marketplace for `cle2ment.json-lsp`. Alternatively, download the plugin ZIP from [GitHub Releases](https://github.com/Cle2ment/winc-json-lsp/releases/latest) (not `Source code`) and select it under Settings → Plugins → Add Plugin.
2. Enable the plugin, review the requested permissions and approve the programs you trust. Starting at the language server root, Winc looks for `node_modules/.bin` in each directory up the tree before searching `PATH`. Only approve programs from trusted projects.
3. **Skip this step if you already have the server.** If it’s missing locally, install Node.js and npm, then click Install and confirm the global installation. Winc will look for the server again. For remote projects, or if you prefer not to grant the plugin permission to run npm, run this command on the target host:

   ```sh
   npm install --global --ignore-scripts --no-audit --no-fund vscode-langservers-extracted@4.10.0
   ```

   This package includes several language servers and may replace an existing global version. The plugin never installs it automatically when you open or save a file. Restart Winc after changing `PATH` manually.

On Windows, the default launcher is npm’s `.cmd` file. If you only have a standalone `.exe`, set “Windows language server entry point” to `Windows (.exe)` in the plugin settings. No npm installation is needed in that case. On macOS and Linux, the command has no extension.

You can also install from the Git URL `https://github.com/Cle2ment/winc-json-lsp`. For development, register `plugins/cle2ment.json-lsp/` as a development plugin and disable the installed copy.

**Switching from custom commands:** The Winc settings `lsp.commands.json` and `lsp.commands.jsonc` take precedence over the plugin commands. Back them up, then remove only the keys you want the plugin to handle. An empty array disables the language service. To revert, disable the plugin and restore your backup. If your custom commands associate schemas by filename, read the section on schema associations in the guides above before switching.

## Verify in Winc

Save the following as both `demo.json` and `demo.jsonc`. Check that Winc identifies the latter as `JSON with Comments`. Only the first file should report a comment error.

```jsonc
{
  // JSONC
  "enabled": true
}
```

Replace the contents of `demo.json` with the following. When you’re online, Winc should report that `name` must be a string. Hover over the key for details or start a new line inside the object to try completion for `scripts`.

```json
{
  "$schema": "https://www.schemastore.org/package.json",
  "name": 42
}
```

## Local checks

You’ll need Winc 0.3.798 or later, Python 3.9+ and the default language server on `PATH` (`.cmd` on Windows). Run these checks from the repository root. They don’t build a ZIP.

```sh
winc plugin check plugins/cle2ment.json-lsp
python -B -m unittest discover -s tests
```

The tests cover the manifest, snippets, translations and stdio protocol. They don’t run the installer or replace UI and permission checks in Winc. If `winc` shows no output on Windows, use `& "$env:LOCALAPPDATA\Programs\winc\winc.exe"` instead of `winc` in PowerShell.

## Contributing

Questions, bug reports, translation improvements and code contributions are welcome in Chinese or English. Read the [contribution guide](CONTRIBUTING.md) and [code of conduct](CODE_OF_CONDUCT.md) first. Target `master` in pull requests. [Report vulnerabilities privately](https://github.com/Cle2ment/winc-json-lsp/security/advisories/new) and keep reproduction details out of public issues. See the [security policy](SECURITY.md).

## Releases

Pull requests and pushes to `master` run checks only. To release a version, update the plugin version in `plugin.json` and the release notes in `CHANGELOG.md` in a pull request. Once it’s merged, sync the default branch and push a signed tag matching the manifest version at the merged commit.

The [release workflow](.github/workflows/release.yml) verifies the version, runs tests, builds the ZIP in the runner’s temporary directory and attaches it to the GitHub Release. Don’t create or store ZIPs in the repository root. To retry a release, run the workflow manually from `master` and enter the tag. It uses the tagged source and won’t overwrite an existing asset of the same name.

Once cross-repository access is configured, a successful release automatically opens an update PR in [Winc Registry](https://github.com/DEEIX-AI/winc-registry). The marketplace index updates after the maintainers review and merge it. See the [contribution guide](CONTRIBUTING.md) for setup and retries.

## License

Copyright © 2026 Cle2ment and JSON(C) contributors.

This project is free software under the [GNU General Public License, version 3 or any later version](LICENSE) (`GPL-3.0-or-later`). It comes without any warranty. Winc and the separately installed language server are not bundled with the plugin and retain their own licenses.

References: [Winc plugin manual §18](https://winc.si/zh-cn/manual/plugins/) · [Manifest schema](https://winc.si/schema/plugin.schema.json) · [Standalone language server](https://github.com/hrsh7th/vscode-langservers-extracted)
