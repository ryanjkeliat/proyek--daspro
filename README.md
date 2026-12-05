---

## Identitas Akademik & Tim Pengembang

Proyek ini disusun untuk memenuhi tugas Proyek Akhir Praktikum **Dasar Pemrograman**:

- **Kelompok:** Kelompok 2 (KOM A2'26)
- **Program Studi:** D-3 Teknik Informatika
- **Fakultas:** Fakultas Vokasi
- **Institusi:** Universitas Sumatera Utara (USU), Medan
- **Tahun Akademik:** 2026

### Anggota Kelompok
| Nama Lengkap | NIM |
| :--- | :---: |
| **Heryan Jentri Keliat** | 261712044 |
| **Dennis Alex Candra Napitupulu** | 261712042 |
| **Nur Hafshah** | 261712025 |

### Pembimbing
- **Dosen Pengampu:** Bapak Ade Maulana, S.Kom., M.T.I
- **Asisten Laboratorium:** Prawisdha Rizqya Anhar
  
# Sistem Panduan Budidaya & Kalkulator Estimasi Hasil Panen Pekarangan (SDGs 2)

Program berbasis *Command Line Interface* (CLI) menggunakan bahasa pemrograman **Python** untuk membantu perencanaan budidaya tanaman pangan di lahan pekarangan skala rumah tangga. Proyek ini dikembangkan sebagai upaya mendukung target **Sustainable Development Goals (SDGs) Poin 2: *Zero Hunger* (Tanpa Kelaparan)**.

---

## Deskripsi Proyek

Pemanfaatan pekarangan rumah membutuhkan perhitungan alokasi ruang, jumlah bibit, estimasi panen, dan jadwal perawatan yang tepat agar lahan terbatas dapat dimanfaatkan secara optimal. Aplikasi ini hadir sebagai alat bantu perencanaan yang mempermudah pengguna terutama pemula dalam menyimulasikan penanaman, memantau usia tanaman, hingga mengekspor jadwal perawatan ke kalender digital.

---

## Fitur Utama

1. **Simulasi & Pembuatan Periode Tanam Baru (`Menu 1`)**
   - Menghitung otomatis jumlah polybag/bibit berdasarkan alokasi luas lahan ($m^2$ yang dikonversi ke $cm^2$ untuk akurasi pembagian bulat).
   - Validasi input angka dan tanggal (termasuk pengecekan tahun kabisat) tanpa *crash*.
   - Menampilkan estimasi tanggal panen, bobot hasil panen ($kg$), estimasi penghematan kotor ($Rp$), serta panduan singkat budidaya.
   - Menyimpan rencana tanam yang telah dikonfirmasi ke dalam basis data teks (`database_pekarangan.txt`) dengan kode periode otomatis (`PT001`, `PT002`, dst.).
2. **Pemantauan Jadwal & Progres Tanam (`Menu 2`)**
   - Melacak usia tanaman (*Hari Setelah Tanam* / HST) secara *real-time* berdasarkan tanggal sistem.
   - Menampilkan hitung mundur menuju panen tercepat dan panen terakhir.
   - Menampilkan kembali rincian jadwal penyiraman, pemupukan susulan, dan panduan perawatan.
3. **Manajemen Data Periode Tersimpan (`Menu 3`)**
   - Menampilkan seluruh daftar periode tanam yang aktif tersimpan di database.
   - Menghapus data periode tanam tertentu dari database dengan konfirmasi keamanan.
4. **Ekspor Jadwal Siap Salin (`jadwal_PTxxx.txt`)**
   - Menghasilkan ringkasan jadwal perawatan terstruktur (format tanggal `YYYY-MM-DD`) yang disimpan ke file `.txt` terpisah dan siap disalin ke asisten AI (seperti Gemini) atau Google Calendar.

---

## Daftar Komoditas Tanaman

Program ini memuat **10 jenis tanaman pekarangan** beserta parameter agronomisnya:

| Kode | Nama Tanaman | Luas / Polybag | Umur Panen | Estimasi Hasil / Pohon | Pupuk Susulan (HST) | Estimasi Harga / kg |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **SL** | Selada | $0,06\text{ m}^2$ | 42 hari | $0,082\text{ kg}$ | - (Pupuk dasar) | Rp 20.000 |
| **CB** | Cabai Rawit | $0,20\text{ m}^2$ | 105 hari | $0,086\text{ kg}$ | 35 | Rp 80.000 |
| **MT** | Mentimun | $0,16\text{ m}^2$ | 40 hari | $0,148\text{ kg}$ | 14, 28 | Rp 15.000 |
| **SW** | Sawi Hijau | $0,12\text{ m}^2$ | 28 hari | $0,260\text{ kg}$ | 14 | Rp 12.000 |
| **BH** | Bayam Hijau | $0,02\text{ m}^2$ | 27 hari | $0,0163\text{ kg}$ | 21 | Rp 16.000 |
| **BM** | Bayam Merah | $0,02\text{ m}^2$ | 29 hari | $0,0135\text{ kg}$ | 21 | Rp 22.000 |
| **BD** | Bawang Daun | $0,04\text{ m}^2$ | 75 hari | $0,055\text{ kg}$ | 21, 42 | Rp 28.000 |
| **BR** | Bawang Merah | $0,05\text{ m}^2$ | 60 hari | $0,033\text{ kg}$ | - (Pupuk dasar) | Rp 42.000 |
| **TR** | Terong Ungu | $0,12\text{ m}^2$ | 65 hari | $0,160\text{ kg}$ | 14, 35, 56 | Rp 17.000 |
| **TM** | Tomat Sayur | $0,25\text{ m}^2$ | 70 hari | $0,800\text{ kg}$ | 10, 24, 44 | Rp 12.000 |

---

## Arsitektur & Alur Kerja Sistem

Program dibangun dengan pendekatan pemrograman prosedural yang dimodularisasi ke dalam 18 fungsi spesifik menggunakan pustaka bawaan Python (`datetime`):

1. **Validasi Input Tanpa Exception (`angka_valid`, `tanggal_valid`)**
   - Memeriksa keabsahan angka desimal maupun bulat serta format tanggal `DD-MM-YYYY` (termasuk validasi batas hari per bulan dan tahun kabisat) sebelum dikonversi agar program tidak berhenti mendadak saat terjadi kesalahan ketik.
2. **Konversi Satuan Presisi (`ke_cm2`)**
   - Seluruh perhitungan luas lahan ($m^2$) dikonversi ke dalam satuan bilangan bulat $cm^2$ ($\text{luas} \times 10.000$) untuk menghindari galat pembulatan *floating-point* pada operasi pembagian bulat (`//`) saat menentukan kapasitas polybag.
3. **Penyimpanan Basis Data Teks (`baca_database`, `buat_kode_periode`)**
   - Data periode tanam disimpan secara persisten pada file `database_pekarangan.txt` dengan pemisah (*delimiter*) tanda pipa (`|`) berformat:
     ```text
     KODE_PERIODE|TANGGAL_MULAI|LUAS_TOTAL|KODE_TANAMAN:JUMLAH_BIBIT
     ```
   - Kode periode dibuat otomatis secara berurutan (`PT001`, `PT002`, dst.) berdasarkan nomor terbesar yang tersimpan di dalam basis data.
4. **Integrasi Kalender Digital (`buat_teks_jadwal`, `simpan_jadwal`)**
   - Jadwal penyiraman, pemupukan susulan berdasarkan Hari Setelah Tanam (HST), dan tanggal panen diformat ke standar ISO (`YYYY-MM-DD`) dan diekspor ke berkas terpisah (`jadwal_PTxxx.txt`) agar mudah disalin ke asisten digital maupun Google Calendar.

---

## Contoh Tampilan & Output Program

### 1. Format Baris pada `database_pekarangan.txt`
```text
PT001|2026-12-05|2.0|CB:3,SL:5
