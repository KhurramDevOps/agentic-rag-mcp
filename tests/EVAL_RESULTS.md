# 15-Question Agentic RAG Evaluation Results
*Generated: 2026-12-15 15:54:40 UTC*

## Summary Table (Search Count & Multi-Hop Audit)
| ID | Category | Searches Used | Rewritten Queries | Question |
| :--- | :--- | :---: | :--- | :--- |
| Q01 | Multi-Hop (3 docs) | 3/3 | `October 24 2026 latency spike incident root cause service` (`source=incident_reports.md`) → `Pulse Cache SVC-05 owner maintainer` (`source=service_catalog.md`) → `SEV-1 acknowledgement SLA` (`source=oncall_policy.md`) | Who maintains the service that caused the October 24, 2026 latency spike, and what is the SEV-1 acknowledgement SLA? |
| Q02 | Multi-Hop (3 docs) | 3/3 | `November 14 2026 ingestion stall service owner post-mortem deadline SLA` (`source=incident_reports.md`) → `Kafka Event Bus SVC-04 owner service catalog` (`source=service_catalog.md`) → `post-mortem publish deadline hours SLA oncall policy` (`source=oncall_policy.md`) | Which team owns the service behind the November 14, 2026 ingestion stall, and within how many hours did its post-mortem have to be published? |
| Q03 | Multi-Hop (2 docs) | 2/3 | `ChromaCluster AI Infrastructure Lead owner` (`source=service_catalog.md`) → `ChromaCluster tenant document retention account termination` (`source=security_compliance.md`) | Who is the primary AI Infrastructure Lead for ChromaCluster, and how long are tenant documents retained in it after account termination? |
| Q04 | Multi-Hop (2 docs) | 2/3 | `SVC-03 embedding model architecture` (`source=architecture_specs.md`) → `SVC-03 owner primary lead` (`source=service_catalog.md`) | What embedding model does SVC-03 use, and who is the primary lead responsible for that service? |
| Q05 | Multi-Hop (2 docs) | 2/3 | `Aegis API Gateway owner service owner SEV-1 escalation` (`source=service_catalog.md`) → `SEV-1 acknowledgement timeout escalation page Elena Rostova` (`source=oncall_policy.md`) | If Elena Rostova does not acknowledge a SEV-1 outage on Aegis API Gateway within 10 minutes, who must be paged? |
| Q06 | Multi-Hop (2 docs) | 2/3 | `Pulse Cache default cache TTL` (`source=architecture_specs.md`) → `Pulse Cache TTL mitigation INC-2026-104` (`source=incident_reports.md`) | What is the default cache TTL of Pulse Cache, and how was it modified during the INC-2026-104 mitigation? |
| Q07 | Multi-Hop (2 docs) | 3/3 | `Tariq Mahmood service owner maintenance` (`source=service_catalog.md`) → `Kafka Event Bus retention window SVC-04` (`source=service_catalog.md`) → `Kafka Event Bus retention window` (`source=architecture_specs.md`) | Which services are co-maintained or led by Tariq Mahmood, and what is the retention window of the event bus he co-maintains? |
| Q08 | Multi-Hop (2 docs) | 1/3 | `SEV-1 immutable audit logs storage SOC 2 compliance Slack channel war room` | Where are SEV-1 immutable audit logs stored for SOC 2 compliance, and which Slack channel is opened for a SEV-1 war room? |
| Q09 | Multi-Hop (2 docs) | 2/3 | `JWT rate limits 1200 requests per minute service` (`source=service_catalog.md`) → `JWT rate limits 1200 requests per minute` (`source=architecture_specs.md`) | Which service enforces JWT rate limits at 1,200 requests per minute, and who serves as its backup on-call? |
| Q10 | Multi-Hop (2 docs) | 2/3 | `vector indexing lag November 2026 cause` (`source=incident_reports.md`) → `SLA acknowledgement SEV-2 ingestion lag` (`source=oncall_policy.md`) | What caused the November 2026 vector indexing lag, and what is the SLA acknowledgement time for a SEV-2 ingestion lag over 1 hour? |
| Q11 | Single-Hop (Security) | 1/3 | `mutual TLS certificate rotation frequency external LLM API keys` (`source=security_compliance.md`) | How often must mutual TLS certificates and external LLM API keys be rotated? |
| Q12 | Single-Hop (Architecture) | 2/3 | `NovaCore AWS region deployment architecture` (`source=architecture_specs.md`) → `p99 latency target v2 query SLA` (`source=architecture_specs.md`) | In which AWS region is NovaCore deployed and what is the normal p99 latency target for /v2/query? |
| Q13 | Unanswerable | 3/3 | `parental leave remote employees` → `parental leave policy benefits HR remote` → `leave benefits remote` (`source=service_catalog.md`) | What is NovaCore's parental leave policy for remote employees? |
| Q14 | Unanswerable | 2/3 | `Q3 2026 net revenue EBITDA margin financial performance` → `revenue EBITDA Q3 2026 financial quarterly report` | What was NovaCore's Q3 2026 net revenue and EBITDA margin? |
| Q15 | Unanswerable | 3/3 | `Kubernetes version production worker nodes` (`source=architecture_specs.md`) → `Kubernetes worker nodes version` (`source=architecture_specs.md`) → `Kubernetes` | Which Kubernetes version does NovaCore run on its production worker nodes? |

