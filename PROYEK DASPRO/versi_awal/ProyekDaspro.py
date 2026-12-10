# =============================================================
# PROYEK AKHIR DASAR PEMROGRAMAN
# Sistem Panduan Budidaya dan Kalkulator Estimasi Hasil Panen
# Pekarangan (SDGs 2 - Tanpa Kelaparan)
# FILE : pekarangan.py
# =============================================================
from datetime import datetime, timedelta

FILE_DB = "database_pekarangan.txt"   # 1 periode tanam = 1 baris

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
def angka_valid(teks):                      # "2" atau "2.5" -> True
    return teks.replace(".", "", 1).isdigit()


def tanggal_valid(teks):                    # format DD-MM-YYYY, tanpa try-except
    b = teks.split("-")
    if len(b) != 3 or not (b[0].isdigit() and b[1].isdigit() and b[2].isdigit()):
        return False
    hari, bulan, tahun = int(b[0]), int(b[1]), int(b[2])
    batas = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if tahun % 4 == 0:
        batas[1] = 29
    return 1 <= bulan <= 12 and 2000 <= tahun <= 2100 and 1 <= hari <= batas[bulan - 1]


def tanya(pertanyaan):                      # True bila pengguna menjawab y
    return input(pertanyaan).strip().lower() == "y"


def ke_cm2(m2):                             # m2 -> cm2 (bilangan bulat)
    return int(round(m2 * 10000))


def tgl(d):
    return d.strftime("%Y-%m-%d")


def rupiah(angka):                          # 26240 -> "Rp 26.240"
    return "Rp " + f"{round(angka):,}".replace(",", ".")


def hitung(kode, jumlah, mulai):            # luas, tanggal panen, kg, hemat
    t = TANAMAN[kode]
    kg = jumlah * t["hasil"]
    return jumlah * t["luas"], mulai + timedelta(days=t["panen"]), kg, kg * t["harga"]


# ---------------- FUNGSI DATABASE (FILE TEKS) ----------------
def baca_database():                        # list berisi [kode, tanggal, luas, tanaman]
    file = open(FILE_DB, "a")               # mode "a" membuat file bila belum ada
    file.close()
    file = open(FILE_DB, "r")
    baris_file = file.readlines()
    file.close()
    data = []
    for baris in baris_file:
        bagian = baris.strip().split("|")
        if len(bagian) == 4:
            data.append(bagian)
    return data


def ubah_ke_pilihan(teks):                  # "SL:5,CB:3" -> {"SL": 5, "CB": 3}
    pilihan = {}
    for item in teks.split(","):
        kode, jumlah = item.split(":")
        pilihan[kode] = int(jumlah)
    return pilihan


def buat_kode_periode(data):                # PT001, PT002, ...
    terbesar = 0
    for d in data:
        if int(d[0][2:]) > terbesar:
            terbesar = int(d[0][2:])
    return f"PT{terbesar + 1:03d}"


# ---------------- TAMPILAN ----------------
def tampilkan_daftar():
    print("-" * 76)
    print("Kode | Nama Tanaman  | Lahan/Pohon | Umur Panen | Hasil/Pohon | Harga/kg")
    for kode in TANAMAN:
        t = TANAMAN[kode]
        print(f"{kode:^4} | {t['nama']:<13} | {t['luas']:>8.2f} m2 | {t['panen']:>7} hari "
              f"| {t['hasil']:>8.3f} kg | {rupiah(t['harga'])}")
    print("-" * 76)


