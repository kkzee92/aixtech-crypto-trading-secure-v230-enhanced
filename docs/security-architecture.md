# Cybersecurity and Data Security Architecture (v230 Enhanced)

**Version**: Enhanced (educational framework) — zero-trust, audit stubs, AI-harness inspired gates

## 1. Threat Model

| Threat | Impact | Likelihood | Mitigation |
|--------|--------|------------|------------|
| Compromised API keys | Unauthorized trading / withdrawal | Medium | No-withdrawal keys, IP allowlist, rotation, vault, sub-accounts |
| MITM on data feeds | Bad signals / bad execution | Low-Medium | TLS 1.3+, certificate pinning, multi-source validation, anomaly detection |
| Supply-chain / dependency attack | Code execution, secret theft | Medium | Lockfiles, Dependabot, SCA scanning, CI gates |
| Data exfiltration | Strategy / portfolio leakage | Medium | Encryption at rest, least privilege, HMAC audit logs, minimize retention |
| DoS / rate-limit exhaustion | Missed opportunities or stuck positions | Medium | Circuit breakers, local caching, multiple endpoints, rate limiters |
| Smart-contract exploit (DeFi) | Loss of deposited capital | Medium-High | Audited contracts only, strict position limits, on-chain monitoring, kill switches |
| Insider / config error | Accidental large order | Low | Dual-control stubs, position size gates, config validation, kill switches |
| AI / agent-induced error | Incorrect signals or config | Medium | Human review gates, disclosure, deterministic RiskGate, audit trails |

## 2. Defense in Depth

### Secrets & Key Management
- **Zero hard-coded secrets**. Use environment variables + secrets manager (HashiCorp Vault, AWS Secrets Manager, 1Password CLI, etc.).
- Trading keys: **trade-only, no withdrawal**, IP-restricted where possible.
- Prefer exchange sub-accounts with limited capital.
- Key rotation schedule: 30–90 days or on suspicion.
- Fernet / AES-256-GCM for any local secret storage.
- `security_utils.get_secrets_status()` for runtime checks.

### Network & Transport
- All external calls over TLS 1.3+.
- Prefer authenticated WebSockets over polling.
- Rate limiting + exponential backoff + circuit breakers.
- Isolated network segment / VPC for trading components.

### Data Integrity & Privacy
- Validate every external price / volume / news item (range checks, multi-source confirmation).
- Immutable, HMAC-signed audit log of every signal, risk decision, and simulated action (`AuditLogger`).
- Encrypt portfolio state and configuration at rest.
- Minimize retention of raw personal data (PDPA-inspired guards).

### Application Security
- Principle of least privilege for any service accounts.
- Input validation and type checking on all strategy parameters (`validate_config`).
- Dependency scanning in CI (Dependabot / Snyk / pip-audit).
- Sandboxed strategy execution (timeouts, resource limits).
- Multiple independent kill switches (local file flag, API endpoint, drawdown threshold, anomaly detector).
- AI disclosure trail: document when AI-assisted components are used.

## 3. Monitoring & Incident Response

- Real-time alerts: anomalous API usage, large proposed notional, drawdown thresholds, feed staleness, frequent signals.
- Separate monitoring plane that can independently trigger kill switches.
- Runbook: key compromise → revoke + rotate; exchange outage → flatten / pause; feed anomaly → pause signals; AI anomaly → human review.

## 4. Compliance Notes

Automated systems may be subject to record-keeping, market-manipulation, and customer-asset rules depending on jurisdiction. This framework is educational only — consult legal counsel before any live use. PDPA / privacy principles applied to data minimization.

---

**Priority**: Capital preservation and operational resilience over maximum returns. Inspired by safety patterns from AI agent harnesses (e.g., zeekiankok92).
