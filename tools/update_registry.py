# SPDX-License-Identifier: GPL-3.0-or-later
"""Propose a published JSON(C) version to Winc Registry, never push to upstream."""

import argparse
import base64
import json
import re
import subprocess

SOURCE = "Cle2ment/winc-json-lsp"
FORK = "Cle2ment/winc-registry"
REGISTRY = "DEEIX-AI/winc-registry"
PLUGIN = "cle2ment.json-lsp"
PATH = f"plugins/{PLUGIN}.toml"
URL = f"https://github.com/{SOURCE}"


def api(repo, endpoint, method="GET", **data):
    cmd = ["gh", "api", f"repos/{repo}/{endpoint}".rstrip("/")]
    if method != "GET":
        cmd += ["--method", method, "--input", "-"]
    return json.loads(subprocess.check_output(cmd, input=json.dumps(data).encode() if data else None))


def version_number(version):
    if not re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", version, re.ASCII):
        raise ValueError(f"Expected a stable release, got {version!r}")
    return tuple(map(int, version.split(".")))


def registration(text, version, commit):
    # Keep the registry's formatting, comments and author tables intact.
    import tomllib

    current = tomllib.loads(text)
    expected = {
        "repository": SOURCE,
        "repository_id": 1500182129,
        "owner_id": 88412363,
        "path": f"plugins/{PLUGIN}",
    }
    if any(current.get(k) != v for k, v in expected.items()):
        raise ValueError("Registry source or ownership changed; review manually")
    if current.get("status", "active") != "active" or commit in current.get("blocked_commits", []):
        raise ValueError("Registry status requires manual review")
    old = current["version"]
    if version_number(version) < version_number(old):
        return old, text
    if (version, commit) == (old, current["commit"]):
        return old, text
    if version == old or commit == current["commit"]:
        raise ValueError("Conflicting version or pinned commit in registry")
    updated = text
    for key, value in (("version", version), ("commit", commit)):
        updated = re.sub(
            rf'^{key}[ \t]*=[ \t]*"{re.escape(current[key])}"',
            f'{key} = "{value}"', updated, count=1, flags=re.MULTILINE,
        )
    if tomllib.loads(updated) != dict(current, version=version, commit=commit):
        raise ValueError("Unexpected registration format")
    return old, updated


def read_file(repo, path, ref):
    file = api(repo, f"contents/{path}?ref={ref}")
    return base64.b64decode(file["content"]).decode(), file["sha"]


def proposal(old, version, commit, manifest):
    commands = manifest["contributes"]["languageServers"]
    launchers = sorted({" ".join([entry["command"], *entry["args"]]) for entry in commands})
    permissions = json.dumps(manifest.get("permissions", []), ensure_ascii=False, indent=2)
    return f"""## 变更说明

更新 JSON(C) 的社区插件注册，仅修改 `version` 和 `commit`。
[版本说明]({URL}/blob/{commit}/plugins/{PLUGIN}/CHANGELOG.md) · [源码差异]({URL}/compare/v{old}...v{version})

| 插件 | 原版本 | 新版本 | 上游提交 |
| --- | --- | --- | --- |
| `{PLUGIN}` | {old} | {version} | [{commit}]({URL}/commit/{commit}) |

**审核要点**

[清单]({URL}/blob/{commit}/plugins/{PLUGIN}/plugin.json)要求 Winc `{manifest['winc']}`。
依赖独立 JSON 语言服务器，npm 版需要 Node.js 和 npm。仅本地经用户确认后才执行全局安装。
语言服务器启动命令：{", ".join(f"`{cmd}`" for cmd in launchers)}。

申请的权限及安装参数：

```json
{permissions}
```

**校验结果**

[发布构建]({URL}/releases/tag/v{version})已通过 Winc 插件检查、自动化测试及 ZIP 校验。
已核对版本标签、清单版本和默认分支历史。"""


def update(tag, commit, *, dry_run=False):
    if not tag.startswith("v") or not re.fullmatch("[0-9a-f]{40}", commit):
        raise ValueError("Expected a version tag and full commit SHA")
    version = tag[1:]
    version_number(version)
    release = api(SOURCE, f"releases/tags/{tag}")
    if release["draft"] or release["prerelease"] or release["tag_name"] != tag:
        raise ValueError("Not a published stable release")
    if api(SOURCE, f"commits/{tag}")["sha"] != commit:
        raise ValueError("Tag moved since the release build")
    comparison = api(SOURCE, f"compare/{commit}...master")
    if comparison["status"] not in ("ahead", "identical"):
        raise ValueError("Release commit is not in master")
    manifest = json.loads(read_file(SOURCE, f"plugins/{PLUGIN}/plugin.json", commit)[0])
    if manifest["id"] != PLUGIN or manifest["version"] != version:
        raise ValueError("Release manifest mismatch")

    base = api(REGISTRY, "commits/main")["sha"]
    text, blob = read_file(REGISTRY, PATH, base)
    old, updated = registration(text, version, commit)
    if text == updated:
        print(f"Registry already has {old}; no update needed.")
        return

    branch = f"automation/{PLUGIN}-{tag}"
    head = f"Cle2ment:{branch}"
    title = f"Update {PLUGIN} to {version}"
    body = proposal(old, version, commit, manifest)
    if api(FORK, "")["parent"]["full_name"] != REGISTRY:
        raise ValueError("Unexpected registry fork")
    existing = api(REGISTRY, f"pulls?state=all&base=main&head={head}")
    if existing:
        print(f"Already submitted: {existing[0]['html_url']}")
        return
    if dry_run:
        print(updated, body, sep="\n")
        return

    # Start at upstream main, not the fork's potentially outdated default branch.
    ref = f"refs/heads/{branch}"
    refs = api(FORK, f"git/matching-refs/heads/{branch}")
    tip = next((item["object"]["sha"] for item in refs if item["ref"] == ref), None)
    if tip is None:
        api(FORK, "git/refs", "POST", ref=ref, sha=base)
    if tip is None or tip == base:
        content = base64.b64encode(updated.encode()).decode()
        api(FORK, f"contents/{PATH}", "PUT", branch=branch, message=title, sha=blob, content=content)
    # A retry after a failed PR request must not submit unrelated fork edits.
    diff = api(REGISTRY, f"compare/{base}...{head}")
    if (
        diff["ahead_by"] != 1
        or [f["filename"] for f in diff["files"]] != [PATH]
        or read_file(FORK, PATH, branch)[0] != updated
    ):
        raise ValueError("Unexpected fork changes; review the branch manually")
    pr = api(REGISTRY, "pulls", "POST", head=head, base="main", title=title, body=body)
    print(f"Submitted: {pr['html_url']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tag")
    parser.add_argument("commit")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    update(args.tag, args.commit, dry_run=args.dry_run)
