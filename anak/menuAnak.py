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

WARNA_MERAH = "\033[38;5;196m"


def pilih_anak():
    """Pilih profil anak dari anak.txt; kalau belum ada, anak mengetik namanya.
    Mengembalikan None jika hanya menekan Enter (kembali ke pemilihan role)."""
    daftar_anak_terdaftar = integrasi.daftar_anak()
    tampilan.judul_terbuka("Mode Anak")

    if daftar_anak_terdaftar:
        tampilan.baris()
        tampilan.baris("  Siapa yang main hari ini?")
        tampilan.baris()
        for nomor, nama_anak in enumerate(daftar_anak_terdaftar, 1):
            tampilan.baris(f"    {nomor}. {nama_anak}")
        tampilan.baris()
        tampilan.baris("  Tekan Enter untuk kembali ke pemilihan role")
        tampilan.bawah()
        while True:
            jawaban = tampilan.tanya("\nPilih nomor yang sesuai: ")
            if jawaban == "":
                return None
            if jawaban.isdigit() and 1 <= int(jawaban) <= len(daftar_anak_terdaftar):
                return daftar_anak_terdaftar[int(jawaban) - 1]
            print("Pilihan tidak valid!")

    tampilan.baris()
    tampilan.baris("  Halo! Siapa namamu?")
    tampilan.baris()
    tampilan.baris("  Tekan Enter untuk kembali ke pemilihan role")
    tampilan.bawah()
    while True:
        nama_anak = tampilan.tanya("\nMasukkan nama kamu: ")
        if nama_anak == "":
            return None
        elif datastore.PEMISAH in nama_anak:
            print(f"Nama tidak boleh mengandung karakter '{datastore.PEMISAH}'!")
        else:
            return nama_anak


def _tampilkan_menu(nama_anak):
    # Jumlah pesan yang belum dibaca, ditampilkan seperti lonceng di menu orang tua.
    baru = sum(1 for n in notifikasiAnak._milik_anak(nama_anak) if n[3].lower() == "belum")
    lonceng = "(N) Notifikasi"
    if baru > 0:
        lonceng += f" *{baru}"
    lonceng = tampilan.warna(lonceng, tampilan.WARNA_ORANYE, tebal=True)

    tampilan.menu_bawah("1. Beranda", "2. Laporan", "3. Misi")
    tampilan.menu_bawah("4. Aktivitas", "5. Level", lonceng)
    tampilan.menu_bawah(tampilan.warna("0. Logout", WARNA_MERAH, tebal=True))


def menu_anak(nama_anak):
    """Menu anak: tiga menu harian Liandra + tiga menu gamifikasi Fadhli."""
    datastore.siapkan_anak(nama_anak)
    while True:
        tampilan.clear_terminal()
        beranda.tampilkan(nama_anak)
        _tampilkan_menu(nama_anak)
        pilihan_menu = tampilan.tanya("\nPilih menu (0-5/N): ").lower()

        if pilihan_menu == "0":
            return  # Logout: kembali ke layar pilih anak.
        elif pilihan_menu == "1":
            continue  # Beranda ditampilkan setiap kali loop dimulai.
        elif pilihan_menu == "2":
            laporan.tampilkan(nama_anak)
        elif pilihan_menu == "n":
            notifikasiAnak.tampilkan(nama_anak)
        elif pilihan_menu == "3":
            misi.tampil_daftar(nama_anak)
        elif pilihan_menu == "4":
            aktivitas.tampil_menu(nama_anak)
        elif pilihan_menu == "5":
            level.tampilkan(nama_anak)
        else:
            tampilan.pesan("Pilihan tidak valid!")
            tampilan.jeda()


def jalankan_anak():
    """Pilih profil anak, buka menunya, dan ulangi setiap kali logout."""
    while True:
        tampilan.clear_terminal()
        nama_anak = pilih_anak()
        if nama_anak is None:
            return
        menu_anak(nama_anak)


if __name__ == "__main__":
    jalankan_anak()