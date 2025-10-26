# 🚀 Deployment Guide

## Quick Deploy to Vercel

### Option 1: One-Click Deploy

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new)

### Option 2: Vercel CLI

```bash
# Install Vercel CLI
npm i -g vercel

# Login
vercel login

# Deploy from project root
cd /path/to/quant-strategies-app
vercel

# Deploy to production
vercel --prod
```

## Environment Variables

Set these in your Vercel project dashboard or via CLI:

```bash
# Frontend
NEXT_PUBLIC_API_URL=/api  # Or your backend URL

# Backend (if using separate deployment)
DATABASE_URL=your_database_url
REDIS_URL=your_redis_url
```

## Build Commands

The project will automatically detect:
- **Frontend**: Next.js app in `app/` directory
- **Backend**: Python FastAPI in `backend/` directory

Vercel will run:
- Frontend: `cd app && npm install && npm run build`
- Backend: Auto-detected from Python files

## Custom Domain

1. Go to your Vercel project settings
2. Click "Domains"
3. Add your custom domain
4. Follow DNS configuration instructions

## Monitoring

- Check deployment status: Vercel dashboard
- View logs: `vercel logs`
- Monitor performance: Vercel Analytics (enable in project settings)

## Troubleshooting

### Build fails
- Check Node.js version (18+)
- Ensure all dependencies are listed in package.json
- Check Vercel build logs for errors

### API not working
- Verify environment variables are set
- Check CORS settings in backend
- Ensure backend serverless functions are configured

### Frontend not loading
- Check NEXT_PUBLIC_API_URL is correct
- Verify API routes are accessible
- Check browser console for errors

## Support

For deployment issues:
1. Check Vercel documentation: https://vercel.com/docs
2. Review build logs in Vercel dashboard
3. Create an issue on GitHub
