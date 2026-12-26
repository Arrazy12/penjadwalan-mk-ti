"use client"

import * as React from "react"
import { cn } from "@/lib/utils"

export interface TableProps extends React.HTMLAttributes<HTMLTableElement> {
  className?: string
}

export function Table({ className, ...props }: TableProps) {
  return (
    <table className={cn("w-full text-sm caption-medium", className)} {...props} />
  )
}

export interface TableHeaderProps extends React.HTMLAttributes<HTMLTableSectionElement> {
  className?: string
}
export function TableHeader({ className, ...props }: TableHeaderProps) {
  return (
    <thead className={cn("[&_tr]:border-b", className)} {...props} />
  )
}

export interface TableBodyProps extends React.HTMLAttributes<HTMLTableSectionElement> {
  className?: string
}
export function TableBody({ className, ...props }: TableBodyProps) {
  return (
    <tbody className={cn("[&_tr:last-child]:border-0", className)} {...props} />
  )
}

export interface TableFooterProps extends React.HTMLAttributes<HTMLTableSectionElement> {
  className?: string
}
export function TableFooter({ className, ...props }: TableFooterProps) {
  return (
    <tfoot className={cn("[&_tr]:border-b bg-muted font-medium", className)} {...props} />
  )
}

export interface TableRowProps extends React.HTMLAttributes<HTMLTableRowElement> {
  className?: string
}
export function TableRow({ className, ...props }: TableRowProps) {
  return (
    <tr className={cn("transition-colors hover:bg-accent/50 data-[state=selected]:bg-accent", className)} {...props} />
  )
}

export interface TableHeadProps extends React.HTMLAttributes<HTMLTableCellElement> {
  className?: string
}
export function TableHead({ className, ...props }: TableHeadProps) {
  return (
    <th
      className={cn(
        "text-left font-medium uppercase text-xs tracking-wider text-muted-foreground [&_th]:bg-muted",
        className
      )}
      {...props}
    />
  )
}

export interface TableCellProps extends React.HTMLAttributes<HTMLTableCellElement> {
  className?: string
}
export function TableCell({ className, ...props }: TableCellProps) {
  return (
    <td className={cn("p-3 align-middle [&_th]:bg-muted", className)} {...props} />
  )
}

export interface TableCaptionProps extends React.HTMLAttributes<HTMLTableCaptionElement> {
  className?: string
}
export function TableCaption({ className, ...props }: TableCaptionProps) {
  return (
    <caption className={cn("mt-4 text-sm text-muted-foreground", className)} {...props} />
  )
}
