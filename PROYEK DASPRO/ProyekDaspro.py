# =============================================================
# PROYEK AKHIR DASAR PEMROGRAMAN
# Sistem Panduan Budidaya dan Kalkulator Estimasi Hasil Panen
# Pekarangan (SDGs 2 - Tanpa Kelaparan)
# FILE : ProyekDaspro.py
#
# Jalankan dengan: python ProyekDaspro.py
# =============================================================
"""Program CLI untuk merencanakan budidaya tanaman pangan di pekarangan.

Fitur: simulasi periode tanam, estimasi panen, pemantauan progres,
daftar/hapus periode, dan ekspor teks jadwal perawatan.
"""
import math
from datetime import datetime, timedelta

FILE_DB = "database_pekarangan.txt"      # 1 periode tanam = 1 baris
FORMAT_TANGGAL_INPUT = "%d-%m-%Y"        # DD-MM-YYYY (masukan pengguna)
FORMAT_TANGGAL_SIMPAN = "%Y-%m-%d"       # YYYY-MM-DD (isi berkas/jadwal)
PEMISAH_DATA = "|"
PEMISAH_ITEM = ","
PEMISAH_JUMLAH = ":"

# luas = m2 per polybag, panen = umur panen (HST), hasil = kg per polybag,
# pupuk = hari pupuk susulan (HST), harga = Rp per kg
TANAMAN = {
    "SL": {"nama": "Selada", "luas": 0.06, "panen": 42, "hasil": 0.082, "pupuk": [], "harga": 20000,
           "siram": "2x sehari (pagi dan sore)",
           "info": "Kotoran ayam fermentasi 7 hari sebelum tanam (tanpa pupuk susulan)",
           "panduan": "Semai 2-3 minggu, pindah ke polybag 25x25 cm sebelum jam 09.00 atau setelah jam 15.00."},
    "CB": {"nama": "Cabai Rawit", "luas": 0.20, "panen": 105, "hasil": 0.086, "pupuk": [35], "harga": 80000,
           "siram": "2x sehari (pagi dan sore)",
           "info": "Pupuk kandang kambing, bokashi, dan NPK fase pembungaan",
           "panduan": "Semai benih lalu pindah ke polybag 50x40 cm di area matahari penuh."},
    "MT": {"nama": "Mentimun", "luas": 0.16, "panen": 40, "hasil": 0.148, "pupuk": [14, 28], "harga": 15000,
           "siram": "2x sehari (pagi dan sore)",
           "info": "Pupuk kandang ayam dan NPK Mutiara",
           "panduan": "Tanam langsung di polybag diameter 40 cm, pangkas pucuk pada 20 HST."},
    "SW": {"nama": "Sawi Hijau", "luas": 0.12, "panen": 28, "hasil": 0.260, "pupuk": [14], "harga": 12000,
           "siram": "2x sehari (pagi dan sore)",
           "info": "Pupuk Nitrogen dan pupuk kandang",
           "panduan": "Semai lalu pindah ke polybag 35x35 cm, butuh sinar matahari 10-15 jam/hari."},
    "BH": {"nama": "Bayam Hijau", "luas": 0.02, "panen": 27, "hasil": 0.0163, "pupuk": [21], "harga": 16000,
           "siram": "2x sehari (pagi dan sore)",
           "info": "Kocor pupuk NPK 16-16-16 (5 g/L)",
           "panduan": "Sebar benih langsung dalam alur tanam berjarak 15 cm."},
    "BM": {"nama": "Bayam Merah", "luas": 0.02, "panen": 29, "hasil": 0.0135, "pupuk": [21], "harga": 22000,
           "siram": "2x sehari (pagi dan sore)",
           "info": "Kocor pupuk NPK 16-16-16 (5 g/L)",
           "panduan": "Sebar benih langsung dalam alur tanam berjarak 15 cm."},
    "BD": {"nama": "Bawang Daun", "luas": 0.04, "panen": 75, "hasil": 0.055, "pupuk": [21, 42], "harga": 28000,
           "siram": "1x sehari hingga tanah lembap",
           "info": "Urea, SP-36, dan KCl (21 HST) serta Urea susulan (42 HST)",
           "panduan": "Tanam bibit anakan (potong ujung daun/akar hingga 15 cm) sedalam 5 cm."},
    "BR": {"nama": "Bawang Merah", "luas": 0.05, "panen": 60, "hasil": 0.033, "pupuk": [], "harga": 42000,
           "siram": "2x sehari (pagi dan sore)",
           "info": "Media topsoil + pupuk guano 2:1 (tanpa pupuk susulan)",
           "panduan": "Tanam umbi tegak (2/3 bagian terbenam) di polybag 20x25 cm."},
    "TR": {"nama": "Terong Ungu", "luas": 0.12, "panen": 65, "hasil": 0.160, "pupuk": [14, 35, 56], "harga": 17000,
           "siram": "2x sehari (pagi dan sore)",
           "info": "Urea, SP-36, dan KCl 3 tahap (atau air limbah lele 1x/minggu)",
           "panduan": "Semai lalu pindah bibit ke polybag 35x35 cm."},
    "TM": {"nama": "Tomat Sayur", "luas": 0.25, "panen": 70, "hasil": 0.800, "pupuk": [10, 24, 44], "harga": 12000,
           "siram": "2x sehari (pagi dan sore) tanpa genangan",
           "info": "Pupuk ZA (10, 24, 44 HST) dan KCl (24 & 44 HST)",
           "panduan": "Semai, sapih umur 7-10 hari, pindah tanam umur 30-35 hari jarak 50x50 cm."},
}


