import axios from "axios"

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"

export const api = axios.create({
  baseURL: API_BASE,
  headers: { "Content-Type": "application/json" },
})

api.interceptors.request.use((config) => {
  const token = typeof localStorage !== "undefined" ? localStorage.getItem("token") : null
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

export type Role = "admin" | "dosen" | "mahasiswa"

export interface User {
  id: number
  username: string
  email: string
  role: Role
  is_active: boolean
  created_at: string
}

export interface Dosen {
  id: number
  kode_dosen: string
  nama_dosen: string
  jabatan_fungsional?: string
  max_sks: number
  sks_3: number
  sks_2: number
  total_sks: number
}

export interface MataKuliah {
  id: number
  kode_mk: string
  nama_mk: string
  sks_teori: number
  sks_praktikum: number
  semester: string
  is_praktikum: boolean
}

export interface Ruang {
  id: number
  nama_ruang: string
  kapasitas: number
  jenis_ruang: string
}

export interface PengampunMK {
  id: number
  id_dosen: number
  id_mk: number
  kelas: string
  dosen_nama?: string
  mk_nama?: string
  mk_kode?: string
}

export interface JadwalHasil {
  id: number
  id_pengampu: number
  id_ruang: number
  id_mk: number
  hari: string
  sesi_mulai: string
  durasi_sesi: number
  semester: string
  tahun_ajar: string
  dosen_nama?: string
  mk_nama?: string
  mk_kode?: string
  ruang_nama?: string
  kelas?: string
}

export interface AGConfig {
  id?: number
  pop_size: number
  pc: number
  pm: number
  max_gen: number
  target_fitness: number
}

export interface JobStatus {
  job_id: string
  status: string
  progress: number
  fitness?: number
  message?: string
}

export interface JadwalHistory {
  id: number
  semester: string
  tahun_ajar: string
  status: string
  generated_at: string
  total_penalti: number
  fitness: number
}

export async function login(username: string, password: string) {
  const form = new URLSearchParams()
  form.append("username", username)
  form.append("password", password)
  const { data } = await api.post<{ access_token: string }>("/auth/login", form, {
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
  })
  return data
}

export async function me() {
  const { data } = await api.get<User>("/auth/me")
  return data
}

export async function logout() {
  await api.post("/auth/logout")
}

// Master data
export function listDosen() { return api.get<Dosen[]>("/master/dosen") }
export function createDosen(d: Omit<Dosen, "id">) { return api.post<Dosen>("/master/dosen", d) }
export function updateDosen(id: number, d: Partial<Dosen>) { return api.put<Dosen>(`/master/dosen/${id}`, d) }
export function deleteDosen(id: number) { return api.delete(`/master/dosen/${id}`) }

export function listMK() { return api.get<MataKuliah[]>("/master/mata-kuliah") }
export function createMK(m: Omit<MataKuliah, "id">) { return api.post<MataKuliah>("/master/mata-kuliah", m) }
export function updateMK(id: number, m: Partial<MataKuliah>) { return api.put<MataKuliah>(`/master/mata-kuliah/${id}`, m) }
export function deleteMK(id: number) { return api.delete(`/master/mata-kuliah/${id}`) }

export function listRuang() { return api.get<Ruang[]>("/master/ruang") }
export function createRuang(r: Omit<Ruang, "id">) { return api.post<Ruang>("/master/ruang", r) }
export function updateRuang(id: number, r: Partial<Ruang>) { return api.put<Ruang>(`/master/ruang/${id}`, r) }
export function deleteRuang(id: number) { return api.delete(`/master/ruang/${id}`) }

export function listPengampun() { return api.get<PengampunMK[]>("/master/pengampun-mk") }
export function createPengampun(p: Omit<PengampunMK, "id">) { return api.post<PengampunMK>("/master/pengampun-mk", p) }
export function updatePengampun(id: number, p: Partial<PengampunMK>) { return api.put<PengampunMK>(`/master/pengampun-mk/${id}`, p) }
export function deletePengampun(id: number) { return api.delete(`/master/pengampun-mk/${id}`) }

export function listSesi() { return api.get("/master/sesi-jam") }

// Jadwal
export function listJadwal(params?: { semester?: string; ruang?: string; dosen?: string }) {
  return api.get<JadwalHasil[]>("/jadwal", { params })
}
export function jadwalMatrix(semester?: string) {
  return api.get<{ hari: string[]; matrix: Record<string, Record<string, any[]>> }>("/jadwal/matrix", { params: { semester } })
}
export function overrideJadwal(jadwalId: number, id_ruang: number, hari: string, sesi_mulai: string) {
  return api.post("/jadwal/override", null, { params: { jadwal_id: jadwalId, id_ruang, hari, sesi_mulai } })
}

// AG
export function getAGConfig() { return api.get<AGConfig>("/ag/config") }
export function setAGConfig(c: AGConfig) { return api.post<AGConfig>("/ag/config", c) }
export function generateJadwal(body: { semester?: string; tahun_ajar?: string; pop_size?: number; pc?: number; pm?: number; max_gen?: number }) {
  return api.post<{ job_id: string; status: string; message: string; result?: any }>("/ag/generate", body)
}
export function getJobStatus(jobId: string) { return api.get<JobStatus>(`/ag/status/${jobId}`) }
export function getJobResult(jobId: string) { return api.get(`/ag/result/${jobId}`) }

// Export
export function exportExcel(semester?: string) {
  return api.get("/export/excel", { params: { semester }, responseType: "blob" })
}
export function exportPdf(semester?: string) {
  return api.get("/export/pdf", { params: { semester }, responseType: "blob" })
}

// Import
export function importCSV(files: { daftar_mk?: File; tabel_bantu?: File; jadwal?: File }) {
  const form = new FormData()
  if (files.daftar_mk) form.append("daftar_mk_file", files.daftar_mk)
  if (files.tabel_bantu) form.append("tabel_bantu_file", files.tabel_bantu)
  if (files.jadwal) form.append("jadwal_file", files.jadwal)
  return api.post("/import/csv", form, { headers: { "Content-Type": "multipart/form-data" } })
}
