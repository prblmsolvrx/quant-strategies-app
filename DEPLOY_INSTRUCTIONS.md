# 🚀 Deployment Instructions

## Quick Deploy to Vercel

### Method 1: Using Vercel CLI (Fastest)

```bash
# 1. Install Vercel CLI (if not installed)
npm install -g vercel

# 2. Login to Vercel
vercel login

# 3. Navigate to app directory
cd app

# 4. Deploy
vercel

# 5. Follow prompts:
#    - Set up and deploy? Y
#    - Which scope? (select your account)
#    - Link to existing project? N (or Y if you have one)
#    - What's your project's name? quant-strategies-app
#    - In which directory is your code located? ./
#    - Want to override settings? N

# 6. Deploy to production
vercel --prod
```

### Method 2: Via GitHub (Recommended)

```bash
# 1. Push code to GitHub
git add .
git commit -m "Production ready"
git push origin main

# 2. Go to vercel.com
# 3. Click "Add New Project"
# 4. Import your GitHub repository
# 5. Configure:
#    - Framework: Next.js
#    - Root Directory: app
#    - Build Command: npm run build
#    - Install Command: npm install
#    - Output Directory: .next
# 6. Add Environment Variables (see below)
# 7. Click "Deploy"
```

### Method 3: Direct Deployment

```bash
cd app
npx vercel --prod
```

---

## 🔧 Environment Variables

Add these in Vercel Dashboard → Settings → Environment Variables:

```env
# Required
DATABASE_URL=postgresql://user:password@host:5432/database

NEXTAUTH_SECRET=generate-a-random-secret-here
# Generate with: openssl rand -base64 32

NEXTAUTH_URL=https://your-project.vercel.app

NEXT_PUBLIC_API_URL=https://your-project.vercel.app/api

# Optional - OAuth
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-secret

GITHUB_CLIENT_ID=your-github-client-id
GITHUB_CLIENT_SECRET=your-github-secret
```

---

## 📊 After Deployment

Your app will be live at:
- **Production**: `https://your-project.vercel.app`
- **Preview**: `https://your-project-git-branch.vercel.app`

---

## ✅ Post-Deployment Checklist

- [ ] Visit your app URL
- [ ] Test authentication
- [ ] Check all pages load
- [ ] Verify API endpoints
- [ ] Monitor logs in Vercel dashboard
- [ ] Run database migrations
- [ ] Test strategies browser
- [ ] Check analytics dashboard

---

## 🐛 Troubleshooting

### Build Fails
- Check build logs in Vercel
- Verify all dependencies in package.json
- Ensure Node.js version is correct

### Database Connection
- Verify DATABASE_URL is correct
- Check database is accessible
- Run migrations: `npx prisma migrate deploy`

### Environment Variables
- Ensure all required vars are set
- Redeploy after adding variables
- Check for typos

---

## 🎉 Success!

Your app is now live and accessible worldwide!

**Deploy command**: `vercel --prod`

