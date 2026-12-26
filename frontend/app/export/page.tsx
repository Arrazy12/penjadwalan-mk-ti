"use client"

import { useState } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { exportExcel, exportPdf } from "@/lib/api"
import { FileDown as FilePdf, FileText } from "lucide-react"

export default function ExportPage() {
  const [semester, setSemester] = useState("")
  const [loading, setLoading] = useState(false)

  const download = async (format: "excel" | "pdf") => {
    setLoading(true)
    try {
      const res = format === "excel" ? await exportExcel(semester || undefined) : await exportPdf(semester || undefined)
      const url = window.URL.createObjectURL(new Blob([res.data]))
      const a = document.createElement("a")
      a.href = url
      a.download = `jadwal_mk.${format === "excel" ? "xlsx" : "pdf"}`
      a.click()
      window.URL.revokeObjectURL(url)
    } catch {
      alert("Gagal mengekspor")
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="container mx-auto py-6 max-w-2xl">
      <h1 className="text-2xl font-bold mb-6">Ekspor Jadwal</h1>
      <Card>
        <CardHeader>
          <CardTitle>Unduh Jadwal</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <label className="text-sm font-medium">Filter Semester (opsional)</label>
            <Input value={semester} onChange={(e) => setSemester(e.target.value)} placeholder="Contoh: II" />
          </div>
          <div className="flex gap-3">
            <Button onClick={() => download("excel")} disabled={loading} className="w-full">
              <FileText className="mr-2 w-4 h-4" />Ekspor Excel (.xlsx)
            </Button>
            <Button variant="outline" onClick={() => download("pdf")} disabled={loading} className="w-full">
              <FilePdf className="mr-2 w-4 h-4" />Ekspor PDF
            </Button>
          </div>
          <p className="text-xs text-muted-foreground">File akan diunduh sesuai susunan jadwal terbaru di sistem.</p>
        </CardContent>
      </Card>
    </div>
  )
}
