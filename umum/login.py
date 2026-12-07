import os
import time
import msvcrt

# Lokasi file: anti-candu_project/data/keluarga.txt
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE_KELUARGA = os.path.join(BASE_DIR, "data", "keluarga.txt")

PEMISAH = "|"


def loading():
    print("\nMemproses", end="")

    for i in range(3):
        time.sleep(0.5)
        print(".", end="", flush=True)

    print("\n")


def clear_terminal():
    os.system('cls' if os.name == 'nt' else 'clear')


def exit_projek():
    print("Terima kasih telah menggunakan sistem Anti-Candu")
    exit()

def input_bintang(prompt):
    print(prompt, end="", flush=True)

    password = ""

    while True:
        char = msvcrt.getch()

        # Jika menekan Enter
        if char in (b'\r', b'\n'):
            print()
            break

        # Jika menekan Backspace
        elif char == b'\x08':
            if len(password) > 0:
                password = password[:-1]
                print('\b \b', end="", flush=True)

        # Jika karakter biasa
        else:
            password += char.decode("utf-8")
            print("*", end="", flush=True)

    return password

def cek_exit(input_user):
    if input_user.lower() == "exit":
        exit_projek()


def greetings():
    print("|----------------------------------------------------------|")
    print("|          Selamat datang di sistem Anti-Candu             |")
    print("|----------------------------------------------------------|")
    print("|          Sistem ini dibuat untuk membantu orangtua       |")
    print("|          dalam mengontrol penggunaan gadget anak         |")
    print("|----------------------------------------------------------|")
    print("|          Role yang tersedia:                             |")
    print("|          - Orangtua                                      |")
    print("|          - Anak                                          |")
    print("|----------------------------------------------------------|")
    print("|          Untuk keluar dari sistem ketik EXIT             |")
    print("|----------------------------------------------------------|\n")


def cek_akun(username, pin):
    if not os.path.exists(FILE_KELUARGA):
        return False

    with open(FILE_KELUARGA, "r", encoding="utf-8") as file:
        for baris in file:
            baris = baris.strip()
            if not baris:
                continue

            data = baris.split(PEMISAH)
            if len(data) < 2:
                continue

            if data[0] == username and data[1] == pin:
                return True

    return False


def login():
    print("|----------------------------------------------------------|")
    print("|                     Login akun                           |")
    print("|----------------------------------------------------------|\n")

    username = input("Masukkan nama orang tua: ").strip()
    cek_exit(username)

    pin = input_bintang("Masukkan pin: ").strip()
    cek_exit(pin)
    
    if cek_akun(username, pin):
        return username
    else:
        return None