# ---------------- FUNGSI BANTUAN ----------------
def angka_valid(teks):
    """Kembalikan True bila teks dapat dibaca sebagai angka berhingga."""
    try:
        nilai = float(teks)
    except ValueError:
        return False
    return math.isfinite(nilai)


def tahun_kabisat(tahun):
    """Kembalikan True bila tahun termasuk tahun kabisat (aturan Gregorian)."""
    return (tahun % 4 == 0 and tahun % 100 != 0) or tahun % 400 == 0


def jumlah_hari(bulan, tahun):
    """Kembalikan jumlah hari pada bulan (1-12) untuk tahun tertentu."""
    batas = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if bulan == 2 and tahun_kabisat(tahun):
        return 29
    return batas[bulan - 1]


def tanggal_bagian_valid(hari, bulan, tahun):
    """Periksa rentang tahun, bulan, dan hari dalam satu tanggal."""
    if not (2000 <= tahun <= 2100 and 1 <= bulan <= 12):
        return False
    return 1 <= hari <= jumlah_hari(bulan, tahun)


def tanggal_valid(teks):
    """Kembalikan True bila teks berformat DD-MM-YYYY dan tanggalnya ada."""
    bagian = teks.split("-")
    if len(bagian) != 3 or not all(b.isdigit() for b in bagian):
        return False
    return tanggal_bagian_valid(int(bagian[0]), int(bagian[1]), int(bagian[2]))


def tanggal_simpan_valid(teks):
    """Kembalikan True bila teks berformat YYYY-MM-DD dan tanggalnya ada."""
    bagian = teks.split("-")
    if len(bagian) != 3 or not all(b.isdigit() for b in bagian):
        return False
    return tanggal_bagian_valid(int(bagian[2]), int(bagian[1]), int(bagian[0]))


def tanya(pertanyaan):
    """Kembalikan True bila pengguna menjawab y."""
    return input(pertanyaan).strip().lower() == "y"


def ke_cm2(m2):
    """Ubah luas meter persegi menjadi sentimeter persegi (bilangan bulat)."""
    return int(round(m2 * 10000))


def tgl(d):
    """Ubah objek tanggal menjadi teks YYYY-MM-DD."""
    return d.strftime(FORMAT_TANGGAL_SIMPAN)


def rupiah(angka):
    """Format angka menjadi teks rupiah, contoh 26240 -> 'Rp 26.240'."""
    return "Rp " + f"{round(angka):,}".replace(",", ".")


def hitung(kode, jumlah, mulai):
    """Hitung luas terpakai, tanggal panen, bobot (kg), dan penghematan."""
    t = TANAMAN[kode]
    kg = jumlah * t["hasil"]
    return jumlah * t["luas"], mulai + timedelta(days=t["panen"]), kg, kg * t["harga"]


# ---------------- FUNGSI DATABASE (FILE TEKS) ----------------
def pastikan_file_db():
    """Buat berkas database kosong bila belum ada."""
    with open(FILE_DB, "a", encoding="utf-8"):
        pass


