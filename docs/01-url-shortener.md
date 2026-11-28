# 1. URL Shortener — Design Document

## Requirements

**Functional:** create short links, redirect by code, reject unknown/expired/disabled links, optionally support custom aliases and expiry, and collect click analytics asynchronously.

**Non-functional:** low redirect latency, high read availability, durable mappings, unique codes, horizontal scaling, cache-failure handling, abuse prevention.

## Assumptions

- 10 million new URLs/month; 100 million redirects/month.
- 30 days/month; average original URL 500 bytes.
- Approximate row payload 607 bytes including metadata; five-year retention.
- Seven Base62 characters are used for capacity illustration. This implementation's sequential-ID code length grows as needed.

## APIs

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/v1/urls` | Create a short URL |
| GET | `/{short_code}` | Redirect |
| GET | `/health` | Health endpoint |

Creation returns 201. Redirect returns 302 with a `Location` header. A 302 allows destination changes more easily than a permanently cached 301; set explicit cache headers when required.

## Data model

`urls(id BIGINT IDENTITY PRIMARY KEY, short_code VARCHAR(10) UNIQUE NOT NULL, original_url TEXT NOT NULL, created_at TIMESTAMPTZ, expires_at TIMESTAMPTZ NULL, status active|inactive)`.

The PostgreSQL unique constraint is the final uniqueness guarantee. Redis is not used as a uniqueness lock.

## Architecture and request flows

Create flow: client → load balancer → stateless FastAPI → PostgreSQL insert generates numeric ID → Base62 encode → update mapping in same transaction → return short URL.

Redirect flow: client → load balancer → API → Redis cache lookup → on miss PostgreSQL → populate Redis with TTL → return 302.

Redis is a cache, not source of truth. On Redis outage, bypass cache and query PostgreSQL. Protect the database with timeouts, connection limits, and a circuit breaker in a hardened implementation.

## Scaling and reliability

- **Load balancer:** health-checks API replicas and distributes requests.
- **Horizontal scaling:** stateless API instances scale independently.
- **Cache:** cache-aside Redis reduces repeated DB reads; invalidate on destination/status changes and use TTL as a backstop.
- **CDN:** can cache popular redirects near users, but invalidation and redirect cache headers require care.
- **Replication:** PostgreSQL primary handles writes; replicas can scale reads but may lag. Use primary for read-after-write.
- **Sharding:** partition by short-code hash when a single database becomes a bottleneck; deterministic routing or a directory maps code to shard.
- **Message queue:** publish click events asynchronously so analytics does not slow redirects.
- **Backups:** snapshots and point-in-time recovery; test restores.

## Trade-offs

- Sequential ID + Base62 is simple and collision-free with DB IDs, but codes are enumerable and not secret.
- Redis improves latency/read load but adds invalidation and operational complexity.
- 302 is flexible; 301 can improve caching but makes changed destinations harder.
- Replicas improve read scale but can be stale.
- Sharding scales storage and throughput but increases operational complexity.