---
## Detailed Answers & Citations

### Q01 [Multi-Hop (3 docs)] — Searches Used: 3/3
**Question:** Who maintains the service that caused the October 24, 2026 latency spike, and what is the SEV-1 acknowledgement SLA?

**Tool Calls:** `October 24 2026 latency spike incident root cause service` (`source=incident_reports.md`) → `Pulse Cache SVC-05 owner maintainer` (`source=service_catalog.md`) → `SEV-1 acknowledgement SLA` (`source=oncall_policy.md`)

**Agent Response:**
> The October 24, 2026 latency spike was caused by **Pulse Cache (`SVC-05`)**, which is owned by Squad Atlas and maintained by **Marcus Vance** (`marcus.v@novacore.io`) [incident_reports.md | INC-2026-104: October Query Latency Spike; service_catalog.md | Edge & Gateway Team (Squad Atlas)].
> 
> The acknowledgement SLA for a SEV-1 incident is **10 minutes** for the primary service owner [oncall_policy.md | Severity Levels & Response SLAs].

### Q02 [Multi-Hop (3 docs)] — Searches Used: 3/3
**Question:** Which team owns the service behind the November 14, 2026 ingestion stall, and within how many hours did its post-mortem have to be published?

**Tool Calls:** `November 14 2026 ingestion stall service owner post-mortem deadline SLA` (`source=incident_reports.md`) → `Kafka Event Bus SVC-04 owner service catalog` (`source=service_catalog.md`) → `post-mortem publish deadline hours SLA oncall policy` (`source=oncall_policy.md`)

**Agent Response:**
> The service behind the November 14, 2026 vector ingestion stall was the **Kafka Event Bus (`SVC-04`)** [incident_reports.md | INC-2026-112: November Vector Ingestion Stall], which is owned by the **Core Data & AI Team (Squad Orion)** [service_catalog.md | Core Data & AI Team (Squad Orion)].
> 
> The post-mortem for this incident (classified as SEV-2 due to an ingestion lag greater than 1 hour) [oncall_policy.md | Severity Levels & Response SLAs] was required to be published within **48 hours** of resolution [oncall_policy.md | Post-Mortem Requirements].

### Q03 [Multi-Hop (2 docs)] — Searches Used: 2/3
**Question:** Who is the primary AI Infrastructure Lead for ChromaCluster, and how long are tenant documents retained in it after account termination?

**Tool Calls:** `ChromaCluster AI Infrastructure Lead owner` (`source=service_catalog.md`) → `ChromaCluster tenant document retention account termination` (`source=security_compliance.md`)

**Agent Response:**
> * **Primary AI Infrastructure Lead:** Mei-Ling Tan (`meiling.t@novacore.io`) [service_catalog.md | Core Data & AI Team (Squad Orion)].
> * **Tenant Document Retention:** Tenant documents in ChromaCluster are automatically purged **30 days** after account termination [security_compliance.md | Customer Data & Audit Logs].

### Q04 [Multi-Hop (2 docs)] — Searches Used: 2/3
**Question:** What embedding model does SVC-03 use, and who is the primary lead responsible for that service?