def ubah_ke_pilihan(teks):
    """Ubah 'SL:5,CB:3' menjadi {'SL': 5, 'CB': 3}.

    Kembalikan None bila format atau kode tanaman tidak sah.
    """
    pilihan = {}
    for item in teks.split(PEMISAH_ITEM):
        bagian = item.split(PEMISAH_JUMLAH)
        if len(bagian) != 2:
            return None
        kode, jumlah = bagian[0].strip(), bagian[1].strip()
        if kode not in TANAMAN or not jumlah.isdigit() or int(jumlah) < 1:
            return None
        pilihan[kode] = pilihan.get(kode, 0) + int(jumlah)
    return pilihan or None


def baca_database():
    """Baca berkas database menjadi list [kode, tanggal, luas, teks_tanaman].

    Baris yang rusak dilewati dengan pesan, sehingga program tidak berhenti.
    """
    pastikan_file_db()
    data = []
    with open(FILE_DB, "r", encoding="utf-8") as file:
        for nomor, baris in enumerate(file, start=1):
            bagian = baris.strip().split(PEMISAH_DATA)
            if len(bagian) != 4:
                print(f">>> Baris {nomor} pada {FILE_DB} dilewati (jumlah kolom salah).")
                continue
            kode, tanggal, luas, teks_tanaman = bagian
            kode_sah = kode.startswith("PT") and kode[2:].isdigit()
            if not (kode_sah and tanggal_simpan_valid(tanggal)
                    and angka_valid(luas) and float(luas) > 0
                    and ubah_ke_pilihan(teks_tanaman) is not None):
                print(f">>> Baris {nomor} pada {FILE_DB} dilewati (isi tidak sah).")
                continue
            data.append(bagian)
    return data


def tulis_database(data):
    """Tulis ulang seluruh isi berkas database dari list periode."""
    with open(FILE_DB, "w", encoding="utf-8") as file:
        for d in data:
            file.write(PEMISAH_DATA.join(d) + "\n")


def simpan_periode(kode_periode, mulai, luas_total, pilihan):
    """Tambahkan satu periode tanam baru ke akhir berkas database."""
    daftar = [f"{kode}:{pilihan[kode]}" for kode in pilihan]
    baris = PEMISAH_DATA.join([kode_periode, tgl(mulai), str(luas_total), PEMISAH_ITEM.join(daftar)])
    with open(FILE_DB, "a", encoding="utf-8") as file:
        file.write(baris + "\n")


def buat_kode_periode(data):
    """Buat kode periode berikutnya (PT001, PT002, ...) dari data tersimpan."""
    terbesar = 0
    for d in data:
        nomor = d[0][2:]
        if nomor.isdigit():
            terbesar = max(terbesar, int(nomor))
    return f"PT{terbesar + 1:03d}"


def cari_periode(data, kode_cari):
    """Cari satu periode pada list database berdasarkan kodenya."""
    for d in data:
        if d[0] == kode_cari:
            return d
    return None


# ---------------- TAMPILAN ----------------
def tampilkan_daftar():
    """Tampilkan tabel 10 tanaman beserta parameternya."""
    print("-" * 76)
    print("Kode | Nama Tanaman  | Lahan/Pohon | Umur Panen | Hasil/Pohon | Harga/kg")
    for kode in TANAMAN:
        t = TANAMAN[kode]
        print(f"{kode:^4} | {t['nama']:<13} | {t['luas']:>8.2f} m2 | {t['panen']:>7} hari "
              f"| {t['hasil']:>8.3f} kg | {rupiah(t['harga'])}")
    print("-" * 76)


def tampilkan_usia(mulai, umur_panen):
    """Tampilkan usia tanaman dan sisa hari menuju panen."""
    usia = (datetime.now() - mulai).days
    sisa = umur_panen - usia
    if usia < 0:
        print(f"   Usia tanaman       : belum mulai tanam ({-usia} hari lagi)")
    else:
        print(f"   Usia tanaman       : {usia} hari setelah tanam")
    if sisa > 0:
        print(f"   Sisa menuju panen  : {sisa} hari lagi")
    elif sisa == 0:
        print("   Sisa menuju panen  : PANEN HARI INI")
    else:
        print(f"   Sisa menuju panen  : sudah lewat {-sisa} hari (siap panen)")


