"""
Beranda & alur orang tua.

Membaca data/anak.txt (id|nama|usia|id_keluarga) dan
data/penggunaan.txt (id_anak|tanggal|kategori|menit).
Menu 2 (Anak)   -> orangtua.menu_anak
Menu 4 (Aturan) -> orangtua.menu_aturan
Menu 5 (Profil) -> orangtua.menu_profil
"""
from datetime import datetime, timedelta

from umum.login import cek_exit, clear_terminal, loading, login
from umum.register import register
from umum.data_helper import baca_data, tanggal_hari_ini, ambil_keluarga
from umum.tampilan import (
    LEBAR, baris, atas, bawah, pemisah, jeda,
    format_durasi, sapaan, progress_bar, grafik_mingguan, warna, ORANYE,
)

from orangtua.menu_anak import menu_anak, ambil_anak
from orangtua.menu_aturan import menu_aturan, BATAS_DEFAULT
from orangtua.menu_profil import menu_profil, mulai_sesi

HARI_SINGKAT = ["sen", "sel", "rab", "kam", "jum", "sab", "min"]


# ---------- Data penggunaan & batas ----------

def total_per_tanggal(id_anak):
    """Dict {'YYYY-MM-DD': total_menit} dari penggunaan.txt."""
    hasil = {}
    for k in baca_data("penggunaan.txt"):
        if k[0] != id_anak:
            continue
        try:
            hasil[k[1]] = hasil.get(k[1], 0) + int(k[3])
        except ValueError:
            continue
    return hasil


def pakai_mingguan(per_tanggal):
    """Total menit Senin..Minggu pada minggu berjalan."""
    hari_ini = datetime.now().date()
    senin = hari_ini - timedelta(days=hari_ini.weekday())
    return [
        per_tanggal.get((senin + timedelta(days=i)).strftime("%Y-%m-%d"), 0)
        for i in range(7)
    ]


def menit_dari_jam(teks):
    """'HH:MM' -> menit sejak 00:00, atau None jika format salah."""
    try:
        jam, menit = teks.split(":")
        return int(jam) * 60 + int(menit)
    except ValueError:
        return None


def batas_harian(id_anak):
    """
    Batas penggunaan hari ini (menit), diambil dari aturan.txt:
    baris dengan jenis_aturan mengandung 'batas', durasi = jam_selesai - jam_mulai,
    berlaku jika kolom hari kosong/'-'/'setiap'/'semua' atau memuat hari ini.
    Jika tidak ada, pakai BATAS_DEFAULT.

    Menu Aturan menyimpan batas sebagai: id_anak|Batas|00:00|HH:MM|Setiap hari|-
    sehingga beranda otomatis mengikuti perubahan dari sana.
    """
    singkat_hari_ini = HARI_SINGKAT[datetime.now().weekday()]
    total = 0
    ada = False

    for k in baca_data("aturan.txt"):
        if k[0] != id_anak or "batas" not in k[1].lower():
            continue
        hari = k[4].lower()
        berlaku = (
            hari in ("", "-", "setiap hari", "semua")
            or singkat_hari_ini in hari
        )
        if not berlaku:
            continue

        mulai, selesai = menit_dari_jam(k[2]), menit_dari_jam(k[3])
        if mulai is None or selesai is None or selesai <= mulai:
            continue
        total += selesai - mulai
        ada = True

    return total if ada else BATAS_DEFAULT


def muat_anak(id_keluarga):
    """Anak milik keluarga + pemakaian hari ini, batas, dan data mingguan."""
    hari_ini = tanggal_hari_ini()
    daftar = []
    for a in ambil_anak(id_keluarga):
        per_tanggal = total_per_tanggal(a["id"])
        daftar.append({
            **a,
            "pakai": per_tanggal.get(hari_ini, 0),
            "batas": batas_harian(a["id"]),
            "mingguan": pakai_mingguan(per_tanggal),
        })
    return daftar


# ---------- Beranda ----------

