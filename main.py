from umum.login import (
    cek_exit,
    loading,
    clear_terminal,
    greetings,
)
from orangtua.metodeOrangtua import jalankan_orangtua


def pilih_role():
    print("Pilih role Anda:")
    print("1. Orang tua")
    print("2. Anak")

    while True:
        pilihan = input("Pilihan (1/2): ").strip()
        cek_exit(pilihan)

        if pilihan == "1":
            return "orangtua"
        elif pilihan == "2":
            return "anak"
        else:
            print("Pilihan tidak valid, masukkan 1 atau 2!\n")


def jalankan_anak():
    # Placeholder: menunggu format data akun anak
    print("Fitur untuk role anak belum tersedia.")


# Tampilan awal
greetings()

role = pilih_role()

loading()
clear_terminal()

if role == "orangtua":
    jalankan_orangtua()
else:
    jalankan_anak()