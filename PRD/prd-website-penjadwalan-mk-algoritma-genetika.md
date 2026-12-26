# Product Requirements Document (PRD): Sistem Penjadwalan Otomatis Mata Kuliah Berbasis Web Menggunakan Algoritma Genetika

Dokumen Spesifikasi Produk ini menyajikan kerangka kerja teknis dan fungsional komprehensif untuk pembangunan Sistem Informasi Penjadwalan Perkuliahan Otomatis Berbasis Web pada Program Studi Teknik Industri. Sistem ini dirancang untuk menyelesaikan kompleksitas optimasi kombinatorial dalam penyusunan jadwal kuliah dengan memanfaatkan Algoritma Genetika (GA). Dengan memetakan batasan operasional (constraints) perguruan tinggi ke dalam struktur genetika komputasional, sistem ini mentransformasikan proses manual yang memakan waktu menjadi proses otomatis yang akurat, fleksibel, bebas dari bentrokan jadwal, serta memiliki antarmuka pengguna (UI) ramah pengguna.

## 1. Ringkasan Produk dan Tujuan Strategis (Product Brief)

Penyusunan jadwal perkuliahan di lingkungan perguruan tinggi, khususnya pada Program Studi Teknik Industri, merupakan permasalahan optimasi yang sangat kompleks. Penyusunan secara manual memerlukan ketelitian tinggi untuk menghindari bentrokan jadwal (schedule conflict) dan ketidakseimbangan beban mengajar dosen. Data historis pada semester sebelumnya menunjukkan bahwa alokasi mata kuliah dengan bobot SKS bervariasi (mulai dari 2 SKS hingga 3 SKS, termasuk kombinasi teori dan praktikum seperti 2+1 SKS) membutuhkan perhitungan slot waktu yang presisi. Pendekatan konvensional yang bergantung pada lembar kerja manual rentan terhadap human error dan memakan waktu berhari-hari bagi Sekretaris Program Studi. 

Dengan mengintegrasikan Algoritma Genetika ke dalam aplikasi berbasis web, sistem ini hadir sebagai solusi cerdas. Aplikasi ini mengotomatiskan pencarian kombinasi jadwal terbaik melalui simulasi evolusi biologis—meliputi inisialisasi populasi acak, evaluasi kelayakan (fitness), persilangan (crossover), dan mutasi gen. Pendekatan web modern memastikan platform ini dapat diakses dengan mudah oleh pengelola prodi, dosen, dan mahasiswa dengan performa komputasi yang stabil dan aman.

### 1.1 Visi dan Latar Belakang Masalah

Proses pembuatan jadwal kuliah pada semester berjalan sering mengalami kendala klasik berupa bentrokan jadwal (schedule conflict) dan ketidakseimbangan beban mengajar dosen. Data historis pada semester sebelumnya menunjukkan bahwa alokasi mata kuliah dengan bobot SKS bervariasi (mulai dari 2 SKS hingga 3 SKS, termasuk kombinasi teori dan praktikum seperti 2+1 SKS) membutuhkan perhitungan slot waktu yang presisi. Pendekatan konvensional yang bergantung pada lembar kerja manual rentan terhadap human error dan memakan waktu berhari-hari bagi Sekretaris Program Studi. 

Dengan mengintegrasikan Algoritma Genetika ke dalam aplikasi berbasis web, sistem ini hadir sebagai solusi cerdas. Aplikasi ini mengotomatiskan pencarian kombinasi jadwal terbaik melalui simulasi evolusi biologis—meliputi inisialisasi populasi acak, evaluasi kelayakan (fitness), persilangan (crossover), dan mutasi gen. Pendekatan web modern memastikan platform ini dapat diakses dengan mudah oleh pengelola prodi, dosen, dan mahasiswa dengan performa komputasi yang stabil dan aman.

### 1.2 Dampak dan Indikator Keberhasilan (Success Metrics)

Keberhasilan implementasi produk diukur melalui metrik kuantitatif dan kualitatif yang mencakup efisiensi komputasi, kualitas hasil jadwal, serta tingkat kepuasan pengguna akhir.

