import os
from datetime import datetime

# Import modul dari file
from umum.login import cek_exit, clear_terminal, loading, login
from umum.register import register
from orangtua.notifikasi import tampilkan_notifikasi, jumlah_belum_dibaca
from orangtua.catatan_perubahan import tampilkan_catatan, tampilkan_cuplikan

# Lokasi file: anti-candu_project/data/anak.txt (file ini diasumsikan di root, sejajar main.py)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_ANAK = os.path.join(BASE_DIR, "data", "anak.txt")

PEMISAH = "|"
LEBAR = 58
HARI = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]


def baca_anak(username):
    daftar = []

    if not os.path.exists(FILE_ANAK):
        return daftar

    with open(FILE_ANAK, "r", encoding="utf-8") as file:
        for baris in file:
            baris = baris.strip()
            if not baris:
                continue

            data = baris.split(PEMISAH)
            if len(data) < 6 or data[0] != username:
                continue

            try:
                daftar.append({
                    "nama": data[1],
                    "umur": int(data[2]),
                    "batas": int(data[3]),
                    "pakai": int(data[4]),
                    "mingguan": [int(x) for x in data[5].split(",")],
                })
            except ValueError:
                continue

    return daftar


# ---------- Helper tampilan ----------

def format_durasi(menit):
    return f"{menit // 60}j {menit % 60}m"


def sapaan():
    jam = datetime.now().hour
    if jam < 11:
        return "Selamat pagi"
    elif jam < 15:
        return "Selamat siang"
    elif jam < 18:
        return "Selamat sore"
    return "Selamat malam"


def progress_bar(persen, panjang=24):
    persen = max(0, min(persen, 100))
    isi = round(persen / 100 * panjang)
    return "█" * isi + "░" * (panjang - isi)


def garis():
    print("|" + "-" * LEBAR + "|")


def baris(teks=""):
    print("|" + teks.ljust(LEBAR) + "|")


def grafik_mingguan(total_mingguan, tinggi=4):
    maks = max(total_mingguan) if max(total_mingguan) > 0 else 1

    for level in range(tinggi, 0, -1):
        teks = "     "
        for nilai in total_mingguan:
            teks += "███  " if nilai / maks * tinggi >= level - 0.5 else "     "
        baris(teks)

    baris("     " + "".join(f"{h}  " for h in HARI))


# ---------- Beranda ----------

def tampilkan_beranda(username):
    anak_list = baca_anak(username)

    print("|" + "=" * LEBAR + "|")
    baris(f"  Keluarga {username}")
    baris(f"  {sapaan()}, Ayah/Bunda!")
    print("|" + "=" * LEBAR + "|")

    if not anak_list:
        baris()
        baris("  Belum ada profil anak.")
        baris("  Tambahkan profil anak lewat menu Anak.")
        baris()
        garis()
        return

    # Ringkasan total
    total_pakai = sum(a["pakai"] for a in anak_list)
    total_batas = sum(a["batas"] for a in anak_list)
    sisa = max(total_batas - total_pakai, 0)
    persen = round(total_pakai / total_batas * 100) if total_batas else 0

    baris()
    baris(f"  Penggunaan hari ini  {persen}%")
    baris(f"  [{progress_bar(persen)}]")
    baris(f"  Terpakai : {format_durasi(total_pakai)}")
    baris(f"  Sisa     : {format_durasi(sisa)}")
    baris(f"  Batas    : {format_durasi(total_batas)}")
    baris()

    # Grafik mingguan (jumlah semua anak)
    total_mingguan = [0] * 7
    for a in anak_list:
        for i, nilai in enumerate(a["mingguan"][:7]):
            total_mingguan[i] += nilai
    grafik_mingguan(total_mingguan)
    baris()
    garis()
    tampilkan_cuplikan()
    garis()

    # Kartu per anak
    for a in anak_list:
        persen_anak = round(a["pakai"] / a["batas"] * 100) if a["batas"] else 0
        baris(f"  ({a['nama'][0].upper()}) {a['nama']}  -  {a['umur']} th")
        baris(f"      {format_durasi(a['pakai'])} / {format_durasi(a['batas'])}")
        baris(f"      [{progress_bar(persen_anak, 20)}] {persen_anak}%")
        garis()


def tampilkan_menu():
    print("  1. Beranda   2. Anak   3. Laporan   4. Aturan   5. Profil")
    baru = jumlah_belum_dibaca()
    print(" N. Notifikasi (" + str(baru) + " baru)   C. Catatan Perubahan")


def menu_utama(username):
    while True:
        clear_terminal()
        tampilkan_beranda(username)
        tampilkan_menu()

        pilihan = input("\nPilih menu (1-5): ").strip()
        cek_exit(pilihan)

        if pilihan == "1":
            continue
        elif pilihan.lower() == "n":
            tampilkan_notifikasi()
        elif pilihan.lower() == "c":
            tampilkan_catatan()
        elif pilihan in ("2", "3", "4", "5"):
            print("\nMenu ini belum tersedia.")
            input("Tekan Enter untuk kembali...")
        else:
            print("\nPilihan tidak valid!")
            input("Tekan Enter untuk kembali...")


# ---------- Alur orang tua ----------

def jalankan_orangtua():
    print("Apakah anda sudah memiliki akun orang tua? (y/n)")
    jawaban = input("Jawaban: ").strip()
    cek_exit(jawaban)

    loading()
    clear_terminal()

    if jawaban.lower() == "y":
        username = login()

    elif jawaban.lower() == "n":
        register()

        loading()
        clear_terminal()

        print("Silahkan login dengan akun baru")
        username = login()

    else:
        print("Pilihan tidak valid!")
        return

    if username:
        loading()
        clear_terminal()

        print("Login berhasil!")

        loading()
        menu_utama(username)

    else:
        print("Login gagal, silahkan coba lagi")