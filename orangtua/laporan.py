from datetime import datetime

from umum.login import clear_terminal
from orangtua.beranda import (baca_tabel, baca_anak, hitung_mingguan, hitung_persen,
                              format_durasi, progress_bar, garis, baris,
                              FILE_PENGGUNAAN, LEBAR, HARI)

# Format penggunaan.txt (kolom ke-5 "jam" ditambahkan untuk Laporan):
#   id anak | tanggal | kategori | menit | jam mulai
#   contoh: 1 | 2026-12-11 | Edukasi | 12 | 10:15
# Kalau kolom jam tidak ada, dianggap jam 12:00.

KATEGORI = ["Edukasi", "Produktif", "Sosial", "Hiburan", "Game", "Lainnya"]

# Aturan jam (sementara ditulis di sini; nanti bisa dibaca dari aturan.txt milik Zaidan)
TIDUR_MULAI = "21:00"
TIDUR_SELESAI = "05:30"
TENANG_MULAI = "19:00"
TENANG_SELESAI = "20:00"


# ---------- Ambil dan hitung data ----------

def ambil_jam(data):
    # satu baris penggunaan -> teks jam, contoh "10:15"
    if len(data) >= 5:
        return data[4]
    return "12:00"


def pilih_data(id_anak, data_pakai, periode):
    # periode = "hari" (hari ini saja) atau "minggu" (Senin sampai hari ini)
    hasil = []

    sekarang = datetime.now()
    hari_ini = datetime(sekarang.year, sekarang.month, sekarang.day)

    for data in data_pakai:
        if data[0] != id_anak:
            continue                      # bukan milik anak ini, lewati

        tgl = data[1]
        tanggal = datetime(int(tgl[0:4]), int(tgl[5:7]), int(tgl[8:10]))
        selisih = (hari_ini - tanggal).days

        if periode == "hari" and selisih == 0:
            hasil.append(data)
        elif periode == "minggu" and selisih >= 0 and selisih <= hari_ini.weekday():
            hasil.append(data)

    return hasil


def total_menit(rows):
    total = 0
    for data in rows:
        total = total + int(data[3])
    return total


def menit_per_jam(rows):
    # list 24 angka: menit pemakaian di tiap jam (jam 00 sampai 23)
    hasil = [0] * 24
    for data in rows:
        jam = int(ambil_jam(data)[0:2])
        hasil[jam] = hasil[jam] + int(data[3])
    return hasil


def total_per_kategori(rows):
    # dictionary: {"Edukasi": 28, "Game": 19, ...}
    hasil = {}
    for nama in KATEGORI:
        hasil[nama] = 0

    for data in rows:
        nama = data[2]
        if nama not in KATEGORI:
            nama = "Lainnya"
        hasil[nama] = hasil[nama] + int(data[3])

    return hasil


def jumlah_kategori(rows):
    # berapa macam kategori yang dipakai
    dipakai = []
    for data in rows:
        if data[2] not in dipakai:
            dipakai.append(data[2])
    return len(dipakai)


def jam_pertama(rows):
    if len(rows) == 0:
        return "-"
    paling_awal = ambil_jam(rows[0])
    for data in rows:
        if ambil_jam(data) < paling_awal:     # teks "HH:MM" bisa dibandingkan langsung
            paling_awal = ambil_jam(data)
    return paling_awal


def jam_terakhir(rows):
    if len(rows) == 0:
        return "-"
    paling_akhir = ambil_jam(rows[0])
    for data in rows:
        if ambil_jam(data) > paling_akhir:
            paling_akhir = ambil_jam(data)
    return paling_akhir


def menit_malam(rows):
    # menit pemakaian di waktu tidur (21:00 sampai 05:30)
    total = 0
    for data in rows:
        jam = ambil_jam(data)
        if jam >= TIDUR_MULAI or jam < TIDUR_SELESAI:
            total = total + int(data[3])
    return total