def tampilkan_rincian(pilihan, mulai, tampil_usia):
    """Tampilkan rincian rencana tanam beserta totalnya."""
    total_bibit, total_luas, total_kg, total_hemat = 0, 0.0, 0.0, 0.0
    print("\n" + "=" * 60 + "\nRINCIAN RENCANA TANAM\n" + "=" * 60)
    for nomor, kode in enumerate(pilihan, start=1):
        t = TANAMAN[kode]
        luas, panen, kg, hemat = hitung(kode, pilihan[kode], mulai)
        total_bibit += pilihan[kode]
        total_luas += luas
        total_kg += kg
        total_hemat += hemat
        print(f"{nomor}. {t['nama']} ({kode})")
        print(f"   Jumlah bibit       : {pilihan[kode]} polybag")
        print(f"   Luas terpakai      : {luas:.2f} m2")
        print(f"   Estimasi panen     : {tgl(panen)} (umur {t['panen']} hari)")
        print(f"   Estimasi hasil     : {kg:.2f} kg")
        print(f"   Estimasi hemat     : {rupiah(hemat)}")
        print(f"   Jadwal penyiraman  : {t['siram']}")
        if tampil_usia:
            tampilkan_usia(mulai, t["panen"])
        print(f"   Info pupuk         : {t['info']}")
        if len(t["pupuk"]) == 0:
            print("   Pupuk susulan      : tidak ada (cukup pupuk dasar)")
        for hst in t["pupuk"]:
            print(f"   Pupuk {hst} HST        : {tgl(mulai + timedelta(days=hst))}")
        print(f"   Panduan singkat    : {t['panduan']}\n")
    print("-" * 60)
    print(f"TOTAL BIBIT          : {total_bibit} polybag")
    print(f"TOTAL LUAS TERPAKAI  : {total_luas:.2f} m2")
    print(f"TOTAL ESTIMASI HASIL : {total_kg:.2f} kg")
    print(f"TOTAL ESTIMASI HEMAT : {rupiah(total_hemat)}")
    print("-" * 60)


def buat_teks_jadwal(kode_periode, mulai, luas_total, pilihan):
    """Susun teks jadwal perawatan siap salin untuk satu periode tanam."""
    garis = "=" * 60
    teks = [garis, f"JADWAL BUDIDAYA PEKARANGAN - {kode_periode}",
            f"Dibuat tanggal      : {tgl(datetime.now())}", garis,
            f"Tanggal mulai tanam : {tgl(mulai)}",
            f"Luas pekarangan     : {luas_total:.2f} m2", ""]
    total_kg, total_hemat = 0.0, 0.0
    for kode in pilihan:
        t = TANAMAN[kode]
        luas, panen, kg, hemat = hitung(kode, pilihan[kode], mulai)
        total_kg += kg
        total_hemat += hemat
        teks.append(f"{t['nama']} ({pilihan[kode]} polybag)")
        teks.append(f"- {tgl(mulai)} s/d {tgl(panen)} : Siram {t['siram']}")
        for hst in t["pupuk"]:
            teks.append(f"- {tgl(mulai + timedelta(days=hst))} ({hst} HST) : Pemupukan - {t['info']}")
        teks.append(f"- {tgl(panen)} : Panen, estimasi {kg:.2f} kg")
    teks += ["", f"Total estimasi hasil : {total_kg:.2f} kg",
             f"Total estimasi hemat : {rupiah(total_hemat)}", garis]
    return "\n".join(teks)


def simpan_jadwal(kode_periode, teks_jadwal):
    """Simpan teks jadwal ke berkas jadwal_PTxxx.txt."""
    nama_file = "jadwal_" + kode_periode + ".txt"
    with open(nama_file, "w", encoding="utf-8") as file:
        file.write(teks_jadwal)
    print(f">>> Teks jadwal disimpan di file: {nama_file}")


# ---------------- MASUKAN PENGGUNA ----------------
def minta_luas_total():
    """Minta luas pekarangan (m2) yang lebih dari 0."""
    while True:
        teks = input("Total luas pekarangan (m2), contoh 2.5 : ").strip()
        if angka_valid(teks) and float(teks) > 0:
            return float(teks)
        print(">>> Masukkan angka lebih dari 0, contoh: 2 atau 2.5")


def minta_tanggal_mulai():
    """Minta tanggal mulai tanam; kosong berarti hari ini."""
    while True:
        teks = input("Tanggal mulai tanam (DD-MM-YYYY, kosong = hari ini) : ").strip()
        if teks == "":
            return datetime.now()
        if tanggal_valid(teks):
            return datetime.strptime(teks, FORMAT_TANGGAL_INPUT)
        print(">>> Format salah atau tanggal tidak ada. Contoh: 26-11-2026")


