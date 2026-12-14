---
date: 2026-08-20
category: policy
---
# Engineering On-Call & Escalation Policy

## Severity Levels & Response SLAs
* **SEV-1 (Critical Outage / p99 > 1000 ms for > 15 min):** Primary service owner must acknowledge within **10 minutes** and open a war room in `#inc-sev1`. If unacknowledged after 10 minutes, page the Engineering Director (**David Lindqvist**).
* **SEV-2 (Degraded Performance / Ingestion Lag > 1 hr):** Primary service owner must acknowledge within **30 minutes** and post status updates every hour in `#inc-sev2`.

## Post-Mortem Requirements
Every SEV-1 and SEV-2 incident requires a blameless post-mortem document published within **48 hours** of resolution, signed off by the owning squad's Tech Lead.
