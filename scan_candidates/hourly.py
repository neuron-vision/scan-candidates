"""Turn a plan into a feed update for one hourly pull request."""

from dataclasses import dataclass

from scan_candidates.feed import render_feed
from scan_candidates.predict import predict

SELF_LINK = "https://neuron-vision.github.io/scan-candidates/feed/candidates.xml"


@dataclass(frozen=True)
class Proposal:
    changed: bool
    branch: str
    path: str
    title: str
    body: str


def propose(plan, previous_feed, now, self_link=SELF_LINK):
    candidates = predict(plan, now=now)
    body = render_feed(candidates, now=now, self_link=self_link)
    count = len(candidates)
    noun = "candidate" if count == 1 else "candidates"
    return Proposal(
        changed=body != previous_feed,
        branch="candidates/" + now.strftime("%Y%m%dT%H"),
        path="feed/candidates.xml",
        title=f"Publish {count} {noun}",
        body=body,
    )
