"""Menu utama Mode Anak: Beranda, Laporan, Notifikasi, Misi, Aktivitas, dan Level."""
import os
import sys

# supaya file ini juga bisa dijalankan langsung: python anak/menuAnak.py
FOLDER_PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if FOLDER_PROJECT not in sys.path:
    sys.path.insert(0, FOLDER_PROJECT)

from anak import aktivitas, datastore, integrasi, level, misi  # noqa: E402
from anak import beranda, laporan, notifikasiAnak  # noqa: E402
from umum import tampilan  # noqa: E402


def pilih_anak():
    """Pilih profil anak dari anak.txt; kalau belum ada, anak mengetik namanya."""
    daftar_anak_terdaftar = integrasi.daftar_anak()
    tampilan.anak_judul("Mode Anak")

    if daftar_anak_terdaftar:
        tampilan.baris()
        tampilan.baris("  Siapa yang main hari ini?")
        tampilan.baris()
        for nomor, nama_anak in enumerate(daftar_anak_terdaftar, 1):
            tampilan.baris(f"    {nomor}. {nama_anak}")
        tampilan.baris()
        tampilan.anak_garis_bawah()
        while True:
            jawaban = tampilan.anak_tanya("\nPilih nomor yang sesuai: ")
            if jawaban.isdigit() and 1 <= int(jawaban) <= len(daftar_anak_terdaftar):
                return daftar_anak_terdaftar[int(jawaban) - 1]
            print("Pilihan tidak valid!")

    tampilan.baris()
    tampilan.baris("  Halo! Siapa namamu?")
    tampilan.baris()
    tampilan.anak_garis_bawah()
    while True:
        nama_anak = tampilan.anak_tanya("\nMasukkan nama kamu: ")
        if nama_anak == "":
            print("Nama tidak boleh kosong!")
        elif datastore.PEMISAH in nama_anak:
            print(f"Nama tidak boleh mengandung karakter '{datastore.PEMISAH}'!")
        else:
            return nama_anak


def menu_anak(nama_anak):
    """Menu anak: tiga menu harian Liandra + tiga menu gamifikasi Fadhli."""
    datastore.siapkan_anak(nama_anak)
    while True:
        tampilan.clear_terminal()
        beranda.tampilkan(nama_anak)
        tampilan.anak_menu_bawah("1. Beranda", "2. Laporan", "3. Notifikasi")
        tampilan.anak_menu_bawah("4. Misi", "5. Aktivitas", "6. Level")
        pilihan_menu = tampilan.anak_tanya("\nPilih menu (1-6): ")

        if pilihan_menu == "1":
            # Beranda ditampilkan setiap kali loop dimulai.
            continue
        elif pilihan_menu == "2":
            laporan.tampilkan(nama_anak)
        elif pilihan_menu == "3":
            notifikasiAnak.tampilkan(nama_anak)
        elif pilihan_menu == "4":
            misi.tampil_daftar(nama_anak)
        elif pilihan_menu == "5":
            aktivitas.tampil_menu(nama_anak)
        elif pilihan_menu == "6":
            level.tampilkan(nama_anak)
        else:
            tampilan.anak_pesan("Pilihan tidak valid!")
            tampilan.anak_tekan_enter()


def jalankan_anak():
    """Pilih profil anak, lalu buka menu untuk profil tersebut."""
    nama_anak = pilih_anak()
    if nama_anak is not None:
        menu_anak(nama_anak)


if __name__ == "__main__":
    jalankan_anak()