"""Rank plan entries into scan candidates.

The two Always Free hosts run this. Heavier scanners consume the RSS
and do the full scan. This function stays dependency-free so it can
run on a 1 GB VM.
"""

from datetime import datetime, timedelta, timezone

LANGUAGES = {"python", "javascript", "typescript", "go", "rust", "java"}
FRESH = timedelta(days=180)


def _parse(value):
    text = value.replace("Z", "+00:00")
    parsed = datetime.fromisoformat(text)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


def predict(plan, now):
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    ranked = []
    for repo in plan.get("repos", []):
        if repo.get("archived"):
            continue
        language = str(repo.get("language") or "").lower()
        if language not in LANGUAGES:
            continue
        pushed = _parse(repo["pushed_at"])
        age = now - pushed
        if age > FRESH:
            continue
        reasons = []
        score = 0
        if age <= timedelta(days=30):
            score += 5
            reasons.append("recent push")
        else:
            score += 2
            reasons.append("pushed within 180 days")
        score += 1
        reasons.append(language)
        stars = int(repo.get("stars") or 0)
        if stars < 50:
            score += 2
            reasons.append("small enough to scan")
        ranked.append(
            {
                "repo": repo["name"],
                "score": score,
                "reasons": reasons,
                "generated_at": now.isoformat(),
            }
        )
    ranked.sort(key=lambda item: (-item["score"], item["repo"]))
    return ranked
