from __future__ import annotations

from app.core.pipeline import Publisher
from app.models.schemas import Channel, PlatformPostStatus, PostPlan, PublishResult


class InstagramPublisher(Publisher):
    channel = Channel.INSTAGRAM

    def publish(self, post: PostPlan) -> PublishResult:
        # Production implementation should use Graph API container -> publish flow.
        return PublishResult(
            platform_id=f"ig_{post.id}",
            status=PlatformPostStatus.PUBLISHED,
            metadata={"api_flow": "container_publish", "respect_reels_rate_limits": True},
        )
