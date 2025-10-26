# 🔧 Vercel Environment Variables Setup

## Required Environment Variables

Add these in Vercel Dashboard → Your Project → Settings → Environment Variables

### 1. Database Configuration

```env
DATABASE_URL=postgresql://user:password@host:5432/database
```

**Option A: Use Vercel Postgres**
1. Go to Vercel Dashboard → Storage
2. Create Postgres database
3. Copy connection string
4. Add as `DATABASE_URL`

**Option B: Use External Database**
- Supabase: https://supabase.com
- Railway: https://railway.app
- Neon: https://neon.tech

### 2. NextAuth Configuration

```env
NEXTAUTH_SECRET=your-secret-here
NEXTAUTH_URL=https://your-project.vercel.app
```

**Generate NEXTAUTH_SECRET:**
```bash
openssl rand -base64 32
```

### 3. API Configuration

```env
NEXT_PUBLIC_API_URL=https://your-project.vercel.app/api
```

### 4. OAuth Providers (Optional)

**Google OAuth:**
```env
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-secret
```

**GitHub OAuth:**
```env
GITHUB_CLIENT_ID=your-github-client-id
GITHUB_CLIENT_SECRET=your-github-secret
```

---

## 📋 Step-by-Step Setup

### 1. Go to Vercel Dashboard
Visit: https://vercel.com/soumik-ghoshs-projects-6ff6c042/app/settings

### 2. Navigate to Environment Variables
Click: Settings → Environment Variables

### 3. Add Each Variable
Click "Add" and enter:
- Variable name
- Value
- Environment: Production, Preview, Development

### 4. Redeploy
After adding variables:
```bash
cd app
vercel --prod --force
```

---

## ✅ Checklist

- [ ] DATABASE_URL added
- [ ] NEXTAUTH_SECRET generated and added
- [ ] NEXTAUTH_URL set to production URL
- [ ] NEXT_PUBLIC_API_URL set
- [ ] OAuth providers configured (optional)
- [ ] Redeployed after adding variables

---

## 🚀 After Setup

1. Test your app: https://your-project.vercel.app
2. Verify authentication works
3. Check database connection
4. Test all features

---

**Environment variables are critical for production!**

