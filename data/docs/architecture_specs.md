---
date: 2026-09-15
category: engineering
---
# NovaCore Platform Architecture Specifications

## Core Services Overview
NovaCore operates on a distributed microservices architecture deployed across AWS `ap-southeast-1` (Singapore). All external API requests route through the **Aegis API Gateway** (`SVC-01`), which enforces JWT validation and rate limiting at 1,200 requests per minute per tenant.

## Data & Vector Storage Layer
User session state and transactional orders are stored in **PostgreSQL 16** (`SVC-02`), while semantic document embeddings run on **ChromaCluster** (`SVC-03`) using `all-MiniLM-L6-v2` 384-dimensional vectors. Asynchronous event streaming between services uses **Kafka** (`SVC-04`) with a 7-day retention window.

## Caching & Latency Targets
The **Pulse Cache** (`SVC-05`), backed by Redis 7.2, caches hot tenant metadata with a default TTL of 300 seconds. Under normal load, p99 latency for `/v2/query` must remain under 180 ms.
