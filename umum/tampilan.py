"""
nama_file: umum/tampilan.py
Helper tampilan terminal berbasis kotak ASCII, bertema warna
biru, oranye, hijau, dan ungu (kode ANSI 256 warna).

Dipakai bersama oleh Menu Orang Tua dan Menu Anak.
Modul ini TIDAK mengimpor modul lain di project saat dimuat
(aman dari circular import); umum.login hanya diimpor saat fungsinya dipanggil.
"""
import os
import random
import re
import sys
import time
from datetime import datetime

LEBAR_KOTAK = 58
LEBAR = LEBAR_KOTAK  # alias lama, supaya kode yang masih memakai LEBAR tidak rusak
NAMA_HARI_SINGKAT = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]
HARI = NAMA_HARI_SINGKAT  # alias lama
TERMINAL_INTERAKTIF = sys.stdout.isatty()


# =====================================================================
# BAGIAN UMUM (dipakai Menu Orang Tua & Menu Anak)
# =====================================================================

# ---------- Warna ----------

# Mengaktifkan dukungan kode ANSI di terminal Windows.
if os.name == "nt":
    os.system("")

WARNA_BIRU = "\033[38;5;39m"
WARNA_ORANYE = "\033[38;5;208m"
WARNA_HIJAU = "\033[38;5;42m"
WARNA_UNGU = "\033[38;5;141m"
GAYA_TEBAL = "\033[1m"
RESET_WARNA = "\033[0m"

# alias lama (dipakai file orangtua)
BIRU, ORANYE, HIJAU, UNGU = WARNA_BIRU, WARNA_ORANYE, WARNA_HIJAU, WARNA_UNGU
TEBAL, RESET = GAYA_TEBAL, RESET_WARNA

POLA_KODE_ANSI = re.compile(r"(\033\[[0-9;]*m)")


def warna(teks, kode_warna, tebal=False):
    """Bungkus teks dengan warna. Set env NO_COLOR untuk mematikan warna."""
    if os.environ.get("NO_COLOR"):
        return str(teks)
    awalan_tebal = GAYA_TEBAL if tebal else ""
    return f"{awalan_tebal}{kode_warna}{teks}{RESET_WARNA}"


def panjang_tampil(teks):
    """Panjang teks yang terlihat di layar (kode warna tidak dihitung)."""
    return len(POLA_KODE_ANSI.sub("", teks))


def potong(teks, panjang_maksimal):
    """Potong teks berdasarkan panjang terlihat, tanpa merusak kode warna."""
    if panjang_tampil(teks) <= panjang_maksimal:
        return teks

    teks_hasil = ""
    sisa_karakter = panjang_maksimal - 3  # 3 karakter disisakan untuk "..."
    for potongan in POLA_KODE_ANSI.split(teks):
        if POLA_KODE_ANSI.fullmatch(potongan):
            teks_hasil += potongan
        else:
            teks_dipakai = potongan[:sisa_karakter]
            teks_hasil += teks_dipakai
            sisa_karakter -= len(teks_dipakai)

    penutup_warna = RESET_WARNA if POLA_KODE_ANSI.search(teks_hasil) else ""
    return teks_hasil + penutup_warna + "..."


def warna_persen(persen):
    """Hijau jika aman, oranye jika mendekati atau melewati batas."""
    return WARNA_ORANYE if persen >= 80 else WARNA_HIJAU


def label_persen(persen):
    """Persentase berwarna. Lewat batas: oranye tebal dengan tanda '!'."""
    melewati_batas = persen > 100
    teks_persen = f"{persen}%{' !' if melewati_batas else ''}"
    return warna(teks_persen, warna_persen(persen), tebal=melewati_batas)


# ---------- Kotak dasar ----------

# Karakter garis ganda (menyambung, tanpa putus)
SUDUT_KIRI_ATAS, SUDUT_KANAN_ATAS = "╔", "╗"
SUDUT_KIRI_BAWAH, SUDUT_KANAN_BAWAH = "╚", "╝"
GARIS_HORIZONTAL, GARIS_VERTIKAL = "═", "║"
SAMBUNGAN_KIRI, SAMBUNGAN_KANAN = "╠", "╣"

_kotak_sedang_terbuka = False  # True jika sedang berada di dalam kotak


def _cetak_garis(karakter_kiri, karakter_isi, karakter_kanan):
    print(warna(karakter_kiri + karakter_isi * LEBAR_KOTAK + karakter_kanan, WARNA_BIRU))


def baris(teks=""):
    """Cetak satu baris di dalam kotak. Teks yang kepanjangan dipotong."""
    teks = potong(str(teks), LEBAR_KOTAK)
    isi_baris = teks + " " * (LEBAR_KOTAK - panjang_tampil(teks))
    sisi_kotak = warna(GARIS_VERTIKAL, WARNA_BIRU)
    print(sisi_kotak + isi_baris + sisi_kotak)


def _ratakan_tengah(teks):
    spasi_kiri = (LEBAR_KOTAK - panjang_tampil(teks)) // 2
    return " " * max(spasi_kiri, 0) + teks


