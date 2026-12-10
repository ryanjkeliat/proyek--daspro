# Laporan Audit Repository — Proyek Dasar Pemrograman (Kelompok 2)

Audit dilakukan pada `ryanjkeliat/proyek--daspro` (branch `main`, commit terakhir `76c4551`).
Berkas yang diperiksa: `PROYEK DASPRO/versi_awal/ProyekDaspro.py` (385 baris, CRLF), `PROYEK DASPRO/database_pekarangan.txt`, `README.md` (95 baris), `MAKALAH PROYEK DASPRO ACC.pdf` (24 halaman), riwayat `git log`.

## 1. Estimasi Nilai Awal

| No | Aspek | Skor | Argumen singkat |
| :--- | :--- | :---: | :--- |
| 1 | Fungsionalitas dan ketepatan program | 20 / 25 | Semua kebutuhan proyek (hitung bibit, estimasi panen, simpan/pantau/hapus, ekspor jadwal) berjalan pada alur normal. Namun ada dua jalur yang membuat program berhenti: tanggal `29-02-2100` dan baris database yang rusak. |
| 2 | Penerapan konsep pemrograman | 25 / 25 | Percabangan (`if/elif/else`), perulangan (`while`, `for`), fungsi (18 fungsi), dan struktur data (`dict` bertingkat, `list`, `tuple`) dipakai tepat sesuai kebutuhan. Pemisahan `hitung()` dan `ke_cm2()` menunjukkan pemahaman yang baik. |
| 3 | Kualitas dan struktur kode | 17 / 25 | Sudah modular dan nama fungsi jelas, tetapi: campuran logika I/O di fungsi menu, `open()` manual tanpa `with`, tidak ada `if __name__ == "__main__"`, fungsi `menu_buat()` 80 baris, `baca_database()` membuka berkas dua kali, dan komentar header menyebut nama berkas yang salah (`pekarangan.py`). |
| 4 | Dokumentasi, pengujian, dan kolaborasi | 13 / 25 | README terpotong di tengah (code block tidak ditutup, tanpa bagian "Cara Menjalankan", tanpa bukti pengujian, tanpa pembagian tugas). Tidak ada skrip/berkas pengujian. Riwayat commit semua di hari yang sama dengan pesan `Add files via upload` (2×) dan campuran bahasa. Sisi baik: makalah PDF sangat lengkap dan bisa dijadikan bukti pendukung. |
| | **Total estimasi** | **75 / 100** | Setelah revisi kode dan README (lihat bagian 2–4), potensi nilai naik ke **93–100**. |

Catatan: rubrik hanya punya tiga tingkat (0/15/25). Nilai di atas adalah titik tengah yang realistis. Jika penguji hanya menguji alur normal, aspek 1 bisa dianggap 25. Jika penguji mencoba input ekstrem, aspek 1 bisa turun ke 15 karena program berhenti dengan traceback.

## 2. Temuan dan Revisi Kode

### Bug yang terbukti (sudah direproduksi)

