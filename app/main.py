import pika
import psycopg
from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl
from redis import Redis
from redis.exceptions import RedisError

from app.config import BASE_URL, REDIS_URL, RATE_LIMIT_CAPACITY, RATE_LIMIT_REFILL_PER_SECOND
from app.rate_limiter.limiter import RedisTokenBucket
from app.url_shortener.service import create_short_url, get_original_url
from app.notifications.publisher import publish_notification
from app.notifications.schemas import NotificationRequest

app = FastAPI(title="Day 57 System Design Lab", version="1.0.0")
redis_client = Redis.from_url(REDIS_URL, decode_responses=False)
rate_limiter = RedisTokenBucket(redis_client, RATE_LIMIT_CAPACITY, RATE_LIMIT_REFILL_PER_SECOND)

class URLRequest(BaseModel):
    original_url: HttpUrl

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/v1/urls", status_code=201)
def shorten_url(request: URLRequest):
    try:
        code = create_short_url(str(request.original_url))
        return {
            "short_code": code,
            "short_url": f"{BASE_URL.rstrip('/')}/{code}",
            "original_url": str(request.original_url),
        }
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail="URL storage unavailable") from exc

@app.get("/{short_code}")
def redirect_url(short_code: str):
    try:
        destination = get_original_url(short_code, redis_client)
    except RedisError:
        # Cache outage: fall back to the source-of-truth database.
        try:
            destination = get_original_url(short_code, None)
        except psycopg.Error as exc:
            raise HTTPException(status_code=503, detail="URL lookup unavailable") from exc
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail="URL lookup unavailable") from exc

    if destination is None:
        raise HTTPException(status_code=404, detail="Short URL not found or expired")
    return RedirectResponse(destination, status_code=302)

@app.get("/api/v1/rate-limit/{client_id}")
def rate_limit_demo(client_id: str):
    try:
        result = rate_limiter.allow(client_id)
    except RedisError as exc:
        raise HTTPException(status_code=503, detail="Rate limiter unavailable") from exc
    if not result["allowed"]:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded",
            headers={"Retry-After": str(result["retry_after_seconds"])},
        )
    return result

@app.post("/api/v1/notifications", status_code=202)
def enqueue_notification(request: NotificationRequest):
    try:
        notification_id = publish_notification(request.model_dump())
    except (pika.exceptions.AMQPError, OSError) as exc:
        raise HTTPException(status_code=503, detail="Notification queue unavailable") from exc
    return {
        "notification_id": notification_id,
        "status": "accepted",
        "message": "Notification queued for asynchronous processing",
    }
