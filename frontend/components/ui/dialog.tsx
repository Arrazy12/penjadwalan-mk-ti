"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface DialogProps extends React.HTMLAttributes<HTMLDivElement> {
  open: boolean
  onOpenChange: (open: boolean) => void
  children: React.ReactNode
}

export function Dialog({ open, onOpenChange, children, ...props }: DialogProps) {
  if (!open) return null
  return (
    <div
      className={cn("fixed inset-0 z-50 flex items-center justify-center", props.className)}
      onClick={(e) => {
        if (e.target === e.currentTarget) onOpenChange(false)
      }}
    >
      <div className="fixed inset-0 bg-black/40 backdrop-blur-sm" onClick={(e) => e.stopPropagation()} />
      <div className="relative bg-background p-6 rounded-xl shadow-xl border w-full max-w-lg">
        {children}
      </div>
    </div>
  )
}