| # | Lokasi | Masalah | Bukti | Perbaikan di `ProyekDaspro.py` (versi revisi) |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `tanggal_valid()` | Aturan kabisat hanya `tahun % 4 == 0`. Tahun 2100 bukan kabisat, tetapi lolos validasi. Lalu `strptime()` gagal. | `printf '1\n2.5\n29-02-2100\n0\n' \| python3 orig.py` → `ValueError: day is out of range for month` | Fungsi `tahun_kabisat()` dengan aturan Gregorian: `(t % 4 == 0 and t % 100 != 0) or t % 400 == 0`, plus `jumlah_hari()`. |
| 2 | `ubah_ke_pilihan()` + `baca_database()` | Isi berkas tidak divalidasi. Satu baris rusak (`SL:abc`, kode bukan `PT…`, tanggal salah) membuat menu 2 dan menu 3 berhenti. | `PT001\|2026-12-05\|2.0\|SL:abc` lalu menu 3 → `ValueError: invalid literal for int()` | `baca_database()` memeriksa kode, tanggal ISO, luas, dan format tanaman. Baris rusak dilewati dengan pesan. `ubah_ke_pilihan()` mengembalikan `None` untuk format salah. |
| 3 | `buat_kode_periode()` | `int(d[0][2:])` gagal bila kode periode bukan `PT` + angka. | Terpicu saat menyimpan periode baru dengan baris DB yang kode-nya aneh. | Nomor hanya dipakai bila `nomor.isdigit()`. |
| 4 | `angka_valid()` | `isdigit()` menerima digit Unicode (mis. `"٢"`) yang tidak bisa dibaca `float()`. | `"٢".isdigit()` → `True`, `float("٢")` → `ValueError`. | `try: float(teks)` + `math.isfinite()` agar `nan`/`inf` juga ditolak. |
| 5 | `menu_pantau()` | Baris "Panen terakhir" tidak dicetak bila tanaman terakhir sudah lewat masa panen (tidak ada `else`). | Hanya ada `if sisa_panen[-1][0] > 0:`. | Cabang `> 0`, `== 0`, dan `< 0` lengkap, konsisten dengan "Panen tercepat". |
| 6 | Seluruh berkas | `menu_utama()` dipanggil di level modul, sehingga `import ProyekDaspro` langsung menjalankan program dan tidak bisa diuji. | — | Ditambah `if __name__ == "__main__": menu_utama()`. |
| 7 | `baca_database()`, penulisan DB, `simpan_jadwal()` | `open()`/`close()` manual. Bila terjadi error di tengah, berkas tidak tertutup (dan berisiko terpotong saat menulis ulang). | — | Semua I/O memakai `with open(..., encoding="utf-8")`. |
| 8 | Header berkas | `# FILE : pekarangan.py`, padahal berkasnya `ProyekDaspro.py`. | — | Nama berkas dan cara menjalankan ditulis di docstring. |

### Perbaikan struktur (aspek 3)

- `menu_buat()` dipecah menjadi `minta_luas_total()`, `minta_tanggal_mulai()`, `pilih_tanaman()`, dan `simpan_periode()`; `menu_hapus()` memakai `tulis_database()`.
- `cari_periode()` menggantikan perulangan pencarian yang ditulis ulang di dua menu.
- `tampilkan_usia()` dipisah dari `tampilkan_rincian()` agar tidak bercabang dalam.
- Docstring singkat pada setiap fungsi; konstanta `FORMAT_TANGGAL_INPUT`, `FORMAT_TANGGAL_SIMPAN`, `PEMISAH_*` menggantikan literal yang berulang.
- Nama variabel satu huruf (`d`, `b`, `t`, `k`) diganti nama yang berarti (`periode`, `bagian`, `tanaman`, `kode`).
- Semua perilaku, teks menu, format angka, dan isi database tetap sama, sehingga tangkapan layar di makalah tetap valid.

### Catatan yang tidak diubah (bukan bug)

- `luas_total` di database adalah luas pekarangan, bukan luas terpakai. Ini benar, tetapi di menu 3 sebaiknya diberi judul "Luas Pekarangan".
- Berkas `jadwal_PTxxx.txt` tidak ikut terhapus saat periode dihapus. Ini sudah dijelaskan di makalah (Bab 4.4). Bila ingin otomatis, tambahkan `os.remove()` dengan pemeriksaan `os.path.exists()`.

## 3. Kode Python Hasil Revisi

Berkas: `PROYEK DASPRO/ProyekDaspro.py` (versi revisi, siap pakai, tanpa pustaka tambahan).
Versi lama diarsipkan di `PROYEK DASPRO/versi_awal/ProyekDaspro.py`.

Hasil uji yang sudah dijalankan:

