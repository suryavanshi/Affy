from __future__ import annotations

from abc import ABC, abstractmethod
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone

from app.core.config import CONFIG
from app.models.schemas import Channel, ComplianceResult, Offer, PlatformPostStatus, PostPlan, PublishResult


class AffiliateConnector(ABC):
    @abstractmethod
    def list_offers(self, query: str, limit: int = 25) -> list[Offer]:
        raise NotImplementedError


class Publisher(ABC):
    channel: Channel

    @abstractmethod
    def publish(self, post: PostPlan) -> PublishResult:
        raise NotImplementedError


class ComplianceEngine:
    def validate(self, post: PostPlan) -> ComplianceResult:
        reasons: list[str] = []
        disclosure = CONFIG.compliance.affiliate_disclosure_text.lower()
        if disclosure not in post.description.lower():
            reasons.append("Missing FTC-style affiliate disclosure.")

        if post.requires_human_approval and not post.approved_by and not CONFIG.compliance.auto_post_allowed:
            reasons.append("Human approval required before publishing.")

        return ComplianceResult(ok=len(reasons) == 0, reasons=reasons)


class RateLimiter:
    """In-memory limiter for demo; replace with Redis-backed counters in production."""

    def __init__(self) -> None:
        self._history: dict[Channel, deque[datetime]] = defaultdict(deque)

    def allow(self, channel: Channel, now: datetime | None = None) -> bool:
        current = now or datetime.now(tz=timezone.utc)
        window_start = current - timedelta(hours=1)
        entries = self._history[channel]
        while entries and entries[0] < window_start:
            entries.popleft()
        if len(entries) >= CONFIG.rate_limit.max_posts_per_hour_per_channel:
            return False
        entries.append(current)
        return True


class Deduplicator:
    def __init__(self) -> None:
        self._seen: set[str] = set()

    def is_unique(self, dedupe_key: str) -> bool:
        if dedupe_key in self._seen:
            return False
        self._seen.add(dedupe_key)
        return True


class PipelineEngine:
    def __init__(self, publishers: dict[Channel, Publisher]) -> None:
        self.publishers = publishers
        self.compliance = ComplianceEngine()
        self.rate_limiter = RateLimiter()
        self.deduplicator = Deduplicator()

    def process_post(self, post: PostPlan) -> PublishResult:
        if not self.deduplicator.is_unique(post.dedupe_key):
            return PublishResult(platform_id="", status=PlatformPostStatus.BLOCKED, metadata={"reason": "duplicate"})

        compliance = self.compliance.validate(post)
        if not compliance.ok:
            return PublishResult(
                platform_id="",
                status=PlatformPostStatus.BLOCKED,
                metadata={"reason": "compliance", "details": compliance.reasons},
            )

        if not self.rate_limiter.allow(post.channel):
            return PublishResult(platform_id="", status=PlatformPostStatus.BLOCKED, metadata={"reason": "rate_limit"})

        publisher = self.publishers[post.channel]
        return publisher.publish(post)
