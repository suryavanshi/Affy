# Affy

A modular scaffold for an affiliate-content automation platform with compliance and approval rails.

## What is implemented

- **Plugin-based pipeline engine** for connectors and channel publishers.
- **Compliance rails**:
  - FTC-style affiliate disclosure enforced in descriptions/captions.
  - Human approval required before posting unless `auto_post_allowed` is explicitly enabled.
- **Posting protections**:
  - Per-channel rate limit (configurable).
  - Dedupe via `dedupe_key` to prevent repeat/mass posting.
- **Adapter stubs** that reflect platform realities:
  - TikTok: initialize-post + upload flow, with approval/scope expectations.
  - Instagram: Graph API container -> publish flow and Reels rate-limit awareness.
  - YouTube: resumable upload approach.
  - CJ + Impact connector placeholders with normalized offers.
- **FastAPI service** (`app/api/main.py`) for health and demo posting endpoint.
- **Celery worker tasks** (`app/workers/tasks.py`) for creative generation/publishing orchestration placeholders.

## Architecture

- `app/core/pipeline.py`
  - `AffiliateConnector` and `Publisher` plugin interfaces.
  - `PipelineEngine` orchestration.
  - `ComplianceEngine`, `RateLimiter`, `Deduplicator` rails.
- `app/models/schemas.py`
  - Unified API models (`Offer`, `PostPlan`, `PublishResult`, channel/status enums).
- `app/models/unified_schema.sql`
  - Normalized Postgres tables for affiliate accounts, merchants, products, offers, links, campaigns, content, assets, publishing, newsletters, and analytics events.
- `app/adapters/connectors/*`
  - `CJConnector`, `ImpactConnector` as source adapters.
- `app/adapters/publishers/*`
  - `TikTokPublisher`, `InstagramPublisher`, `YouTubePublisher` channel adapters.
- `app/api/main.py`
  - API service entrypoint.
- `app/workers/tasks.py`
  - Celery worker entrypoint.

## Runtime shape (for production target)

- API: FastAPI
- Workers: Celery + Redis
- DB: Postgres (source of truth)
- Object storage: S3-compatible
- Secrets: Vault / AWS Secrets Manager / Doppler (or encrypted env for local)

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
uvicorn app.api.main:app --reload
```

Run tests:

```bash
pytest -q
```
