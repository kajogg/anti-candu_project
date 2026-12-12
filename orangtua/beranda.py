"""
Beranda (versi lama, membaca file langsung).

Ctrl+C / Ctrl+Break / Ctrl+Z dikunci (lihat umum.kunci).
"""
import os
from datetime import datetime

from umum.kunci import kunci_ctrl_c
from orangtua.notifikasi import jumlah_belum_dibaca
from orangtua.catatan_perubahan import tampilkan_cuplikan
from umum import tampilan as ui

# Kunci saat modul dimuat, sehingga semua function di file ini aman dari Ctrl+C.
# Aman dipanggil berulang kali.
kunci_ctrl_c()

# Alamat file data
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE_ANAK = os.path.join(BASE_DIR, "data", "anak.txt")
FILE_PENGGUNAAN = os.path.join(BASE_DIR, "data", "penggunaan.txt")

LEBAR = 58
BATAS_AWAL = 120    # batas harian (menit) kalau anak.txt tidak punya kolom batas
HARI = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]

# -------------- Baca file ----------------

def baca_tabel(alamat_file, kolom_minimal):
    # Membaca file txt, hhasilnya list of list.
    hasil = []

    if not os.path.exists(alamat_file):
        return hasil

    with open(alamat_file, "r", encoding="utf-8") as file:
        for isi in file:
            isi = isi.strip()
            if isi == "":
                continue

            data = isi.split("|")
            for i in range(len(data)):
                data[i] = data[i].strip()

            if len(data)  >= kolom_minimal:
                hasil.append(data)

    return hasil

def baca_anak(username):
    # Ambil anak milik username ini saja. Tiap anak disimpan sebagai dictionary.
    anak_list = []

    for data in baca_tabel(FILE_ANAK, 4):
        if data[3] == username:
            batas = BATAS_AWAL
            if len(data) >= 5:
                batas = int(data[4])

            anak = {
                "id": data[0],
                "nama": data[1],
                "usia": data[2],
                "batas": batas
            }
            anak_list.append(anak)

    return anak_list

# -------------- Hitung Pemakaian ----------------

def pakai_hari_ini(id_anak, data_pakai):
    # Jumlahmenit pemakaian satu anak pada hari ini
    hari_ini = str(datetime.now())[:10]     # contoh "2026-12-11"
    total = 0

    for data in data_pakai:
        if data[0] == id_anak and data[1] == hari_ini:
            total = total + int(data[3])

    return total

def hitung_mingguan(daftar_id, data_pakai):
    # Total per menit per hari (Senin sampai Minggu) di minggu ini, untuk semua anak.
    # Hasilnya list 7 angka
    total = [0, 0, 0, 0, 0 , 0, 0]

    sekarang = datetime.now()
    hari_ini = datetime(sekarang.year, sekarang.month, sekarang.day)

    for data in data_pakai:
        if data[0] in daftar_id:
            tgl = data[1]
            tanggal = datetime(int(tgl[0:4]), int(tgl[5:7]),  int(tgl[8:10]))

            selisih = (hari_ini - tanggal).days     # beberapa hari yang lalu
            urutan = tanggal.weekday()              # 0 = Senin ... 6 = Minggu

            # Hanya hitung yang masih di minggu ini
            if selisih >= 0 and selisih <= hari_ini.weekday():
                total[urutan] = total[urutan] + int(data[3])

    return total

# -------------- Helper Tampilan ----------------

def garis():
    ui.garis()


def baris(teks=""):
    ui.baris(teks)


def sapaan():
    return ui.sapaan()


def format_durasi(menit):
    return ui.format_durasi(menit)


def progress_bar(persen, panjang=24):
    return ui.progress_bar(persen, panjang)


def hitung_persen(pakai, batas):
    if batas == 0:
        return 0
    return round(pakai / batas * 100)


def grafik_mingguan(total_mingguan):
    ui.grafik_mingguan(total_mingguan)

# -------------- Bagian-bagian Beranda ----------------

def tampilkan_header(username):
    baru = jumlah_belum_dibaca()

    lonceng = "(N) Notifikasi"
    if baru > 0:
        lonceng += " *" + str(baru)

    ui.garis_tebal()

    kiri = "  Keluarga " + username

    baris(
        ui.warna(
            kiri.ljust(LEBAR - len(lonceng) - 2),
            ui.BIRU,
            tebal=True
        )
        + ui.warna(lonceng, ui.ORANYE, tebal=True)
    )

    baris(
        ui.warna(
            "  " + sapaan() + ", Ayah/Bunda!",
            ui.UNGU,
            tebal=True
        )
    )

    ui.garis_tebal()

def tampilkan_ringkasan(anak_list, data_pakai):
    total_pakai = 0
    total_batas = 0
    daftar_id = []

    for anak in anak_list:
        total_pakai += pakai_hari_ini(anak["id"], data_pakai)
        total_batas += anak["batas"]
        daftar_id.append(anak["id"])

    sisa = max(0, total_batas - total_pakai)

    persen = hitung_persen(total_pakai, total_batas)

    baris()

    baris(
        "  " + ui.warna(
            "Penggunaan hari ini",
            ui.BIRU,
            tebal=True
        )
        + " " + ui.warna(
            str(persen) + "%",
            ui.warna_persen(persen),
            tebal=True
        )
    )

    baris(
        "  ["
        + progress_bar(persen)
        + "]"
    )

    baris(
        "  Terpakai "
        + ui.warna(format_durasi(total_pakai), ui.ORANYE)
        + "   Sisa "
        + ui.warna(format_durasi(sisa), ui.HIJAU)
        + "   Batas "
        + ui.warna(format_durasi(total_batas), ui.UNGU)
    )

    baris()

    grafik_mingguan(
        hitung_mingguan(daftar_id, data_pakai)
    )

    baris()
    garis()

def tampilkan_kartu_anak(anak_list, data_pakai):

    for anak in anak_list:
        pakai = pakai_hari_ini(anak["id"], data_pakai)
        persen = hitung_persen(pakai, anak["batas"])

        inisial = anak["nama"][0].upper()

        baris(
            "  "
            + ui.warna("(" + inisial + ")", ui.ORANYE, tebal=True)
            + " "
            + ui.warna(anak["nama"], ui.BIRU, tebal=True)
            + " - "
            + ui.warna(anak["usia"] + " th", ui.UNGU)
        )

        baris(
            "      "
            + ui.warna(format_durasi(pakai), ui.ORANYE)
            + " / "
            + ui.warna(format_durasi(anak["batas"]), ui.UNGU)
            + "   ["
            + progress_bar(persen, 20)
            + "] "
            + ui.warna(
                str(persen) + "%",
                ui.warna_persen(persen),
                tebal=True
            )
        )

        garis()

# ---------- Layar Beranda ----------

def tampilkan_beranda(username):
    kunci_ctrl_c()

    anak_list = baca_anak(username)
    data_pakai = baca_tabel(FILE_PENGGUNAAN, 4)

    tampilkan_header(username)

    if len(anak_list) == 0:
        baris()
        baris(ui.warna("  Belum ada profil anak.", ui.ORANYE))
        baris(ui.warna(
            "  Tambahkan profil anak lewat menu Anak.",
            ui.UNGU
        ))
        baris()
        garis()

    else:
        tampilkan_ringkasan(anak_list, data_pakai)
        tampilkan_kartu_anak(anak_list, data_pakai)

    tampilkan_cuplikan()
    garis()