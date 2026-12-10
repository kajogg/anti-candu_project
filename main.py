from turtle import reset

from umum.login import (
    exit_projek,
    loading,
    clear_terminal,
    greetings,
)
from orangtua.metodeOrangtua import jalankan_orangtua
from anak.menuAnak import jalankan_anak


def pilih_role():
    print("Pilih role Anda:")
    print("1. Orang tua")
    print("2. Anak")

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


# Tampilan awal
greetings()

pesan_error = "Input tidak valid! Pilih 1, 2, atau ketik EXIT."
print(f"{merah}{pesan_error}{reset}")


def jalankan_anak():
    # Placeholder: menunggu format data akun anak
    print("Fitur untuk role anak belum tersedia.")


def main():
    greetings()
    role = pilih_role()
    loading()
    clear_terminal()

    if role == "orangtua":
        jalankan_orangtua()
    else:
        jalankan_anak()


if __name__ == "__main__":
    main()