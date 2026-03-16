from __future__ import annotations

from app.core.pipeline import Publisher
from app.models.schemas import Channel, PlatformPostStatus, PostPlan, PublishResult


class YouTubePublisher(Publisher):
    channel = Channel.YOUTUBE

    def publish(self, post: PostPlan) -> PublishResult:
        # Production implementation should use resumable upload with Google API client.
        return PublishResult(
            platform_id=f"yt_{post.id}",
            status=PlatformPostStatus.PUBLISHED,
            metadata={"upload_mode": "resumable"},
        )
