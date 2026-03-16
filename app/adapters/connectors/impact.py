from __future__ import annotations

from app.core.pipeline import AffiliateConnector
from app.models.schemas import Offer


class ImpactConnector(AffiliateConnector):
    """Stub connector aligned with Impact catalog/listing patterns."""

    def list_offers(self, query: str, limit: int = 25) -> list[Offer]:
        return [
            Offer(
                source="impact",
                advertiser_id="imp-adv-001",
                advertiser_name="Sample Brand",
                product_id="prod-001",
                title=f"{query} - Featured Product",
                description="Top converting affiliate offer.",
                category="apparel",
                price=49.00,
                currency="USD",
                deeplink="https://example.com/impact/prod-001",
                commission_rate=0.05,
            )
        ][:limit]
