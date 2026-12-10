"""Penghubung Mode Anak dengan bagian lain proyek (orang tua & notifikasi).

Semua fungsi aman dipakai walau modul lain belum ada: kalau gagal, diam saja.
"""
import os

from anak import datastore as ds

PEMISAH = "|"

try:  # modul milik bagian orang tua
    from orangtua.notifikasi import baca_semua_notif, tambah_notifikasi, tulis_semua_notif
except Exception:  # pragma: no cover
    baca_semua_notif = tambah_notifikasi = tulis_semua_notif = None


def kabari_ortu(pesan, jenis="misi"):
    """Kirim notifikasi ke orang tua (data/notifikasi.txt)."""
    if tambah_notifikasi is None:
        return
    try:
        tambah_notifikasi("ortu", ds.bersihkan(pesan), jenis)
    except Exception:
        pass


def pesan_untuk_anak(nama, tandai_dibaca=True):
    """Ambil notifikasi 'anak' yang belum dibaca untuk anak ini (mis. 'Misi baru untuk Raka')."""
    if baca_semua_notif is None:
        return []
    try:
        semua = baca_semua_notif()
        hasil = [n for n in semua if n[1] == "anak" and n[3] == "belum" and nama.lower() in n[2].lower()]
        if hasil and tandai_dibaca and tulis_semua_notif:
            for n in hasil:
                n[3] = "sudah"
            tulis_semua_notif(semua)
        return [n[2] for n in hasil]
    except Exception:
        return []


def daftar_anak():
    """Nama anak yang terdaftar di anak.txt (format: ortu|nama|umur|batas|pakai|mingguan).

    File anak.txt dicari di data/ dan orangtua/data/ (lokasi yang dipakai metodeOrangtua.py).
    """
    kandidat = [os.path.join(ds.DATA_DIR, "anak.txt"),
                os.path.join(ds.BASE_DIR, "orangtua", "data", "anak.txt")]
    nama = []
    for path in kandidat:
        if not os.path.exists(path):
            continue
        with open(path, "r", encoding="utf-8") as file:
            for baris in file:
                bagian = [x.strip() for x in baris.strip().split(PEMISAH)]
                if len(bagian) >= 2 and bagian[1] and bagian[1] not in nama:
                    nama.append(bagian[1])
    return nama