def tampilkan_beranda(id_keluarga, nama_keluarga):
    anak_list = muat_anak(id_keluarga)

    # Kotak header
    atas()
    baris(f"  Keluarga {nama_keluarga}")
    baris(f"  {sapaan()}, Ayah/Bunda!")
    bawah()

    if not anak_list:
        atas()
        baris()
        baris("  Belum ada profil anak.")
        baris("  Tambahkan profil anak lewat menu Anak.")
        baris()
        bawah()
        return

    total_pakai = sum(a["pakai"] for a in anak_list)
    total_batas = sum(a["batas"] for a in anak_list)
    sisa = max(total_batas - total_pakai, 0)
    persen = round(total_pakai / total_batas * 100) if total_batas else 0

    total_mingguan = [0] * 7
    for a in anak_list:
        for i, nilai in enumerate(a["mingguan"]):
            total_mingguan[i] += nilai

    # Kotak ringkasan + grafik
    atas()
    baris()
    baris(f"  Penggunaan hari ini  {persen}%")
    baris(f"  [{progress_bar(persen)}]")
    baris(f"  Terpakai : {format_durasi(total_pakai)}")
    baris(f"  Sisa     : {format_durasi(sisa)}")
    baris(f"  Batas    : {format_durasi(total_batas)}")
    baris()
    grafik_mingguan(total_mingguan)
    baris()
    bawah()

    # Satu kotak per anak
    for a in anak_list:
        persen_anak = round(a["pakai"] / a["batas"] * 100) if a["batas"] else 0
        atas()
        baris(f"  ({a['nama'][0].upper()}) {a['nama']}  -  {a['usia']} th")
        baris(f"      {format_durasi(a['pakai'])} / {format_durasi(a['batas'])}")
        baris(f"      [{progress_bar(persen_anak, 20)}] {persen_anak}%")
        bawah()


def tampilkan_menu():
    atas()
    baris("  1. Beranda  2. Anak  3. Laporan  4. Aturan  5. Profil")
    bawah()


def tampilkan_menu():
    print("  1. Beranda   2. Anak   3. Laporan   4. Aturan   5. Profil")


def menu_utama(id_keluarga, nama_keluarga):
    """
    Loop menu orang tua. Mengembalikan "logout" bila sesi diakhiri
    dari menu Profil (kunci Mode Orang Tua / ganti akun).
    """
    while True:
        # Nama bisa berubah di keluarga.txt: selalu pakai data terbaru.
        # Batas harian juga dibaca ulang dari aturan.txt setiap beranda dirender.
        keluarga = ambil_keluarga(id_keluarga)
        if not keluarga:
            print("\nData keluarga tidak ditemukan. Silahkan login ulang.")
            jeda()
            return "logout"
        nama_keluarga = keluarga["nama"]

        clear_terminal()
        tampilkan_beranda(id_keluarga, nama_keluarga)
        tampilkan_menu()

        pilihan = input("\nPilih menu (1-5): ").strip()
        cek_exit(pilihan)

        if pilihan == "1":
            continue
        elif pilihan == "2":
            menu_anak(id_keluarga)
        elif pilihan == "4":
            menu_aturan(id_keluarga, nama_keluarga)
        elif pilihan == "5":
            if menu_profil(id_keluarga, nama_keluarga) == "logout":
                return "logout"
        elif pilihan == "3":
            print("\nMenu ini belum tersedia.")
            jeda()
        else:
            print("\nPilihan tidak valid!")
            jeda()


# ---------- Alur orang tua ----------

def jalankan_orangtua():
    while True:
        print("Apakah anda sudah memiliki akun orang tua? (y/n)")
        jawaban = input("Jawaban: ").strip()
        cek_exit(jawaban)

        if jawaban.lower() in ("y", "n"):
            break

        print("Pilihan tidak valid! Masukkan 'y' atau 'n' (atau ketik 'exit' untuk keluar).\n")

    loading()
    clear_terminal()

    if jawaban.lower() == "y":
        hasil = login()

    else:
        if not register():
            print("Registrasi gagal, silahkan coba lagi")
            return

        loading()
        clear_terminal()

        print("Silahkan login dengan akun baru")
        hasil = login()

    if not hasil:
        print("Login gagal, silahkan coba lagi")
        return

    # login() mengembalikan (id_keluarga, nama_keluarga)
    id_keluarga, nama_keluarga = hasil
    mulai_sesi(id_keluarga)

    loading()
    clear_terminal()

    print("Login berhasil!")

    loading()
    if menu_utama(id_keluarga, nama_keluarga) == "logout":
        clear_terminal()
        print("Sesi orang tua berakhir.")