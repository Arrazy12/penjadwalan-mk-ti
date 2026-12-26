export default function DashboardPage() {
  return (
    <div className="container mx-auto py-6">
      <h1 className="text-2xl font-bold mb-6">Dashboard</h1>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="rounded-xl border p-6 bg-card shadow-sm">
          <p className="text-sm text-muted-foreground">Jadwal Tergenerate</p>
          <p className="text-3xl font-bold">0</p>
        </div>
        <div className="rounded-xl border p-6 bg-card shadow-sm">
          <p className="text-sm text-muted-foreground">Total Pelanggaran Hard</p>
          <p className="text-3xl font-bold text-destructive">0</p>
        </div>
        <div className="rounded-xl border p-6 bg-card shadow-sm">
          <p className="text-sm text-muted-foreground">Fitness Terbaik</p>
          <p className="text-3xl font-bold">-</p>
        </div>
      </div>
      <div className="mt-8 rounded-xl border p-6 bg-card shadow-sm">
        <h3 className="text-sm font-semibold mb-4">Ringkasan</h3>
        <p className="text-sm text-muted-foreground">
          Silakan impor data master melalui menu Master Data, lalu generate jadwal melalui menu Generate Jadwal.
        </p>
      </div>
    </div>
  )
}
