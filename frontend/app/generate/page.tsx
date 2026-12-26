"use client"

import { useState, useEffect, useRef } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { generateJadwal, getJobStatus, getJobResult } from "@/lib/api"
import { Play, RefreshCw, ChartColumn } from "lucide-react"
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts"

export default function GeneratePage() {
  const [running, setRunning] = useState(false)
  const [jobId, setJobId] = useState<string | null>(null)
  const [status, setStatus] = useState<{ status: string; progress: number; fitness?: number; message?: string }>({ status: "idle", progress: 0 })
  const [history, setHistory] = useState<{ gen: number; fitness: number }[]>([])
  const [result, setResult] = useState<any>(null)
  const [penalty, setPenalty] = useState(0)
  const [semester, setSemester] = useState("")
  const [tahunAjaran, setTahunAjaran] = useState("2026/2027")

  const intervalRef = useRef<NodeJS.Timeout | null>(null)

  const start = async () => {
    setPenalty(0)
    setHistory([])
    setResult(null)
    setRunning(true)
    try {
      const { data } = await generateJadwal({ semester: semester || undefined, tahun_ajar: tahunAjaran })
      setJobId(data.job_id)
      if (data.result) {
        // Direct mode (Vercel): the response already contains the result.
        setResult(data.result)
        setHistory(data.result.history ?? [])
        setStatus({ status: "SUCCESS", progress: 100, message: data.message })
        setRunning(false)
      } else {
        poll(data.job_id)
      }
    } catch (e: any) {
      setRunning(false)
      alert(e.response?.data?.detail || "Gagal memulai generate")
    }
  }

  const poll = (id: string) => {
    const iv = setInterval(async () => {
      try {
        const { data } = await getJobStatus(id)
        setStatus(data)
        if (data.fitness != null) setPenalty(data.fitness)
        if (data.status === "SUCCESS" || data.status === "FAILURE") {
          clearInterval(iv)
          setRunning(false)
          if (data.status === "SUCCESS") {
            const r = await getJobResult(id)
            setResult(r.data)
            setHistory(r.data.history ?? [])
          }
        }
      } catch { /* ignore polling errors */ }
    }, 1500)
    intervalRef.current = iv
  }

  useEffect(() => {
    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current)
    }
  }, [])

  return (
    <div className="container mx-auto py-6 max-w-4xl">
      <h1 className="text-2xl font-bold mb-6">Generate Jadwal</h1>
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <Card>
            <CardHeader>
              <div className="flex items-center justify-between">
                <CardTitle>Eksekusi Algoritma Genetika</CardTitle>
                <div className="flex gap-2">
                  <Button onClick={start} disabled={running}>
                    {running ? "Sedang Berjalan..." : <><Play className="mr-2 w-4 h-4" />Mulai Generasi</>}
                  </Button>
                  <Button variant="outline" size="sm" onClick={() => location.reload()}>
                    <RefreshCw className="mr-2 w-4 h-4" />Reset
                  </Button>
                </div>
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <div className="flex justify-between text-sm">
                  <span>Semester</span>
                  <Input value={semester} onChange={(e) => setSemester(e.target.value)} placeholder="Contoh: II" className="w-24" />
                </div>
                <div className="flex justify-between text-sm">
                  <span>Tahun Ajaran</span>
                  <Input value={tahunAjaran} onChange={(e) => setTahunAjaran(e.target.value)} className="w-32" />
                </div>
              </div>
              <div className="w-full bg-secondary rounded-full h-2.5 overflow-hidden">
                <div className="h-full bg-primary transition-all duration-500" style={{ width: `${status.progress}%` }}></div>
              </div>
              <p className="text-sm text-muted-foreground">{status.message || "Siap"} ({status.progress}%)</p>
              {running && (
                <p className="text-xs text-muted-foreground">Proses berjalan di belakang layar. Halaman dapat ditutup dan dibuka kembali.</p>
              )}
              {jobId && <p className="text-xs text-muted-foreground">Job ID: {jobId}</p>}
            </CardContent>
          </Card>

          {result && (
            <Card>
              <CardHeader>
                <CardTitle>Hasil Generate</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-3 gap-4 text-sm">
                  <div className="p-3 rounded border bg-secondary">
                    <div className="text-xs text-muted-foreground">Fitness</div>
                    <div className="font-bold">{result.best_fitness?.toFixed(4) || "-"}</div>
                  </div>
                  <div className="p-3 rounded border bg-secondary">
                    <div className="text-xs text-muted-foreground">Total Penalti</div>
                    <div className="font-bold">{result.total_penalti}</div>
                  </div>
                  <div className="p-3 rounded border bg-secondary">
                    <div className="text-xs text-muted-foreground">Hard Violations</div>
                    <div className={`font-bold ${result.hard_violations === 0 ? "text-green-600" : "text-destructive"}`}>{result.hard_violations}</div>
                  </div>
                </div>
                <div className="flex justify-between text-xs text-muted-foreground">
                  <span>Generasi: {result.generations}</span>
                  <span>Waktu: {result.elapsed_seconds} detik</span>
                </div>
              </CardContent>
            </Card>
          )}
        </div>

        <div className="lg:col-span-1">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2"><ChartColumn className="w-4 h-4" /> Konvergensi Fitness</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={history}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="gen" label="Generasi" />
                    <YAxis label="Fitness" />
                    <Tooltip />
                    <Line type="monotone" dataKey="fitness" stroke="#3b82f6" />
                  </LineChart>
                </ResponsiveContainer>
              </div>
              <p className="text-xs text-muted-foreground mt-2">
                Target fitness = 1.0 (jadwal sempurna, tanpa pelanggaran).
              </p>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}
