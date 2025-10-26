# 📁 Project Structure

## Organization

This project is organized into clear sections for easy navigation and deployment.

```
quant-strategies-app/
│
├── 📱 app/                          # Next.js Frontend Application
│   ├── app/                        # Pages and routes
│   ├── components/                 # React components
│   ├── lib/                        # Utilities and helpers
│   ├── hooks/                      # Custom React hooks
│   ├── prisma/                     # Database schema
│   ├── __tests__/                  # Test files
│   └── package.json               # Frontend dependencies
│
├── 🔌 backend/                     # FastAPI Backend (Optional)
│   ├── main.py                    # API server
│   └── requirements.txt           # Python dependencies
│
├── 🐍 src/                         # Python Strategies (Existing)
│   ├── strategies/                # All 181+ trading strategies
│   ├── backtesting/               # Backtesting framework
│   ├── core/                      # Core modules
│   └── infrastructure/            # Infrastructure code
│
├── 📚 docs/                        # Documentation
│   ├── deployment/                # Deployment guides
│   │   ├── START_HERE.md
│   │   ├── DEPLOY_NOW.md
│   │   ├── PRODUCTION_READY.md
│   │   ├── VERCEL_DEPLOYMENT_GUIDE.md
│   │   ├── DEPLOYMENT_COMPLETE.md
│   │   ├── FINAL_ENHANCEMENTS.md
│   │   └── TODO_STATUS.md
│   │
│   └── guides/                    # Setup and guides
│       ├── README_FULL_STACK.md
│       ├── SETUP_GUIDE.md
│       └── DEPLOYMENT.md
│
├── ⚙️  config/                     # Configuration files
│   ├── strategies.yaml
│   └── exchange_config.yaml
│
├── 🧪 tests/                       # Integration tests
│   └── *.py
│
├── 📄 Root Files                   # Key documentation
│   ├── README.md                  # Main README
│   ├── PROJECT_STRUCTURE.md      # This file
│   └── vercel.json                # Vercel config
│
└── 📋 Scripts                      # Setup scripts
    └── setup.sh
```

---

## 🗂️ Directory Details

### `/app` - Frontend Application

Full-stack Next.js 14 application with:

- **Pages**: Home, Strategies, Analytics, Backtesting, Live Trading
- **Components**: 50+ reusable React components
- **Utilities**: API client, logging, constants
- **Hooks**: Custom React hooks for debounce, localStorage, etc.
- **Database**: Prisma schema and migrations
- **Tests**: Jest unit tests, Playwright E2E tests

### `/backend` - API Server

FastAPI backend for:
- Strategy management
- Backtesting API
- Performance analytics
- Trade execution

### `/src` - Existing Python Code

Your original 181+ trading strategies:
- Statistical arbitrage
- Momentum strategies
- Mean reversion
- Machine learning
- Options strategies
- Crypto/DeFi strategies
- And more...

### `/docs/deployment` - Deployment Guides

All guides for deploying to Vercel:
- Quick start guides
- Production checklists
- Deployment instructions
- Status tracking

### `/docs/guides` - Documentation

Comprehensive documentation:
- Full stack overview
- Setup instructions
- Feature documentation

---

## 🚀 Quick Start

### For Development
```bash
cd app
npm install
npm run dev
```

### For Deployment
```bash
cd app
npm install
vercel --prod
```

### For Python Strategies
```bash
pip install -r requirements.txt
# Use existing src/strategies
```

---

## 📚 Documentation Index

### Deployment
- [Start Here](./docs/deployment/START_HERE.md)
- [Deploy Now](./docs/deployment/DEPLOY_NOW.md)
- [Production Ready](./docs/deployment/PRODUCTION_READY.md)
- [Vercel Deployment Guide](./docs/deployment/VERCEL_DEPLOYMENT_GUIDE.md)

### Guides
- [Full Stack README](./docs/guides/README_FULL_STACK.md)
- [Setup Guide](./docs/guides/SETUP_GUIDE.md)

---

## 🎯 Key Files

- **README.md** - Main documentation
- **PROJECT_STRUCTURE.md** - This file
- **vercel.json** - Vercel configuration
- **app/package.json** - Frontend dependencies
- **app/prisma/schema.prisma** - Database schema

---

## 🏗️ Architecture

```
┌─────────────────────────────────────┐
│         Next.js Frontend          │
│  (Pages, Components, API Routes)  │
└──────────────┬────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│       FastAPI Backend              │
│  (Strategy Management, Backtests) │
└──────────────┬────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│      PostgreSQL Database           │
│  (Users, Strategies, Trades)      │
└────────────────────────────────────┘
```

---

## 📦 Deployment Structure

When deployed to Vercel:

```
Your App
├── .vercel/         # Vercel config
├── app/             # Next.js app (deployed)
└── backend/         # Optional FastAPI functions
```

---

## ✅ Organization Benefits

1. **Clear Separation**: Frontend, backend, docs all separate
2. **Easy Navigation**: Logical file locations
3. **Scalable**: Add new features easily
4. **Deployable**: Everything ready for Vercel
5. **Documented**: Comprehensive docs

---

Built with ❤️ for organized development!

