# 🚀 Quant Strategies - Full Stack Deployment Guide

## Overview

This is a production-ready full-stack algorithmic trading platform built with:
- **Frontend**: Next.js 14 with TypeScript, Tailwind CSS, and shadcn/ui
- **Backend**: FastAPI with Python
- **Deployment**: Vercel (Frontend + Serverless API)

## 🏗️ Architecture

```
├── app/                  # Next.js frontend application
│   ├── app/             # App router pages and layouts
│   ├── components/      # React components (UI, dashboard, etc.)
│   ├── lib/            # Utilities and helpers
│   └── public/         # Static assets
├── backend/             # FastAPI backend
│   ├── main.py         # API server
│   └── requirements.txt # Python dependencies
└── vercel.json         # Vercel deployment configuration
```

## 🚀 Quick Start

### Prerequisites

- Node.js 18+ 
- Python 3.9+
- Vercel CLI (for deployment)
- Git

### Local Development

#### 1. Frontend Setup

```bash
cd app
npm install
npm run dev
```

Frontend will run on `http://localhost:3000`

#### 2. Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Create .env file from .env.example
cp .env.example .env

# Run the server
python main.py
```

Backend API will run on `http://localhost:8000`

#### 3. Access the App

- **Frontend**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs
- **API ReDoc**: http://localhost:8000/redoc

## 📦 Deployment to Vercel

### Method 1: Via Vercel CLI (Recommended)

```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
vercel

# Follow the prompts to configure:
# - Link to existing project or create new
# - Set environment variables if needed
```

### Method 2: Via GitHub Integration

1. Push your code to GitHub
2. Go to [vercel.com](https://vercel.com)
3. Import your repository
4. Vercel will automatically detect the Next.js project
5. Add environment variables if needed
6. Deploy!

### Environment Variables

Add these to your Vercel project settings:

```
NEXT_PUBLIC_API_URL=https://your-project.vercel.app/api
```

## 🎨 Features

### Frontend
- ✨ Modern, beautiful UI with dark mode
- 📊 Interactive charts and visualizations
- 📱 Fully responsive design
- ⚡ Optimized performance
- 🔄 Real-time data updates
- 🎯 Strategy browser and management
- 📈 Advanced analytics dashboard

### Backend
- 🔌 RESTful API with FastAPI
- 📝 Auto-generated API documentation
- 🔒 CORS configured
- 🧪 Ready for strategy integration
- 📊 Backtesting endpoints
- 🚀 Serverless-ready

## 🛠️ Development

### Project Structure

```
app/
├── app/              # Next.js pages
│   ├── layout.tsx   # Root layout
│   └── page.tsx     # Home page
├── components/       # React components
│   ├── ui/          # shadcn/ui components
│   ├── navbar.tsx   # Navigation bar
│   ├── dashboard/   # Dashboard components
│   └── strategy-grid.tsx
├── lib/             # Utilities
└── public/          # Static files

backend/
├── main.py          # FastAPI application
└── requirements.txt # Dependencies
```

### Key Dependencies

**Frontend:**
- `next`: React framework
- `@tanstack/react-query`: Data fetching
- `recharts`: Charting library
- `lucide-react`: Icons
- `tailwindcss`: Styling

**Backend:**
- `fastapi`: Web framework
- `uvicorn`: ASGI server
- `pydantic`: Data validation

## 📊 API Endpoints

### Strategies
- `GET /api/strategies` - List all strategies
- `GET /api/strategies/{id}` - Get strategy details

### Backtesting
- `POST /api/backtest` - Run backtest

### Analytics
- `GET /api/performance` - Platform metrics
- `GET /api/categories` - Strategy categories

View full API documentation at `/docs` when backend is running.

## 🎯 Next Steps

1. **Connect Real Strategies**: Integrate with your Python strategy implementations
2. **Add Database**: Configure PostgreSQL for data persistence
3. **Authentication**: Add user authentication with NextAuth.js
4. **Real-time Data**: WebSocket connections for live market data
5. **Advanced Charts**: Integrate TradingView charts
6. **Notifications**: Add alert system for important events

## 🔒 Security

- API keys should be stored in environment variables
- Use HTTPS in production
- Implement rate limiting
- Add authentication middleware
- Validate all inputs
- Use CORS properly in production

## 📝 License

MIT License - See LICENSE file

## 🤝 Contributing

Contributions welcome! See CONTRIBUTING.md for guidelines.

## 💬 Support

For issues and questions:
- GitHub Issues: [Create an issue](../../issues)
- Documentation: See DOCUMENTATION.md

---

**Built with ❤️ for the algorithmic trading community**