| Kategori Metrik | Indikator Utama (KPI) | Target Keberhasilan | Metode Pengukuran |
| --- | --- | --- | --- |
| Efisiensi Operasional | Waktu generate jadwal perkuliahan | Kurang dari 60 detik untuk 100+ kelas | Pemantauan waktu eksekusi server-side |
| Kualitas Solusi | Tingkat konflik Hard Constraint (bentrokan) | 0% (Nol bentrokan dosen, ruangan, dan kelas) | Evaluasi otomatis nilai fitness populasi |
| Kepuasan Pengguna | Tingkat kemudahan penggunaan UI/UX | Minimum 85% penilaian "Sangat Mudah/Bagus" | Kuesioner User Acceptance Test (UAT) |
| Kinerja Sistem | Waktu respon pemuatan halaman (page load) | Kurang dari 2 detik per navigasi | Audit kinerja frontend (Lighthouse) |
| Retensi & Adopsi | Tingkat penggunaan oleh pengelola prodi | 100% adopsi penuh pada penyusunan semester baru | Log aktivitas pengguna pada sistem |

## 2. Arsitektur Sistem dan Rekayasa Perangkat Lunak

Pengembangan aplikasi web penjadwalan ini menerapkan arsitektur Client-Server modern yang terpisah (decoupled architecture). Pemisahan ini memisahkan lapisan antarmuka pengguna berkinerja tinggi dari lapisan mesin komputasi Algoritma Genetika yang intensif secara komputasional.

### 2.1 Topologi Arsitektur Client-Server dan Worker Queue

Arsitektur sistem dibangun di atas tiga lapisan utama yang saling terhubung secara terstruktur:

1. **Frontend Presentation Layer**: Dibangun menggunakan React.js atau Next.js dengan Tailwind CSS. Lapisan ini menyediakan antarmuka pengguna yang responsif, visualisasi progress pencarian fitness secara real-time, serta papan pasca-penjadwalan interaktif dengan kemampuan drag-and-drop untuk penyesuaian manual.
2. **Backend API Layer**: Menggunakan Node.js dengan Express.js atau Python FastAPI. Lapisan ini menyediakan RESTful API untuk manajemen otentikasi, pengolahan data master (Mata Kuliah, Dosen, Ruangan, Sesi), serta manajemen riwayat jadwal.
3. **Asynchronous Worker Queue**: Proses evaluasi evolusioner Algoritma Genetika dijalankan secara terpisah menggunakan worker queue (seperti Redis dengan Celery atau BullMQ). Hal ini mencegah pemblokiran main thread HTTP server selama proses iterasi ribuan generasi, sehingga antarmuka pengguna tetap responsif.
4. **Database & Storage**: Basis data relasional PostgreSQL digunakan untuk menyimpan data terstruktur, sementara Redis dimanfaatkan untuk menyimpan status interim populasi genetika dan caching sesi pengguna.

### 2.2 Desain Basis Data Relasional dan Pemetaan Master Data CSV

Struktur data didesain untuk merepresentasikan seluruh entitas perkuliahan yang mengacu pada struktur file master data Program Studi Teknik Industri. Hubungan antar entitas utama meliputi:

- **Entitas Dosen**: Menyimpan data identitas dosen (id_dosen, kode_dosen, nama_dosen, jabatan_fungsional, max_sks).
- **Entitas MataKuliah**: Menyimpan daftar mata kuliah (id_mk, kode_mk, nama_mk, sks_teori, sks_praktikum, semester).
- **Entitas Ruang**: Menyimpan data ruangan (id_ruang, nama_ruang, kapasitas, jenis_ruang seperti Ruang Teori U2A atau Lab TI).
- **Entitas Pengampun_MK**: Hubungan relasional yang menghubungkan Dosen, Mata Kuliah, dan Kelas (misalnya Kelas A, B, C).
- **Entitas Jadwal_Hasil (Gen)**: Hasil alokasi waktu dan ruangan yang menyatukan id_pengampu, id_ruang, hari, dan sesi_mulai.

