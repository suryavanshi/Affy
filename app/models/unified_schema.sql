-- Unified, normalized Postgres schema for affiliate data across networks.

CREATE TABLE IF NOT EXISTS affiliate_network_account (
    id BIGSERIAL PRIMARY KEY,
    network TEXT NOT NULL,
    account_name TEXT NOT NULL,
    external_account_id TEXT NOT NULL,
    auth_ref TEXT,
    status TEXT NOT NULL DEFAULT 'active',
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (network, external_account_id)
);

CREATE TABLE IF NOT EXISTS merchant (
    id BIGSERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    network TEXT NOT NULL,
    external_merchant_id TEXT NOT NULL,
    website_url TEXT,
    logo_url TEXT,
    status TEXT NOT NULL DEFAULT 'active',
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (network, external_merchant_id)
);

CREATE TABLE IF NOT EXISTS product (
    id BIGSERIAL PRIMARY KEY,
    merchant_id BIGINT NOT NULL REFERENCES merchant(id) ON DELETE CASCADE,
    network TEXT NOT NULL,
    external_product_id TEXT NOT NULL,
    title TEXT NOT NULL,
    brand TEXT,
    category TEXT,
    price NUMERIC(12, 2),
    currency CHAR(3),
    availability TEXT,
    image_urls JSONB NOT NULL DEFAULT '[]'::jsonb,
    rating NUMERIC(3, 2),
    review_count INTEGER,
    key_features JSONB NOT NULL DEFAULT '[]'::jsonb,
    description TEXT,
    product_url TEXT,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (network, external_product_id),
    CHECK (price IS NULL OR price >= 0),
    CHECK (rating IS NULL OR (rating >= 0 AND rating <= 5)),
    CHECK (review_count IS NULL OR review_count >= 0)
);

CREATE TABLE IF NOT EXISTS offer (
    id BIGSERIAL PRIMARY KEY,
    affiliate_network_account_id BIGINT REFERENCES affiliate_network_account(id) ON DELETE SET NULL,
    merchant_id BIGINT NOT NULL REFERENCES merchant(id) ON DELETE CASCADE,
    product_id BIGINT REFERENCES product(id) ON DELETE SET NULL,
    network TEXT NOT NULL,
    external_offer_id TEXT NOT NULL,
    title TEXT NOT NULL,
    commission_type TEXT,
    commission_value NUMERIC(10, 4),
    cookie_window_days INTEGER,
    terms TEXT,
    exclusions TEXT,
    deep_link_rules JSONB NOT NULL DEFAULT '{}'::jsonb,
    start_at TIMESTAMPTZ,
    end_at TIMESTAMPTZ,
    status TEXT NOT NULL DEFAULT 'active',
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (network, external_offer_id)
);

