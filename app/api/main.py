from __future__ import annotations

from datetime import datetime, timezone

from fastapi import FastAPI

from app.adapters.publishers.instagram import InstagramPublisher
from app.adapters.publishers.tiktok import TikTokPublisher
from app.adapters.publishers.youtube import YouTubePublisher
from app.core.config import CONFIG
from app.core.pipeline import PipelineEngine
from app.models.schemas import Channel, Offer, PlatformPostStatus, PostPlan

app = FastAPI(title="Affy API", version="0.1.0")

engine = PipelineEngine(
    publishers={
        Channel.YOUTUBE: YouTubePublisher(),
        Channel.TIKTOK: TikTokPublisher(),
        Channel.INSTAGRAM: InstagramPublisher(),
    }
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/posts/demo")
def create_demo_post(channel: Channel) -> dict:
    offer = Offer(
        source="cj",
        advertiser_id="cj-adv-001",
        advertiser_name="Joe's New Balance Outlet",
        product_id="nb-574",
        title="New Balance 574",
        description="Classic sneaker",
        category="footwear",
        price=79.99,
        currency="USD",
        deeplink="https://example.com/affiliate",
        commission_rate=0.02,
    )

    post = PostPlan(
        id="demo-post-1",
        channel=channel,
        scheduled_for=datetime.now(tz=timezone.utc),
        title="Today's Sneaker Deal",
        description=f"Check this out. {CONFIG.compliance.affiliate_disclosure_text}",
        offer=offer,
        dedupe_key=f"{channel}:{offer.product_id}",
        approved_by="editor@affy.local",
        status=PlatformPostStatus.READY,
    )

    result = engine.process_post(post)
    return result.model_dump()