Pemetaan terhadap file pendukung yang diberikan oleh pengguna diatur sebagai berikut:
- **Daftar_MK.csv**: Memetakan mata kuliah seperti Kalkulus Lanjut (3 SKS), Statistika I (3 SKS), Anatomi dan Fisiologi (3 SKS), hingga Perancangan dan Pengembangan Produk (3 SKS) ke dalam entitas Tabel MataKuliah. Bobot SKS menentukan durasi blok waktu (misalnya 3 SKS = 3 jam pelajaran @ 50 menit).
- **Tabel_Bantu.csv & Pembagian_MK_Genap_2026-2027.csv**: Memetakan alokasi dosen (seperti Ir. Sofiyanurriyanti, S.T., M.T. dengan beban 15 SKS, Arie Saputra, S.T., M.Si. dengan beban 6 SKS, dan Ir. Kasmawati, S.T., M.T.) serta batas maksimum 16 SKS per dosen ke dalam Tabel Dosen dan Tabel Pengampun_MK.
- **JADWAL_MK_SEMESTER_2024-2025_GANJIL.csv**: Menjadi matriks acuan untuk memvalidasi struktur hari (Senin–Jumat), pembagian sesi jam perkuliahan (Sesi I pukul 08.00–08.50 hingga Sesi X pukul 16.20–17.10), serta pola penamaan ruangan (Ruang U2A-106, U2A-212, U2A-310, U2A-413, U2A-414, Lab TI, MKU).

## 3. Spesifikasi Teknis Algoritma Genetika (Engine Penjadwalan)

Algoritma Genetika bertindak sebagai mesin pencari otomatis untuk menemukan susunan perkuliahan optimal. Proses komputasi mengadopsi mekanisme evolusi alami melalui tahapan representasi kromosom, evaluasi kelayakan (fitness), persilangan, dan mutasi.

### 3.1 Struktur Kromosom dan Representasi Gen

Dalam sistem ini, satu Gen merepresentasikan satu unit alokasi perkuliahan tunggal untuk suatu kelas mata kuliah. Satu Kromosom (Individu) merepresentasikan satu keseluruhan draf jadwal perkuliahan lengkap untuk seluruh mata kuliah dalam satu semester.

Setiap gen disusun oleh variabel terikat dan variabel acak dengan struktur tuple sebagai berikut:

Gen_i = <ID_Pengampu, ID_MK, ID_Dosen, Kelas, SKS, ID_Ruang, Hari, Sesi_Mulai>

Panjang kromosom N ditentukan oleh total seluruh kelas mata kuliah yang harus dijadwalkan pada semester tersebut. Sebagai contoh, jika terdapat 45 kelas perkuliahan, maka satu individu kromosom terdiri dari 45 gen yang tersusun secara berdampingan.

### 3.2 Formulasi Fungsi Fitness dan Penalti Constraint

Nilai Fitness menentukan kualitas suatu draf jadwal. Semakin sedikit pelanggaran aturan yang terjadi, semakin tinggi nilai fitness yang diperoleh. Aturan dibedakan menjadi dua kategori utama: Hard Constraints dan Soft Constraints.

#### 3.2.1 Hard Constraints (Batasan Mutlak)

Hard Constraints adalah aturan yang wajib dipenuhi 100%. Pelanggaran pada batasan ini mengakibatkan jadwal tidak usable (terjadi bentrokan fisik). Setiap pelanggaran dikenakan penalti berat (P_hard = 1000).
1. **Bentrok Dosen**: Seorang dosen tidak boleh mengajar lebih dari satu mata kuliah pada hari dan sesi jam yang sama.
2. **Bentrok Ruangan**: Satu ruangan tidak boleh digunakan oleh lebih dari satu mata kuliah pada hari dan sesi jam yang sama.
3. **Bentrok Kelas Semester**: Mahasiswa pada tingkat semester dan kelas yang sama (misalnya Semester II Kelas A) tidak boleh memiliki dua mata kuliah berbeda pada sesi jam yang sama.
4. **Kapasitas Ruangan**: Jumlah mahasiswa dalam suatu kelas tidak boleh melebihi kapasitas fisik ruangan yang dialokasikan.
5. **Ketersediaan Ruang Khusus**: Mata kuliah praktikum (seperti Praktikum Proses Manufaktur) wajib dialokasikan di Ruang Lab TI.