def pelanggaran_tenang(rows):
    # berapa kali anak memakai layar di waktu tenang (19:00 sampai 20:00)
    jumlah = 0
    for data in rows:
        jam = ambil_jam(data)
        if jam >= TENANG_MULAI and jam < TENANG_SELESAI:
            jumlah = jumlah + 1
    return jumlah


# ---------- Gambar grafik ----------

def gambar_per_jam(per_jam):
    # Grafik batang 24 jam, tinggi 4 tingkat
    tinggi = 4
    maks = 1
    for nilai in per_jam:
        if nilai > maks:
            maks = nilai

    batang = []
    for nilai in per_jam:
        t = nilai * tinggi // maks
        if nilai > 0 and t == 0:
            t = 1
        batang.append(t)

    for level in range(tinggi, 0, -1):
        teks = "    "
        for t in batang:
            if t >= level:
                teks = teks + "█ "
            else:
                teks = teks + "  "
        baris(teks)

    # satu kotak = 2 huruf, jadi jam 06 jatuh di 12 huruf setelah jam 00, dst.
    baris("    " + "00".ljust(12) + "06".ljust(12) + "12".ljust(12) + "18".ljust(12) + "24")


def gambar_jam_sibuk(per_jam):
    # Strip 24 kotak: makin gelap = makin sering dipakai
    tingkat = [" ", "░", "▒", "▓", "█"]
    maks = 1
    for nilai in per_jam:
        if nilai > maks:
            maks = nilai

    teks = "    "
    for nilai in per_jam:
        i = nilai * 4 // maks
        if nilai > 0 and i == 0:
            i = 1
        teks = teks + tingkat[i] * 2

    baris(teks)
    baris("    " + "00".ljust(12) + "06".ljust(12) + "12".ljust(12) + "18".ljust(12) + "24")


def gambar_menit_per_hari(total_mingguan, batas):
    # Grafik batang Sen sampai Min + garis batas harian (seperti desain)
    tinggi = 6
    maks = batas
    for nilai in total_mingguan:
        if nilai > maks:
            maks = nilai
    if maks == 0:
        maks = 1

    batang = []
    for nilai in total_mingguan:
        t = nilai * tinggi // maks
        if nilai > 0 and t == 0:
            t = 1
        batang.append(t)

    level_batas = batas * tinggi // maks
    if level_batas < 1:
        level_batas = 1

    for level in range(tinggi, 0, -1):
        if level == level_batas:
            teks = "  Batas "
        else:
            teks = "        "

        for t in batang:
            if t >= level:
                teks = teks + " ███ "
            elif level == level_batas:
                teks = teks + "-----"
            else:
                teks = teks + "     "
        baris(teks)

    teks = "        "
    for nama in HARI:
        teks = teks + " " + nama + " "
    baris(teks)

    teks = "  menit "
    for nilai in total_mingguan:
        teks = teks + (" " + str(nilai)).ljust(5)
    baris(teks)


def gambar_kategori(per_kategori):
    # Satu baris per kategori: nama, bar, persen dari total
    total = 0
    for nama in KATEGORI:
        total = total + per_kategori[nama]

    for nama in KATEGORI:
        persen = hitung_persen(per_kategori[nama], total)
        baris("  " + nama.ljust(10) + progress_bar(persen, 24) + " " + str(persen) + "%")


# ---------- Dua tampilan: Hari Ini dan 7 Hari ----------

