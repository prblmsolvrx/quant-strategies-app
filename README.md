# Algorithmic Trading Strategies Platform

> **Status:** Under cleanup — see [Known Repository Issues](#known-repository-issues) before running the full-stack app.  
> **Disclaimer:** Research and educational codebase only. No strategy parameters or backtest figures here constitute investment advice or verified live trading performance.

Modular Python quantitative research library paired with a **FastAPI** backend (`backend/`) and **Next.js 14** frontend scaffold (`app/`), covering strategy research, backtesting adapters, infrastructure components, and visualization utilities.

## Architecture

```text
.
├── src/
│   ├── strategies/           # Research modules (arbitrage, crypto, event_driven, market_making, mean_reversion, ml, momentum, options, statistical_arbitrage)
│   ├── backtesting/          # Backtesting frameworks, adapters, analyzers, and reporting
│   ├── exchange_integration/ # Exchange client wrappers and config helpers
│   ├── infrastructure/       # Core execution/data infrastructure utilities
│   ├── core/                 # Shared base types and framework utilities
│   └── visualization/        # Plotting and analysis helpers
├── backend/                  # FastAPI service (backend/main.py)
├── app/                      # Next.js 14 + Prisma + Jest/Playwright frontend scaffold
├── tests/                    # Infrastructure unit tests (test_infrastructure_components.py)
└── docs/                     # Guides, API docs, and examples
```

## Quick Start (Python Backend)

```bash
git clone https://github.com/prblmsolvrx/quant-strategies-app.git
cd quant-strategies-app
python -m venv .venv && source .venv/bin/activate
pip install -r backend/requirements.txt
uvicorn backend.main:app --reload
```

## Running Existing Tests

```bash
pytest tests/
```

## Known Repository Issues

Tracked honestly as part of repository cleanup:

1. **Broken submodule:** `app/app` is currently committed as a git submodule without a remote URL (`submodule_git_url: null`), preventing a clean clone of the Next.js App Router pages.
2. **Strategy count & folder normalization:** Consolidate overlapping directories (`src/strategies/ml` vs `machine_learning`, `market_making` vs `market_making_hft`), reconcile the exact verified strategy count, and replace generic marketing claims with reproducible backtest reports.
3. **Compliance hygiene:** Remove or strictly relocate educational market-manipulation notes out of runnable strategy directories.
4. **License & metadata:** Restore a standard unmodified MIT `LICENSE` (currently flagged `NOASSERTION` due to appended text) and update placeholder contact info in `pyproject.toml`.
5. **Root clutter & CI:** Move deployment/status markdown files into `docs/`, upgrade `.github/workflows/deploy.yml` off Node 18 / `actions/checkout@v3`, and add a PR CI workflow (`pytest`, `ruff`, `tsc --noEmit`).

## License

MIT (see cleanup item #4 regarding `LICENSE` formatting).
