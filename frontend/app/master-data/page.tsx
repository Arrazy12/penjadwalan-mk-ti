"use client"

import { useState, useEffect } from "react"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import {
  listDosen, createDosen, updateDosen, deleteDosen,
  listMK, createMK, updateMK, deleteMK,
  listRuang, createRuang, updateRuang, deleteRuang,
  listPengampun, createPengampun, updatePengampun, deletePengampun,
  importCSV,
  type Dosen, type MataKuliah, type Ruang, type PengampunMK,
} from "@/lib/api"
import { Plus, Trash2, Pen, Save, X } from "lucide-react"

type Tab = "dosen" | "mk" | "ruang" | "pengampun"

export default function MasterDataPage() {
  const [tab, setTab] = useState<Tab>("dosen")
  const [editing, setEditing] = useState<Record<string, boolean>>({})
  const [drafts, setDrafts] = useState<Record<string, any>>({})

  const [dosens, setDosens] = useState<Dosen[]>([])
  const [mks, setMks] = useState<MataKuliah[]>([])
  const [ruangs, setRuangs] = useState<Ruang[]>([])
  const [pengampuns, setPengampuns] = useState<PengampunMK[]>([])

  useEffect(() => { loadAll() }, [])

  const loadAll = async () => {
    const [d, m, r, p] = await Promise.all([
      listDosen(), listMK(), listRuang(), listPengampun(),
    ])
    setDosens(d.data)
    setMks(m.data)
    setRuangs(r.data)
    setPengampuns(p.data)
  }

  const tabs: { key: Tab; label: string }[] = [
    { key: "dosen", label: "Dosen" },
    { key: "mk", label: "Mata Kuliah" },
    { key: "ruang", label: "Ruang" },
    { key: "pengampun", label: "Pengampun MK" },
  ]

  return (
    <div className="container mx-auto py-6">
      <div className="flex items-center gap-4 mb-6">
        <h1 className="text-2xl font-bold">Master Data</h1>
        <div className="flex gap-2">
          {tabs.map((t) => (
            <Button
              key={t.key}
              variant={tab === t.key ? "default" : "outline"}
              size="sm"
              onClick={() => setTab(t.key)}
            >
              {t.label}
            </Button>
          ))}
        </div>
      </div>

      <ImportSection />

      {tab === "dosen" && <DosenSection />}
      {tab === "mk" && <MKSection />}
      {tab === "ruang" && <RuangSection />}
      {tab === "pengampun" && <PengampunSection />}
    </div>
  )
}

