"""Menu utama Mode Anak: Beranda, Laporan, Notifikasi, Misi, Aktivitas, dan Level."""
import os
import sys

# supaya file ini juga bisa dijalankan langsung: python anak/menuAnak.py
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from anak import aktivitas, datastore as ds, integrasi, level, misi  # noqa: E402
from anak import beranda, laporan, notifikasiAnak  # noqa: E402
from anak import tampilan as t  # noqa: E402
from umum.login import cek_exit  # noqa: E402


def tanya(prompt):
    """t.tanya() + dukungan perintah 'exit'."""
    jawaban = t.tanya(prompt).strip()
    cek_exit(jawaban)
    return jawaban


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
            jawab = tanya("\nPilih nomor (1-6): ")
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
        nama = tanya("\nMasukkan nama kamu: ")
        if nama == "0":
            return None
        if nama == "":
            print("Nama tidak boleh kosong!")
        elif ds.PEMISAH in nama:
            print(f"Nama tidak boleh mengandung karakter '{ds.PEMISAH}'!")
        else:
            return nama


def menu_anak(nama):
    """Menu anak: tiga menu harian Liandra + tiga menu gamifikasi Fadhli."""
    ds.siapkan_anak(nama)
    while True:
        t.clear_terminal()
        beranda.tampilkan(nama)
        t.menu_bawah("1. Beranda", "2. Laporan", "3. Notifikasi")
        t.menu_bawah("4. Misi", "5. Aktivitas", "6. Level")
        pilihan = tanya("\nPilih menu (1-6): ")

        if pilihan == "1":
            # Beranda ditampilkan setiap kali loop dimulai.
            continue
        elif pilihan == "2":
            laporan.tampilkan(nama)
        elif pilihan == "3":
            notifikasiAnak.tampilkan(nama)
        elif pilihan == "4":
            misi.tampil_daftar(nama)
        elif pilihan == "5":
            aktivitas.tampil_menu(nama)
        elif pilihan == "6":
            level.tampilkan(nama)
        else:
            t.pesan("Pilihan tidak valid!")
            t.tekan_enter()


def jalankan_anak():
    """Pilih profil anak, lalu buka menu untuk profil tersebut."""
    nama = pilih_anak()
    if nama is not None:
        menu_anak(nama)


if __name__ == "__main__":
    jalankan_anak()