| Skenario | Hasil |
| :--- | :--- |
| Luas `abc` lalu `2.5`; tanggal `29-02-2100` lalu `28-02-2028`; kode `SB` (salah), `ZZ` (salah), `SL`, `CB` | Input salah ditolak dengan pesan, periode tersimpan `PT001\|2028-02-28\|2.5\|SL:16,CB:3`, `jadwal_PT001.txt` dibuat |
| Tanggal `29-02-2100` | Ditolak ("Format salah atau tanggal tidak ada"), program lanjut |
| Database berisi `SL:abc` dan baris tanpa 4 kolom | Kedua baris dilewati dengan pesan, menu 3 tetap berjalan |
| Menu 2 kode `PT002` | Usia, panen tercepat dan terakhir, total hasil, total hemat tampil |
| Menu 3 hapus `PT002` | Dikonfirmasi, baris terhapus, program lanjut |
| Menu 2 kode `PT999` | Pesan "tidak ditemukan", kembali ke menu |
| Keluar lewat menu `0` | Exit code 0 |

Versi revisi sudah menggantikan program utama. Repo kini hanya punya satu program aktif, yaitu `PROYEK DASPRO/ProyekDaspro.py`. Versi sebelum revisi tetap tersimpan di `PROYEK DASPRO/versi_awal/ProyekDaspro.py` sebagai riwayat.

## 4. Saran Perbaikan Repository (Aspek 4)

Sudah diterapkan di `README.md`: penutupan code block yang terpotong, bagian **Struktur Repository**, **Cara Menjalankan**, **Skenario Pengujian**, **Pembagian Tugas**, dan **Batasan Program**.

Tambahan yang sebaiknya dilakukan tim:

1. **Bukti pengujian.** Simpan tangkapan layar ke `docs/pengujian/01-menu-utama.png`, `02-simpan-periode.png`, `03-pantau.png`, `04-hapus.png`, `05-jadwal.png`, lalu tautkan di tabel README. Tabel skenario tanpa bukti hanya bernilai sebagian.
2. **Uji negatif wajib ditampilkan.** Sertakan minimal: luas `abc`, tanggal `31-02-2026`, tanggal `29-02-2100`, alokasi melebihi sisa lahan, kode tanaman salah, database rusak. Inilah yang membedakan 15 dan 25 poin pada aspek 1.
3. **Riwayat commit.** Saat ini 8 commit pada satu hari, dua di antaranya `Add files via upload`. Untuk tugas berikutnya pakai pola `feat:`, `fix:`, `docs:` dan commit per fitur (contoh: `feat: tambah validasi tanggal kabisat`, `docs: lengkapi cara menjalankan`). Jangan unggah lewat web GitHub agar pesan commit bermakna.
4. **Bukti kolaborasi.** Tabel pembagian tugas di README harus cocok dengan `git shortlog -sne`. Saat ini kontribusi terkonsentrasi pada dua akun; pastikan anggota ketiga punya commit nyata (mis. bagian pengujian atau dokumentasi).
5. **Konsistensi berkas.** Hapus berkas sementara, samakan akhir baris (LF, bukan CRLF campuran), dan hindari dua berkas program dengan isi hampir sama di repo final.
6. **Tambahkan `requirements.txt`** (kosongkan isinya atau tulis `# hanya pustaka bawaan Python 3.10+`) dan tulis versi Python yang diuji di README. Ini kecil, tetapi menunjukkan kesiapan pakai.

## 5. Ringkasan

- Program sudah memenuhi kebutuhan proyek dan konsep dasarnya kuat (aspek 2 layak 25).
- Nilai utama yang hilang ada pada aspek 4: README terpotong dan tidak ada bukti pengujian.
- Tiga bug yang paling berbahaya: validasi kabisat 2100, berkas database tanpa validasi, dan tidak adanya guard `__main__`.
- Dengan kode revisi + README yang dilengkapi + bukti pengujian + commit yang rapi, total nilai realistis 93–100.
