from app.db.connection import get_connection

DDL = """
CREATE TABLE IF NOT EXISTS urls (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    short_code VARCHAR(10) UNIQUE,
    original_url TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at TIMESTAMPTZ,
    status VARCHAR(20) NOT NULL DEFAULT 'active'
        CHECK (status IN ('active', 'inactive'))
);
CREATE INDEX IF NOT EXISTS idx_urls_created_at ON urls (created_at);
"""

def main():
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(DDL)
    print("Database schema initialized.")

if __name__ == "__main__":
    main()
