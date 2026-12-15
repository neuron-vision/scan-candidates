"""Write feed/candidates.xml from plan/repos.json. Open a PR when it changes."""

import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from scan_candidates.hourly import propose

ROOT = Path(__file__).resolve().parents[1]


def main():
    plan = json.loads((ROOT / "plan" / "repos.json").read_text())
    feed_path = ROOT / "feed" / "candidates.xml"
    previous = feed_path.read_text() if feed_path.exists() else ""
    proposal = propose(plan, previous_feed=previous, now=datetime.now(timezone.utc))
    if not proposal.changed:
        print("feed unchanged")
        return
    feed_path.write_text(proposal.body)
    subprocess.run(["git", "checkout", "-B", proposal.branch], cwd=ROOT, check=True)
    subprocess.run(["git", "add", proposal.path], cwd=ROOT, check=True)
    subprocess.run(["git", "commit", "-m", proposal.title], cwd=ROOT, check=True)
    subprocess.run(["git", "push", "-u", "origin", proposal.branch], cwd=ROOT, check=True)
    subprocess.run(
        ["gh", "pr", "create", "--title", proposal.title, "--body", "Hourly candidate feed update.", "--base", "main"],
        cwd=ROOT,
        check=True,
    )


if __name__ == "__main__":
    main()
