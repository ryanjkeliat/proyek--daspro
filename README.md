# Sistem Panduan Budidaya & Kalkulator Estimasi Hasil Panen Pekarangan (SDGs 2)

Program berbasis *Command Line Interface* (CLI) menggunakan bahasa pemrograman **Python** untuk membantu perencanaan budidaya tanaman pangan di lahan pekarangan skala rumah tangga. Proyek ini dikembangkan sebagai upaya mendukung target **Sustainable Development Goals (SDGs) Poin 2: *Zero Hunger* (Tanpa Kelaparan)**.

---

## Deskripsi Proyek

Pemanfaatan pekarangan rumah membutuhkan perhitungan alokasi ruang, jumlah bibit, estimasi panen, dan jadwal perawatan yang tepat agar lahan terbatas dapat dimanfaatkan secara optimal. Aplikasi ini hadir sebagai alat bantu perencanaan yang mempermudah pengguna—terutama pemula—dalam menyimulasikan penanaman, memantau usia tanaman, hingga mengekspor jadwal perawatan ke kalender digital.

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

## Struktur File Repositori

```text
├── ProyekDaspro1.py          # Kode sumber utama program 
├── database_pekarangan.txt   # File penyimpanan data periode tanam (otomatis dibuat saat program berjalan)
├── jadwal_PT001.txt          # Contoh file output ekspor jadwal tanam per periode
└── README.md                 # Dokumentasi proyek