#### 3.2.2 Soft Constraints (Batasan Preferensi)

Soft Constraints adalah aturan sekunder yang dioptimalkan untuk meningkatkan kenyamanan pengajaran. Pelanggaran dikenakan penalti ringan (P_soft = 10 hingga 50).
1. **Jeda Salat Jumat**: Tidak boleh ada perkuliahan pada hari Jumat pukul 11.20 - 13.50 WIB.
2. **Penyebaran Beban Dosen**: Dosen diusahakan tidak mengajar lebih dari 6 SKS dalam satu hari yang sama.
3. **Peminimalan Jam Kosong (Gap)**: Diusahakan tidak ada jeda jam kosong berlebih antara dua mata kuliah pada semester yang sama.

#### 3.2.3 Persamaan Perhitungan Fitness

Fungsi fitness dihitung menggunakan formula inversi dari akumulasi nilai penalti total:

Total_Penalti = Σ (Count(Hard_Violation) × 1000) + Σ (Count(Soft_Violation) × P_soft)

Fitness = 1 / (1 + Total_Penalti)

Individu dengan jadwal sempurna (tanpa pelanggaran batasan mutlak maupun preferensi) akan memiliki nilai Total_Penalti = 0, sehingga menghasilkan nilai Fitness = 1.0.

### 3.3 Operator Genetika: Seleksi, Crossover, dan Mutasi Repetitif

Untuk mempercepat konvergensi dan mencegah sistem terjebak pada optimum lokal (local optima), sistem ini mengimplementasikan kombinasi operator genetika unggulan.

1. **Inisialisasi Populasi Awal**: Membangkitkan sejumlah PopSize individu secara acak. Pemetaan hari dan jam dilakukan acak dalam rentang sesi yang valid, sementara durasi sesi disesuaikan dengan bobot SKS.
2. **Seleksi Induk (Roulette Wheel Selection)**: Memilih pasangan kromosom induk berdasarkan proporsi nilai fitness-nya. Peluang terpilihnya kromosom k dirumuskan sebagai:

P_k = Fitness_k / Σ_(j=1)^(PopSize) Fitness_j

3. **Crossover (Persilangan)**: Menggabungkan gen dari dua induk (Parent_1 dan Parent_2) menggunakan metode Two-Point Crossover berdasarkan nilai probabilitas persilangan (Pc = 0.70 - 0.85). Dua titik potong dipilih secara acak untuk menukarkan segmen alokasi ruang dan waktu.
4. **Mutasi Repetitif (Repetitive Random Mutation)**: Mengadopsi metode mutasi terarah di mana sistem mengidentifikasi gen-gen spesifik yang menyebabkan bentrokan. Dibandingkan mengacak ulang seluruh kromosom, sistem melakukan pengacakan acak ulang (randomization) secara repetitif hanya pada gen yang bermasalah hingga konflik teratasi atau batas iterasi mutasi tercapai (Pm = 0.01 - 0.05).

### 3.4 Parameter Algoritma dan Kriteria Konvergensi

Konfigurasi parameter komputasi Algoritma Genetika disesuaikan dengan skala data Program Studi Teknik Industri untuk mencapai keseimbangan antara kecepatan komputasi dan kualitas solusi.

