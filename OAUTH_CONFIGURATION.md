# 🔐 OAuth Configuration Guide

Configure authentication providers for your app.

---

## Google OAuth Setup

### Step 1: Create OAuth Credentials

1. Go to: https://console.cloud.google.com
2. Select or create a project
3. Go to "APIs & Services" → "Credentials"
4. Click "Create Credentials" → "OAuth client ID"
5. Choose "Web application"
6. Name: "Quant Strategies App"
7. Authorized redirect URIs:
   ```
   http://localhost:3000/api/auth/callback/google
   https://your-project.vercel.app/api/auth/callback/google
   ```
8. Click "Create"
9. Copy "Client ID" and "Client Secret"

### Step 2: Add to Vercel

Go to Vercel Dashboard → Settings → Environment Variables:

```env
GOOGLE_CLIENT_ID=your-client-id-here
GOOGLE_CLIENT_SECRET=your-client-secret-here
```

---

## GitHub OAuth Setup

### Step 1: Create OAuth App

1. Go to: https://github.com/settings/developers
2. Click "New OAuth App"
3. Application name: "Quant Strategies"
4. Homepage URL: `https://your-project.vercel.app`
5. Authorization callback URL:
   ```
   https://your-project.vercel.app/api/auth/callback/github
   ```
6. Click "Register application"
7. Copy "Client ID" and generate "Client Secret"

### Step 2: Add to Vercel

Go to Vercel Dashboard → Settings → Environment Variables:

```env
GITHUB_CLIENT_ID=your-client-id-here
GITHUB_CLIENT_SECRET=your-client-secret-here
```

---

## Credentials Provider Setup

For email/password login:

1. Update `app/app/api/auth/[...nextauth]/route.ts`
2. Add your user database logic
3. Implement password hashing (bcrypt)
4. Add user validation

---

## Testing Authentication

### Local Testing

```bash
cd app
npm run dev
# Visit http://localhost:3000/auth/signin
```

### Production Testing

1. Visit: `https://your-project.vercel.app/auth/signin`
2. Click "Continue with Google"
3. Complete OAuth flow
4. Verify redirect back to app
5. Check session created

---

## ✅ Checklist

### Google OAuth
- [ ] OAuth credentials created
- [ ] Redirect URIs configured
- [ ] Credentials added to Vercel
- [ ] Tested on production

### GitHub OAuth
- [ ] OAuth app created
- [ ] Callback URL configured
- [ ] Credentials added to Vercel
- [ ] Tested on production

### General
- [ ] All environment variables set
- [ ] App redeployed after adding vars
- [ ] Authentication flow works
- [ ] User sessions persist

---

## 🔒 Security Notes

- Never commit credentials to Git
- Use environment variables
- Enable HTTPS in production
- Implement rate limiting
- Add CSRF protection

---

**OAuth configuration complete! 🎉**

