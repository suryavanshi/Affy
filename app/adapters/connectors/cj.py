from __future__ import annotations

from app.core.pipeline import AffiliateConnector
from app.models.schemas import Offer


class CJConnector(AffiliateConnector):
    """Stub connector aligned with CJ advertiser/link-search API model."""

    def list_offers(self, query: str, limit: int = 25) -> list[Offer]:
        return [
            Offer(
                source="cj",
                advertiser_id="cj-adv-001",
                advertiser_name="Joe's New Balance Outlet",
                product_id="nb-574",
                title=f"{query} - New Balance 574",
                description="Classic running shoe.",
                category="footwear",
                price=79.99,
                currency="USD",
                deeplink="https://example.com/cj/nb-574",
                commission_rate=0.02,
                metadata={"non_commissionable_exclusions": ["gift cards"]},
            )
        ][:limit]