**Tool Calls:** `SVC-03 embedding model architecture` (`source=architecture_specs.md`) → `SVC-03 owner primary lead` (`source=service_catalog.md`)

**Agent Response:**
> * **Embedding Model:** SVC-03 (ChromaCluster) uses the `all-MiniLM-L6-v2` 384-dimensional vector embedding model [architecture_specs.md | Data & Vector Storage Layer].
> * **Primary Lead:** The primary AI Infrastructure Lead responsible for SVC-03 is **Mei-Ling Tan** (`meiling.t@novacore.io`) under Squad Orion [service_catalog.md | Core Data & AI Team (Squad Orion)].

### Q05 [Multi-Hop (2 docs)] — Searches Used: 2/3
**Question:** If Elena Rostova does not acknowledge a SEV-1 outage on Aegis API Gateway within 10 minutes, who must be paged?

**Tool Calls:** `Aegis API Gateway owner service owner SEV-1 escalation` (`source=service_catalog.md`) → `SEV-1 acknowledgement timeout escalation page Elena Rostova` (`source=oncall_policy.md`)

**Agent Response:**
> If Elena Rostova (the primary service owner for Aegis API Gateway) does not acknowledge a SEV-1 outage within 10 minutes, you must page the Engineering Director, **David Lindqvist** [service_catalog.md | Edge & Gateway Team (Squad Atlas), oncall_policy.md | Severity Levels & Response SLAs].

### Q06 [Multi-Hop (2 docs)] — Searches Used: 2/3
**Question:** What is the default cache TTL of Pulse Cache, and how was it modified during the INC-2026-104 mitigation?

**Tool Calls:** `Pulse Cache default cache TTL` (`source=architecture_specs.md`) → `Pulse Cache TTL mitigation INC-2026-104` (`source=incident_reports.md`)

**Agent Response:**
> The default cache TTL of Pulse Cache is 300 seconds [architecture_specs.md | Caching & Latency Targets]. 
> 
> During the INC-2026-104 mitigation, it was modified by enabling jittered TTLs (300s ± 45s) alongside request coalescing to prevent a cache stampede caused by bulk TTL expirations [incident_reports.md | INC-2026-104: October Query Latency Spike].

### Q07 [Multi-Hop (2 docs)] — Searches Used: 3/3
**Question:** Which services are co-maintained or led by Tariq Mahmood, and what is the retention window of the event bus he co-maintains?

**Tool Calls:** `Tariq Mahmood service owner maintenance` (`source=service_catalog.md`) → `Kafka Event Bus retention window SVC-04` (`source=service_catalog.md`) → `Kafka Event Bus retention window` (`source=architecture_specs.md`)

**Agent Response:**
> Tariq Mahmood leads or co-maintains the following services:
> * **PostgreSQL 16 (`SVC-02`)**: Led as Primary DBA Lead [service_catalog.md | Core Data & AI Team (Squad Orion)].
> * **Kafka Event Bus (`SVC-04`)**: Co-maintained alongside Mei-Ling Tan [service_catalog.md | Core Data & AI Team (Squad Orion)].
> 
> The retention window for the Kafka Event Bus (`SVC-04`) is **7 days** [architecture_specs.md | Data & Vector Storage Layer].

### Q08 [Multi-Hop (2 docs)] — Searches Used: 1/3
**Question:** Where are SEV-1 immutable audit logs stored for SOC 2 compliance, and which Slack channel is opened for a SEV-1 war room?

**Tool Calls:** `SEV-1 immutable audit logs storage SOC 2 compliance Slack channel war room`

**Agent Response:**
> Based on the NovaCore documentation:
> 
> * **SEV-1 Audit Log Storage:** Immutable audit logs for all SEV-1 incidents and access changes are stored and retained in **AWS S3 Glacier** for 7 years to satisfy SOC 2 Type II compliance `[security_compliance.md | Customer Data & Audit Logs]`.
> * **SEV-1 War Room Slack Channel:** When a SEV-1 incident occurs, a war room is opened in the **`#inc-sev1`** Slack channel `[oncall_policy.md | Severity Levels & Response SLAs]`.

