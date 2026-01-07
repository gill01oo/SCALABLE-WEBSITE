-- Membuat tabel untuk mencatat pengunjung
CREATE TABLE IF NOT EXISTS visitors (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    visited_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    server VARCHAR(255) NOT NULL
);

-- Membuat index untuk query yang lebih cepat
CREATE INDEX idx_visited_at ON visitors(visited_at DESC);
CREATE INDEX idx_server ON visitors(server);

-- Insert data contoh
INSERT INTO visitors (name, server) VALUES 
    ('Alice', 'web-1'),
    ('Bob', 'web-2'),
    ('Charlie', 'web-3');