export default function AGPage() {
  return (
    <div className="container mx-auto py-6 max-w-2xl">
      <h1 className="text-2xl font-bold mb-6">Algoritma Genetika</h1>
      <div className="rounded-xl border p-6 bg-card shadow-sm">
        <p className="text-sm text-muted-foreground">
          Konfigurasi parameter AG: <a href="/ag-config" className="text-primary hover:underline">Konfigurasi AG</a>.<br />
          Eksekusi generate jadwal: <a href="/generate" className="text-primary hover:underline">Generate Jadwal</a>.
        </p>
      </div>
    </div>
  )
}
