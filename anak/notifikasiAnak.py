"""Notifikasi khusus anak dan pengaturan toggle pengingat."""
import os
from datetime import datetime

from anak import datastore as ds
from anak import integrasi
from umum import tampilan as t

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE_NOTIF = os.path.join(BASE_DIR, "data", "notifikasi.txt")

SIMBOL = {
    "peringatan": "(!)", "istirahat": "(~)", "tidur": "(Z)",
    "batas": "(P)", "misi": "(*)", "misi6": "(*)", "aktivitas": "(+)", "hukuman": "(X)",
}


def _baca_semua():
    hasil = []
    if not os.path.exists(FILE_NOTIF):
        return hasil
    with open(FILE_NOTIF, "r", encoding="utf-8") as file:
        for baris in file:
            bagian = [x.strip() for x in baris.strip().split("|")]
            # Format bersama orang tua: id|untuk|pesan|status|waktu|jenis.
            if len(bagian) >= 6 and bagian[0].isdigit():
                hasil.append(bagian[:6])
    return hasil


def _milik_anak(nama):
    hasil = []
    for notif in _baca_semua():
        tujuan, pesan = notif[1].lower(), notif[2].lower()
        if tujuan == "anak" and nama.lower() in pesan:
            hasil.append(notif)
    return sorted(hasil, key=lambda n: n[4], reverse=True)


def _waktu_lalu(teks):
    try:
        waktu = datetime.strptime(teks, "%Y-%m-%d %H:%M")
    except ValueError:
        return teks
    sekarang = datetime.now()
    selisih_hari = (sekarang.date() - waktu.date()).days
    selisih_menit = max(0, int((sekarang - waktu).total_seconds() // 60))
    if selisih_hari == 0:
        if selisih_menit < 1:
            return "Baru saja"
        if selisih_menit < 60:
            return f"{selisih_menit} menit lalu"
        return f"{selisih_menit // 60} jam lalu"
    if selisih_hari == 1:
        return "Kemarin"
    return f"{selisih_hari} hari lalu"


def _daftar_notifikasi(nama):
    semua = _milik_anak(nama)
    belum = sum(1 for n in semua if n[3].lower() == "belum")
    t.subjudul(t.warna(f"Pesan untuk {nama} ({belum} belum dibaca)",
                       t.WARNA_ORANYE, tebal=True))
    t.baris()
    if not semua:
        t.baris("  Belum ada notifikasi untukmu.")
        t.baris()
        return
    for notif in semua:
        simbol = SIMBOL.get(notif[5].lower(), "(i)")
        baru = notif[3].lower() == "belum"
        teks = f"{simbol} {notif[2][:46]}"
        status = t.warna("BARU", t.WARNA_ORANYE, tebal=True) if baru else "Sudah dibaca"
        t.baris("  " + (t.warna(teks, t.GAYA_TEBAL) if baru else teks))
        t.baris(f"      {_waktu_lalu(notif[4])}  |  {status}")
        t.baris()


def _pengaturan_pengingat(nama):
    aktif = ds.status_pengingat(nama)
    status = (t.warna("AKTIF", t.WARNA_HIJAU, tebal=True) if aktif
              else t.warna("NONAKTIF", t.WARNA_ORANYE, tebal=True))
    t.pemisah()
    t.baris("  " + t.warna("Pengingat penggunaan layar", t.WARNA_UNGU, tebal=True))
    t.baris(f"  Status saat ini: {status}")
    t.baris("  Pengaturan ini disimpan untuk profil anak ini.")


def tampilkan(nama):
    while True:
        t.kepala_halaman("Notifikasi", nama)
        _daftar_notifikasi(nama)
        _pengaturan_pengingat(nama)
        t.bawah()
        # Ditandai setelah tampil, jadi label BARU masih terlihat saat pertama dibuka.
        integrasi.pesan_untuk_anak(nama, tandai_dibaca=True)
        pilih = t.tanya("\n1. Toggle pengingat   0. Kembali\nPilih: ")
        if pilih in ("0", ""):
            return
        if pilih == "1":
            status_baru = not ds.status_pengingat(nama)
            ds.ubah_status_pengingat(nama, status_baru)
            t.pesan("Pengingat sekarang " + ("AKTIF." if status_baru else "NONAKTIF."))
            t.jeda()
        else:
            t.pesan("Pilihan tidak valid!")
            t.jeda()