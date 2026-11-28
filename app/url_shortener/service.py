from redis import Redis

from app.config import URL_CACHE_TTL_SECONDS
from app.db.connection import get_connection
from app.url_shortener.base62 import encode_base62

def create_short_url(original_url: str) -> str:
    # Both writes commit together. The temporary value is never visible outside the transaction.
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO urls (original_url) VALUES (%s) RETURNING id",
                (original_url,),
            )
            row_id = cursor.fetchone()[0]
            short_code = encode_base62(row_id)
            cursor.execute(
                "UPDATE urls SET short_code = %s WHERE id = %s",
                (short_code, row_id),
            )
    return short_code

def get_original_url(short_code: str, redis_client: Redis | None = None):
    cache_key = f"url:{short_code}"
    if redis_client is not None:
        cached = redis_client.get(cache_key)
        if cached is not None:
            return cached.decode("utf-8") if isinstance(cached, bytes) else cached

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT original_url
                FROM urls
                WHERE short_code = %s
                  AND status = 'active'
                  AND (expires_at IS NULL OR expires_at > NOW())
                """,
                (short_code,),
            )
            result = cursor.fetchone()

    if result is None:
        return None
    original_url = result[0]
    if redis_client is not None:
        redis_client.setex(cache_key, URL_CACHE_TTL_SECONDS, original_url)
    return original_url

def invalidate_url_cache(short_code: str, redis_client: Redis):
    redis_client.delete(f"url:{short_code}")
