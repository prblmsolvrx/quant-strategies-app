# 🚀 Quick Deploy to Vercel

## ⚡ Fastest Method (3 Commands)

```bash
# 1. Navigate to app directory
cd app

# 2. Deploy to Vercel
vercel

# 3. Deploy to production
vercel --prod
```

**That's it!** Your app will be live.

---

## 📋 Step-by-Step

### 1. Login (if not already)
```bash
vercel login
```

### 2. Deploy Preview
```bash
cd app
vercel
```

Follow the prompts:
- Set up and deploy? → **Y**
- Which scope? → Select your account
- Link to existing project? → **N** (first time)
- Project name? → **quant-strategies-app**
- Directory? → **./**

### 3. Deploy to Production
```bash
vercel --prod
```

---

## 🔧 Environment Variables

After deployment, add in Vercel Dashboard:

```env
DATABASE_URL=your-database-url
NEXTAUTH_SECRET=your-secret-here
NEXTAUTH_URL=https://your-project.vercel.app
NEXT_PUBLIC_API_URL=https://your-project.vercel.app/api
```

---

## ✅ Done!

Your app will be live at: `https://your-project.vercel.app`

---

## 📚 Full Instructions

See [DEPLOY_INSTRUCTIONS.md](./DEPLOY_INSTRUCTIONS.md) for complete guide.