def layar_hari_ini(anak, data_pakai):
    rows = pilih_data(anak["id"], data_pakai, "hari")
    pakai = total_menit(rows)
    persen = hitung_persen(pakai, anak["batas"])
    sisa = anak["batas"] - pakai
    if sisa < 0:
        sisa = 0

    # Ringkasan
    kanan = str(persen) + "%  "
    teks = "  " + format_durasi(pakai) + " / " + format_durasi(anak["batas"])
    baris(teks.ljust(LEBAR - len(kanan)) + kanan)
    baris("  [" + progress_bar(persen) + "]")
    baris("  " + str(jumlah_kategori(rows)) + " kategori      Sisa " + format_durasi(sisa))
    garis()

    # Per jam
    baris("  Per jam")
    gambar_per_jam(menit_per_jam(rows))
    garis()

    # Tiga kotak kecil
    baris("  Pertama " + jam_pertama(rows)
          + "    Terakhir " + jam_terakhir(rows)
          + "    Malam " + format_durasi(menit_malam(rows)))
    garis()

    # Waktu tenang
    kanan = str(pelanggaran_tenang(rows)) + " pelanggaran  "
    baris("  Waktu tenang".ljust(LEBAR - len(kanan)) + kanan)
    garis()


def layar_7_hari(anak, data_pakai):
    rows = pilih_data(anak["id"], data_pakai, "minggu")

    # Menit per hari
    baris("  Menit per hari")
    gambar_menit_per_hari(hitung_mingguan([anak["id"]], data_pakai), anak["batas"])
    garis()

    # Jam tersibuk
    baris("  Jam tersibuk")
    gambar_jam_sibuk(menit_per_jam(rows))
    garis()

    # Tiga kotak kecil
    baris("  Mulai " + jam_pertama(rows)
          + "    Malam " + format_durasi(menit_malam(rows))
          + "    Tenang " + str(pelanggaran_tenang(rows)) + "x")
    garis()

    # Persentase per kategori
    baris("  Penggunaan per kategori")
    gambar_kategori(total_per_kategori(rows))
    garis()


# ---------- Layar Laporan ----------

def pilih_anak(anak_list):
    # Kembalikan satu anak (dictionary), atau None kalau orang tua memilih kembali
    if len(anak_list) == 1:
        return anak_list[0]       # cuma satu anak, langsung dipakai

    while True:
        clear_terminal()
        print("|" + "=" * LEBAR + "|")
        baris("  Laporan untuk siapa?")
        print("|" + "=" * LEBAR + "|")

        nomor_valid = []
        for i in range(len(anak_list)):
            baris("  " + str(i + 1) + ". " + anak_list[i]["nama"])
            nomor_valid.append(str(i + 1))
        garis()

        pilihan = input("\nPilih nomor anak, Enter untuk kembali: ").strip()

        if pilihan == "":
            return None
        elif pilihan in nomor_valid:
            return anak_list[int(pilihan) - 1]
        else:
            print("Pilihan tidak valid!")
            input("Tekan Enter untuk lanjut...")


def tampilkan_laporan(username):
    anak_list = baca_anak(username)

    if len(anak_list) == 0:
        print("\nBelum ada profil anak, laporan belum bisa ditampilkan.")
        input("Tekan Enter untuk kembali...")
        return

    anak = pilih_anak(anak_list)
    if anak is None:
        return

    periode = "hari"      # tab yang sedang dipilih

    while True:
        clear_terminal()
        data_pakai = baca_tabel(FILE_PENGGUNAAN, 4)

        print("|" + "=" * LEBAR + "|")
        baris("  Laporan - " + anak["nama"])
        print("|" + "=" * LEBAR + "|")

        if periode == "hari":
            baris("  [1. Hari Ini]    2. 7 Hari")
        else:
            baris("   1. Hari Ini    [2. 7 Hari]")
        garis()

        if periode == "hari":
            layar_hari_ini(anak, data_pakai)
        else:
            layar_7_hari(anak, data_pakai)

        pilihan = input("\nPilih tab (1/2), G = ganti anak, Enter untuk kembali: ").strip()

        if pilihan == "":
            return
        elif pilihan == "1":
            periode = "hari"
        elif pilihan == "2":
            periode = "minggu"
        elif pilihan.lower() == "g":
            baru = pilih_anak(anak_list)
            if baru is None:
                return
            anak = baru
        else:
            print("Pilihan tidak valid!")
            input("Tekan Enter untuk lanjut...")