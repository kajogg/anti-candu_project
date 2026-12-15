"""
namafile: umum/data_helper.py
Helper operasi file .txt (tanpa database).
Format: satu baris = satu data, kolom dipisah '|'.

Modul ini TIDAK mengimpor modul lain di project (aman dari circular import).
"""
import os
import shutil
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
    "hukuman.txt":       ["id_anak", "tanggal", "jenis", "alasan", "potongan_menit", "berlaku"],
}

# Aturan PIN (dipakai register.py dan menu_profil.py agar konsisten)
PIN_MIN = 4
PIN_MAKS = 6

# Penanda email yang belum diisi (hasil migrasi akun lama)
EMAIL_KOSONG = "-"

_sudah_migrasi = False


# ---------- Persiapan folder & file ----------

def siapkan_data():
    """Buat folder data/ dan semua file .txt jika belum ada, lalu migrasi akun lama."""
    os.makedirs(DATA_DIR, exist_ok=True)
    for nama_file in SKEMA:
        path = path_data(nama_file)
        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8"):
                pass
    migrasi_keluarga_lama()


def path_data(nama_file):
    return os.path.join(DATA_DIR, nama_file)


# ---------- Penulisan aman ----------

def _tulis_atomik(path, daftar_teks):
    """
    Tulis semua baris ke file sementara, lalu ganti file asli.
    Jika proses terhenti di tengah jalan, file asli tidak rusak.
    """
    sementara = path + ".tmp"
    with open(sementara, "w", encoding="utf-8") as file:
        for teks in daftar_teks:
            file.write(teks + "\n")
    os.replace(sementara, path)


# ---------- Migrasi akun lama ----------

def migrasi_keluarga_lama():
    """
    Ubah baris keluarga.txt format lama (nama|pin) menjadi
    format baru (id|nama_keluarga|email|pin).
    Email diisi '-' karena belum pernah dicatat. Cadangan disimpan
    di keluarga.txt.bak sebelum file diubah. Hanya berjalan sekali per proses.
    """
    global _sudah_migrasi
    if _sudah_migrasi:
        return
    _sudah_migrasi = True

    path = path_data("keluarga.txt")
    if not os.path.exists(path):
        return

    with open(path, "r", encoding="utf-8") as file:
        baris_asli = [b.strip() for b in file if b.strip()]

    pecahan = [b.split(PEMISAH) for b in baris_asli]
    if all(len(k) >= 4 for k in pecahan):
        return  # tidak ada yang perlu dimigrasi

    # Nomor ID terbesar yang sudah dipakai baris format baru
    terbesar = 0
    for kolom in pecahan:
        if len(kolom) >= 4 and kolom[0].startswith("K") and kolom[0][1:].isdigit():
            terbesar = max(terbesar, int(kolom[0][1:]))

    hasil = []
    for teks, kolom in zip(baris_asli, pecahan):
        if len(kolom) == 2:
            terbesar += 1
            hasil.append(PEMISAH.join([
                f"K{terbesar:03d}", kolom[0].strip(), EMAIL_KOSONG, kolom[1].strip(),
            ]))
        else:
            hasil.append(teks)  # baris format baru / tidak dikenal: biarkan apa adanya

    shutil.copyfile(path, path + ".bak")
    _tulis_atomik(path, hasil)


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
    """Timpa seluruh isi file secara atomik (dipakai untuk update/hapus data)."""
    siapkan_data()
    _tulis_atomik(
        path_data(nama_file),
        [PEMISAH.join(str(k) for k in kolom) for kolom in daftar_baris],
    )


def perbarui_baris(nama_file, cocok, ubah=None):
    """
    Ubah atau hapus baris yang memenuhi syarat, tanpa menyentuh baris lain.

    cocok(kolom) -> bool   : syarat baris yang diproses
    ubah(kolom)  -> list   : kolom pengganti; jika ubah=None baris dihapus

    Baris lain (termasuk baris rusak/tidak dikenal) ditulis kembali persis
    seperti aslinya. Mengembalikan jumlah baris yang terkena, atau None
    bila hasil ubah() tidak valid (tidak ada yang ditulis).
    """
    siapkan_data()
    jumlah_kolom = len(SKEMA[nama_file])
    path = path_data(nama_file)

    hasil = []
    terkena = 0

    with open(path, "r", encoding="utf-8") as file:
        for mentah in file:
            teks = mentah.strip()
            if not teks:
                continue

            kolom = [k.strip() for k in teks.split(PEMISAH)]
            if len(kolom) < jumlah_kolom or not cocok(kolom):
                hasil.append(teks)
                continue

            terkena += 1
            if ubah is None:
                continue  # hapus baris

            baru = [str(k) for k in ubah(kolom)]
            if len(baru) != jumlah_kolom:
                return None
            if any(PEMISAH in k or "\n" in k for k in baru):
                return None
            hasil.append(PEMISAH.join(baru))

    _tulis_atomik(path, hasil)
    return terkena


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


def pin_valid(pin):
    """
    Kembalikan (True, "") jika PIN valid, atau (False, alasan).
    Aturan: hanya angka, panjang PIN_MIN sampai PIN_MAKS digit.
    """
    if not pin:
        return False, "PIN tidak boleh kosong."
    if PEMISAH in pin:
        return False, f"PIN tidak boleh mengandung karakter '{PEMISAH}'."
    if not pin.isdigit():
        return False, "PIN hanya boleh berisi angka."
    if not PIN_MIN <= len(pin) <= PIN_MAKS:
        return False, f"PIN harus {PIN_MIN}-{PIN_MAKS} digit."
    return True, ""


def email_valid(email):
    """Pemeriksaan sederhana: ada satu '@', ada titik setelahnya, tanpa spasi/'|'."""
    if not teks_valid(email) or " " in email:
        return False
    lokal, _, domain = email.partition("@")
    return bool(lokal) and "." in domain and not domain.startswith(".") and not domain.endswith(".")


# ---------- Akses data keluarga ----------

def _jadi_dict(k):
    return {"id": k[0], "nama": k[1], "email": k[2], "pin": k[3]}


def ambil_keluarga(id_keluarga):
    """Data keluarga (dict) berdasarkan id persis, atau None."""
    for k in baca_data("keluarga.txt"):
        if k[0] == id_keluarga:
            return _jadi_dict(k)
    return None


def cari_keluarga(kunci):
    """
    Cari keluarga berdasarkan id, nama, atau email (tanpa beda huruf besar/kecil).
    Email placeholder '-' tidak pernah dicocokkan. Mengembalikan dict atau None.
    """
    kunci = str(kunci).strip().lower()
    if not kunci:
        return None
    for k in baca_data("keluarga.txt"):
        email_cocok = k[2] != EMAIL_KOSONG and kunci == k[2].lower()
        if kunci == k[0].lower() or kunci == k[1].lower() or email_cocok:
            return _jadi_dict(k)
    return None


def ubah_pin(id_keluarga, pin_baru):
    """
    Ganti PIN baris keluarga milik id_keluarga saja.
    Return True jika tepat satu baris berubah.
    """
    ok, _ = pin_valid(pin_baru)
    if not ok:
        return False
    hasil = perbarui_baris(
        "keluarga.txt",
        cocok=lambda k: k[0] == id_keluarga,
        ubah=lambda k: [k[0], k[1], k[2], pin_baru],
    )
    return hasil == 1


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