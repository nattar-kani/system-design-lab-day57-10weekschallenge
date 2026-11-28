# Capacity Estimates

All values are illustrative assumptions, not measured production traffic.

## URL shortener

- Writes/month = 10,000,000; redirects/month = 100,000,000; 30 days/month.
- Seconds/month = 30 × 24 × 60 × 60 = 2,592,000.
- Average writes/s = 10M / 2,592,000 ≈ **3.86**.
- Average redirects/s = 100M / 2,592,000 ≈ **38.58**.
- Read/write ratio = **10:1**.
- At 607 bytes/row: monthly raw storage ≈ **6.07 GB**.
- Five-year raw storage ≈ 6.07 × 60 = **364.2 GB**.
- Seven Base62 characters: 62^7 = **3,521,614,606,208** possible codes.

Indexes, replication, backups, page overhead, and growth increase real storage. Average RPS is not peak RPS.

## Rate limiter

Assume 1 million active client buckets and 100 bytes logical state each: **100 MB** raw state. Redis actual memory is higher. At 20,000 requests/s, process about **20,000 atomic decisions/s**.

## Notification service

Assume 5 million notifications/day, 10× peak, 2 KB payload, and 250 ms worker processing:
- Average = 5M / 86,400 ≈ **57.9/s**.
- Peak ≈ **579/s**.
- Daily payload ≈ **10 GB/day**.
- One sequential worker ≈ **4 notifications/s**.
- Required peak slots ≈ 579 / 4 = **145**, before headroom.

Account for provider quotas, retries, metadata, replication, and uneven bursts.
