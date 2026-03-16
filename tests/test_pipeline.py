from __future__ import annotations

from datetime import datetime, timezone

from app.adapters.publishers.youtube import YouTubePublisher
from app.core.config import CONFIG
from app.core.pipeline import PipelineEngine
from app.models.schemas import Channel, Offer, PlatformPostStatus, PostPlan


def make_post(description: str, approved_by: str | None, dedupe_key: str = "youtube:1") -> PostPlan:
    return PostPlan(
        id="p1",
        channel=Channel.YOUTUBE,
        scheduled_for=datetime.now(tz=timezone.utc),
        title="Deal",
        description=description,
        offer=Offer(
            source="cj",
            advertiser_id="a1",
            advertiser_name="Adv",
            product_id="prod",
            title="Prod",
            deeplink="https://example.com",
        ),
        dedupe_key=dedupe_key,
        approved_by=approved_by,
    )


def test_blocks_missing_disclosure() -> None:
    engine = PipelineEngine({Channel.YOUTUBE: YouTubePublisher()})
    post = make_post("No disclosure", approved_by="human")
    result = engine.process_post(post)
    assert result.status == PlatformPostStatus.BLOCKED
    assert result.metadata["reason"] == "compliance"


def test_blocks_without_human_approval_when_autopost_disabled() -> None:
    engine = PipelineEngine({Channel.YOUTUBE: YouTubePublisher()})
    post = make_post(CONFIG.compliance.affiliate_disclosure_text, approved_by=None)
    result = engine.process_post(post)
    assert result.status == PlatformPostStatus.BLOCKED


def test_deduplicates_posts() -> None:
    engine = PipelineEngine({Channel.YOUTUBE: YouTubePublisher()})
    good_desc = CONFIG.compliance.affiliate_disclosure_text
    first = make_post(good_desc, approved_by="human", dedupe_key="k1")
    second = make_post(good_desc, approved_by="human", dedupe_key="k1")

    assert engine.process_post(first).status == PlatformPostStatus.PUBLISHED
    assert engine.process_post(second).status == PlatformPostStatus.BLOCKED
