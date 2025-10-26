# Quant Strategies - Frontend

Modern Next.js frontend for the Ultimate Algorithmic Trading Platform.

## Features

- 🎨 Beautiful, modern UI with dark mode
- 📊 Interactive charts and visualizations  
- 📱 Fully responsive design
- ⚡ Optimized performance with Next.js 14
- 🔄 Real-time updates with React Query
- 🎯 Strategy browser and management
- 📈 Advanced analytics dashboard

## Getting Started

```bash
# Install dependencies
npm install

# Run development server
npm run dev

# Build for production
npm run build

# Start production server
npm start
```

Open [http://localhost:3000](http://localhost:3000) to view the app.

## Project Structure

```
app/
├── app/                # Next.js app directory
│   ├── layout.tsx     # Root layout
│   ├── page.tsx       # Home page
│   └── globals.css    # Global styles
├── components/         # React components
│   ├── ui/            # shadcn/ui components
│   ├── navbar.tsx     # Navigation
│   ├── dashboard/      # Dashboard components
│   └── strategy-grid.tsx
├── lib/               # Utilities
│   └── utils.ts       # Helper functions
└── public/            # Static assets
```

## Tech Stack

- **Next.js 14** - React framework
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling
- **shadcn/ui** - UI components
- **React Query** - Data fetching
- **Recharts** - Charting
- **Lucide React** - Icons

## Deploy to Vercel

```bash
vercel
```

Or connect your GitHub repository to Vercel for automatic deployments.

