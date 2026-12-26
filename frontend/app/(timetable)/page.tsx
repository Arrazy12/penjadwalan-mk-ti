"use client"

import { useEffect, useState } from "react"
import { useRouter } from "next/navigation"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { listJadwal, jadwalMatrix } from "@/lib/api"
import { Badge } from "@/components/ui/badge"

const HARI = ["SENIN", "SELASA", "RABU", "KAMIS", "JUMAT"]

export default function TimetablePage() {
  const router = useRouter()
  const [filter, setFilter] = useState({ semester: "", ruang: "", dosen: "" })
  const [jadwal, setJadwal] = useState<any[]>([])
  const [matrix, setMatrix] = useState<{ hari: string[]; matrix: any } | null>(null)

  const load = async () => {
    const [j, m] = await Promise.all([
      listJadwal(filter),
      jadwalMatrix(filter.semester || undefined),
    ])
    setJadwal(j.data)
    setMatrix(m.data)
  }

  useEffect(() => { load() }, [filter.semester, filter.ruang, filter.dosen])

  return (
    <div className="container mx-auto py-6">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold">Timetable</h1>
          <p className="text-sm text-muted-foreground">Matriks jadwal perkuliahan (Hari vs Sesi)</p>
        </div>
        <div className="flex gap-2">
          <Button onClick={() => router.push("/override")}>Penyesuaian Manual</Button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-4 mb-6">
        <div className="col-span-3">
          <div className="flex gap-2">
            <Input value={filter.semester} onChange={(e) => setFilter({ ...filter, semester: e.target.value })} placeholder="Filter Semester" className="w-48" />
            <Input value={filter.ruang} onChange={(e) => setFilter({ ...filter, ruang: e.target.value })} placeholder="Filter Ruang" className="w-48" />
            <Input value={filter.dosen} onChange={(e) => setFilter({ ...filter, dosen: e.target.value })} placeholder="Filter Dosen" className="w-48" />
          </div>
        </div>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Matriks Jadwal</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full text-sm border-collapse">
              <thead>
                <tr className="bg-muted text-left">
                  <th className="p-3 border-b font-medium w-20">Hari / Sesi</th>
                  {["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"].map((s) => (
                    <th key={s} className="p-3 border-b font-medium text-center w-24">{s}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {HARI.map((hari) => (
                  <tr key={hari} className="border-b">
                    <td className="p-3 border-r font-medium bg-secondary">{hari}</td>
                    {["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"].map((sesi) => (
                      <td key={sesi} className="p-1 border-r border-b h-24 text-center relative">
                        {matrix && matrix.matrix[hari] && matrix.matrix[hari][sesi] ? (
                          <div className="bg-primary/10 border border-primary/30 rounded p-1 text-xs cursor-pointer hover:bg-primary/20 transition" title={`${matrix.matrix[hari][sesi].mk} (${matrix.matrix[hari][sesi].dosen})`}>
                            <div className="font-semibold truncate">{matrix.matrix[hari][sesi].mk_kode}</div>
                            <div className="text-[10px] text-muted-foreground truncate">{matrix.matrix[hari][sesi].dosen}</div>
                            <div className="text-[10px] text-primary">{matrix.matrix[hari][sesi].ruang}</div>
                          </div>
                        ) : null}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>

      <div className="mt-6">
        <Card>
          <CardHeader>
            <CardTitle>Daftar Jadwal</CardTitle>
          </CardHeader>
          <CardContent>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>MK</TableHead>
                  <TableHead>Kode</TableHead>
                  <TableHead>Dosen</TableHead>
                  <TableHead>Ruang</TableHead>
                  <TableHead>Hari</TableHead>
                  <TableHead>Sesi</TableHead>
                  <TableHead>Durasi</TableHead>
                  <TableHead>Semester</TableHead>
                  <TableHead>Kelas</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {jadwal.map((j) => (
                  <TableRow key={j.id}>
                    <TableCell>{j.mk_nama}</TableCell>
                    <TableCell>{j.mk_kode}</TableCell>
                    <TableCell>{j.dosen_nama}</TableCell>
                    <TableCell>{j.ruang_nama}</TableCell>
                    <TableCell>{j.hari}</TableCell>
                    <TableCell>{j.sesi_mulai}</TableCell>
                    <TableCell>{j.durasi_sesi}</TableCell>
                    <TableCell>{j.semester}</TableCell>
                    <TableCell>{j.kelas}</TableCell>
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
