-- DeepSea Vision Database Schema

-- Alerts table
CREATE TABLE IF NOT EXISTS alerts (
    id SERIAL PRIMARY KEY,
    alert_type VARCHAR(50) NOT NULL,
    threat_level VARCHAR(20) NOT NULL,
    class_name VARCHAR(100),
    confidence FLOAT,
    track_id INTEGER,
    reason TEXT,
    severity VARCHAR(20),
    requires_action BOOLEAN DEFAULT FALSE,
    frame_id INTEGER,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_timestamp (timestamp),
    INDEX idx_threat_level (threat_level),
    INDEX idx_alert_type (alert_type)
);

-- Tracking history table
CREATE TABLE IF NOT EXISTS tracking_history (
    id SERIAL PRIMARY KEY,
    track_id INTEGER NOT NULL,
    class_name VARCHAR(100),
    frame_id INTEGER,
    bbox_x1 FLOAT,
    bbox_y1 FLOAT,
    bbox_x2 FLOAT,
    bbox_y2 FLOAT,
    confidence FLOAT,
    speed FLOAT,
    direction VARCHAR(20),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_track_id (track_id),
    INDEX idx_timestamp (timestamp)
);

-- System logs table
CREATE TABLE IF NOT EXISTS system_logs (
    id SERIAL PRIMARY KEY,
    level VARCHAR(20),
    agent_id VARCHAR(100),
    message TEXT,
    metadata JSON,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_level (level),
    INDEX idx_agent_id (agent_id),
    INDEX idx_timestamp (timestamp)
);

-- Session/Health metrics table
CREATE TABLE IF NOT EXISTS system_metrics (
    id SERIAL PRIMARY KEY,
    fps FLOAT,
    cpu_usage FLOAT,
    gpu_usage FLOAT,
    memory_usage FLOAT,
    detected_objects INTEGER,
    tracked_objects INTEGER,
    current_threat_level VARCHAR(20),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_timestamp (timestamp)
);

-- Object statistics table
CREATE TABLE IF NOT EXISTS object_statistics (
    id SERIAL PRIMARY KEY,
    class_name VARCHAR(100),
    count INTEGER,
    avg_confidence FLOAT,
    avg_speed FLOAT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_class_name (class_name),
    INDEX idx_timestamp (timestamp)
);
