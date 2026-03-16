from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class Channel(str, Enum):
    YOUTUBE = "youtube"
    TIKTOK = "tiktok"
    INSTAGRAM = "instagram"
    NEWSLETTER = "newsletter"


class PlatformPostStatus(str, Enum):
    DRAFT = "draft"
    READY = "ready"
    BLOCKED = "blocked"
    PUBLISHED = "published"


class Offer(BaseModel):
    source: str = Field(..., description="Connector source, e.g. cj or impact")
    advertiser_id: str
    advertiser_name: str
    product_id: str
    title: str
    description: str | None = None
    category: str | None = None
    price: float | None = None
    currency: str | None = None
    deeplink: str
    commission_rate: float | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class PostPlan(BaseModel):
    id: str
    channel: Channel
    scheduled_for: datetime
    title: str
    description: str
    asset_uri: str | None = None
    offer: Offer
    status: PlatformPostStatus = PlatformPostStatus.DRAFT
    requires_human_approval: bool = True
    approved_by: str | None = None
    dedupe_key: str


class ComplianceResult(BaseModel):
    ok: bool
    reasons: list[str] = Field(default_factory=list)


class PublishResult(BaseModel):
    platform_id: str
    status: PlatformPostStatus
    metadata: dict[str, Any] = Field(default_factory=dict)
