from datetime import datetime, timezone

from scan_candidates.hourly import propose

NOW = datetime(2026, 12, 15, 14, 0, tzinfo=timezone.utc)
PLAN = {
    "repos": [
        {"name": "acme/fresh", "language": "python", "pushed_at": "2026-12-14T00:00:00Z", "stars": 4},
    ]
}


def test_hourly_proposal_updates_the_feed_and_names_a_branch():
    proposal = propose(PLAN, previous_feed="", now=NOW)
    assert proposal.changed is True
    assert proposal.branch == "candidates/20261215T14"
    assert proposal.path == "feed/candidates.xml"
    assert "acme/fresh" in proposal.body
    assert "1 candidate" in proposal.title


def test_hourly_proposal_is_a_no_op_when_the_feed_matches():
    first = propose(PLAN, previous_feed="", now=NOW)
    second = propose(PLAN, previous_feed=first.body, now=NOW)
    assert second.changed is False