def clear_terminal():
    """Bersihkan layar (impor lazy supaya tidak circular)."""
    try:
        from umum.login import clear_terminal as clear_terminal_login
        clear_terminal_login()
    except Exception:
        os.system("cls" if os.name == "nt" else "clear")


def cek_exit(input_pengguna):
    """Keluar program jika pengguna mengetik 'exit'."""
    try:
        from umum.login import cek_exit as cek_exit_login
        cek_exit_login(input_pengguna)
    except ImportError:
        if input_pengguna.lower() == "exit":
            print("Terima kasih telah menggunakan sistem Anti-Candu")
            raise SystemExit


# ---------- Format ----------

def format_durasi(total_menit):
    return f"{total_menit // 60}j {total_menit % 60}m"


def sapaan():
    jam_sekarang = datetime.now().hour
    if jam_sekarang < 11:
        return "Selamat pagi"
    elif jam_sekarang < 15:
        return "Selamat siang"
    elif jam_sekarang < 18:
        return "Selamat sore"
    return "Selamat malam"


def progress_bar(persen, panjang_bar=24):
    """Progress bar berwarna (dipakai Menu Orang Tua)."""
    kode_warna = warna_persen(persen)
    persen = max(0, min(persen, 100))
    jumlah_terisi = round(persen / 100 * panjang_bar)
    return warna("█" * jumlah_terisi, kode_warna) + "░" * (panjang_bar - jumlah_terisi)


def centang(kondisi):
    """Checklist: [x] jika benar, [ ] jika tidak."""
    return warna("[x]", WARNA_HIJAU) if kondisi else "[ ]"


# =====================================================================
# MENU ORANG TUA
# =====================================================================

def atas():
    global _kotak_sedang_terbuka
    _cetak_garis(SUDUT_KIRI_ATAS, GARIS_HORIZONTAL, SUDUT_KANAN_ATAS)
    _kotak_sedang_terbuka = True


def pemisah():
    """Garis pemisah di tengah kotak (bersambung ke sisi kiri & kanan)."""
    _cetak_garis(SAMBUNGAN_KIRI, GARIS_HORIZONTAL, SAMBUNGAN_KANAN)


def bawah():
    global _kotak_sedang_terbuka
    _cetak_garis(SUDUT_KIRI_BAWAH, GARIS_HORIZONTAL, SUDUT_KANAN_BAWAH)
    _kotak_sedang_terbuka = False


def garis_tebal():
    """Otomatis: membuka kotak jika tertutup, menutup jika terbuka."""
    bawah() if _kotak_sedang_terbuka else atas()


def garis():
    garis_tebal()


def judul(teks_judul, teks_subjudul=""):
    """Header kotak sendiri, teks di tengah."""
    atas()
    baris(_ratakan_tengah(warna(teks_judul, WARNA_HIJAU, tebal=True)))
    if teks_subjudul:
        baris(_ratakan_tengah(warna(teks_subjudul, WARNA_ORANYE)))
    bawah()


def pesan_kotak(teks, simbol="*"):
    """Pesan singkat di dalam kotak. '*' hijau, simbol lain oranye."""
    kode_warna = WARNA_HIJAU if simbol == "*" else WARNA_ORANYE
    atas()
    baris(warna(f"  [{simbol}] {teks}", kode_warna, tebal=True))
    bawah()


def jeda(teks="Tekan Enter untuk kembali..."):
    input("\n" + warna(teks, WARNA_UNGU))


def grafik_mingguan(total_per_hari, tinggi_grafik=4):
    nilai_tertinggi = max(total_per_hari) if max(total_per_hari) > 0 else 1

    for tingkat_baris in range(tinggi_grafik, 0, -1):
        isi_baris = "     "
        for nilai_hari in total_per_hari:
            if nilai_hari / nilai_tertinggi * tinggi_grafik >= tingkat_baris - 0.5:
                isi_baris += warna("███", WARNA_UNGU) + "  "
            else:
                isi_baris += "     "
        baris(isi_baris)

    indeks_hari_ini = datetime.now().weekday()
    label_hari = "".join(
        warna(
            nama_hari,
            WARNA_ORANYE if indeks == indeks_hari_ini else WARNA_UNGU,
            tebal=indeks == indeks_hari_ini,
        ) + "  "
        for indeks, nama_hari in enumerate(NAMA_HARI_SINGKAT)
    )
    baris("     " + label_hari)


# =====================================================================
# MENU ANAK  (semua fungsi berawalan anak_)
# =====================================================================

# ---------- Bingkai ----------
#   ╔════════════════════╗   <- anak_garis_atas()
#   ║ isi baris          ║   <- baris("isi baris")
#   ╟────────────────────╢   <- anak_garis_pemisah()  (pemisah tipis)
#   ╚════════════════════╝   <- anak_garis_bawah()

def anak_garis_atas():
    _cetak_garis(SUDUT_KIRI_ATAS, GARIS_HORIZONTAL, SUDUT_KANAN_ATAS)


def anak_garis_tengah():
    """Garis ganda di tengah kotak (setelah judul)."""
    _cetak_garis(SAMBUNGAN_KIRI, GARIS_HORIZONTAL, SAMBUNGAN_KANAN)


