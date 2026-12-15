"""RSS 2.0 document. GitHub Pages serves the file for free."""

from xml.sax.saxutils import escape


def render_feed(candidates, now, self_link):
    hour = now.strftime("%Y-%m-%dT%H")
    items = []
    for candidate in candidates:
        repo = candidate["repo"]
        reasons = ", ".join(candidate["reasons"])
        items.append(
            "\n".join(
                [
                    "    <item>",
                    f"      <title>{escape(repo)}</title>",
                    f"      <link>https://github.com/{escape(repo)}</link>",
                    f"      <guid>{escape(repo)}@{hour}</guid>",
                    f"      <description>score {candidate['score']}: {escape(reasons)}</description>",
                    "    </item>",
                ]
            )
        )
    body = "\n".join(items)
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0">\n'
        "  <channel>\n"
        "    <title>Scan candidates</title>\n"
        f"    <link>{escape(self_link)}</link>\n"
        "    <description>Repos the tiny predictor wants a full scan of.</description>\n"
        f"    <lastBuildDate>{now.strftime('%a, %d %b %Y %H:00:00 +0000')}</lastBuildDate>\n"
        f"{body}\n"
        "  </channel>\n"
        "</rss>\n"
    )
