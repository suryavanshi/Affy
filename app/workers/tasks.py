from __future__ import annotations

from celery import Celery

celery_app = Celery("affy", broker="redis://localhost:6379/0", backend="redis://localhost:6379/1")


@celery_app.task(name="affy.generate_creative")
def generate_creative(offer_id: str, format_type: str) -> dict[str, str]:
    return {
        "offer_id": offer_id,
        "format": format_type,
        "asset_uri": f"s3://affy-assets/{offer_id}.{format_type}",
    }


@celery_app.task(name="affy.publish_post")
def publish_post(post_id: str) -> dict[str, str]:
    # In production this would load post state from Postgres and run the pipeline.
    return {"post_id": post_id, "status": "queued"}