def pilih_tanaman(luas_total):
    """Minta pilihan tanaman dan alokasi lahan.

    Kembalikan pasangan (pilihan, sisa) dalam cm2.
    """
    pilihan = {}
    sisa = ke_cm2(luas_total)
    terkecil = min(ke_cm2(TANAMAN[kode]["luas"]) for kode in TANAMAN)
    while sisa >= terkecil:
        print(f"\nSisa lahan: {sisa / 10000:.2f} m2")
        tampilkan_daftar()
        kode = input("Kode tanaman (contoh SL), atau SELESAI : ").strip().upper()
        if kode == "SELESAI":
            break
        if kode not in TANAMAN:
            print(">>> Kode tanaman tidak ada di daftar.")
            continue
        teks = input(f"Luas alokasi {TANAMAN[kode]['nama']} (m2), B = batal : ").strip()
        if teks.upper() == "B":
            continue
        if not angka_valid(teks) or float(teks) <= 0:
            print(">>> Masukkan angka lebih dari 0, contoh: 1 atau 0.5")
            continue
        per_pohon = ke_cm2(TANAMAN[kode]["luas"])
        luas_alokasi = ke_cm2(float(teks))
        jumlah = luas_alokasi // per_pohon           # rumus jumlah bibit
        if luas_alokasi > sisa:
            print(f">>> Lahan tidak cukup. Sisa lahan {sisa / 10000:.2f} m2.")
        elif jumlah < 1:
            print(f">>> Terlalu kecil. Minimal {TANAMAN[kode]['luas']:.2f} m2 untuk 1 polybag.")
        else:
            sisa -= jumlah * per_pohon
            pilihan[kode] = pilihan.get(kode, 0) + jumlah
            print(f">>> {TANAMAN[kode]['nama']} ditambahkan: {jumlah} polybag.")
            if not tanya("Tambah tanaman lain? (y/t) : "):
                break
    return pilihan, sisa


# ---------------- MENU ----------------
def menu_buat():
    """Menu 1: simulasi dan pembuatan periode tanam baru."""
    print("\n=== MENU [1] SIMULASI & BUAT PERIODE TANAM BARU ===")
    luas_total = minta_luas_total()
    mulai = minta_tanggal_mulai()
    pilihan, sisa = pilih_tanaman(luas_total)

    if len(pilihan) == 0:
        print(">>> Tidak ada tanaman dipilih. Kembali ke menu utama.")
        return
    print("\n=== RINGKASAN SIMULASI ===")
    print(f"Tanggal mulai tanam : {tgl(mulai)}")
    print(f"Luas pekarangan     : {luas_total:.2f} m2")
    print(f"Sisa lahan          : {sisa / 10000:.2f} m2")
    tampilkan_rincian(pilihan, mulai, False)

    if not tanya("\nApakah Anda siap menanam sesuai rencana di atas? (y/t) : "):
        print(">>> Simulasi DIBATALKAN. Tidak ada data yang disimpan.")
        return
    kode_periode = buat_kode_periode(baca_database())
    simpan_periode(kode_periode, mulai, luas_total, pilihan)
    print(f">>> BERHASIL DISIMPAN dengan kode periode: {kode_periode}")
    teks_jadwal = buat_teks_jadwal(kode_periode, mulai, luas_total, pilihan)
    print("\nBerikut teks jadwal siap copy-paste ke Gemini / Google Calendar:\n")
    print(teks_jadwal)
    simpan_jadwal(kode_periode, teks_jadwal)


