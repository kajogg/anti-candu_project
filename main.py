from umum.login import (
    cek_exit,
    loading,
    clear_terminal,
    greetings,
    login
)

from umum.register import register


def pilih_role():
    """Tampilkan menu role dan kembalikan 'orangtua' atau 'anak'."""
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


def jalankan_orangtua():
    print("Apakah anda sudah memiliki akun orang tua? (y/n)")
    jawaban = input("Jawaban: ")
    cek_exit(jawaban)

    loading()
    clear_terminal()

    # Jika sudah memiliki akun
    if jawaban.lower() == "y":

        if login():
            loading()
            clear_terminal()
            print("Login berhasil!")

        else:
            print("Login gagal, silahkan coba lagi")

    # Jika belum memiliki akun
    elif jawaban.lower() == "n":

        register()

        loading()
        clear_terminal()

        print("Silahkan login dengan akun baru")

        if login():
            loading()
            clear_terminal()
            print("Login berhasil!")

        else:
            print("Login gagal, silahkan coba lagi")

    else:
        print("Pilihan tidak valid!")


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