"""
Helper tampilan terminal berbasis kotak ASCII.

Modul ini TIDAK mengimpor modul lain di project (aman dari circular import).
"""
from datetime import datetime

LEBAR = 58
HARI = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]


# ---------- Kotak ----------

def garis():
    print("|" + "-" * LEBAR + "|")


def garis_tebal():
    print("|" + "=" * LEBAR + "|")


def baris(teks=""):
    """Cetak satu baris di dalam kotak. Teks yang kepanjangan dipotong."""
    teks = str(teks)
    if len(teks) > LEBAR:
        teks = teks[:LEBAR - 3] + "..."
    print("|" + teks.ljust(LEBAR) + "|")


def judul(teks, subjudul=""):
    """Header kotak dengan garis tebal di atas dan bawah."""
    garis_tebal()
    baris(f"  {teks}")
    if subjudul:
        baris(f"  {subjudul}")
    garis_tebal()


def pesan_kotak(teks, simbol="*"):
    """Pesan singkat di dalam kotak (dipakai untuk sukses/gagal)."""
    garis()
    baris(f"  [{simbol}] {teks}")
    garis()


def jeda(teks="Tekan Enter untuk kembali..."):
    input(f"\n{teks}")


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
    persen = max(0, min(persen, 100))
    isi = round(persen / 100 * panjang)
    return "█" * isi + "░" * (panjang - isi)


def centang(kondisi):
    """Checklist: [x] jika benar, [ ] jika tidak."""
    return "[x]" if kondisi else "[ ]"


# ---------- Grafik ----------

def grafik_mingguan(total_mingguan, tinggi=4):
    maks = max(total_mingguan) if max(total_mingguan) > 0 else 1

    for level in range(tinggi, 0, -1):
        teks = "     "
        for nilai in total_mingguan:
            teks += "███  " if nilai / maks * tinggi >= level - 0.5 else "     "
        baris(teks)

    baris("     " + "".join(f"{h}  " for h in HARI))