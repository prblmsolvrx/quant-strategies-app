#!/bin/bash

# Quick Deploy Script for Quant Strategies Platform
# Run this from the app directory

echo "🚀 Deploying Quant Strategies Platform to Vercel..."
echo ""

# Check if vercel is installed
if ! command -v vercel &> /dev/null; then
    echo "⚠️  Vercel CLI not found. Installing..."
    npm install -g vercel
fi

# Check if logged in
if ! vercel whoami &> /dev/null; then
    echo "🔐 Please login to Vercel..."
    vercel login
fi

echo "📦 Deploying to Vercel..."
vercel

echo ""
echo "✅ Preview deployment complete!"
echo ""
echo "🚀 Deploying to production..."
vercel --prod

echo ""
echo "🎉 Your app is now live!"
echo ""
echo "Next steps:"
echo "1. Add environment variables in Vercel dashboard"
echo "2. Setup database connection"
echo "3. Configure OAuth providers (optional)"
echo ""
echo "See DEPLOY_INSTRUCTIONS.md for details"

