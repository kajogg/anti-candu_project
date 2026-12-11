"""
Helper tampilan terminal berbasis kotak ASCII, bertema warna
biru, oranye, hijau, dan ungu (kode ANSI 256 warna).

Modul ini TIDAK mengimpor modul lain di project (aman dari circular import).
"""
import os
import re
from datetime import datetime

LEBAR = 58
HARI = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]


# ---------- Warna ----------

# Mengaktifkan dukungan kode ANSI di terminal Windows.
if os.name == "nt":
    os.system("")

BIRU = "\033[38;5;39m"
ORANYE = "\033[38;5;208m"
HIJAU = "\033[38;5;42m"
UNGU = "\033[38;5;141m"
TEBAL = "\033[1m"
RESET = "\033[0m"

POLA_ANSI = re.compile(r"(\033\[[0-9;]*m)")


def warna(teks, kode, tebal=False):
    """Bungkus teks dengan warna. Set env NO_COLOR untuk mematikan warna."""
    if os.environ.get("NO_COLOR"):
        return str(teks)
    return f"{TEBAL if tebal else ''}{kode}{teks}{RESET}"


def panjang_tampil(teks):
    """Panjang teks yang terlihat di layar (kode warna tidak dihitung)."""
    return len(POLA_ANSI.sub("", teks))


def potong(teks, maks):
    """Potong teks berdasarkan panjang terlihat, tanpa merusak kode warna."""
    if panjang_tampil(teks) <= maks:
        return teks

    hasil = ""
    sisa = maks - 3
    for bagian in POLA_ANSI.split(teks):
        if POLA_ANSI.fullmatch(bagian):
            hasil += bagian
        else:
            hasil += bagian[:sisa]
            sisa -= len(bagian[:sisa])

    reset = RESET if POLA_ANSI.search(hasil) else ""
    return hasil + reset + "..."


def warna_persen(persen):
    """Hijau jika aman, oranye jika mendekati atau melewati batas."""
    return ORANYE if persen >= 80 else HIJAU


def label_persen(persen):
    """Persentase berwarna. Lewat batas: oranye tebal dengan tanda '!'."""
    lewat = persen > 100
    teks = f"{persen}%{' !' if lewat else ''}"
    return warna(teks, warna_persen(persen), tebal=lewat)


# ---------- Kotak ----------

# Karakter garis ganda (menyambung, tanpa putus)
_TL, _TR, _BL, _BR = "╔", "╗", "╚", "╝"
_H, _V = "═", "║"
_ML, _MR = "╠", "╣"

_terbuka = False  # True jika sedang berada di dalam kotak


def _cetak_garis(kiri, tengah, kanan):
    print(warna(kiri + tengah * LEBAR + kanan, BIRU))


def atas():
    global _terbuka
    _cetak_garis(_TL, _H, _TR)
    _terbuka = True


def pemisah():
    """Garis pemisah di tengah kotak (bersambung ke sisi kiri & kanan)."""
    _cetak_garis(_ML, _H, _MR)


def bawah():
    global _terbuka
    _cetak_garis(_BL, _H, _BR)
    _terbuka = False


def garis_tebal():
    """Otomatis: membuka kotak jika tertutup, menutup jika terbuka."""
    bawah() if _terbuka else atas()


def garis():
    garis_tebal()


def baris(teks=""):
    """Cetak satu baris di dalam kotak. Teks yang kepanjangan dipotong."""
    teks = potong(str(teks), LEBAR)
    isi = teks + " " * (LEBAR - panjang_tampil(teks))
    sisi = warna(_V, BIRU)
    print(sisi + isi + sisi)


def judul(teks, subjudul=""):
    """Header kotak sendiri, teks di tengah."""
    def tengah(t):
        kiri = (LEBAR - panjang_tampil(t)) // 2
        return " " * kiri + t

    atas()
    baris(tengah(warna(teks, HIJAU, tebal=True)))
    if subjudul:
        baris(tengah(warna(subjudul, ORANYE)))
    bawah()


def pesan_kotak(teks, simbol="*"):
    """Pesan singkat di dalam kotak. '*' hijau, simbol lain oranye."""
    kode = HIJAU if simbol == "*" else ORANYE
    atas()
    baris(warna(f"  [{simbol}] {teks}", kode, tebal=True))
    bawah()

def jeda(teks="Tekan Enter untuk kembali..."):
    input("\n" + warna(teks, UNGU))

# ---------- Format ----------

def format_durasi(menit):
    return f"{menit // 60}j {menit % 60}m"


def sapaan():
    jam = datetime.now().hour
    if jam < 11:
        return "Selamat pagi"
    elif jam < 15:
        return "Selamat siang"
    elif jam < 18:
        return "Selamat sore"
    return "Selamat malam"


def progress_bar(persen, panjang=24):
    kode = warna_persen(persen)
    persen = max(0, min(persen, 100))
    isi = round(persen / 100 * panjang)
    return warna("█" * isi, kode) + "░" * (panjang - isi)


def centang(kondisi):
    """Checklist: [x] jika benar, [ ] jika tidak."""
    return warna("[x]", HIJAU) if kondisi else "[ ]"


# ---------- Grafik ----------

def grafik_mingguan(total_mingguan, tinggi=4):
    maks = max(total_mingguan) if max(total_mingguan) > 0 else 1

    for level in range(tinggi, 0, -1):
        teks = "     "
        for nilai in total_mingguan:
            if nilai / maks * tinggi >= level - 0.5:
                teks += warna("███", UNGU) + "  "
            else:
                teks += "     "
        baris(teks)

    hari_ini = datetime.now().weekday()
    label = "".join(
        warna(h, ORANYE if i == hari_ini else UNGU, tebal=i == hari_ini) + "  "
        for i, h in enumerate(HARI)
    )
    baris("     " + label)
