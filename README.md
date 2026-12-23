# Automated Cryptocurrency Trading Information System (v230 Enhanced)

**Educational & Architectural Framework** — Not financial advice. Use at your own risk. No live trading execution included. Paper / simulation only.

This repository provides an enhanced modular architecture for **automated cryptocurrency trading information systems**. It focuses on:

- Multi-factor signal generation (technical indicators including StochRSI, ATR, VWAP proxy, trend, volume, volatility regime)
- Cybersecurity and data security architecture (zero-trust principles, audit logging stubs, secrets hygiene)
- Risk-managed strategy outlines per asset class (Spot, Perpetual Futures, DeFi, Stablecoins, Options)
- Mandatory RiskGate with anomaly detection stubs and kill switches
- Inspired by AI agent harness patterns (CI gates, disclosure, safety) referenced from zeekiankok92 repositories

## Architecture Overview

```
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│   Data Layer    │──▶│  Signal Layer  │──▶│   Risk Gate     │
│ (Market, On-   │    │ (Multi-factor │    │ (Limits,      │
│ chain, News)   │    │ + StochRSI,   │    │ Anomaly,      │
│                 │    │ ATR, VWAP)    │    │ Kill Switch)  │
└──────────────┘    └──────────────┘    └──────────────┘
                                                     │
                                                     ▼
                                            ┌──────────────┐
                                            │  Execution    │
                                            │ (Paper /     │
                                            │  Simulated)  │
                                            └──────────────┘
```

### Core Principles
1. **Separation of concerns**: Signals never directly execute orders.
2. **Risk gate is mandatory** and deterministic.
3. **Least privilege**: API keys (if used) have trade-only, no withdrawal permissions.
4. **Auditability**: Every decision is logged (HMAC-signed stubs).
5. **Kill switches** at multiple levels.
6. **Zero-trust** for secrets, data feeds, and strategy outputs.
7. **AI disclosure**: Components may use AI-assisted development; human review required.

## Asset Class Strategies

| Asset Class          | Primary Strategies                  | Key Risks                  | Notes                          |
|----------------------|-------------------------------------|----------------------------|--------------------------------|
| Spot                | Trend following, Mean reversion, DCA, Multi-factor | Volatility, Liquidity     | Simplest to start              |
| Perpetual Futures   | Funding rate arb, Momentum, Basis, Volatility | Leverage, Funding, Liquidation | Requires strong risk controls |
| Options             | Volatility selling, Directional     | Time decay, Greeks        | Advanced                       |
| DeFi / Yield        | Liquidity provision, Farming, Arb   | Smart contract, Impermanent loss | On-chain monitoring needed    |
| Stablecoins / Cash  | Yield optimization, Arbitrage       | Depeg risk                | Capital preservation focus     |

Detailed strategy outlines are in `docs/strategies/`.

## Security & Data Architecture

See `docs/security-architecture.md` for threat model, secrets management, network security, data integrity, and incident response.

## Getting Started

```bash
git clone https://github.com/kkzee92/aixtech-crypto-trading-secure-v230-enhanced.git
cd aixtech-crypto-trading-secure-v230-enhanced
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
PYTHONPATH=src python -m main
```

**Disclaimer**: This is an educational project. Cryptocurrency trading involves substantial risk of loss. Past performance is not indicative of future results. Always do your own research and consider consulting a financial advisor. No live order execution is implemented. Inspired by patterns from https://github.com/zeekiankok92 (AI agent harness).

## License
MIT
