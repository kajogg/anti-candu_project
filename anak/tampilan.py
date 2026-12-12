"""Fungsi tampilan Mode Anak.
nama_file: anak.tampilan.py
Memakai print() biasa (tanpa library tambahan, tanpa curses), tapi dibuat rapi seperti
kartu berbingkai. Bentuk dasar:

    ╔════════════════════╗   <- garis_atas()
    ║ isi baris          ║   <- baris("isi baris")
    ╟────────────────────╢   <- garis()  (pemisah tipis)
    ╚════════════════════╝   <- penutup()
"""
import random
import sys
import time

try:
    from umum.login import cek_exit, clear_terminal
except Exception:  # dipakai bila file dijalankan sendiri / bukan di Windows
    import os

    def cek_exit(input_user):
        if input_user.lower() == "exit":
            print("Terima kasih telah menggunakan sistem Anti-Candu")
            raise SystemExit

    def clear_terminal():
        os.system("cls" if os.name == "nt" else "clear")

LEBAR = 58  # lebar isi kotak (sama dengan menu orang tua)
INTERAKTIF = sys.stdout.isatty()


# ---------- Bingkai ----------
def garis_atas():
    print("╔" + "═" * LEBAR + "╗")


def garis_tengah():
    print("╠" + "═" * LEBAR + "╣")


def garis():
    print("╟" + "─" * LEBAR + "╢")


def penutup():
    print("╚" + "═" * LEBAR + "╝")


def baris(teks=""):
    print("║" + str(teks)[:LEBAR].ljust(LEBAR) + "║")


def tengah(teks):
    print("║" + str(teks)[:LEBAR].center(LEBAR) + "║")


def baris_lr(kiri, kanan):
    """Satu baris dengan teks di kiri dan teks lain rata kanan."""
    spasi = LEBAR - len(kiri) - len(kanan) - 2
    baris(kiri + " " * max(spasi, 1) + kanan)


def subjudul(teks):
    baris("  » " + teks)


def judul(teks):
    """Kepala kotak: judul di tengah."""
    garis_atas()
    tengah(teks)
    garis_tengah()


def kepala(judul_halaman, nama=None, tab=None):
    """Bersihkan layar, cetak kepala halaman + menu tab (Misi / Aktivitas / Level)."""
    clear_terminal()
    garis_atas()
    tengah("A N T I   C A N D U   -   MODE ANAK")
    garis_tengah()
    if tab:
        menu = ""
        for nama_tab in ["Misi", "Aktivitas", "Level"]:
            if nama_tab == tab:
                menu += f"  [ {nama_tab} ]  "
            else:
                menu += f"    {nama_tab}    "
        tengah(menu)
        garis()
    teks = judul_halaman
    if nama:
        teks += f"  -  {nama}"
    baris("  " + teks)
    garis()


# ---------- Grafik teks ----------
def progress_bar(persen, panjang=24):
    persen = max(0, min(persen, 100))
    isi = round(persen / 100 * panjang)
    return "█" * isi + "░" * (panjang - isi)


def bar(nilai, maks, panjang=24):
    persen = round(nilai / maks * 100) if maks else 0
    return progress_bar(persen, panjang)


def bar_persen(nilai, maks, panjang=24):
    """Contoh hasil: [██████░░░░░░] 50%"""
    persen = round(nilai / maks * 100) if maks else 0
    return f"[{progress_bar(persen, panjang)}] {persen:>3}%"


def sparkline(nilai):
    blok = "▁▂▃▄▅▆▇█"
    if not nilai:
        return ""
    kecil, besar = min(nilai), max(nilai)
    rentang = (besar - kecil) or 1
    return "".join(blok[int((v - kecil) / rentang * (len(blok) - 1))] for v in nilai)


# ---------- Input ----------
def tanya(prompt):
    """Input biasa + cek kata EXIT (sama seperti bagian lain program)."""
    try:
        jawab = input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return "0"
    cek_exit(jawab)
    return jawab


def tekan_enter(teks="Tekan Enter untuk kembali..."):
    try:
        input("\n" + teks)
    except (EOFError, KeyboardInterrupt):
        print()


def pesan(teks):
    print("\n" + teks)


def menu_bawah(*pilihan):
    """Cetak baris menu, contoh: menu_bawah('1. Misi', '0. Kembali')"""
    print("  " + "    ".join(pilihan))


# ---------- Animasi sederhana ----------
def tidur(detik):
    if INTERAKTIF:
        time.sleep(detik)


def konfeti(jumlah=6):
    simbol = ["*", "+", ".", "o", "x", "~"]
    for _ in range(jumlah):
        teks = ""
        for _ in range(LEBAR):
            teks += random.choice(simbol) if random.random() < 0.25 else " "
        print(" " + teks)
        tidur(0.1)


def ketik(teks, jeda=0.04):
    """Efek mengetik huruf demi huruf."""
    if not INTERAKTIF:
        print(teks)
        return
    for huruf in teks:
        print(huruf, end="", flush=True)
        time.sleep(jeda)
    print()
