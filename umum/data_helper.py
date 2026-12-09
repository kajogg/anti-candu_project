"""
Helper operasi file .txt (tanpa database).
Format: satu baris = satu data, kolom dipisah '|'.

Modul ini TIDAK mengimpor modul lain di project (aman dari circular import).
"""
import os
from datetime import datetime

PEMISAH = "|"

# Root project = satu level di atas folder umum/
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")

# Skema: nama file -> daftar nama kolom (jumlah kolom dipakai untuk validasi baris)
SKEMA = {
    "keluarga.txt":      ["id", "nama_keluarga", "email", "pin"],
    "anak.txt":          ["id", "nama", "usia", "id_keluarga"],
    "aturan.txt":        ["id_anak", "jenis_aturan", "jam_mulai", "jam_selesai", "hari", "pengecualian"],
    "aktivitas.txt":     ["id", "id_anak", "jenis", "durasi", "tanggal"],
    "misi.txt":          ["id", "id_anak", "nama_misi", "progres", "status"],
    "level.txt":         ["id_anak", "level", "poin"],
    "notifikasi.txt":    ["id", "untuk", "pesan", "status_baca", "waktu"],
    "log_perubahan.txt": ["id", "kategori", "keterangan", "pelaku", "waktu"],
    "penggunaan.txt":    ["id_anak", "tanggal", "kategori", "menit"],
}


# ---------- Persiapan folder & file ----------

def siapkan_data():
    """Buat folder data/ dan semua file .txt jika belum ada."""
    os.makedirs(DATA_DIR, exist_ok=True)
    for nama_file in SKEMA:
        path = path_data(nama_file)
        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8"):
                pass


def path_data(nama_file):
    return os.path.join(DATA_DIR, nama_file)


# ---------- Baca / tulis ----------

def baca_data(nama_file):
    """
    Baca file dan kembalikan list of list (kolom per baris).
    Baris kosong atau rusak (kolom kurang dari skema) dilewati.
    """
    siapkan_data()
    jumlah_kolom = len(SKEMA.get(nama_file, []))
    hasil = []

    with open(path_data(nama_file), "r", encoding="utf-8") as file:
        for baris in file:
            baris = baris.strip()
            if not baris:
                continue
            kolom = [k.strip() for k in baris.split(PEMISAH)]
            if len(kolom) < jumlah_kolom:
                continue
            hasil.append(kolom)

    return hasil


def tambah_data(nama_file, kolom):
    """
    Append satu baris baru. Mengembalikan True jika berhasil.
    Gagal (False) bila jumlah kolom salah atau ada '|' di dalam isi kolom.
    """
    siapkan_data()
    kolom = [str(k) for k in kolom]

    if len(kolom) != len(SKEMA[nama_file]):
        return False
    if any(PEMISAH in k or "\n" in k for k in kolom):
        return False

    path = path_data(nama_file)

    # Pastikan baris baru tidak menempel di baris terakhir yang tanpa newline
    perlu_newline = False
    if os.path.getsize(path) > 0:
        with open(path, "rb") as file:
            file.seek(-1, os.SEEK_END)
            perlu_newline = file.read(1) != b"\n"

    try:
        with open(path, "a", encoding="utf-8") as file:
            if perlu_newline:
                file.write("\n")
            file.write(PEMISAH.join(kolom) + "\n")
    except OSError:
        return False

    return True


def tulis_ulang(nama_file, daftar_baris):
    """Timpa seluruh isi file (dipakai untuk update/hapus data)."""
    siapkan_data()
    with open(path_data(nama_file), "w", encoding="utf-8") as file:
        for kolom in daftar_baris:
            file.write(PEMISAH.join(str(k) for k in kolom) + "\n")


# ---------- ID otomatis ----------

def buat_id(nama_file, prefix, panjang=3):
    """
    Buat ID unik berurutan, contoh: A001, A002, ...
    Berdasarkan angka terbesar pada kolom pertama file tersebut.
    """
    terbesar = 0
    for kolom in baca_data(nama_file):
        id_lama = kolom[0]
        if id_lama.startswith(prefix):
            angka = id_lama[len(prefix):]
            if angka.isdigit():
                terbesar = max(terbesar, int(angka))
    return f"{prefix}{terbesar + 1:0{panjang}d}"


# ---------- Waktu & validasi ----------

def waktu_sekarang():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def tanggal_hari_ini():
    return datetime.now().strftime("%Y-%m-%d")


def teks_valid(teks):
    """True jika tidak kosong dan tidak mengandung '|'."""
    return bool(teks.strip()) and PEMISAH not in teks


# ---------- Log perubahan ----------

def catat_log(kategori, keterangan, pelaku):
    """Tambah satu baris ke log_perubahan.txt. Return True jika berhasil."""
    id_log = buat_id("log_perubahan.txt", "L")
    return tambah_data("log_perubahan.txt", [
        id_log,
        kategori.replace(PEMISAH, "/"),
        keterangan.replace(PEMISAH, "/"),
        pelaku.replace(PEMISAH, "/"),
        waktu_sekarang(),
    ])