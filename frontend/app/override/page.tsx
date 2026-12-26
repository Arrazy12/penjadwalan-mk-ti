"use client"

import { useEffect, useState } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { overrideJadwal, listJadwal, listRuang } from "@/lib/api"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { ArrowLeft, RotateCcw } from "lucide-react"
import Link from "next/link"

export default function OverridePage() {
  const [jadwal, setJadwal] = useState<any[]>([])
  const [ruangs, setRuangs] = useState<any[]>([])
  const [selected, setSelected] = useState<number | null>(null)
  const [msg, setMsg] = useState("")
  const [form, setForm] = useState({ id_ruang: "", hari: "", sesi: "" })

  const load = async () => {
    const [j, r] = await Promise.all([listJadwal(), listRuang()])
    setJadwal(j.data)
    setRuangs(r.data)
  }

  useEffect(() => { load().catch(() => setMsg("Gagal memuat data")) }, [])

  const apply = async (id: number, id_ruang: number, hari: string, sesi: string) => {
    try {
      await overrideJadwal(id, id_ruang, hari, sesi)
      setMsg("Override berhasil disimpan")
      load()
    } catch (e: any) {
      setMsg(e.response?.data?.detail || "Override gagal: bentrokan terdeteksi")
    }
  }

  return (
    <div className="container mx-auto py-6 max-w-5xl">
      <div className="flex items-center gap-2 mb-6">
        <Link href="/timetable"><Button variant="outline" size="sm"><ArrowLeft className="w-4 h-4 mr-2" />Kembali ke Timetable</Button></Link>
        <Button onClick={load}><RotateCcw className="w-4 h-4 mr-2" />Muat Ulang</Button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="lg:col-span-1">
          <Card>
            <CardHeader><CardTitle>Pilih Jadwal</CardTitle></CardHeader>
            <CardContent className="max-h-[60vh] overflow-y-auto space-y-2">
              {jadwal.map((j) => (
                <button
                  key={j.id}
                  onClick={() => setSelected(selected === j.id ? null : j.id)}
                  className={`w-full text-left p-3 rounded border transition ${selected === j.id ? "bg-primary text-primary-foreground" : "bg-background text-foreground hover:bg-accent"}`}
                >
                  <div className="font-semibold">{j.mk_nama}</div>
                  <div className="text-xs text-muted-foreground">{j.dosen_nama} • {j.hari} {j.sesi_mulai} • {j.ruang_nama} • Kelas {j.kelas}</div>
                </button>
              ))}
            </CardContent>
          </Card>
        </div>

        <div className="lg:col-span-1">
          {selected ? (
            <Card>
              <CardHeader><CardTitle>Posisi Baru</CardTitle></CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-3">
                  <div className="space-y-1">
                    <Label>Ruang</Label>
                    <select
                      className="h-10 w-full rounded-md border border-input bg-background px-3 text-sm"
                      value={form.id_ruang}
                      onChange={(e) => setForm({ ...form, id_ruang: e.target.value })}
                    >
                      <option value="">Pilih ruang</option>
                      {ruangs.map((r) => <option key={r.id} value={r.id}>{r.nama_ruang}</option>)}
                    </select>
                  </div>
                  <div className="space-y-1">
                    <Label>Hari</Label>
                    <select
                      className="h-10 w-full rounded-md border border-input bg-background px-3 text-sm"
                      value={form.hari}
                      onChange={(e) => setForm({ ...form, hari: e.target.value })}
                    >
                      <option value="">Pilih hari</option>
                      {["SENIN", "SELASA", "RABU", "KAMIS", "JUMAT"].map((h) => <option key={h} value={h}>{h}</option>)}
                    </select>
                  </div>
                  <div className="space-y-1">
                    <Label>Sesi mulai</Label>
                    <select
                      className="h-10 w-full rounded-md border border-input bg-background px-3 text-sm"
                      value={form.sesi}
                      onChange={(e) => setForm({ ...form, sesi: e.target.value })}
                    >
                      <option value="">Pilih sesi mulai</option>
                      {["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"].map((x) => <option key={x} value={x}>{x}</option>)}
                    </select>
                  </div>
                </div>
                <div className="pt-4 flex gap-2">
                  <Button onClick={() => setSelected(null)} variant="outline">Batal</Button>
                  <Button
                    disabled={!form.id_ruang || !form.hari || !form.sesi}
                    onClick={() => apply(selected, Number(form.id_ruang), form.hari, form.sesi)}
                  >
                    Simpan Perubahan
                  </Button>
                </div>
                {msg && <p className={`text-sm ${msg.includes("berhasil") ? "text-green-600" : "text-destructive"}`}>{msg}</p>}
              </CardContent>
            </Card>
          ) : (
            <Card>
              <CardContent className="text-center py-10 text-muted-foreground">Pilih kartu jadwal di sebelah kiri untuk menyesuaikan.</CardContent>
            </Card>
          )}
        </div>
      </div>

      <div className="mt-6">
        <Card>
          <CardHeader><CardTitle>Semua Jadwal</CardTitle></CardHeader>
          <CardContent>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>MK</TableHead>
                  <TableHead>Dosen</TableHead>
                  <TableHead>Ruang</TableHead>
                  <TableHead>Hari</TableHead>
                  <TableHead>Sesi</TableHead>
                  <TableHead>Semester</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {jadwal.map((j) => (
                  <TableRow key={j.id}>
                    <TableCell>{j.mk_nama}</TableCell>
                    <TableCell>{j.dosen_nama}</TableCell>
                    <TableCell>{j.ruang_nama}</TableCell>
                    <TableCell>{j.hari}</TableCell>
                    <TableCell>{j.sesi_mulai}</TableCell>
                    <TableCell>{j.semester}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
