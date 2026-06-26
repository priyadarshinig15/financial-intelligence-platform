CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS financial_metrics (
    id bigserial PRIMARY KEY,
    ticker text NOT NULL,
    metric text NOT NULL,
    fiscal_period text NOT NULL,
    value numeric NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS market_prices (
    id bigserial PRIMARY KEY,
    ticker text NOT NULL,
    price_date date NOT NULL,
    close numeric NOT NULL,
    volume bigint NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (ticker, price_date)
);

CREATE TABLE IF NOT EXISTS research_events (
    id bigserial PRIMARY KEY,
    ticker text NOT NULL,
    event_date date NOT NULL,
    event_type text NOT NULL,
    summary text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS research_documents (
    id bigserial PRIMARY KEY,
    doc_id text NOT NULL UNIQUE,
    title text NOT NULL,
    source text NOT NULL,
    body text NOT NULL,
    embedding vector(1536),
    created_at timestamptz NOT NULL DEFAULT now()
);

INSERT INTO financial_metrics (ticker, metric, fiscal_period, value)
VALUES
    ('NVDA', 'revenue_growth_yoy', '2026-Q1', 0.78),
    ('NVDA', 'gross_margin', '2026-Q1', 0.74),
    ('NVDA', 'forward_pe', 'latest', 39.5),
    ('MSFT', 'revenue_growth_yoy', '2026-Q1', 0.16),
    ('MSFT', 'gross_margin', '2026-Q1', 0.69)
ON CONFLICT DO NOTHING;

INSERT INTO market_prices (ticker, price_date, close, volume)
VALUES
    ('NVDA', '2026-06-25', 152.30, 210000000),
    ('MSFT', '2026-06-25', 489.10, 36000000)
ON CONFLICT DO NOTHING;

INSERT INTO research_events (ticker, event_date, event_type, summary)
VALUES
    ('NVDA', '2026-06-01', 'earnings', 'Management highlighted strong datacenter demand and supply constraints.'),
    ('NVDA', '2026-06-10', 'risk', 'Analysts noted export control and valuation sensitivity risks.')
ON CONFLICT DO NOTHING;