def menu_pantau():
    """Menu 2: pantau jadwal dan progres satu periode tanam."""
    print("\n=== MENU [2] PANTAU JADWAL & PROGRES TANAM ===")
    kode_cari = input("Masukkan kode periode (contoh PT001) : ").strip().upper()
    periode = cari_periode(baca_database(), kode_cari)
    if periode is None:
        print(f">>> Kode periode {kode_cari} tidak ditemukan. Lihat daftar lewat menu [3].")
        return

    kode, tanggal, luas, teks_tanaman = periode
    mulai = datetime.strptime(tanggal, FORMAT_TANGGAL_SIMPAN)
    pilihan = ubah_ke_pilihan(teks_tanaman)
    usia = (datetime.now() - mulai).days
    print(f"\nDETAIL PERIODE TANAM {kode}")
    print(f"Tanggal mulai tanam : {tgl(mulai)}")
    print(f"Tanggal hari ini    : {tgl(datetime.now())}")
    print(f"Usia tanaman        : {usia} hari setelah tanam")

    sisa_panen = sorted((TANAMAN[k]["panen"] - usia, TANAMAN[k]["nama"]) for k in pilihan)
    sisa_tercepat, nama_tercepat = sisa_panen[0]
    if sisa_tercepat > 0:
        print(f"Panen tercepat      : {sisa_tercepat} hari lagi ({nama_tercepat})")
    elif sisa_tercepat == 0:
        print(f"Panen tercepat      : PANEN HARI INI ({nama_tercepat})")
    else:
        print(f"Panen tercepat      : {nama_tercepat} sudah siap panen")
    sisa_terakhir, nama_terakhir = sisa_panen[-1]
    if sisa_terakhir > 0:
        print(f"Panen terakhir      : {sisa_terakhir} hari lagi ({nama_terakhir})")
    elif sisa_terakhir == 0:
        print(f"Panen terakhir      : PANEN HARI INI ({nama_terakhir})")
    else:
        print(f"Panen terakhir      : {nama_terakhir} sudah siap panen")

    tampilkan_rincian(pilihan, mulai, True)
    if tanya("Tampilkan ulang teks jadwal siap salin? (y/t) : "):
        teks_jadwal = buat_teks_jadwal(kode, mulai, float(luas), pilihan)
        print("\n" + teks_jadwal)
        if tanya("Simpan ulang teks jadwal ke file? (y/t) : "):
            simpan_jadwal(kode, teks_jadwal)


def menu_hapus():
    """Menu 3: tampilkan daftar periode dan hapus satu periode."""
    print("\n=== MENU [3] DAFTAR PERIODE TERSIMPAN / HAPUS DATA ===")
    data = baca_database()
    if len(data) == 0:
        print(">>> Belum ada periode tersimpan. Buat dulu lewat menu [1].")
        return
    print(f"Jumlah periode tersimpan: {len(data)}")
    print("Kode  | Tanggal Mulai | Luas Total | Daftar Tanaman")
    for kode, tanggal, luas, teks_tanaman in data:
        pilihan = ubah_ke_pilihan(teks_tanaman)
        nama = [f"{TANAMAN[k]['nama']} ({pilihan[k]} bibit)" for k in pilihan]
        print(f"{kode:<5} | {tanggal}    | {luas:>8} m2 | {', '.join(nama)}")

    kode_hapus = input("Kode periode yang ingin dihapus (kosong = batal) : ").strip().upper()
    if kode_hapus == "":
        return
    if cari_periode(data, kode_hapus) is None:
        print(f">>> Kode periode {kode_hapus} tidak ditemukan.")
        return
    if not tanya(f"Yakin ingin menghapus periode {kode_hapus}? (y/t) : "):
        print(">>> Penghapusan dibatalkan.")
        return
    data_baru = [d for d in data if d[0] != kode_hapus]
    tulis_database(data_baru)
    print(f">>> Periode {kode_hapus} berhasil dihapus dari {FILE_DB}.")
    print(f">>> File jadwal_{kode_hapus}.txt (jika ada) tidak ikut terhapus.")


def menu_utama():
    """Tampilkan menu utama sampai pengguna memilih keluar (0)."""
    while True:
        print("\n" + "=" * 60)
        print("   SISTEM PANDUAN BUDIDAYA & KALKULATOR HASIL PANEN")
        print("   PEKARANGAN  -  SDGs 2 (Tanpa Kelaparan)")
        print("=" * 60)
        print("   [1] Simulasi & Buat Periode Tanam Baru")
        print("   [2] Pantau Jadwal & Progres Tanam (Input Kode Periode)")
        print("   [3] Lihat Semua Periode Tersimpan / Hapus Data")
        print("   [0] Keluar")
        pilihan_menu = input("Pilih menu (0-3) : ").strip()
        if pilihan_menu == "1":
            menu_buat()
        elif pilihan_menu == "2":
            menu_pantau()
        elif pilihan_menu == "3":
            menu_hapus()
        elif pilihan_menu == "0":
            print("Terima kasih sudah memakai program ini.")
            return
        else:
            print(">>> Pilihan tidak ada. Silakan masukkan angka 0 sampai 3.")


if __name__ == "__main__":
    menu_utama()
