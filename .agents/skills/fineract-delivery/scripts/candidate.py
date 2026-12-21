"""Read the two local source revisions. Does not inspect builds or deployments."""
import json
import subprocess
import sys
from pathlib import Path


def git(repo, *args):
    return subprocess.run(
        ["git", "--no-optional-locks", "-C", str(repo), *args],
        check=True, stdout=subprocess.PIPE,
    ).stdout


def candidate(repo):
    if not (repo / ".git").exists():
        raise ValueError(f"{repo.name} 不是独立的 Git 工作区")
    rev = git(repo, "rev-parse", "--verify", "HEAD").decode().strip()
    branch = git(repo, "branch", "--show-current").decode().strip()
    # Without rename detection each changed path occupies exactly one NUL-delimited record.
    status = git(repo, "status", "--porcelain=v1", "--no-renames",
                 "--untracked-files=all", "-z")
    if git(repo, "rev-parse", "--verify", "HEAD").decode().strip() != rev:
        raise ValueError(f"{repo.name} 读取期间提交已变化，请重新核对")
    return {"branch": branch or None, "commit": rev, "changed_paths": status.count(b"\0")}


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[4]
    try:
        manifest = json.loads((root / "workspace.yaml").read_text())
        repos = {item["directory"]: candidate(root.parent / item["directory"])
                 for item in manifest["repositories"]}
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"无法完整读取双仓版本。{error}")
    print(json.dumps({"local_source": repos}, ensure_ascii=False, indent=2))
