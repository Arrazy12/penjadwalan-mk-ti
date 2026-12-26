"use client"

import * as React from "react"
import Link from "next/link"
import { usePathname } from "next/navigation"
import { cn } from "@/lib/utils"
import {
  LayoutDashboard,
  FileText,
  Users,
  Settings,
  ChartColumn,
  LogOut,
  User,
  RefreshCw,
} from "lucide-react"

const navItems = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/master-data", label: "Master Data", icon: FileText },
  { href: "/ag-config", label: "Konfigurasi AG", icon: Settings },
  { href: "/generate", label: "Generate Jadwal", icon: ChartColumn },
  { href: "/timetable", label: "Timetable", icon: RefreshCw },
  { href: "/export", label: "Ekspor", icon: DownloadIcon },
]

function DownloadIcon({ className }: any) {
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      width="24"
      height="24"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      className={className}
    >
      <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
      <polyline points="7 10 12 15 17 10" />
      <line x1="12" x2="12" y1="15" y2="3" />
    </svg>
  )
}

export interface SidebarProps {
  user: { username: string; role: string }
}

export function Sidebar({ user }: SidebarProps) {
  const pathname = usePathname()
  const isAdmin = user.role === "admin"
  return (
    <aside className="fixed inset-y-0 left-0 z-50 w-64 bg-background border-r border-border flex flex-col">
      <div className="p-6 border-b border-border">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 rounded bg-primary flex items-center justify-center text-primary-foreground text-xs font-bold">
            JM
          </div>
          <span className="font-semibold text-sm">Jadwal MK</span>
        </div>
      </div>
      <nav className="flex-1 px-3 space-y-1">
        {navItems.map((item) => {
          const hidden = item.label === "Generate Jadwal" || item.label === "Konfigurasi AG" ? !isAdmin : false
          if (hidden) return null
          const active = pathname === item.href
          const Icon = item.icon
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium transition-colors",
                active
                  ? "bg-primary text-primary-foreground"
                  : "text-muted-foreground hover:bg-accent hover:text-accent-foreground"
              )}
            >
              <Icon className={cn("w-5 h-5", active ? "text-primary-foreground" : "text-muted-foreground")} />
              {item.label}
            </Link>
          )
        })}
      </nav>
      <div className="p-4 border-t border-border">
        <button
          type="button"
          onClick={() => {
            localStorage.removeItem("token")
            window.location.href = "/login"
          }}
          className="flex w-full items-center gap-3 rounded-md px-3 py-2 text-sm text-destructive hover:bg-destructive/10"
        >
          <LogOut className="w-5 h-5" />
          Keluar
        </button>
        <div className="mt-2 text-xs text-muted-foreground px-3">
          {user.username} <br />
          <span className="capitalize">{user.role}</span>
        </div>
      </div>
    </aside>
  )
}

export interface NavbarProps {
  onMenu: () => void
}

export function Navbar({ onMenu }: NavbarProps) {
  return (
    <header className="sticky top-0 z-40 flex h-16 items-center gap-2 border-b border-border bg-background/95 backdrop-blur px-4">
      <button className="mr-4 rounded-lg p-2 text-muted-foreground hover:bg-accent" onClick={onMenu}>
        <span className="sr-only">Buka menu</span>
        <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><line x1="3" x2="21" y1="12" y2="12"/><line x1="3" x2="21" y1="6" y2="6"/><line x1="3" x2="21" y1="18" y2="18"/></svg>
      </button>
      <span className="text-sm font-semibold">Sistem Penjadwalan MK</span>
      <div className="ml-auto flex items-center gap-2">
        <User className="w-5 h-5 text-muted-foreground" />
        <span className="text-xs text-muted-foreground hidden sm:block">Profil</span>
      </div>
    </header>
  )
}