CREATE TABLE IF NOT EXISTS affiliate_link (
    id BIGSERIAL PRIMARY KEY,
    offer_id BIGINT NOT NULL REFERENCES offer(id) ON DELETE CASCADE,
    product_id BIGINT REFERENCES product(id) ON DELETE SET NULL,
    destination_url TEXT NOT NULL,
    tracking_url TEXT NOT NULL,
    short_url TEXT,
    link_type TEXT NOT NULL DEFAULT 'deeplink',
    utm_source TEXT,
    utm_medium TEXT,
    utm_campaign TEXT,
    generated_by TEXT,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS campaign (
    id BIGSERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    topic TEXT,
    niche TEXT,
    channel_targets JSONB NOT NULL DEFAULT '[]'::jsonb,
    cadence TEXT,
    start_date DATE,
    end_date DATE,
    status TEXT NOT NULL DEFAULT 'active',
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CHECK (end_date IS NULL OR start_date IS NULL OR end_date >= start_date)
);

CREATE TABLE IF NOT EXISTS content_item (
    id BIGSERIAL PRIMARY KEY,
    campaign_id BIGINT REFERENCES campaign(id) ON DELETE SET NULL,
    product_id BIGINT REFERENCES product(id) ON DELETE SET NULL,
    offer_id BIGINT REFERENCES offer(id) ON DELETE SET NULL,
    affiliate_link_id BIGINT REFERENCES affiliate_link(id) ON DELETE SET NULL,
    channel TEXT NOT NULL,
    title TEXT,
    script TEXT,
    caption TEXT,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    disclosure_text TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'draft',
    scheduled_for TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS asset (
    id BIGSERIAL PRIMARY KEY,
    content_item_id BIGINT REFERENCES content_item(id) ON DELETE SET NULL,
    campaign_id BIGINT REFERENCES campaign(id) ON DELETE SET NULL,
    asset_type TEXT NOT NULL,
    storage_provider TEXT NOT NULL,
    storage_uri TEXT NOT NULL,
    mime_type TEXT,
    checksum TEXT,
    width INTEGER,
    height INTEGER,
    duration_seconds INTEGER,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CHECK (width IS NULL OR width > 0),
    CHECK (height IS NULL OR height > 0),
    CHECK (duration_seconds IS NULL OR duration_seconds >= 0)
);

CREATE TABLE IF NOT EXISTS publish_job (
    id BIGSERIAL PRIMARY KEY,
    content_item_id BIGINT NOT NULL REFERENCES content_item(id) ON DELETE CASCADE,
    channel TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'queued',
    retries INTEGER NOT NULL DEFAULT 0,
    max_retries INTEGER NOT NULL DEFAULT 3,
    platform_post_id TEXT,
    scheduled_for TIMESTAMPTZ,
    published_at TIMESTAMPTZ,
    last_error TEXT,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CHECK (retries >= 0),
    CHECK (max_retries >= 0)
);

CREATE TABLE IF NOT EXISTS newsletter_issue (
    id BIGSERIAL PRIMARY KEY,
    campaign_id BIGINT REFERENCES campaign(id) ON DELETE SET NULL,
    content_item_id BIGINT REFERENCES content_item(id) ON DELETE SET NULL,
    subject TEXT NOT NULL,
    html TEXT NOT NULL,
    send_status TEXT NOT NULL DEFAULT 'draft',
    provider_message_id TEXT,
    scheduled_for TIMESTAMPTZ,
    sent_at TIMESTAMPTZ,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS analytics_event (
    id BIGSERIAL PRIMARY KEY,
    event_type TEXT NOT NULL,
    event_ts TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    network TEXT,
    merchant_id BIGINT REFERENCES merchant(id) ON DELETE SET NULL,
    product_id BIGINT REFERENCES product(id) ON DELETE SET NULL,
    offer_id BIGINT REFERENCES offer(id) ON DELETE SET NULL,
    affiliate_link_id BIGINT REFERENCES affiliate_link(id) ON DELETE SET NULL,
    campaign_id BIGINT REFERENCES campaign(id) ON DELETE SET NULL,
    content_item_id BIGINT REFERENCES content_item(id) ON DELETE SET NULL,
    publish_job_id BIGINT REFERENCES publish_job(id) ON DELETE SET NULL,
    newsletter_issue_id BIGINT REFERENCES newsletter_issue(id) ON DELETE SET NULL,
    channel TEXT,
    value NUMERIC(14, 4),
    currency CHAR(3),
    external_event_id TEXT,
    attributes JSONB NOT NULL DEFAULT '{}'::jsonb,
    CHECK (event_type IN ('impression', 'click', 'conversion'))
);

CREATE INDEX IF NOT EXISTS idx_product_merchant_id ON product (merchant_id);
CREATE INDEX IF NOT EXISTS idx_offer_merchant_id ON offer (merchant_id);
CREATE INDEX IF NOT EXISTS idx_offer_product_id ON offer (product_id);
CREATE INDEX IF NOT EXISTS idx_affiliate_link_offer_id ON affiliate_link (offer_id);
CREATE INDEX IF NOT EXISTS idx_content_item_campaign_id ON content_item (campaign_id);
CREATE INDEX IF NOT EXISTS idx_publish_job_content_item_id ON publish_job (content_item_id);
CREATE INDEX IF NOT EXISTS idx_analytics_event_ts ON analytics_event (event_ts);
CREATE INDEX IF NOT EXISTS idx_analytics_event_type ON analytics_event (event_type);
CREATE INDEX IF NOT EXISTS idx_analytics_event_offer_id ON analytics_event (offer_id);
