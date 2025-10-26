import { withAuth } from 'next-auth/middleware'

export default withAuth({
  callbacks: {
    authorized: ({ token, req }) => {
      // Only require auth for protected routes
      if (req.nextUrl.pathname.startsWith('/protected')) {
        return !!token
      }
      return true
    },
  },
})

export const config = {
  matcher: [
    '/protected/:path*',
    '/api/protected/:path*',
  ],
}

