import os
from datetime import datetime

from umum.login import clear_terminal

# Alamat file data: anti-candu_project/data/log_perubahan.txt
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE_LOG = os.path.join(BASE_DIR, "data", "log_perubahan.txt")

LEBAR = 58

# Tab filter: Semua, Aturan, Anak, PIN
FILTER = ["Semua", "Aturan", "Anak", "PIN"]

BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]

# -------------- Baca dan tulis file ----------------

def baca_semua_log():
    semua = []

    if not os.path.exists(FILE_LOG):
        return semua

    with open(FILE_LOG, "r", encoding="utf-8") as file:
        for baris in file:
            baris = baris.strip()
            if baris == "":
                continue

            data = baris.split("|")
            for i in range(len(data)):
                data[i] = data[i].strip()

            if len(data) >= 5:
                semua.append(data)

    return semua

def tambah_log(kategori, keterangan, pelaku="Ayah/Bunda"):
    # Dipanggil dari layar lain (Aturan, Profil Anak, Profil) setiap ada perubahan.
    # kategori = "Aturan", "Anak", atau "PIN"

    semua = baca_semua_log()

    if len(semua) == 0:
        id_baru = 1
    else:
        id_baru = int(semua[-1][0]) + 1

    waktu = str(datetime.now())[:16]    # Contoh "2026-11-14 19:02"
    data_baru = [str(id_baru), kategori, keterangan, pelaku, waktu]

    with open(FILE_LOG, "a", encoding="utf-8") as file:
        file.write(" | ".join(data_baru) + "\n")

# -------------- Helper tampilan ----------------

def garis():
    print("|" + "-" * LEBAR + "|")

def baris(teks=""):
    print("|" + teks.ljust(LEBAR) + "|")

def tanggal_pendek(waktu_teks):
    # "2026-11-20 19:02" -> "20 Nov"
    tanggal = int(waktu_teks[8:10])
    bulan = int(waktu_teks[5:7])
    return str(tanggal) + " " + BULAN[bulan -1]     #list mulai dari index 0, jadi bulan -1

def tanggal_jam(waktu_teks):
    # "2026-11-14 19:02" -> "14 Nov, 19:02"
    return tanggal_pendek(waktu_teks) + ", " + waktu_teks[11:16]

def simbol_log(kategori, keterangan):
    # ikon di sisi kiri tiap catatan
    if kategori == "PIN":
        return "(K)"    # gembok / kunci
    elif kategori == "Anak":
        return "(A)"
    else:
        # kategori Aturan: lihat kata di keterangannya
        if "tidur" in keterangan:
            return "(Z)"    # bulan
        elif "Dukungan" in keterangan:
            return "(<3)"   # hati
        else:
            return "(=)"    # garis tiga (aturan biasa)

def tampilkan_tab(aktif):
    teks = " "
    for i in range(len(FILTER)):
        nama = FILTER[i]
        if nama == aktif:
            teks = teks + "[" + str(i + 1) + " " + nama + "]  "
        else:
            teks = teks + " " + str(i + 1) + " " + nama + "   "
    baris(teks)

# -------------- Cuplikan untuk Beranda ----------------

def tampilkan_cuplikan(jumlah=2):
    # Kartu kecil "Catatan Perubahan" di Beranda 
    semua = baca_semua_log()
    semua.reverse()     # terbaru di depan

    baris("  Catatan Perubahan             Lihat semua (C)")

    if len(semua)  == 0:
        baris("  Belum ada catatan.")
        return

    batas = jumlah
    if len(semua) < jumlah:
        batas = len(semua)

    for i in range(batas):
        log = semua[i]
        kiri = " " + log[2][:38]
        kanan = tanggal_pendek(log[4]) + " "
        baris(kiri.ljust(LEBAR - len(kanan)) + kanan)

# -------------- Layar Catatan Perubahan ----------------

def tampilkan_catatan():
    aktif = "Semua"     # tab yang sedang dipilih

    while True:
        clear_terminal()
        semua = baca_semua_log()

        # Ambil catatan sesuai tab yang aktif
        hasil = []
        for log in semua:
            if aktif == "Semua" or log[1] == aktif:
                hasil.append(log)

        hasil.reverse()     # terbaru di atas

        print("|" + "=" * LEBAR + "|")
        baris(" <- Catatan Perubahan")
        print("|" + "=" * LEBAR + "|")
        tampilkan_tab(aktif)
        garis()

        if len(hasil) == 0:
            baris()
            baris("  Belum ada catatan.")
            baris()
            garis()
        else:
            for log in hasil:
                kategori = log[1]
                keterangan = log[2]
                pelaku = log[3]
                waktu = log[4]

                simbol = simbol_log(kategori, keterangan)

                baris(" " + simbol.ljust(5) + keterangan[:48])
                baris("      " + tanggal_jam(waktu) + " - oleh " + pelaku)
                garis()

        pilihan = input("\nPilih tab (1-4), Enter untuk kembali: ").strip()

        if pilihan == "":
            return
        elif pilihan in ("1", "2", "3", "4"):
            aktif = FILTER[int(pilihan) -1]
        else:
            print("Pilihan tidak valid!")
            input("Tekan Enter untuk lanjut...")
