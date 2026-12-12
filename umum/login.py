"""
Login akun orang tua + utilitas terminal umum (loading, clear, exit).

Login membaca data/keluarga.txt (id|nama_keluarga|email|pin) lewat data_helper.
Modul ini TIDAK mengimpor register.py (register.py yang mengimpor modul ini).
"""
import os
import time
import msvcrt
import sys

from umum.data_helper import cari_keluarga, ambil_keluarga
from umum.tampilan import judul

MAKS_PERCOBAAN = 3

# ---------- Input PIN dengan bintang ----------
def input_pin(prompt="Masukkan PIN: "):
    print(prompt, end="", flush=True)
    pin = ""

    while True:
        karakter = msvcrt.getch()

        # Enter
        if karakter in (b'\r', b'\n'):
            print()
            break

        # Backspace
        elif karakter == b'\x08':
            if pin:
                pin = pin[:-1]
                print('\b \b', end="", flush=True)

        # Karakter angka
        elif karakter.isdigit():
            pin += karakter.decode()
            print("*", end="", flush=True)

    return pin

# ---------- Utilitas terminal ----------

def loading(
    pesan: str = "Memproses",
    mode: str = "spinner",
    langkah: int = 8,
    jeda: float = 0.12,
) -> None:
    cyan = "\033[96m"
    hijau = "\033[92m"
    kuning = "\033[93m"
    reset = "\033[0m"

    spinner_frames = ["|", "/", "-", "\\"]

    print()
    for i in range(langkah):
        if mode == "bar":
            terisi = int(((i + 1) / langkah) * 16)
            kosong = 16 - terisi
            bar = f"{hijau}{'█' * terisi}{reset}{'░' * kosong}"
            persen = int(((i + 1) / langkah) * 100)
            print(f"\r{cyan}{pesan}{reset} [{bar}] {kuning}{persen:3d}%{reset}", end="", flush=True)
        else:
            frame = spinner_frames[i % len(spinner_frames)]
            titik = "." * ((i % 3) + 1)
            print(f"\r{cyan}{pesan}{kuning} {frame} {reset}{cyan}{titik:<3}{reset}", end="", flush=True)
        time.sleep(jeda)

    if mode == "bar":
        print(f"\r{cyan}{pesan}{reset} [{hijau}{'█' * 16}{reset}] {hijau}100% ✓{reset}\n")
    else:
        print(f"\r{cyan}{pesan}... {hijau}Selesai ✓{reset}   \n")


def clear_terminal():
    os.system('cls' if os.name == 'nt' else 'clear')


def exit_projek() -> None:
    hijau = "\033[92m"
    cyan = "\033[96m"
    kuning = "\033[93m"
    reset = "\033[0m"

    baris_1 = "Terima kasih telah menggunakan Anti-Candu"
    baris_2 = "Tetap jaga ritme sehat & keseimbangan!"

    lebar = max(len(baris_1), len(baris_2)) + 6
    garis = "═" * lebar

    print(f"\n{cyan}╔{garis}╗{reset}")
    print(f"{cyan}║{reset}{hijau}{baris_1.center(lebar)}{reset}{cyan}║{reset}")
    print(f"{cyan}║{reset}{kuning}{baris_2.center(lebar)}{reset}{cyan}║{reset}")
    print(f"{cyan}╚{garis}╝{reset}\n")

    time.sleep(0.6)
    sys.exit(0)

def cek_exit(input_user):
    if input_user.lower() == "exit":
        exit_projek()


def greetings() -> None:
    cyan = "\033[96m"
    hijau = "\033[92m"
    kuning = "\033[93m"
    putih = "\033[97m"
    reset = "\033[0m"

    judul = "SELAMAT DATANG DI SISTEM ANTI-CANDU"
    baris_kiri = [
        "Sistem ini dibuat untuk membantu orangtua",
        "dalam mengontrol penggunaan gadget anak.",
        "",
        "Role yang tersedia:",
        "  - Orangtua",
        "  - Anak",
        "",
        "Untuk keluar dari sistem, ketik EXIT.",
    ]

    lebar = max(len(judul), *(len(b) for b in baris_kiri)) + 6
    garis = "═" * lebar

    print(f"\n{cyan}╔{garis}╗{reset}")
    print(f"{cyan}║{reset}{hijau}{judul.center(lebar)}{reset}{cyan}║{reset}")
    print(f"{cyan}╠{garis}╣{reset}")

    for baris in baris_kiri:
        warna = kuning if "EXIT" in baris else putih
        teks_rata = f"   {baris}".ljust(lebar)
        print(f"{cyan}║{reset}{warna}{teks_rata}{reset}{cyan}║{reset}")

    print(f"{cyan}╚{garis}╝{reset}\n")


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
    Minta nama keluarga dan PIN, maksimal MAKS_PERCOBAAN kali.
    Mengembalikan (id_keluarga, nama_keluarga) jika berhasil, atau None.

    Login gagal (dan memakai jatah percobaan) jika:
      - nama keluarga kosong -> "Nama keluarga wajib diisi!"
      - PIN kosong           -> "PIN wajib diisi!"
      - nama/PIN tidak cocok -> "Nama keluarga atau PIN salah."
    """
    judul("Login akun")
    print()

    for percobaan in range(1, MAKS_PERCOBAAN + 1):
        pesan_gagal = None

        kunci = input("Masukkan nama keluarga: ").strip()
        cek_exit(kunci)

        if not kunci:
            pesan_gagal = "Nama keluarga wajib diisi!"
        else:
            pin = input_pin("Masukkan pin: ").strip()
            cek_exit(pin)

            if not pin:
                pesan_gagal = "PIN wajib diisi!"
            else:
                keluarga = cek_akun(kunci, pin)
                if keluarga:
                    return keluarga["id"], keluarga["nama"]
                pesan_gagal = "Nama keluarga atau PIN salah."

        sisa = MAKS_PERCOBAAN - percobaan
        if sisa > 0:
            print(f"\n{pesan_gagal} Sisa percobaan: {sisa}\n")
        else:
            print(f"\n{pesan_gagal}")

    return None