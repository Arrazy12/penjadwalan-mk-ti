export default function ProfilePage() {
  return (
    <div className="container mx-auto py-6 max-w-3xl">
      <h1 className="text-2xl font-bold mb-6">Profil & Jadwal Pribadi</h1>
      <div className="rounded-xl border p-6 bg-card shadow-sm">
        <p className="text-sm text-muted-foreground">
          Halaman ini menampilkan jadwal mengajar pribadi (dosen) atau jadwal semester (mahasiswa) berdasarkan role yang login.
        </p>
      </div>
    </div>
  )
}
