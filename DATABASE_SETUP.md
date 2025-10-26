# 🗄️ Database Setup & Migrations

## Setup PostgreSQL Database

### Option 1: Vercel Postgres (Easiest)

1. Go to Vercel Dashboard
2. Click on your project
3. Go to "Storage" tab
4. Click "Create Database"
5. Select "Postgres"
6. Choose region
7. Click "Create"
8. Copy the `POSTGRES_URL`
9. Add as `DATABASE_URL` environment variable

### Option 2: External Database

**Recommended Providers:**
- **Supabase**: https://supabase.com (Free tier available)
- **Railway**: https://railway.app (Free tier)
- **Neon**: https://neon.tech (Free tier)

**Steps:**
1. Create database on chosen provider
2. Copy connection string
3. Add as `DATABASE_URL` in Vercel

---

## Run Database Migrations

After deploying:

### 1. Connect to Vercel

```bash
cd app
vercel link
```

### 2. Pull Environment Variables

```bash
vercel env pull .env.local
```

### 3. Run Migrations

```bash
npx prisma migrate deploy
```

### 4. Generate Prisma Client (if needed)

```bash
npx prisma generate
```

---

## Verify Database

### 1. Open Prisma Studio

```bash
cd app
npx prisma studio
```

Opens at: http://localhost:5555

### 2. Check Tables

You should see:
- User
- Account  
- Session
- Strategy
- Backtest
- Trade

---

## Manual Schema Creation

If migrations fail:

```bash
cd app

# Push schema to database
npx prisma db push

# Or reset and migrate
npx prisma migrate dev
```

---

## ✅ Checklist

- [ ] Database created (Vercel Postgres or external)
- [ ] DATABASE_URL added to environment variables
- [ ] Migrations run: `npx prisma migrate deploy`
- [ ] Verify tables exist: `npx prisma studio`
- [ ] Test database connection

---

## 🐛 Troubleshooting

### Connection Failed
- Check DATABASE_URL is correct
- Verify network access
- Check database is running

### Migration Errors
- Check Prisma schema syntax
- Verify database permissions
- Try: `npx prisma db push`

---

**Database setup complete! 🎉**