def anak_garis_pemisah():
    """Pemisah tipis di dalam kotak anak."""
    _cetak_garis("╟", "─", "╢")


def anak_garis_bawah():
    _cetak_garis(SUDUT_KIRI_BAWAH, GARIS_HORIZONTAL, SUDUT_KANAN_BAWAH)


def anak_baris_tengah(teks):
    """Satu baris dengan teks rata tengah."""
    baris(_ratakan_tengah(str(teks)))


def anak_baris_kiri_kanan(teks_kiri, teks_kanan):
    """Satu baris dengan teks di kiri dan teks lain rata kanan."""
    jumlah_spasi = LEBAR_KOTAK - panjang_tampil(teks_kiri) - panjang_tampil(teks_kanan) - 2
    baris(teks_kiri + " " * max(jumlah_spasi, 1) + teks_kanan)


def anak_subjudul(teks):
    baris("  » " + teks)


def anak_judul(teks_judul):
    """Kepala kotak anak: judul di tengah (kotak dibiarkan terbuka)."""
    anak_garis_atas()
    anak_baris_tengah(teks_judul)
    anak_garis_tengah()


def anak_kepala_halaman(judul_halaman, nama_anak=None, tab_aktif=None):
    """Bersihkan layar, cetak kepala halaman + menu tab (Misi / Aktivitas / Level)."""
    clear_terminal()
    anak_garis_atas()
    anak_baris_tengah("A N T I   C A N D U   -   MODE ANAK")
    anak_garis_tengah()
    if tab_aktif:
        teks_menu_tab = ""
        for nama_tab in ["Misi", "Aktivitas", "Level"]:
            if nama_tab == tab_aktif:
                teks_menu_tab += f"  [ {nama_tab} ]  "
            else:
                teks_menu_tab += f"    {nama_tab}    "
        anak_baris_tengah(teks_menu_tab)
        anak_garis_pemisah()
    teks_judul = judul_halaman
    if nama_anak:
        teks_judul += f"  -  {nama_anak}"
    baris("  " + teks_judul)
    anak_garis_pemisah()


# ---------- Grafik teks ----------

def anak_progress_bar(persen, panjang_bar=24):
    """Bar polos tanpa warna (tampilan anak tetap seperti semula)."""
    persen = max(0, min(persen, 100))
    jumlah_terisi = round(persen / 100 * panjang_bar)
    return "█" * jumlah_terisi + "░" * (panjang_bar - jumlah_terisi)


def anak_bar(nilai_sekarang, nilai_maksimal, panjang_bar=24):
    persen = round(nilai_sekarang / nilai_maksimal * 100) if nilai_maksimal else 0
    return anak_progress_bar(persen, panjang_bar)


def anak_bar_persen(nilai_sekarang, nilai_maksimal, panjang_bar=24):
    """Contoh hasil: [██████░░░░░░] 50%"""
    persen = round(nilai_sekarang / nilai_maksimal * 100) if nilai_maksimal else 0
    return f"[{anak_progress_bar(persen, panjang_bar)}] {persen:>3}%"


def anak_sparkline(daftar_nilai):
    karakter_blok = "▁▂▃▄▅▆▇█"
    if not daftar_nilai:
        return ""
    nilai_terkecil, nilai_terbesar = min(daftar_nilai), max(daftar_nilai)
    selisih = (nilai_terbesar - nilai_terkecil) or 1
    return "".join(
        karakter_blok[int((nilai - nilai_terkecil) / selisih * (len(karakter_blok) - 1))]
        for nilai in daftar_nilai
    )


# ---------- Input ----------

def anak_tanya(teks_pertanyaan):
    """Input biasa + cek kata EXIT (sama seperti bagian lain program)."""
    try:
        jawaban = input(teks_pertanyaan).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return "0"
    cek_exit(jawaban)
    return jawaban


def anak_tekan_enter(teks="Tekan Enter untuk kembali..."):
    try:
        input("\n" + teks)
    except (EOFError, KeyboardInterrupt):
        print()


def anak_pesan(teks):
    print("\n" + teks)


def anak_menu_bawah(*daftar_pilihan):
    """Cetak baris menu, contoh: anak_menu_bawah('1. Misi', '2. Laporan')"""
    print("  " + "    ".join(daftar_pilihan))


# ---------- Animasi sederhana ----------

def anak_tidur(detik):
    if TERMINAL_INTERAKTIF:
        time.sleep(detik)


def anak_konfeti(jumlah_baris=6):
    daftar_simbol = ["*", "+", ".", "o", "x", "~"]
    for _ in range(jumlah_baris):
        isi_baris = ""
        for _ in range(LEBAR_KOTAK):
            isi_baris += random.choice(daftar_simbol) if random.random() < 0.25 else " "
        print(" " + isi_baris)
        anak_tidur(0.1)


def anak_ketik(teks, jeda_per_huruf=0.04):
    """Efek mengetik huruf demi huruf."""
    if not TERMINAL_INTERAKTIF:
        print(teks)
        return
    for huruf in teks:
        print(huruf, end="", flush=True)
        time.sleep(jeda_per_huruf)
    print()