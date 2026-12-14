---
date: 2026-11-25
category: security
---
# Security, Access Control & Data Retention Policy

## Secrets & Authentication
All internal service-to-service traffic must use mutual TLS (mTLS) with certificates rotated every **30 days** via HashiCorp Vault. API keys for external LLM providers must never be hardcoded in repositories and must be rotated every **90 days**.

## Customer Data & Audit Logs
Tenant uploaded documents in **ChromaCluster (`SVC-03`)** are encrypted at rest using AES-256 and automatically purged **30 days** after account termination. Immutable audit logs for all SEV-1 incidents and access changes are retained in AWS S3 Glacier for **7 years** to satisfy SOC 2 Type II compliance.
