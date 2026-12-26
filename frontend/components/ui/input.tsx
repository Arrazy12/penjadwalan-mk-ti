"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {}

const Input = React.forwardRef<HTMLInputElement, InputProps>(
  ({ className, type, ...props }, ref) => {
    return (
      <input
        type={type}
        className={cn(
          "flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-1 file:border-0 file:py-0 file:btn file:text-sm file:font-medium file:bg-transparent file:text-sm place-self-center text-sm file:(mr-4 h-6 w-8 rounded bg-transparent text-sm font-medium disabled:cursor-not-allowed disabled:opacity-50)",
          className
        )}
        ref={ref}
        {...props}
      />
    )
  }
)
Input.displayName = "Input"

export { Input }
