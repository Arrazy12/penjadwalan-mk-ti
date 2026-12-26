"use client"

import { useState } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Button } from "@/components/ui/button"
import { Label } from "@/components/ui/label"
import { getAGConfig, setAGConfig } from "@/lib/api"
import { Play, Save, RefreshCw } from "lucide-react"

export default function AGConfigPage() {
  const [cfg, setCfg] = useState<{ pop_size: number; pc: number; pm: number; max_gen: number; target_fitness: number }>({
    pop_size: 100, pc: 0.8, pm: 0.05, max_gen: 1000, target_fitness: 1.0,
  })
  const [saving, setSaving] = useState(false)
  const [msg, setMsg] = useState("")

  const load = async () => {
    try {
      const { data } = await getAGConfig()
      setCfg({ pop_size: data.pop_size, pc: data.pc, pm: data.pm, max_gen: data.max_gen, target_fitness: data.target_fitness })
    } catch { setMsg("Gagal memuat konfigurasi") }
  }

  const save = async (e: React.FormEvent) => {
    e.preventDefault()
    setSaving(true)
    try {
      await setAGConfig(cfg)
      setMsg("Konfigurasi berhasil disimpan")
    } catch { setMsg("Gagal menyimpan konfigurasi") } finally { setSaving(false) }
  }

  return (
    <div className="container mx-auto py-6 max-w-2xl">
      <h1 className="text-2xl font-bold mb-6">Konfigurasi Algoritma Genetika</h1>
      <Card>
        <CardHeader>
          <CardTitle>Parameter AG</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={save} className="space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label>Ukuran Populasi</Label>
                <Input type="number" value={cfg.pop_size} onChange={(e) => setCfg({ ...cfg, pop_size: Number(e.target.value) || 50 })} min="50" max="200" />
              </div>
              <div className="space-y-2">
                <Label>Probabilitas Crossover (Pc)</Label>
                <Input type="number" value={cfg.pc} onChange={(e) => setCfg({ ...cfg, pc: Number(e.target.value) || 0.8 })} step="0.05" min="0" max="1" />
              </div>
              <div className="space-y-2">
                <Label>Probabilitas Mutasi (Pm)</Label>
                <Input type="number" value={cfg.pm} onChange={(e) => setCfg({ ...cfg, pm: Number(e.target.value) || 0.05 })} step="0.01" min="0" max="1" />
              </div>
              <div className="space-y-2">
                <Label>Maksimum Generasi</Label>
                <Input type="number" value={cfg.max_gen} onChange={(e) => setCfg({ ...cfg, max_gen: Number(e.target.value) || 1000 })} min="200" max="3000" />
              </div>
              <div className="space-y-2">
                <Label>Target Fitness</Label>
                <Input type="number" value={cfg.target_fitness} onChange={(e) => setCfg({ ...cfg, target_fitness: Number(e.target.value) || 1 })} step="0.01" min="0.95" max="1" />
              </div>
            </div>
            {msg && <p className="text-sm text-primary">{msg}</p>}
            <Button type="submit" disabled={saving}>
              {saving ? "Menyimpan..." : <><Save className="mr-2 w-4 h-4" />Simpan</>}
            </Button>
            <Button type="button" onClick={load} variant="outline" size="sm">
              <RefreshCw className="mr-2 w-4 h-4" />Muat Ulang
            </Button>
          </form>
        </CardContent>
      </Card>
      <div className="mt-6 text-sm text-muted-foreground">
        Parameter akan digunakan saat generate jadwal. Target fitness 1.0 berarti jadwal tanpa pelanggaran hard constraint.
      </div>
    </div>
  )
}
