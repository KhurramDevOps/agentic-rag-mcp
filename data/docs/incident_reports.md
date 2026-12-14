---
date: 2026-11-18
category: operations
---
# Q4 2026 Post-Mortem Incident Reports

## INC-2026-104: October Query Latency Spike
On October 24, 2026, p99 latency on `/v2/query` spiked from 145 ms to 1,420 ms for 47 minutes. Root cause analysis identified a cache stampede in **Pulse Cache (`SVC-05`)** triggered by a bulk TTL expiration after a configuration deploy. Mitigation involved enabling jittered TTLs (300s ± 45s) and request coalescing.

## INC-2026-112: November Vector Ingestion Stall
On November 14, 2026, document indexing lagged by 3 hours. The bottleneck occurred in **Kafka Event Bus (`SVC-04`)** consumer group `chroma-indexer-prod`, which experienced partition rebalancing storms due to oversized batch payloads exceeding 4 MB. Reducing max batch size to 512 KB resolved the stall.
