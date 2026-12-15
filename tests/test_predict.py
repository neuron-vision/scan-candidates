from datetime import datetime, timezone

from scan_candidates.predict import predict


NOW = datetime(2026, 12, 15, 12, 0, tzinfo=timezone.utc)


def test_archived_repos_are_not_candidates():
    plan = {"repos": [{"name": "acme/old", "archived": True, "language": "python", "pushed_at": "2026-12-01T00:00:00Z"}]}
    assert predict(plan, now=NOW) == []


def test_recent_python_repo_outranks_stale_one():
    plan = {
        "repos": [
            {"name": "acme/stale", "language": "python", "pushed_at": "2024-01-01T00:00:00Z", "stars": 100},
            {"name": "acme/fresh", "language": "python", "pushed_at": "2026-12-10T00:00:00Z", "stars": 3},
        ]
    }
    ranked = predict(plan, now=NOW)
    assert [item["repo"] for item in ranked] == ["acme/fresh"]
    assert ranked[0]["score"] > 0
    assert "recent push" in ranked[0]["reasons"]


def test_unknown_language_is_skipped():
    plan = {"repos": [{"name": "acme/nim", "language": "nim", "pushed_at": "2026-12-10T00:00:00Z"}]}
    assert predict(plan, now=NOW) == []
