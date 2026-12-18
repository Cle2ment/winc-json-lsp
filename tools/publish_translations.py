# SPDX-License-Identifier: GPL-3.0-or-later
"""Sign a translation snapshot as the Actions bot, then publish it as the PAT owner."""

import argparse
import json
import os
import subprocess
from pathlib import Path

from tools.translate import PLUGIN, README_TARGETS, ROOT, TARGETS, load_targets


def targets(kind):
    if kind == "readme":
        return list(README_TARGETS.values())
    directory = PLUGIN.relative_to(ROOT).as_posix()
    paths = []
    for tag in load_targets(TARGETS):
        name = "README.md" if tag == "en-US" else f"README.{tag}.md"
        paths.extend([f"{directory}/{name}", f"{directory}/locales/{tag}.json"])
    return paths


def api(endpoint, method="GET", *, bot=False, **data):
    env = os.environ.copy()
    pat = env.pop("TRANSLATION_PAT")
    if not bot:
        env["GH_TOKEN"] = pat
    cmd = ["gh", "api", f"repos/{env['GITHUB_REPOSITORY']}/{endpoint}"]
    if data:
        cmd.extend(["--method", method, "--input", "-"])
    payload = json.dumps(data).encode() if data else None
    return json.loads(subprocess.check_output(cmd, input=payload, env=env))


def publish(kind, base):
    branch = f"automation/{kind}-translations"
    label = "README" if kind == "readme" else "plugin"
    title = f"i18n: sync {label} translations from zh-CN"
    files = [
        {"path": path, "type": "blob", "mode": "100644", "content": Path(path).read_text(encoding="utf-8")}
        for path in targets(kind)
    ]
    parent = api("git/commits/" + base)
    original = parent["tree"]["sha"]
    tree = api("git/trees", "POST", bot=True, base_tree=original, tree=files)
    if tree["sha"] == original:
        print("Translations unchanged.")
        return

    # The REST API signs bot commits only if no author, committer or signature is supplied.
    commit = api("git/commits", "POST", bot=True, tree=tree["sha"], parents=[base], message=title)
    if not commit["verification"]["verified"]:
        raise RuntimeError("GitHub did not verify the translation commit")

    # Both the ref update (synchronize) and PR creation (opened) must use the PAT
    # so that the build runs without a separate workflow approval.
    ref = f"refs/heads/{branch}"
    refs = api(f"git/matching-refs/heads/{branch}")
    if api("git/ref/heads/master")["object"]["sha"] != base:
        raise RuntimeError("master has advanced; rerun translation from the current source")
    if any(item["ref"] == ref for item in refs):
        api(f"git/{ref}", "PATCH", sha=commit["sha"], force=True)
    else:
        api("git/refs", "POST", ref=ref, sha=commit["sha"])

    owner = os.environ["GITHUB_REPOSITORY_OWNER"]
    existing = api(f"pulls?state=open&base=master&head={owner}:{branch}")
    body = (
        f"Generated with DeepSeek Flash from {base}.\n"
        "Review technical terms, installation instructions and Markdown before merging.\n"
        "This branch is refreshed on each translation run."
    )
    if existing:
        pr = api(f"pulls/{existing[0]['number']}", "PATCH", body=body)
    else:
        pr = api("pulls", "POST", head=branch, base="master", title=title, body=body)
    print(pr["html_url"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=("plugin", "readme"))
    args = parser.parse_args()
    if not os.environ.get("TRANSLATION_PAT"):
        raise SystemExit("Configure the TRANSLATION_PAT Actions secret first")
    publish(args.kind, os.environ["GITHUB_SHA"])
