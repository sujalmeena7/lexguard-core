<div align="center">
  <img src="https://img.icons8.com/fluency/96/scales.png" alt="LexGuard Logo" width="80" />
  <h1>LexGuard AI — Engineering Case Study</h1>
  <p><b>India's DPDP 2023 Compliance Engine</b></p>

  <p>
    🌐 <a href="https://lexguard.co.in">lexguard.co.in</a> &nbsp;•&nbsp;
    🧭 <a href="https://dashboard.lexguard.co.in">dashboard.lexguard.co.in</a> &nbsp;•&nbsp;
    🔌 <a href="https://api.lexguard.co.in">api.lexguard.co.in</a>
  </p>
</div>

---

> **About this repository.** This is the public engineering write-up for **LexGuard AI**.
> The product is live, paying customers run it daily, and the implementation lives in a
> **private repository**. This page exists so collaborators, partners, and recruiters can
> understand the system, the engineering decisions behind it, and the production posture —
> without exposing the proprietary core that gives LexGuard its edge.
>
> If you'd like a guided walk-through, see [Contact](#contact).

---

## The problem

India's **Digital Personal Data Protection Act 2023** introduced statutory penalties of
up to ₹250 Crore per breach. Every Indian SaaS, fintech, and consumer business is now
a Data Fiduciary on the hook for:

- A privacy policy that survives legal scrutiny
- A consent architecture that is genuinely granular
- A deletion / right-to-be-forgotten pipeline that actually works
- Continuous evidence of compliance — not a one-time audit

Most teams discover the gap two weeks before a regulator letter arrives. LexGuard
closes that gap before it opens.

## What LexGuard does

LexGuard is a **four-surface compliance platform**. Each surface targets a different
stage of the DPDP lifecycle — from a one-off legal document review to a live CI/CD
guardrail that blocks non-compliant code before it ships.

| Surface | What it gives you |
|---|---|
| **Document Audit** | Upload a privacy policy or terms of service. Get a compliance score, flagged clauses with section-level citations to the DPDP Act, and a remediation roadmap — in under 30 seconds. |
| **System Assessments** | Deterministic, defensible questionnaires that score your live architecture for Privacy by Design, Consent, and Deletion readiness. Reproducible — same inputs, same score, every time. |
| **Continuous Monitor** | Register a URL once. LexGuard re-audits it on a schedule and alerts you the moment compliance drifts. |
| **CI/CD Guardrail** | A GitHub Action that calls LexGuard after deploy and fails the build if your live policy drops below your team's threshold. |

## System architecture

          ┌────────────────────────────────────────────────┐
          │                Vercel Edge                     │
          │   Marketing site  ·  Authenticated dashboard   │
          └────────────────────────┬───────────────────────┘
                                   │  authenticated API calls
                                   ▼
          ┌────────────────────────────────────────────────┐
          │           AWS EC2 (ap-south-1, Mumbai)         │
          │   Reverse-proxy + auto-TLS  ·  FastAPI core    │
          │   Background workers  ·  Telemetry pipeline    │
          └────────┬───────────────────────────┬───────────┘
                   │                           │
                   ▼                           ▼
          ┌─────────────────┐         ┌────────────────────┐
          │ MongoDB Atlas   │         │ Supabase           │
          │ Operational     │         │ Identity & RLS     │
          └─────────────────┘         └────────────────────┘

   ┌──────────────────────────────────────────────────┐
   │  GitHub Action  →  authenticated LexGuard API    │
   │  Build fails if live policy < team threshold     │
   └──────────────────────────────────────────────────┘

The compliance engine itself — the prompts, retrieval logic, scoring rubrics, and
detection rules — lives behind the API in the private repository.

## Engineering principles

A non-exhaustive list of disciplines applied across the codebase:

- **Property-based testing** for the safety-critical paths (PII redaction, output
  normalization, data-shape invariants) — not just example tests. The system is
  expected to behave correctly across the full input space, not just the inputs we
  thought to write down.
- **Deterministic scoring** wherever an LLM isn't strictly necessary. The system
  assessments have zero LLM dependency, which means they're auditable, reproducible,
  and cheap.
- **Defensive AI orchestration** — primary and fallback model providers, retries
  with backoff, and bounded budgets so a vendor outage never takes down the product.
- **Privacy by construction** — input is normalized and redacted before it crosses
  any AI boundary. Audit data is purged automatically per the published retention
  policy, enforced at the database layer rather than in application code.
- **Single-leader background work** — multi-worker safe scheduling for monitor scans
  using a database-backed lease, so scaling out workers does not multiply API spend
  or duplicate alerts.
- **Operational discipline** — request-id propagation end-to-end, Prometheus
  exposition for the SLOs that matter, structured logs, and a deploy pipeline that
  fails fast if the container does not reach a healthy state on the host.
- **Server-side trust boundaries** — money-handling code never trusts client input;
  amounts and entitlements are validated and reconciled server-side, with idempotent
  fulfillment to survive duplicate webhooks.

## Tech stack (categorical)

| Layer | Choices |
|---|---|
| API runtime | Python · FastAPI · async I/O end-to-end |
| AI orchestration | A primary + fallback LLM router · vector retrieval · domain-specific embeddings |
| Data | MongoDB Atlas · Supabase (identity, row-level security) |
| Frontend | Next.js · React · Tailwind · shadcn/ui · Framer Motion · Recharts |
| Reports | Client-side PDF generation pipeline |
| Reliability | Rate limiting · retries · circuit-breakers · TTL-backed retention |
| Infra | AWS EC2 (Mumbai) · Docker Compose · auto-TLS reverse proxy · MongoDB Atlas |
| CI/CD | GitHub Actions · zero-downtime container recreation · health-gated deploys |
| Distribution | A published GitHub Action (Node 20) for build-time enforcement |

## Live deployments

- **Marketing site** — [lexguard.co.in](https://lexguard.co.in)
- **Dashboard** — [dashboard.lexguard.co.in](https://dashboard.lexguard.co.in)
- **Public API** — [api.lexguard.co.in](https://api.lexguard.co.in) (returns
  `{"service":"LexGuard AI","status":"ok"}` on the root path)
- **GitHub Action** — published and consumable from any workflow

## Why this repository is read-only

The four surfaces above represent over a year of iteration on the parts that matter
most:

- The retrieval strategy that keeps LLM hallucinations away from regulatory citations
- The scoring rubrics that make "70% compliant" a defensible number a lawyer can sign
- The detection logic that catches non-compliant clauses standard libraries miss
- The drift-monitor algorithm that distinguishes a meaningful compliance regression
  from cosmetic policy edits

These are the parts a competitor would copy first. They live in the private
repository, where they belong.

## Roadmap

- Multi-jurisdiction expansion (GDPR, CCPA) using the same scoring spine
- A self-hosted enterprise tier
- Native integrations with the privacy tooling teams already use

## Contact

If you're a customer, partner, or hiring manager who wants a deeper walk-through:

- LinkedIn — [Sujal Meena](https://linkedin.com/in/sujalmeena7)
- Site — [lexguard.co.in](https://lexguard.co.in)
- Email — [sujalmeena@lexguard.co.in](mailto:sujalmeena@lexguard.co.in)


I'm happy to share the private repository under NDA for serious diligence.

## License & ownership

> **All rights reserved. © Sujal Meena.**
>
> The LexGuard product, source code, prompts, scoring rubrics, retrieval pipelines,
> detection logic, design system, and brand assets are proprietary. Nothing in this
> repository or the linked deployments is licensed for redistribution, reuse,
> derivative works, model training, or commercial replication. Contact the author
> for licensing inquiries.

