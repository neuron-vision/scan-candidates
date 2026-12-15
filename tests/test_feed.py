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


def test_empty_feed_is_still_rss():
    xml = render_feed([], now=datetime(2026, 12, 15, tzinfo=timezone.utc), self_link="https://example.test/feed.xml")
    root = ElementTree.fromstring(xml)
    assert root.tag == "rss"
    assert root.find("channel/item") is None