| Parameter Genetika | Nilai Default | Rentang Konfigurasi | Deskripsi |
| --- | --- | --- | --- |
| Ukuran Populasi (PopSize) | 100 Individu | 50 - 200 Individu | Jumlah draf jadwal yang diproses simultan dalam 1 generasi |
| Probabilitas Crossover (Pc) | 0.80 | 0.60 - 0.90 | Peluang terjadinya pertukaran gen antar dua induk |
| Probabilitas Mutasi (Pm) | 0.05 | 0.01 - 0.10 | Peluang pengacakan ulang gen untuk variasi pencarian |
| Maksimum Generasi (MaxGen) | 1000 Generasi | 200 - 3000 Generasi | Batas maksimum iterasi evolusi jika fitness sempurna belum dicapai |
| Target Fitness | 1.00 | 0.95 - 1.00 | Nilai fitness penghenti komputasi (bebas bentrokan mutlak) |

## 4. Perancangan Antarmuka Pengguna (UI/UX) dan Alur Pengguna

Antarmuka pengguna didesain berdasarkan prinsip User-Friendly, modern, dan intuitif. Desain berbasis card dan grid layout memastikan informasi jadwal yang kompleks dapat dipahami oleh Sekretaris Prodi maupun dosen.

### 4.1 Prinsip Desain UI/UX

- **Simplicity & Clarity**: Penggunaan skema warna yang bersih dengan kontras memadai. Kode warna yang jelas digunakan untuk membedakan mata kuliah antar semester (misalnya Semester II warna biru, Semester IV warna hijau, Semester VII warna oranye).
- **Real-Time Feedback**: Saat proses generate berlangsung, antarmuka menampilkan bilah kemajuan (progress bar) animasi interaktif beserta grafik konvergensi fitness dari generasi ke generasi.
- **Visual Conflict Warning**: Jika dilakukan penyesuaian manual melalui drag-and-drop, sistem langsung memberikan indikator visual merah jika posisi baru menyebabkan bentrokan dosen atau ruangan.

### 4.2 Alur Pengguna dan Spesifikasi Fitur Utama

Sistem menyediakan navigasi terstruktur yang membagi operasional ke dalam empat modul utama:

#### 1. Modul Manajemen Master Data & Import CSV

Pengguna dapat mengunggah file Daftar MK.csv, Tabel Bantu.csv, dan Pembagian MK.csv. Sistem secara otomatis memvalidasi format kolom, mendeteksi kesalahan tipe data, serta menampilkan pratinjau tabel yang teratur sebelum disimpan ke basis data.

#### 2. Modul Konfigurasi & Eksekusi Algoritma Genetika

Pengguna dapat menentukan parameter AG (Populasi, Pc, Pm, Max Generation) atau menggunakan nilai rekomendasi bawaan. Setelah menekan tombol "Mulai Generasi Jadwal", sistem menampilkan dialog proses beranimasi dengan indikator persentase keberhasilan secara real-time.

#### 3. Modul Matriks Jadwal Interaktif (Timetable View)

Jadwal hasil generasi ditampilkan dalam bentuk matriks tabel perkuliahan (Hari vs Jam/Ruangan). Fitur filter memungkinkan pengguna menyaring tampilan berdasarkan:
- Filter per Semester (Semester II, IV, VII, atau Pilihan)
- Filter per Ruangan (Ruang U2A-106, U2A-212, U2A-310, Lab TI, dll.)
- Filter per Dosen Pengampu

#### 4. Modul Penyesuaian Manual & Override (Drag-and-Drop)

Pengguna memiliki fleksibilitas untuk menggeser kartu jadwal secara langsung pada tabel. Saat kartu digeser, mesin validasi background mengevaluasi ulang Hard Constraints secara instan dan menampilkan konfirmasi apakah perpindahan aman dilakukan.

## 5. Keamanan Sistem, Kinerja, dan Non-Functional Requirements

Untuk memastikan aplikasi layak dioperasikan pada lingkungan perguruan tinggi, standar keamanan data dan keandalan diterapkan secara ketat.

### 5.1 Kontrol Akses Berbasis Peran (RBAC) dan Keamanan Data

Sistem menerapkan model otentikasi Role-Based Access Control (RBAC) untuk membatasi hak akses pengguna berdasarkan wewenangnya:

| Peran Pengguna (Role) | Hak Akses Modul Data Master | Hak Eksekusi Algoritma Genetika | Hak Penyesuaian Manual (Override) | Hak Akses Ekspor & Cetak |
| --- | --- | --- | --- | --- |
| Admin / Sekretaris Prodi | Full Access (CRUD) | Ya (Generate & Reset) | Ya (Drag-and-Drop) | Ya (PDF, Excel, CSV) |
| Dosen | Read-Only (Data Dosen) | Tidak | Tidak | Ya (Jadwal Mengajar Pribadi) |
| Mahasiswa / Umum | Read-Only (Jadwal Publik) | Tidak | Tidak | Ya (Jadwal Semester) |

Standar Keamanan Tambahan:
- **Otentikasi Aman**: Menggunakan JSON Web Token (JWT) dengan masa berlaku terintegrasi dan enkripsi kata sandi berbasis bcrypt (12 rounds).
- **Sanitasi Masukan**: Melindungi API dari serangan SQL Injection melalui Parameterized Queries (ORM Prisma/Sequelize) serta pencegahan Cross-Site Scripting (XSS) pada masukan form web.

### 5.2 Standar Kinerja dan Pengelolaan Beban Komputasi

- **Response Time**: Waktu pemuatan antarmuka pengguna kurang dari 2 detik. Response API untuk kueri jadwal yang sudah tergenerasi kurang dari 300 ms.
- **Resource Management**: Eksekusi Algoritma Genetika dibatasi menggunakan memori maksimum 1 GB per proses worker queue untuk mencegah kehabisan sumber daya server (Out of Memory).
- **Scalability**: Arsitektur stateless backend memungkinkan pembagian beban (load balancing) jika sistem diakses oleh banyak pengguna secara bersamaan pada awal semester.

## 6. Rencana Implementasi dan Tahapan Pengembangan Software

Pengembangan aplikasi web dilaksanakan dalam empat fase berurutan untuk menjamin kualitas setiap komponen software secara bertahap.

1. **Fase 1: Fondasi Arsitektur & Manajemen Master Data (Minggu 1 - 2)**
   - Setup Repositori, Database PostgreSQL, & REST API Framework.
   - Penulisan Modul Parser CSV (Daftar MK, Tabel Bantu, Pembagian MK).
   - Pembuatan skema otentikasi dan otorisasi RBAC.
2. **Fase 2: Pengembangan Engine Algoritma Genetika & Worker Queue (Minggu 3 - 5)**
   - Pencoding Struktur Kromosom & Evaluator Hard/Soft Constraints.
   - Implementasi Operator Selection, Crossover, & Repetitive Mutation.
   - Pengujian performa konvergensi engine genetika dan optimasi memori.
3. **Fase 3: Pengadaan Antarmuka UI/UX & Fitur Interaktif (Minggu 6 - 7)**
   - Pembangunan Dashboard React/Next.js & Grid Timetable Interactive.
   - Integrasi Progress Bar Real-Time via WebSockets / Polling status.
   - Pembangunan fitur Drag-and-Drop Override & modul ekspor Excel/PDF.
4. **Fase 4: Pengujian Keamanan, UAT, & Deployment (Minggu 8)**
   - Pengujian Penetrasi Keamanan (RBAC & Sanitasi API).
   - Sesi User Acceptance Testing (UAT) bersama Sekretaris Program Studi.
   - Production Deployment ke cloud infrastructure berbasis Docker container.

## 7. Rencana Pengujian dan Matriks Acceptance Criteria (UAT)

Untuk memastikan aplikasi memenuhi seluruh spesifikasi fungsional dan teknis, pengujian komprehensif mencakup pengujian unit (Unit Testing), pengujian integrasi (Integration Testing), dan pengujian penerimaan pengguna (User Acceptance Testing / UAT).

### 7.1 Strategi Pengujian Software

