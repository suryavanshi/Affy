from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ComplianceConfig:
    affiliate_disclosure_text: str = "#ad Affiliate disclosure: I may earn a commission from qualifying purchases."
    auto_post_allowed: bool = False


@dataclass(frozen=True)
class RateLimitConfig:
    max_posts_per_hour_per_channel: int = 2


@dataclass(frozen=True)
class AppConfig:
    compliance: ComplianceConfig = ComplianceConfig()
    rate_limit: RateLimitConfig = RateLimitConfig()


CONFIG = AppConfig()