def tampilkan_rincian(pilihan, mulai, tampil_usia):
    total_bibit, total_luas, total_kg, total_hemat = 0, 0.0, 0.0, 0.0
    print("\n" + "=" * 60 + "\nRINCIAN RENCANA TANAM\n" + "=" * 60)
    nomor = 1
    for kode in pilihan:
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
            usia = (datetime.now() - mulai).days
            sisa = t["panen"] - usia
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
        print(f"   Info pupuk         : {t['info']}")
        if len(t["pupuk"]) == 0:
            print("   Pupuk susulan      : tidak ada (cukup pupuk dasar)")
        for hst in t["pupuk"]:
            print(f"   Pupuk {hst} HST        : {tgl(mulai + timedelta(days=hst))}")
        print(f"   Panduan singkat    : {t['panduan']}\n")
        nomor += 1
    print("-" * 60)
    print(f"TOTAL BIBIT          : {total_bibit} polybag")
    print(f"TOTAL LUAS TERPAKAI  : {total_luas:.2f} m2")
    print(f"TOTAL ESTIMASI HASIL : {total_kg:.2f} kg")
    print(f"TOTAL ESTIMASI HEMAT : {rupiah(total_hemat)}")
    print("-" * 60)


def buat_teks_jadwal(kode_periode, mulai, luas_total, pilihan):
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
    nama_file = "jadwal_" + kode_periode + ".txt"
    file = open(nama_file, "w")
    file.write(teks_jadwal)
    file.close()
    print(f">>> Teks jadwal disimpan di file: {nama_file}")


# ---------------- MENU ----------------
def menu_buat():
    print("\n=== MENU [1] SIMULASI & BUAT PERIODE TANAM BARU ===")
    while True:
        teks = input("Total luas pekarangan (m2), contoh 2.5 : ").strip()
        if angka_valid(teks) and float(teks) > 0:
            luas_total = float(teks)
            break
        print(">>> Masukkan angka lebih dari 0, contoh: 2 atau 2.5")
    while True:
        teks = input("Tanggal mulai tanam (DD-MM-YYYY, kosong = hari ini) : ").strip()
        if teks == "":
            mulai = datetime.now()
            break
        if tanggal_valid(teks):
            mulai = datetime.strptime(teks, "%d-%m-%Y")
            break
        print(">>> Format salah atau tanggal tidak ada. Contoh: 26-11-2026")

    # Pilih tanaman: luas dihitung dalam cm2 (bilangan bulat) agar pembagian akurat
    pilihan = {}
    sisa = ke_cm2(luas_total)
    terkecil = ke_cm2(TANAMAN["SL"]["luas"])
    for kode in TANAMAN:
        if ke_cm2(TANAMAN[kode]["luas"]) < terkecil:
            terkecil = ke_cm2(TANAMAN[kode]["luas"])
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
        if not angka_valid(teks):
            print(">>> Masukkan angka, contoh: 1 atau 0.5")
            continue
        per_pohon = ke_cm2(TANAMAN[kode]["luas"])
        jumlah = ke_cm2(float(teks)) // per_pohon          # rumus jumlah bibit
        if ke_cm2(float(teks)) > sisa:
            print(f">>> Lahan tidak cukup. Sisa lahan {sisa / 10000:.2f} m2.")
        elif jumlah < 1:
            print(f">>> Terlalu kecil. Minimal {TANAMAN[kode]['luas']:.2f} m2 untuk 1 polybag.")
        else:
            sisa = sisa - jumlah * per_pohon
            if kode in pilihan:
                pilihan[kode] = pilihan[kode] + jumlah
            else:
                pilihan[kode] = jumlah
            print(f">>> {TANAMAN[kode]['nama']} ditambahkan: {jumlah} polybag.")
            if not tanya("Tambah tanaman lain? (y/t) : "):
                break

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
    daftar = []
    for kode in pilihan:
        daftar.append(kode + ":" + str(pilihan[kode]))
    file = open(FILE_DB, "a")
    file.write(f"{kode_periode}|{tgl(mulai)}|{luas_total}|{','.join(daftar)}\n")
    file.close()
    print(f">>> BERHASIL DISIMPAN dengan kode periode: {kode_periode}")
    teks_jadwal = buat_teks_jadwal(kode_periode, mulai, luas_total, pilihan)
    print("\nBerikut teks jadwal siap copy-paste ke Gemini / Google Calendar:\n")
    print(teks_jadwal)
    simpan_jadwal(kode_periode, teks_jadwal)