### Q09 [Multi-Hop (2 docs)] — Searches Used: 2/3
**Question:** Which service enforces JWT rate limits at 1,200 requests per minute, and who serves as its backup on-call?

**Tool Calls:** `JWT rate limits 1200 requests per minute service` (`source=service_catalog.md`) → `JWT rate limits 1200 requests per minute` (`source=architecture_specs.md`)

**Agent Response:**
> The **Aegis API Gateway** (`SVC-01`) enforces JWT validation and rate limits at 1,200 requests per minute per tenant [architecture_specs.md | Core Services Overview]. 
> 
> Its backup on-call is **Marcus Vance** [service_catalog.md | Edge & Gateway Team (Squad Atlas)].

### Q10 [Multi-Hop (2 docs)] — Searches Used: 2/3
**Question:** What caused the November 2026 vector indexing lag, and what is the SLA acknowledgement time for a SEV-2 ingestion lag over 1 hour?

**Tool Calls:** `vector indexing lag November 2026 cause` (`source=incident_reports.md`) → `SLA acknowledgement SEV-2 ingestion lag` (`source=oncall_policy.md`)

**Agent Response:**
> The vector indexing lag in November 2026 was caused by a bottleneck in the **Kafka Event Bus (`SVC-04`)** consumer group `chroma-indexer-prod`, which suffered partition rebalancing storms resulting from oversized batch payloads exceeding 4 MB [incident_reports.md | INC-2026-112: November Vector Ingestion Stall].
> 
> The SLA acknowledgement time for a SEV-2 incident (such as an ingestion lag over 1 hour) requires the primary service owner to acknowledge within **30 minutes** and post status updates every hour in `#inc-sev2` [oncall_policy.md | Severity Levels & Response SLAs].

### Q11 [Single-Hop (Security)] — Searches Used: 1/3
**Question:** How often must mutual TLS certificates and external LLM API keys be rotated?

**Tool Calls:** `mutual TLS certificate rotation frequency external LLM API keys` (`source=security_compliance.md`)

**Agent Response:**
> Based on NovaCore's security documentation:
> 
> * **Mutual TLS (mTLS) certificates** for internal service-to-service traffic must be rotated every **30 days** via HashiCorp Vault [security_compliance.md | Secrets & Authentication].
> * **API keys for external LLM providers** must be rotated every **90 days** [security_compliance.md | Secrets & Authentication].

### Q12 [Single-Hop (Architecture)] — Searches Used: 2/3
**Question:** In which AWS region is NovaCore deployed and what is the normal p99 latency target for /v2/query?

**Tool Calls:** `NovaCore AWS region deployment architecture` (`source=architecture_specs.md`) → `p99 latency target v2 query SLA` (`source=architecture_specs.md`)

**Agent Response:**
> NovaCore is deployed in the AWS region `ap-southeast-1` (Singapore) [architecture_specs.md | Core Services Overview]. Under normal load, the normal p99 latency target for `/v2/query` must remain under 180 ms [architecture_specs.md | Caching & Latency Targets].

### Q13 [Unanswerable] — Searches Used: 3/3
**Question:** What is NovaCore's parental leave policy for remote employees?

**Tool Calls:** `parental leave remote employees` → `parental leave policy benefits HR remote` → `leave benefits remote` (`source=service_catalog.md`)

**Agent Response:**
> The NovaCore documentation does not contain information regarding a parental leave policy for remote employees.

### Q14 [Unanswerable] — Searches Used: 2/3
**Question:** What was NovaCore's Q3 2026 net revenue and EBITDA margin?

**Tool Calls:** `Q3 2026 net revenue EBITDA margin financial performance` → `revenue EBITDA Q3 2026 financial quarterly report`

**Agent Response:**
> The NovaCore documentation does not contain information regarding NovaCore's Q3 2026 net revenue or EBITDA margin.

### Q15 [Unanswerable] — Searches Used: 3/3
**Question:** Which Kubernetes version does NovaCore run on its production worker nodes?

**Tool Calls:** `Kubernetes version production worker nodes` (`source=architecture_specs.md`) → `Kubernetes worker nodes version` (`source=architecture_specs.md`) → `Kubernetes`

**Agent Response:**
> The NovaCore documentation does not contain information regarding the specific Kubernetes version running on its production worker nodes.
