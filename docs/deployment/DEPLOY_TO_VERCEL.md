# 🚀 Deploy to Vercel - Step by Step Guide

## Prerequisites

- GitHub account
- Vercel account (sign up at vercel.com)
- Git installed locally

## Step 1: Push to GitHub

```bash
# Initialize git if not already done
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit - Production ready trading platform"

# Add remote (replace with your GitHub username)
git remote add origin https://github.com/your-username/quant-strategies-app.git

# Push to GitHub
git push -u origin main
```

## Step 2: Connect to Vercel

1. Go to [vercel.com](https://vercel.com)
2. Click "Add New Project"
3. Import your GitHub repository
4. Select the repository

## Step 3: Configure Build Settings

Vercel will auto-detect Next.js. Verify:

- **Framework Preset**: Next.js
- **Root Directory**: `app`
- **Build Command**: `cd app && npm install && npx prisma generate && npm run build`
- **Output Directory**: `.next`
- **Install Command**: `cd app && npm install`

## Step 4: Set Environment Variables

In Vercel dashboard, go to **Settings → Environment Variables**

Add these variables:

```env
# Required
DATABASE_URL=postgresql://user:pass@host:5432/db
NEXTAUTH_SECRET=generate-with-openssl-rand-base64-32
NEXTAUTH_URL=https://your-project.vercel.app

# Optional - OAuth
GOOGLE_CLIENT_ID=your-google-id
GOOGLE_CLIENT_SECRET=your-google-secret
GITHUB_CLIENT_ID=your-github-id
GITHUB_CLIENT_SECRET=your-github-secret

# API
NEXT_PUBLIC_API_URL=https://your-project.vercel.app/api
```

## Step 5: Setup Database

### Option A: Vercel Postgres (Recommended)

1. In Vercel dashboard, go to **Storage** tab
2. Click "Create Database"
3. Select "Postgres"
4. Choose a region
5. Click "Create"
6. Copy the `POSTGRES_URL` from connection string
7. Add as `DATABASE_URL` environment variable

### Option B: External Database

Use Supabase, Railway, or Neon:

```env
DATABASE_URL=postgresql://user:password@host:5432/database
```

## Step 6: Run Database Migrations

After deployment, run migrations:

```bash
# Install Vercel CLI
npm i -g vercel

# Connect to your project
vercel link

# Run migrations
cd app
npx prisma migrate deploy
```

Or add to Vercel's post-deploy hook:

In `vercel.json`:
```json
{
  "buildCommand": "cd app && npm install && npx prisma generate && npm run build",
  "installCommand": "cd app && npm install",
  "framework": "nextjs",
  "rootDirectory": "app"
}
```

## Step 7: Deploy

Click **"Deploy"** in Vercel dashboard

Your app will be live at:
- **Production**: `https://your-project.vercel.app`
- **Preview**: Each push creates a preview URL

## Step 8: Verify Deployment

1. Visit your deployed URL
2. Check all pages load correctly
3. Test authentication
4. Verify API endpoints
5. Check database connectivity

## Step 9: Custom Domain (Optional)

1. In Vercel dashboard, go to **Settings → Domains**
2. Add your custom domain
3. Update DNS records as instructed
4. Wait for DNS propagation

## Production Checklist

- ✅ Environment variables configured
- ✅ Database connected and migrated
- ✅ OAuth providers configured
- ✅ Build succeeds without errors
- ✅ All pages load correctly
- ✅ API endpoints working
- ✅ Authentication working
- ✅ Error tracking configured (optional)
- ✅ Analytics enabled (optional)

## Troubleshooting

### Build Fails

Check build logs for:
- Missing dependencies
- TypeScript errors
- Environment variables not set
- Database connection issues

### Database Connection

```bash
# Test database locally first
cd app
npx prisma studio
```

### Environment Variables

Ensure all required variables are set in Vercel dashboard.

### Production API Issues

Update `NEXT_PUBLIC_API_URL` to production URL.

## Monitoring

- Check Vercel dashboard for logs
- Monitor function execution time
- Track error rates
- Set up alerts

## Success! 🎉

Your app is now live and ready to use!

**Deployment complete at: https://your-project.vercel.app**

---

## Quick Commands

```bash
# Install Vercel CLI
npm i -g vercel

# Login
vercel login

# Deploy
vercel

# Deploy to production
vercel --prod

# View logs
vercel logs

# Run tests
vercel build --prod
```