def menu_pantau():
    print("\n=== MENU [2] PANTAU JADWAL & PROGRES TANAM ===")
    kode_cari = input("Masukkan kode periode (contoh PT001) : ").strip().upper()
    for kode, tanggal, luas, teks_tanaman in baca_database():
        if kode == kode_cari:
            mulai = datetime.strptime(tanggal, "%Y-%m-%d")
            pilihan = ubah_ke_pilihan(teks_tanaman)
            usia = (datetime.now() - mulai).days
            print(f"\nDETAIL PERIODE TANAM {kode}")
            print(f"Tanggal mulai tanam : {tgl(mulai)}")
            print(f"Tanggal hari ini    : {tgl(datetime.now())}")
            print(f"Usia tanaman        : {usia} hari setelah tanam")
            sisa_panen = []
            for k in pilihan:
                sisa_panen.append((TANAMAN[k]["panen"] - usia, TANAMAN[k]["nama"]))
            sisa_panen.sort()
            if sisa_panen[0][0] > 0:
                print(f"Panen tercepat      : {sisa_panen[0][0]} hari lagi ({sisa_panen[0][1]})")
            else:
                print(f"Panen tercepat      : {sisa_panen[0][1]} sudah siap panen")
            if sisa_panen[-1][0] > 0:
                print(f"Panen terakhir      : {sisa_panen[-1][0]} hari lagi ({sisa_panen[-1][1]})")
            tampilkan_rincian(pilihan, mulai, True)
            if tanya("Tampilkan ulang teks jadwal siap salin? (y/t) : "):
                teks_jadwal = buat_teks_jadwal(kode, mulai, float(luas), pilihan)
                print("\n" + teks_jadwal)
                if tanya("Simpan ulang teks jadwal ke file? (y/t) : "):
                    simpan_jadwal(kode, teks_jadwal)
            return
    print(f">>> Kode periode {kode_cari} tidak ditemukan. Lihat daftar lewat menu [3].")


def menu_hapus():
    print("\n=== MENU [3] DAFTAR PERIODE TERSIMPAN / HAPUS DATA ===")
    data = baca_database()
    if len(data) == 0:
        print(">>> Belum ada periode tersimpan. Buat dulu lewat menu [1].")
        return
    print(f"Jumlah periode tersimpan: {len(data)}")
    print("Kode  | Tanggal Mulai | Luas Total | Daftar Tanaman")
    for kode, tanggal, luas, teks_tanaman in data:
        pilihan = ubah_ke_pilihan(teks_tanaman)
        nama = []
        for k in pilihan:
            nama.append(f"{TANAMAN[k]['nama']} ({pilihan[k]} bibit)")
        print(f"{kode:<5} | {tanggal}    | {luas:>8} m2 | {', '.join(nama)}")

    kode_hapus = input("Kode periode yang ingin dihapus (kosong = batal) : ").strip().upper()
    if kode_hapus == "":
        return
    data_baru = []
    for d in data:
        if d[0] != kode_hapus:
            data_baru.append(d)
    if len(data_baru) == len(data):
        print(f">>> Kode periode {kode_hapus} tidak ditemukan.")
    elif tanya(f"Yakin ingin menghapus periode {kode_hapus}? (y/t) : "):
        file = open(FILE_DB, "w")
        for d in data_baru:
            file.write("|".join(d) + "\n")
        file.close()
        print(f">>> Periode {kode_hapus} berhasil dihapus dari {FILE_DB}.")
        print(f">>> File jadwal_{kode_hapus}.txt (jika ada) tidak ikut terhapus.")
    else:
        print(">>> Penghapusan dibatalkan.")


def menu_utama():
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
            break
        else:
            print(">>> Pilihan tidak ada. Silakan masukkan angka 0 sampai 3.")
            
menu_utama()