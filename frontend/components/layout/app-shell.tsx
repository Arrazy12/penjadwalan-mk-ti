"use client"

import { useEffect, useState } from "react"
import { usePathname, useRouter } from "next/navigation"
import { Sidebar } from "@/components/layout/sidebar"
import { me, type User } from "@/lib/api"

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname()
  const router = useRouter()
  const isLogin = pathname === "/login"
  const [user, setUser] = useState<User | null>(null)

  useEffect(() => {
    if (isLogin) {
      setUser(null)
      return
    }
    me()
      .then(setUser)
      .catch(() => {
        localStorage.removeItem("token")
        router.replace("/login")
      })
  }, [isLogin, pathname, router])

  if (isLogin) return <>{children}</>
  if (!user) return <p className="p-6 text-sm text-muted-foreground">Memuat...</p>

  return (
    <div className="min-h-screen">
      <Sidebar user={user} />
      <main className="ml-64 px-4">{children}</main>
    </div>
  )
}
