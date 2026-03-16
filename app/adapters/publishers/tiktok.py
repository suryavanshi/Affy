from __future__ import annotations

from app.core.pipeline import Publisher
from app.models.schemas import Channel, PlatformPostStatus, PostPlan, PublishResult


class TikTokPublisher(Publisher):
    channel = Channel.TIKTOK

    def publish(self, post: PostPlan) -> PublishResult:
        # Production implementation should:
        # 1) Validate app approval + video.publish scope
        # 2) Run initialize-post flow and upload video to TikTok servers
        return PublishResult(
            platform_id=f"tt_{post.id}",
            status=PlatformPostStatus.PUBLISHED,
            metadata={"api_flow": "init_then_upload"},
        )
