CREATE TABLE IF NOT EXISTS users (
    id BIGSERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    role VARCHAR(30) NOT NULL DEFAULT 'GRID_OPERATOR',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS grid_scenarios (
    id BIGSERIAL PRIMARY KEY,
    scenario_name VARCHAR(100) DEFAULT 'Manual Scenario',
    solar_mw NUMERIC(10, 2) NOT NULL,
    wind_mw NUMERIC(10, 2) NOT NULL,
    load_mw NUMERIC(10, 2) NOT NULL,
    voltage_pu NUMERIC(6, 4) NOT NULL,
    frequency_hz NUMERIC(6, 3) NOT NULL,
    reactive_power_mvar NUMERIC(10, 2) NOT NULL,
    renewable_ramp_pct NUMERIC(6, 2) NOT NULL,
    load_variation_pct NUMERIC(6, 2) DEFAULT 0,
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS model_versions (
    id BIGSERIAL PRIMARY KEY,
    version VARCHAR(100) UNIQUE NOT NULL,
    algorithm VARCHAR(100) NOT NULL,
    dataset_name TEXT NOT NULL,
    metrics JSONB,
    status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS predictions (
    id BIGSERIAL PRIMARY KEY,
    scenario_id BIGINT NOT NULL REFERENCES grid_scenarios(id) ON DELETE CASCADE,
    risk_score NUMERIC(5, 4),
    risk_level VARCHAR(20) NOT NULL,
    confidence NUMERIC(5, 4),
    contributing_factors JSONB,
    mitigation_notes TEXT,
    model_version VARCHAR(100) DEFAULT 'v0.1.0-prototype',
    model_status VARCHAR(50) DEFAULT 'prototype',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS alerts (
    id BIGSERIAL PRIMARY KEY,
    prediction_id BIGINT REFERENCES predictions(id) ON DELETE SET NULL,
    severity VARCHAR(20) NOT NULL,
    message TEXT NOT NULL,
    related_parameter VARCHAR(50),
    status VARCHAR(20) NOT NULL DEFAULT 'OPEN',
    acknowledged_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS chat_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(200) NOT NULL DEFAULT 'Grid Consultation',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS chat_messages (
    id BIGSERIAL PRIMARY KEY,
    session_id UUID NOT NULL REFERENCES chat_sessions(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL,
    content TEXT NOT NULL,
    sources JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_grid_scenarios_created ON grid_scenarios(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_predictions_created ON predictions(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_predictions_scenario ON predictions(scenario_id);
CREATE INDEX IF NOT EXISTS idx_alerts_status_severity ON alerts(status, severity);
CREATE INDEX IF NOT EXISTS idx_chat_messages_session ON chat_messages(session_id, created_at ASC);
