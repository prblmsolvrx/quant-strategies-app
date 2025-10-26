'use client'

import Link from 'next/link'
import { TrendingUp, Menu, X, Bell, User } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { useState } from 'react'
import { useSession } from 'next-auth/react'

export function Navbar() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)
  const { data: session } = useSession()
  const isAuthenticated = !!session
  const user = session?.user

  return (
    <nav className="border-b border-zinc-800 bg-zinc-950/95 backdrop-blur-lg sticky top-0 z-50">
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          <Link href="/" className="flex items-center space-x-2 group">
            <div className="relative">
              <TrendingUp className="h-8 w-8 text-blue-500 group-hover:text-blue-400 transition-colors" />
              <div className="absolute top-0 right-0 h-2 w-2 bg-green-500 rounded-full animate-pulse" />
            </div>
            <span className="text-xl font-bold gradient-text">Quant Strategies</span>
          </Link>
          
          {/* Desktop Navigation */}
          <div className="hidden md:flex items-center space-x-6">
            <Link href="/strategies" className="text-sm text-gray-400 hover:text-white transition-colors relative group">
              Strategies
              <span className="absolute -bottom-1 left-0 w-0 h-0.5 bg-blue-500 group-hover:w-full transition-all" />
            </Link>
            <Link href="/backtesting" className="text-sm text-gray-400 hover:text-white transition-colors relative group">
              Backtesting
              <span className="absolute -bottom-1 left-0 w-0 h-0.5 bg-blue-500 group-hover:w-full transition-all" />
            </Link>
            <Link href="/live" className="text-sm text-gray-400 hover:text-white transition-colors relative group">
              <div className="flex items-center gap-1">
                Live Trading
                <Badge className="bg-green-500 text-white text-xs">●</Badge>
              </div>
              <span className="absolute -bottom-1 left-0 w-0 h-0.5 bg-blue-500 group-hover:w-full transition-all" />
            </Link>
            <Link href="/analytics" className="text-sm text-gray-400 hover:text-white transition-colors relative group">
              Analytics
              <span className="absolute -bottom-1 left-0 w-0 h-0.5 bg-blue-500 group-hover:w-full transition-all" />
            </Link>
          </div>
          
          {/* Actions */}
          <div className="hidden md:flex items-center space-x-3">
            {isAuthenticated ? (
              <>
                <Button variant="ghost" size="sm" className="relative">
                  <Bell className="h-4 w-4" />
                  <div className="absolute top-1 right-1 h-2 w-2 bg-red-500 rounded-full" />
                </Button>
                <Button variant="ghost" size="sm" className="flex items-center gap-2">
                  <User className="h-4 w-4" />
                  <span className="text-xs">{user?.name?.split(' ')[0] || 'User'}</span>
                </Button>
              </>
            ) : (
              <>
                <Button variant="ghost" size="sm" onClick={() => window.location.href = '/auth/signin'}>
                  Sign In
                </Button>
                <Button size="sm" onClick={() => window.location.href = '/auth/signin'}>
                  Get Started
                </Button>
              </>
            )}
          </div>

          {/* Mobile Menu Button */}
          <button
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className="md:hidden text-gray-400 hover:text-white"
          >
            {mobileMenuOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
          </button>
        </div>

        {/* Mobile Menu */}
        {mobileMenuOpen && (
          <div className="md:hidden py-4 space-y-2 border-t border-zinc-800">
            <Link href="/strategies" className="block py-2 text-gray-400 hover:text-white">
              Strategies
            </Link>
            <Link href="/backtesting" className="block py-2 text-gray-400 hover:text-white">
              Backtesting
            </Link>
            <Link href="/live" className="block py-2 text-gray-400 hover:text-white">
              Live Trading
            </Link>
            <Link href="/analytics" className="block py-2 text-gray-400 hover:text-white">
              Analytics
            </Link>
          </div>
        )}
      </div>
    </nav>
  )
}

