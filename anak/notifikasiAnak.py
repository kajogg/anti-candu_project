"""Notifikasi khusus anak dan pengaturan toggle pengingat."""
import os
from datetime import datetime

from anak import datastore as ds
from anak import misi as ui
from anak import tampilan as t

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE_NOTIF = os.path.join(BASE_DIR, "data", "notifikasi.txt")

SIMBOL = {
    "peringatan": "(!)", "istirahat": "(~)", "tidur": "(Z)",
    "batas": "(P)", "misi": "(*)", "misi6": "(*)", "aktivitas": "(+)",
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
    t.subjudul(f"Pesan untuk {nama} ({belum} belum dibaca)")
    if not semua:
        ui.kartu(["Belum ada notifikasi untukmu."], ui.ABU)
        return
    for notif in semua:
        simbol = SIMBOL.get(notif[5].lower(), "(i)")
        status = "BARU" if notif[3].lower() == "belum" else "Sudah dibaca"
        ui.kartu([
            ui.w(f"{simbol} {notif[2][:46]}", ui.TEBAL),
            f"{_waktu_lalu(notif[4])}  |  {status}",
        ], ui.KUNING if status == "BARU" else ui.ABU)


def _pengaturan_pengingat(nama):
    aktif = ds.status_pengingat(nama)
    ui.kartu([
        "Pengingat penggunaan layar",
        f"Status saat ini: {'AKTIF' if aktif else 'NONAKTIF'}",
        "Pengaturan ini disimpan untuk profil anak ini.",
    ], ui.HIJAU if aktif else ui.ABU)


def tampilkan(nama):
    while True:
        t.kepala("Notifikasi", nama)
        _daftar_notifikasi(nama)
        _pengaturan_pengingat(nama)
        t.penutup()
        pilih = t.tanya("\n1. Toggle pengingat   0. Kembali\nPilih: ")
        if pilih in ("0", ""):
            return
        if pilih == "1":
            status_baru = not ds.status_pengingat(nama)
            ds.ubah_status_pengingat(nama, status_baru)
            t.pesan("Pengingat sekarang " + ("AKTIF." if status_baru else "NONAKTIF."))
            t.tekan_enter()
        else:
            t.pesan("Pilihan tidak valid!")
            t.tekan_enter()
