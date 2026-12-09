"""
Login akun orang tua + utilitas terminal umum (loading, clear, exit).

Login membaca data/keluarga.txt (id|nama_keluarga|email|pin) lewat data_helper.
Modul ini TIDAK mengimpor register.py (register.py yang mengimpor modul ini).
"""
import os
import time

from umum.data_helper import cari_keluarga, ambil_keluarga
from umum.tampilan import judul

MAKS_PERCOBAAN = 3


# ---------- Utilitas terminal ----------

def loading():
    print("\nMemproses", end="")

    for _ in range(3):
        time.sleep(0.5)
        print(".", end="", flush=True)

    print("\n")


def clear_terminal():
    os.system('cls' if os.name == 'nt' else 'clear')


def exit_projek():
    print("Terima kasih telah menggunakan sistem Anti-Candu")
    exit()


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


# ---------- Verifikasi akun ----------

def cek_akun(kunci, pin):
    """
    Cocokkan kunci (id, nama keluarga, atau email) dan PIN.
    Mengembalikan dict keluarga bila cocok, atau None.
    """
    keluarga = cari_keluarga(kunci)
    if keluarga and keluarga["pin"] == pin:
        return keluarga
    return None


def verifikasi_pin(id_keluarga, pin):
    """True jika pin cocok dengan PIN tersimpan milik id_keluarga."""
    keluarga = ambil_keluarga(id_keluarga)
    return bool(keluarga) and keluarga["pin"] == pin


# ---------- Login ----------

def login():
    """
    Minta nama/email/ID dan PIN, maksimal MAKS_PERCOBAAN kali.
    Mengembalikan (id_keluarga, nama_keluarga) jika berhasil, atau None.
    """
    judul("Login akun")
    print()

    for percobaan in range(1, MAKS_PERCOBAAN + 1):
        kunci = input("Masukkan nama keluarga / email / ID: ").strip()
        cek_exit(kunci)

        pin = input("Masukkan pin: ").strip()
        cek_exit(pin)

        keluarga = cek_akun(kunci, pin)
        if keluarga:
            return keluarga["id"], keluarga["nama"]

        sisa = MAKS_PERCOBAAN - percobaan
        if sisa > 0:
            print(f"\nNama/email atau PIN salah. Sisa percobaan: {sisa}\n")

    return None