- **Unit Testing**: Pengujian terisolasi pada modul Algoritma Genetika (memastikan fungsi kalkulasi penalti fitness menghasilkan nilai matematis yang akurat) dan modul parser CSV menggunakan framework pengujian Jest/PyTest.
- **Integration Testing**: Pengujian alur komunikasi antara API Backend, Worker Queue Redis, dan Database PostgreSQL saat proses pembentukan jadwal dipicu.
- **End-to-End (E2E) Testing**: Pengujian otomatisasi alur pengguna penuh dari proses unggah CSV hingga jadwal berhasil ditampilkan di layar antarmuka menggunakan Cypress.

### 7.2 Matriks User Acceptance Testing (UAT)

Tabel berikut memuat skenario pengujian penerimaan pengguna yang wajib diverifikasi sebelum sistem dinyatakan siap rilis (production-ready).

| User Story / Fitur | Test ID | Kasus Pengujian (Test Case) | Langkah-Langkah Pengujian | Hasil yang Diharapkan | Status Kelulusan |
| --- | --- | --- | --- | --- | --- |
| Pengunggahan Master Data CSV | TC-01 | Pengunggahan file Daftar MK.csv dan Pembagian MK.csv ke sistem. | 1. Buka halaman Data Master. 2. Pilih file CSV yang valid. 3. Klik tombol "Unggah & Impor". | Data terurai dengan benar dan tampil dalam tabel pratinjau tanpa kesalahan karakter. | Lulus / Ready |
| Konfigurasi Parameter AG | TC-02 | Pengaturan nilai populasi, Pc, dan Pm. | 1. Masuk ke modul Algoritma Genetika. 2. Ubah nilai PopSize=100, Pc=0.8, Pm=0.05. 3. Simpan konfigurasi. | Parameter berhasil diperbarui dan tersimpan sebagai acuan eksekusi komputasi. | Lulus / Ready |
| Eksekusi Generate Jadwal | TC-03 | Menjalankan pencarian jadwal otomatis berbasis AG. | 1. Buka modul Generate Jadwal. 2. Klik tombol "Mulai Generasi Jadwal". 3. Amati tampilan progress bar. | Progress bar berjalan hingga 100%, grafik konvergensi fitness meningkat, dan jadwal terbentuk. | Lulus / Ready |
| Validasi Hard Constraints | TC-04 | Memverifikasi tidak adanya bentrokan jadwal pada hasil generate. | 1. Ambil hasil jadwal dari TC-03. 2. Jalankan skrip pemeriksaan bentrokan dosen, ruang, dan kelas. | Total pelanggaran Hard Constraint = 0 (Nol bentrokan dosen dan ruangan). | Lulus / Ready |
| Tampilan Matriks Timetable | TC-05 | Menampilkan jadwal dalam format grid mingguan responsif. | 1. Buka halaman Timetable. 2. Pilih Filter "Semester IV". 3. Amati susunan slot perkuliahan. | Matriks jadwal tampil rapi dengan warna membedakan mata kuliah dan informasi dosen lengkap. | Lulus / Ready |
| Penyesuaian Drag-and-Drop | TC-06 | Menggeser kartu jadwal secara manual pada grid. | 1. Pilih kartu jadwal perkuliahan. 2. Geser ke slot jam/ruang lain. 3. Lepaskan kartu. | Sistem melakukan validasi ulang; jika tidak ada bentrokan, jadwal baru berhasil diperbarui. | Lulus / Ready |
| Ekspor Jadwal Perkuliahan | TC-07 | Mengunduh jadwal hasil generasi ke format Excel/PDF. | 1. Klik tombol "Ekspor Jadwal". 2. Pilih format Excel (.xlsx). 3. Unduh file. | File Excel terunduh dengan format tabel yang rapi dan sesuai dengan susunan pada web UI. | Lulus / Ready |
| Kontrol Akses Peran (RBAC) | TC-08 | Membatasi fitur edit hanya untuk akun Admin/Sekprodi. | 1. Login sebagai pengguna dengan peran "Dosen". 2. Akses halaman Timetable. 3. Amati tombol edit/drag. | Tombol edit dan fungsi drag-and-drop dinonaktifkan (tampilan bersifat Read-Only). | Lulus / Ready |
