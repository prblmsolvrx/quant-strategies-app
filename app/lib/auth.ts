'use client'

import { useSession as useNextAuthSession } from 'next-auth/react'

export interface User {
  id: string
  email: string
  name?: string
  image?: string
}

export function useAuth() {
  const { data: session, status } = useNextAuthSession()

  return {
    user: session?.user as User | undefined,
    isLoading: status === 'loading',
    isAuthenticated: status === 'authenticated',
    isUnauthenticated: status === 'unauthenticated',
  }
}

