import os

from umum.login import cek_exit

# Lokasi file: anti-candu_project/data/keluarga.txt
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE_KELUARGA = os.path.join(BASE_DIR, "data", "keluarga.txt")

PEMISAH = "|"


def username_sudah_ada(username):
    """Cek apakah username sudah terdaftar di keluarga.txt."""
    if not os.path.exists(FILE_KELUARGA):
        return False

    with open(FILE_KELUARGA, "r", encoding="utf-8") as file:
        for baris in file:
            baris = baris.strip()
            if not baris:
                continue
            data = baris.split(PEMISAH)
            if data[0] == username:
                return True
    return False


def simpan_akun(username, pin):
    """Tambahkan satu baris akun baru ke keluarga.txt."""
    os.makedirs(os.path.dirname(FILE_KELUARGA), exist_ok=True)

    with open(FILE_KELUARGA, "a", encoding="utf-8") as file:
        file.write(f"{username}{PEMISAH}{pin}\n")


def register():
    print("|----------------------------------------------------------|")
    print("|          Register akun baru                              |")
    print("|----------------------------------------------------------|\n")

    # Input username
    while True:
        username = input("Masukkan nama orang tua: ").strip()
        cek_exit(username)

        if not username:
            print("Nama tidak boleh kosong!\n")
        elif PEMISAH in username:
            print(f"Nama tidak boleh mengandung karakter '{PEMISAH}'!\n")
        elif username_sudah_ada(username):
            print("Nama sudah terdaftar, gunakan nama lain!\n")
        else:
            break

    # Input pin
    while True:
        pin = input("Masukkan pin: ").strip()
        cek_exit(pin)

        if not pin:
            print("Pin tidak boleh kosong!\n")
        elif PEMISAH in pin:
            print(f"Pin tidak boleh mengandung karakter '{PEMISAH}'!\n")
        else:
            break

    simpan_akun(username, pin)

    print("\nRegistrasi berhasil!")
    return True