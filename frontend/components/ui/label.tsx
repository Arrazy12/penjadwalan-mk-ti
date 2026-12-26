"use client"

import * as React from "react"
import { cn } from "@/lib/utils"
import * as LabelPrimitive from "@radix-ui/react-label"

const Label = LabelPrimitive.Root

interface LabelProps
  extends React.ComponentPropsWithoutRef<typeof LabelPrimitive.Root> {}

export { Label }
export type { LabelProps }
