"""Menu utama Mode Anak: memilih profil, lalu membuka Misi, Aktivitas, atau Level."""
import os
import sys

# supaya file ini juga bisa dijalankan langsung: python anak/menuAnak.py
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from anak import aktivitas, datastore as ds, integrasi, level, misi  # noqa: E402
from anak import tampilan as t  # noqa: E402


def pilih_anak():
    """Pilih profil anak dari anak.txt; kalau belum ada, anak mengetik namanya."""
    terdaftar = integrasi.daftar_anak()
    t.judul("Mode Anak")
    if terdaftar:
        t.baris()
        t.baris("  Siapa yang main hari ini?")
        t.baris()
        for i, nama in enumerate(terdaftar, 1):
            t.baris(f"    {i}. {nama}")
        t.baris()
        t.penutup()
        while True:
            jawab = t.tanya("\nPilih nomor (0 = kembali): ")
            if jawab == "0":
                return None
            if jawab.isdigit() and 1 <= int(jawab) <= len(terdaftar):
                return terdaftar[int(jawab) - 1]
            print("Pilihan tidak valid!")
    t.baris()
    t.baris("  Halo! Siapa namamu?")
    t.baris()
    t.penutup()
    while True:
        nama = t.tanya("\nMasukkan nama kamu (0 = kembali): ")
        if nama == "0":
            return None
        if nama == "":
            print("Nama tidak boleh kosong!")
        elif ds.PEMISAH in nama:
            print(f"Nama tidak boleh mengandung karakter '{ds.PEMISAH}'!")
        else:
            return nama


def _beranda(nama):
    d = ds.baca_level(nama)
    nomor, judul, _awal, berikut = level.info_tingkat(d["xp"])
    aktif = len([m for m in ds.baca_misi(nama) if m["status"] != "selesai"])
    pakai = ds.bonus_hari_ini(nama)
    t.garis_atas()
    t.tengah("A N T I   C A N D U   -   MODE ANAK")
    t.garis_tengah()
    t.baris()
    t.baris(f"   ( ^_^ )   Hai, {nama}!")
    t.baris("             Ayo selesaikan misi hari ini.")
    t.baris()
    t.garis()
    t.subjudul(f"Level {nomor}  -  {judul}")
    t.baris(f"    [{t.bar(d['xp'], berikut or d['xp'], 30)}] {d['xp']}/{berikut or d['xp']} XP")
    t.garis()
    t.subjudul("Bonus waktu layar hari ini")
    t.baris(f"    [{t.bar(pakai, ds.BONUS_MAKS, 30)}] {pakai}/{ds.BONUS_MAKS} menit")
    t.garis()
    t.baris(f"  Misi yang menunggu: {aktif}")
    t.penutup()


def menu_anak(nama):
    ds.siapkan_anak(nama)
    while True:
        t.clear_terminal()
        _beranda(nama)
        t.menu_bawah("1. Misi", "2. Aktivitas", "3. Level", "0. Kembali")
        pilihan = t.tanya("\nPilih menu (0-3): ")
        if pilihan == "1":
            misi.tampil_daftar(nama)
        elif pilihan == "2":
            aktivitas.tampil_menu(nama)
        elif pilihan == "3":
            level.tampilkan(nama)
        elif pilihan in ("0", ""):
            return
        else:
            print("\nPilihan tidak valid!")
            t.tekan_enter()


def jalankan_anak():
    """Pintu masuk dari main.py untuk role anak."""
    nama = pilih_anak()
    if nama:
        menu_anak(nama)


if __name__ == "__main__":
    jalankan_anak()
