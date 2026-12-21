#!/usr/bin/env python3
"""Prepare independent sibling repositories. Existing checkouts are never reset or pulled."""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
HOME = ROOT.parent


def git(folder, *args):
    return subprocess.run(
        ["git", "--no-optional-locks", "-C", str(folder), *args],
        check=True, stdout=subprocess.PIPE, text=True,
    ).stdout.strip()


def entries():
    data = json.loads((ROOT / "workspace.yaml").read_text(encoding="utf-8"))
    if data["version"] != 1 or not data["repositories"]:
        raise ValueError("清单版本或仓库列表不正确")
    seen = {ROOT.name.casefold()}
    for item in data["repositories"]:
        name = item["directory"]
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", name) or name.casefold() in seen:
            raise ValueError("目录重名或不是同级目录")
        seen.add(name.casefold())
        if not re.fullmatch(r"[0-9a-f]{40}", item["commit"]):
            raise ValueError(f"{name} 缺少固定提交")
        for field in ("origin", "upstream"):
            if not re.fullmatch(r"https://github[.]com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+[.]git", item[field]):
                raise ValueError(f"{name} 的 {field} 应使用无凭据的 GitHub HTTPS 地址")
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._/-]*", item["ref"]):
            raise ValueError(f"{name} 的 ref 不合法")
    return data["repositories"]


def check_repo(folder, item, *, preflight=False):
    if folder.is_symlink() or not folder.is_dir() or Path(git(folder, "rev-parse", "--show-toplevel")).resolve() != folder:
        raise ValueError(f"{folder.name} 需要独立的 Git 根目录")
    for field in ("origin", "upstream"):
        if git(folder, "config", "--get", "remote." + field + ".url") != item[field]:
            raise ValueError(f"{folder.name} 的 {field} 与清单不符，保留现场")
    if preflight:
        return
    head = git(folder, "rev-parse", "HEAD")
    status = git(folder, "status", "--porcelain", "--untracked-files=normal")
    exact = head == item["commit"]
    print(folder.name, head[:12], "基线一致" if exact else "偏离基线", "有本地变更" if status else "工作区干净")
    return exact


def clone(item):
    target = HOME / item["directory"]
    with TemporaryDirectory(prefix=".workspace-clone-", dir=HOME) as temp:
        folder = Path(temp) / target.name
        # A moving branch may have advanced. Fetch the locked object before selecting it.
        git(HOME, "clone", "--no-checkout", "--depth=1", "--branch", item["ref"], item["origin"], str(folder))
        git(folder, "remote", "set-branches", "origin", "*")
        git(folder, "remote", "add", "upstream", item["upstream"])
        if git(folder, "rev-parse", "HEAD") != item["commit"]:
            git(folder, "fetch", "--depth=1", "origin", item["commit"])
        git(folder, "switch", "--detach", item["commit"])
        if os.path.lexists(target):
            raise FileExistsError(target)
        folder.rename(target)


def projections(repos):
    yield HOME / "AGENTS.md", ROOT / "AGENTS.md"
    yield HOME / ".agents" / "skills", ROOT / ".agents" / "skills"
    for item in repos:
        name = item["directory"]
        # Same relative links in skills work from either the Teams workspace or this repo.
        yield ROOT / name, HOME / name
        for path in (ROOT / "blueprints" / name).glob("*.yaml"):
            yield HOME / name / ".agents" / "teams" / path.name, path


def exclude_local_blueprints(repos):
    """Limit local Git excludes to managed, untracked links. Never edit a tracked ignore file."""
    for item in repos:
        repo = HOME / item["directory"]
        info = Path(git(repo, "rev-parse", "--path-format=absolute", "--git-path", "info/exclude"))
        if info.is_symlink():
            raise ValueError(f"拒绝改写链接 {info}")
        original = info.read_bytes() if info.exists() else b""
        extra = []
        for path in (ROOT / "blueprints" / repo.name).glob("*.yaml"):
            rel = ".agents/teams/" + path.name
            if git(repo, "ls-files", "--", rel):
                raise ValueError(f"{repo.name}/{rel} 已被业务仓跟踪")
            key = ("/" + rel).encode()
            if key not in original.splitlines():
                extra.append(key)
        if extra:
            info.parent.mkdir(exist_ok=True)
            with NamedTemporaryFile(dir=info.parent, delete=False) as f:
                f.write(original + b"\n# Local Fineract Teams blueprint links\n" + b"\n".join(extra) + b"\n")
                f.flush()
                os.fsync(f.fileno())
            os.replace(f.name, info)


def run(action):
    repos = entries()
    for item in repos:
        folder = HOME / item["directory"]
        if os.path.lexists(folder):
            if action == "init":
                check_repo(folder, item, preflight=True)
        elif action != "init":
            raise FileNotFoundError(folder)
    if action == "init":
        for item in repos:
            if not os.path.lexists(HOME / item["directory"]):
                clone(item)
    pending = []
    for dest, src in projections(repos):
        if not src.exists():
            raise FileNotFoundError(src)
        if os.path.lexists(dest):
            if not dest.is_symlink() or dest.resolve() != src.resolve():
                raise FileExistsError(f"{dest} 已有其他内容，未覆盖")
        else:
            pending.append((dest, src))
    for dest, src in pending:
        if action != "init":
            raise FileNotFoundError(dest)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.symlink_to(os.path.relpath(src, dest.parent), target_is_directory=src.is_dir())
    if action == "init":
        exclude_local_blueprints(repos)
    exact = [check_repo(HOME / item["directory"], item) for item in repos]
    print("工作区链接有效。已有业务仓的分支、远端和修改均未调整。")
    return 0 if all(exact) else 2


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["init", "check"])
    try:
        sys.exit(run(parser.parse_args().action))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        sys.exit(f"未完成工作区配置。{exc}")
