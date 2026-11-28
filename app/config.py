import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://urladmin:urlpassword@localhost:5433/systemdesign")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")
BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8000")
URL_CACHE_TTL_SECONDS = int(os.getenv("URL_CACHE_TTL_SECONDS", "3600"))
RATE_LIMIT_CAPACITY = int(os.getenv("RATE_LIMIT_CAPACITY", "5"))
RATE_LIMIT_REFILL_PER_SECOND = float(os.getenv("RATE_LIMIT_REFILL_PER_SECOND", "0.2"))
NOTIFICATION_QUEUE = os.getenv("NOTIFICATION_QUEUE", "notifications")