function DosenSection() {
  const [dosens, setDosens] = useState<Dosen[]>([])
  const [newItem, setNewItem] = useState<Dosen>({ id: 0, kode_dosen: "", nama_dosen: "", jabatan_fungsional: "", max_sks: 16, sks_3: 0, sks_2: 0, total_sks: 0 })

  useEffect(() => { listDosen().then((r) => setDosens(r.data)) }, [])

  const add = async () => {
    await createDosen(newItem)
    setNewItem({ id: 0, kode_dosen: "", nama_dosen: "", jabatan_fungsional: "", max_sks: 16, sks_3: 0, sks_2: 0, total_sks: 0 })
    listDosen().then((r) => setDosens(r.data))
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Data Dosen</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-2 items-end">
          <Input value={newItem.kode_dosen} onChange={(e) => setNewItem({ ...newItem, kode_dosen: e.target.value })} placeholder="Kode" />
          <Input value={newItem.nama_dosen} onChange={(e) => setNewItem({ ...newItem, nama_dosen: e.target.value })} placeholder="Nama Dosen" />
          <Input value={newItem.jabatan_fungsional ?? ""} onChange={(e) => setNewItem({ ...newItem, jabatan_fungsional: e.target.value })} placeholder="Jabatan" />
          <Button onClick={add}>+ Tambah</Button>
        </div>
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Kode</TableHead>
              <TableHead>Nama</TableHead>
              <TableHead>Jabatan</TableHead>
              <TableHead>Total SKS</TableHead>
              <TableHead>Aksi</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {dosens.map((d) => (
              <TableRow key={d.id}>
                <TableCell>{d.kode_dosen}</TableCell>
                <TableCell>{d.nama_dosen}</TableCell>
                <TableCell>{d.jabatan_fungsional || "-"}</TableCell>
                <TableCell>{d.total_sks}</TableCell>
                <TableCell>
                  <Button size="sm" variant="outline" onClick={() => deleteDosen(d.id).then(() => listDosen()).then((res) => setDosens(res.data)).catch(() => alert("Gagal menghapus: data masih dipakai"))}>
                    <Trash2 className="w-4 h-4" />
                  </Button>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </CardContent>
    </Card>
  )
}

function MKSection() {
  const [mks, setMks] = useState<MataKuliah[]>([])
  const [newItem, setNewItem] = useState<MataKuliah>({ id: 0, kode_mk: "", nama_mk: "", sks_teori: 0, sks_praktikum: 0, semester: "", is_praktikum: false })

  useEffect(() => { listMK().then((r) => setMks(r.data)) }, [])

  const add = async () => {
    await createMK(newItem)
    setNewItem({ id: 0, kode_mk: "", nama_mk: "", sks_teori: 0, sks_praktikum: 0, semester: "", is_praktikum: false })
    listMK().then((r) => setMks(r.data))
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Data Mata Kuliah</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-5 gap-2 items-end">
          <Input value={newItem.kode_mk} onChange={(e) => setNewItem({ ...newItem, kode_mk: e.target.value })} placeholder="Kode MK" />
          <Input value={newItem.nama_mk} onChange={(e) => setNewItem({ ...newItem, nama_mk: e.target.value })} placeholder="Nama MK" />
          <Input type="number" value={newItem.sks_teori} onChange={(e) => setNewItem({ ...newItem, sks_teori: Number(e.target.value) || 0 })} placeholder="SKS Teori" />
          <Input type="number" value={newItem.sks_praktikum} onChange={(e) => setNewItem({ ...newItem, sks_praktikum: Number(e.target.value) || 0 })} placeholder="SKS Praktikum" />
          <Input value={newItem.semester} onChange={(e) => setNewItem({ ...newItem, semester: e.target.value })} placeholder="Semester" />
        </div>
        <Button onClick={add}>+ Tambah</Button>
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Kode</TableHead>
              <TableHead>Nama</TableHead>
              <TableHead>SKS Teori</TableHead>
              <TableHead>SKS Praktikum</TableHead>
              <TableHead>Semester</TableHead>
              <TableHead>Praktikum</TableHead>
              <TableHead>Aksi</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {mks.map((m) => (
              <TableRow key={m.id}>
                <TableCell>{m.kode_mk}</TableCell>
                <TableCell>{m.nama_mk}</TableCell>
                <TableCell>{m.sks_teori}</TableCell>
                <TableCell>{m.sks_praktikum}</TableCell>
                <TableCell>{m.semester}</TableCell>
                <TableCell>{m.is_praktikum ? "Ya" : "Tidak"}</TableCell>
                <TableCell>
                  <Button size="sm" variant="outline" onClick={() => deleteMK(m.id).then(() => listMK()).then((res) => setMks(res.data)).catch(() => alert("Gagal menghapus: data masih dipakai"))}>
                    <Trash2 className="w-4 h-4" />
                  </Button>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </CardContent>
    </Card>
  )
}

function RuangSection() {
  const [ruangs, setRuangs] = useState<Ruang[]>([])
  const [newItem, setNewItem] = useState<Ruang>({ id: 0, nama_ruang: "", kapasitas: 40, jenis_ruang: "Teori" })

  useEffect(() => { listRuang().then((r) => setRuangs(r.data)) }, [])

  const add = async () => {
    await createRuang(newItem)
    setNewItem({ id: 0, nama_ruang: "", kapasitas: 40, jenis_ruang: "Teori" })
    listRuang().then((r) => setRuangs(r.data))
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Data Ruang</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-2 items-end">
          <Input value={newItem.nama_ruang} onChange={(e) => setNewItem({ ...newItem, nama_ruang: e.target.value })} placeholder="Nama Ruang" />
          <Input type="number" value={newItem.kapasitas} onChange={(e) => setNewItem({ ...newItem, kapasitas: Number(e.target.value) || 40 })} placeholder="Kapasitas" />
          <Input value={newItem.jenis_ruang} onChange={(e) => setNewItem({ ...newItem, jenis_ruang: e.target.value })} placeholder="Jenis (Teori/Lab TI/MKU)" />
        </div>
        <Button onClick={add}>+ Tambah</Button>
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Nama</TableHead>
              <TableHead>Kapasitas</TableHead>
              <TableHead>Jenis</TableHead>
              <TableHead>Aksi</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {ruangs.map((r) => (
              <TableRow key={r.id}>
                <TableCell>{r.nama_ruang}</TableCell>
                <TableCell>{r.kapasitas}</TableCell>
                <TableCell>{r.jenis_ruang}</TableCell>
                <TableCell>
                  <Button size="sm" variant="outline" onClick={() => deleteRuang(r.id).then(() => listRuang()).then((res) => setRuangs(res.data)).catch(() => alert("Gagal menghapus: data masih dipakai"))}>
                    <Trash2 className="w-4 h-4" />
                  </Button>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </CardContent>
    </Card>
  )
}

function PengampunSection() {
  const [pengampuns, setPengampuns] = useState<PengampunMK[]>([])
  const [newItem, setNewItem] = useState<PengampunMK>({ id: 0, id_dosen: 0, id_mk: 0, kelas: "A" })

  useEffect(() => { listPengampun().then((r) => setPengampuns(r.data)) }, [])

  const add = async () => {
    await createPengampun(newItem)
    setNewItem({ id: 0, id_dosen: 0, id_mk: 0, kelas: "A" })
    listPengampun().then((r) => setPengampuns(r.data))
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Pengampun Mata Kuliah</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-2 items-end">
          <Input type="number" value={newItem.id_dosen} onChange={(e) => setNewItem({ ...newItem, id_dosen: Number(e.target.value) || 0 })} placeholder="ID Dosen" />
          <Input type="number" value={newItem.id_mk} onChange={(e) => setNewItem({ ...newItem, id_mk: Number(e.target.value) || 0 })} placeholder="ID MK" />
          <Input value={newItem.kelas} onChange={(e) => setNewItem({ ...newItem, kelas: e.target.value })} placeholder="Kelas (A/B/C)" />
        </div>
        <Button onClick={add}>+ Tambah</Button>
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>ID Dosen</TableHead>
              <TableHead>ID MK</TableHead>
              <TableHead>Kelas</TableHead>
              <TableHead>Aksi</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {pengampuns.map((p) => (
              <TableRow key={p.id}>
                <TableCell>{p.id_dosen}</TableCell>
                <TableCell>{p.id_mk}</TableCell>
                <TableCell>{p.kelas}</TableCell>
                <TableCell>
                  <Button size="sm" variant="outline" onClick={() => deletePengampun(p.id).then(() => listPengampun()).then((res) => setPengampuns(res.data)).catch(() => alert("Gagal menghapus: data masih dipakai"))}>
                    <Trash2 className="w-4 h-4" />
                  </Button>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </CardContent>
    </Card>
  )
}

function ImportSection() {
  const [files, setFiles] = useState<{ daftar_mk?: File; tabel_bantu?: File; jadwal?: File }>({})
  const [loading, setLoading] = useState(false)
  const [msg, setMsg] = useState("")

  const fields = [
    { key: "tabel_bantu", label: "Tabel Bantu.csv" },
    { key: "daftar_mk", label: "Daftar MK.csv" },
    { key: "jadwal", label: "Jadwal MK.csv" },
  ] as const

  const upload = async () => {
    setLoading(true)
    setMsg("")
    try {
      const { data } = await importCSV(files)
      const warnings: string[] = data.errors ?? []
      alert(["Impor selesai.", ...warnings].join("\n"))
      window.location.reload()
    } catch (e: any) {
      setMsg(typeof e.response?.data?.detail === "string" ? e.response.data.detail : "Impor gagal. Cek Vercel Logs.")
    } finally {
      setLoading(false)
    }
  }

  return (
    <Card className="mb-6">
      <CardHeader>
        <CardTitle>Impor CSV</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {fields.map((f) => (
            <label key={f.key} className="text-sm space-y-1">
              <span className="font-medium">{f.label}</span>
              <input type="file" accept=".csv" className="block w-full" onChange={(e) => setFiles({ ...files, [f.key]: e.target.files?.[0] })} />
            </label>
          ))}
        </div>
        <Button onClick={upload} disabled={loading || Object.values(files).every((v) => !v)}>
          {loading ? "Mengimpor..." : "Impor"}
        </Button>
        {msg && <p className="text-sm text-destructive">{msg}</p>}
      </CardContent>
    </Card>
  )
}
