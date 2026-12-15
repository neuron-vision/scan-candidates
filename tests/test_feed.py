from datetime import datetime, timezone
from xml.etree import ElementTree

from scan_candidates.feed import render_feed


def test_feed_lists_each_candidate():
    xml = render_feed(
        [
            {
                "repo": "acme/fresh",
                "score": 8,
                "reasons": ["recent push", "python"],
                "generated_at": "2026-12-15T12:00:00+00:00",
            }
        ],
        now=datetime(2026, 12, 15, 12, 0, tzinfo=timezone.utc),
        self_link="https://neuron-vision.github.io/scan-candidates/candidates.xml",
    )
    root = ElementTree.fromstring(xml)
    channel = root.find("channel")
    item = channel.find("item")
    assert item.find("title").text == "acme/fresh"
    assert item.find("link").text == "https://github.com/acme/fresh"
    assert item.find("guid").text == "acme/fresh@2026-12-15T12"
    assert "recent push" in item.find("description").text


def test_feed_escapes_names_and_is_stable_within_an_hour():
    candidate = {"repo": "acme/a&b", "score": 3, "reasons": ["python"], "generated_at": "x"}
    early = render_feed([candidate], now=datetime(2026, 12, 15, 12, 1, tzinfo=timezone.utc), self_link="https://ex.test/a&b")
    late = render_feed([candidate], now=datetime(2026, 12, 15, 12, 59, tzinfo=timezone.utc), self_link="https://ex.test/a&b")
    assert early == late
    root = ElementTree.fromstring(early)
    assert root.find("channel/item/title").text == "acme/a&b"
    assert "a&amp;b" in early
    assert "12:00:00 +0000" in early


def test_empty_feed_is_still_rss():
    xml = render_feed([], now=datetime(2026, 12, 15, tzinfo=timezone.utc), self_link="https://example.test/feed.xml")
    root = ElementTree.fromstring(xml)
    assert root.tag == "rss"
    assert root.find("channel/item") is None
