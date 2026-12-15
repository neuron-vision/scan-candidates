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


def test_small_repo_ranks_above_a_large_one():
    plan = {
        "repos": [
            {"name": "acme/large", "language": "go", "pushed_at": "2026-12-14T00:00:00Z", "stars": 500},
            {"name": "acme/tiny", "language": "go", "pushed_at": "2026-12-14T00:00:00Z", "stars": 2},
        ]
    }
    ranked = predict(plan, now=NOW)
    assert [item["repo"] for item in ranked] == ["acme/tiny", "acme/large"]
    assert ranked[0]["score"] == ranked[1]["score"] + 2
    assert "small enough to scan" in ranked[0]["reasons"]


def test_push_inside_180_days_stays_and_older_push_drops():
    plan = {
        "repos": [
            {"name": "acme/edge", "language": "rust", "pushed_at": "2026-06-18T12:00:00Z", "stars": 1},
            {"name": "acme/old", "language": "rust", "pushed_at": "2026-06-17T12:00:00Z", "stars": 1},
        ]
    }
    ranked = predict(plan, now=NOW)
    assert [item["repo"] for item in ranked] == ["acme/edge"]
    assert "pushed within 180 days" in ranked[0]["reasons"]


def test_missing_language_and_empty_plan_yield_nothing():
    assert predict({"repos": [{"name": "acme/blank", "pushed_at": "2026-12-01T00:00:00Z"}]}, now=NOW) == []
    assert predict({}, now=NOW) == []


def test_naive_clock_is_treated_as_utc():
    plan = {"repos": [{"name": "acme/fresh", "language": "java", "pushed_at": "2026-12-10T00:00:00Z"}]}
    ranked = predict(plan, now=datetime(2026, 12, 15, 12, 0))
    assert ranked[0]["repo"] == "acme/fresh"
    assert ranked[0]["generated_at"].endswith("+00:00")
