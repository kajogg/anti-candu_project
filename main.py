from umum.login import (
    exit_projek,
    loading,
    clear_terminal,
    greetings,
)
from orangtua.metodeOrangtua import jalankan_orangtua
from anak.menuAnak import pilih_anak , menu_anak


def pilih_role() -> str:
    """Tampilkan menu role dan kembalikan 'orangtua' atau 'anak'."""
    cyan = "\033[96m"
    hijau = "\033[92m"
    kuning = "\033[93m"
    merah = "\033[91m"
    putih = "\033[97m"
    reset = "\033[0m"

    judul = "PILIH ROLE ANDA"
    opsi = [
        "[1] Orang tua  - Kelola profil, aturan & log",
        "[2] Anak       - Cek aktivitas, misi & level",
    ]
    catatan = "Ketik EXIT untuk keluar."

    lebar = max(len(judul), len(catatan), *(len(o) for o in opsi)) + 6
    garis = "═" * lebar

    while True:
        print(f"\n{cyan}╔{garis}╗{reset}")
        print(f"{cyan}║{reset}{hijau}{judul.center(lebar)}{reset}{cyan}║{reset}")
        print(f"{cyan}╠{garis}╣{reset}")
        for item in opsi:
            print(f"{cyan}║{reset}{putih}{f'   {item}'.ljust(lebar)}{reset}{cyan}║{reset}")
        print(f"{cyan}╠{garis}╣{reset}")
        print(f"{cyan}║{reset}{kuning}{f'   {catatan}'.ljust(lebar)}{reset}{cyan}║{reset}")
        print(f"{cyan}╚{garis}╝{reset}")

        pilihan = input(f"{cyan}Masukkan pilihan (1/2): {reset}").strip()

        if pilihan == "1":
            return "orangtua"
        if pilihan == "2":
            return "anak"
        if pilihan.upper() == "EXIT":
            exit_projek()

        pesan_error = "Input tidak valid! Pilih 1, 2, atau ketik EXIT."
        print(f"{merah}{pesan_error}{reset}")


def main():
    greetings()

    while True:
        role = pilih_role()
        loading()
        clear_terminal()

        if role == "orangtua":
            jalankan_orangtua()
            input("\nTekan Enter untuk kembali ke pilihan role...")
        else:
            nama = pilih_anak()
            if nama:
                menu_anak(nama)

        # Selesai / kembali: tampilkan lagi sambutan + pilihan role
        clear_terminal()
        greetings()


if __name__ == "__main__":
    main()