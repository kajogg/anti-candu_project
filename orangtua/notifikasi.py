import os
from datetime import datetime

from umum.login import clear_terminal

# Lokasi fle: anti-candu_project/data/notifikasi.txt
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE_NOTIF = os.path.join(BASE_DIR, "data", "notifikasi.txt")

PEMISAH = "|"
LEBAR = 58

# Simbol untuk tiap jenis notifikasi
SIMBOL = {
    "peringatan": "(!)",
    "istirahat": "(~)",
    "tidur": "(Z)",
    "batas": "(P)"
}

# ------------ Baca dan tulis file --------------

def baca_semua_notif():
    # Setiap baris diubah menjadi list
    semua = []

    if not os.path.exists(FILE_NOTIF):
        return semua
    with open(FILE_NOTIF, "r", encoding="utf-8") as file:
        for baris in file:
            baris = baris.strip()
            if baris == "":
                continue

            data = baris.split(PEMISAH)
            data = [x.strip() for x in data]

            if len(data) >= 6:
                semua.append(data)

    return semua

def tulis_semua_notif(semua):
    with open(FILE_NOTIF, "w", encoding="utf-8") as file:
        for data in semua:
            file.write(" | ".join(data) + "\n")

def tambah_notifikasi(untuk, pesan, jenis):
    semua = baca_semua_notif()

    if len(semua) ==0:
        id_baru=1
    else:
        id_baru = int(semua[-1][0]) + 1

    waktu = datetime.now().strftime("%Y-%m-%d %H:%M")

    data_baru = [str(id_baru), untuk, pesan, "belum", waktu, jenis]

    with open(FILE_NOTIF, "a", encoding="utf-8") as file:
        file.write(" | ".join(data_baru) + "\n")

# ------------ Helper tampilan --------------

def garis():
    print("|" + "-" * LEBAR + "|")

def baris(teks=""):
    print("|" + teks.ljust(LEBAR) + "|")

def waktu_lalu(waktu_teks):
    try:
        waktu = datetime.strptime(waktu_teks, "%Y-%m-%d %H:%M")
    except ValueError:
        return waktu_teks

    selisih = datetime.now() - waktu
    menit = int(selisih.total_seconds() // 60)

    if menit < 1:
        return "Baru saja"
    elif menit <60:
        return f"{menit} menit lalu"
    elif menit < 60 * 24:
        return f"{menit // 60} jam lalu"
    elif selisih.days == 1:
        return "kemarin"
    else: 
        return f"{selisih.days} hari lalu"

# ------------ Layar Notifikasi --------------

def tampilkan_notifikasi():
    clear_terminal()
    semua = baca_semua_notif()

    milik_ortu = []
    for notif in semua:
        if notif[1] == "ortu":
            milik_ortu.append(notif)

    milik_ortu.reverse()

    print("|" + "=" * LEBAR + "|")
    baris("  Notifikasi")
    print("|" + "=" * LEBAR + "|")

    if len(milik_ortu) == 0:
        baris()
        baris("  Belum ada notifikasi.")
        baris()
        garis()
    else:
        jumlah_baru = 0

        for notif in milik_ortu:
            pesan = notif[2]
            status = notif[3]
            waktu = notif[4]
            jenis = notif[5]

            simbol = SIMBOL.get(jenis, "(i)")

            if status == "belum":
                tanda = "*"
                jumlah_baru += 1
            else:
                tanda = " "

            baris(f" {tanda} {simbol} {pesan[:45]}")
            baris(f"        {waktu_lalu(waktu)}")
            garis()

        baris(f"  * = belum dibaca  |  {jumlah_baru} notifikasi baru")
        garis()

    # Setelah ditampilkan, ubah semua notifikasi ortu jadi "sudah"
    for notif in semua:
        if notif[1] == "ortu":
            notif[3] = "sudah"
    tulis_semua_notif(semua)

    input("\nTekan Enter untuk kembali...")