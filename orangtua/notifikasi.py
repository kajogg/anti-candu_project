"""
Notifikasi orang tua.

Ctrl+C / Ctrl+Break / Ctrl+Z dikunci (lihat umum.kunci).
"""
import os
from datetime import datetime

from umum.kunci import kunci_ctrl_c
from umum.login import clear_terminal
from umum.hukuman import periksa_pelanggaran
from umum.tampilan import (
    LEBAR, BIRU, ORANYE, HIJAU, UNGU,
    warna, panjang_tampil, garis, baris, judul, jeda,
)

# Kunci saat modul dimuat, sehingga semua function di file ini aman dari Ctrl+C.
# Aman dipanggil berulang kali.
kunci_ctrl_c()

# Lokasi file: anti-candu_project/data/notifikasi.txt
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE_NOTIF = os.path.join(BASE_DIR, "data", "notifikasi.txt")

def baca_semua_notif():
    semua = [] # list kosong untuk menampung semua notifikasi

    # kalau file belum ada, langsung kembalikan list kosong
    if not os.path.exists(FILE_NOTIF):
        return semua

    with open(FILE_NOTIF, "r", encoding= "utf-8") as file:
        for baris in file:
            baris = baris.strip()   # buang spasi dan enter di ujung
            if baris == "":
                continue            # lewati baris kosong

            data = baris.split("|")     # pecah baris menjadi list, pemisahnya tanda |
            for i in range(len(data)):
                data[i] = data[i].strip()   # buang spasi di setiap bagian

            if len(data) >= 6:      # hanya ambil baris yang lengkap (6 kolom)
                semua.append(data)
    return semua

def tulis_semua_notif(semua):
    # mode "w" = menimpa isi file dengan data terbaru
    with open(FILE_NOTIF, "w", encoding="utf-8") as file:
        for data in semua:
            file.write(" | ".join(data) + "\n")     # gabungkan list jadi satu baris

def tambah_notifikasi(untuk, pesan, jenis):
    # untuk = "ortu" atau "anak"
    # jenis = "peringatan", "istirahat", "tidur", atau "batas"
    semua = baca_semua_notif()

    if len(semua) == 0:
        id_baru = 1
    else:
        id_baru = int(semua[-1][0]) + 1     # id terakhir ditambah 1

    # str(datetime.now()) hasilnya "2026-12-09 21:31:45.123456"
    # ambil 16 huruf pertama saja: "2026-12-09 21:31"
    waktu = str(datetime.now())[:16]
    data_baru = [str(id_baru), untuk, pesan, "belum", waktu, jenis]

    # mode "a" = append, menambah di baris paling bawah
    with open(FILE_NOTIF, "a", encoding="utf-8") as file:
        file.write(" | ".join(data_baru) + "\n")

def sudah_ada_hari_ini(awalan, jenis):
    # Supaya peringatan yang sama tidak dibuat berulang dalam satu hari
    hari_ini = str(datetime.now())[:10]
    for notif in baca_semua_notif():
        if (notif[1] == "ortu" and notif[5] == jenis
                and notif[4][:10] == hari_ini and notif[2].startswith(awalan)):
            return True
    return False

def periksa_batas(id_keluarga):
    # Dipanggil dari Beranda: buat peringatan 80% / batas penuh
    # import di dalam fungsi supaya tidak terjadi circular import
    from orangtua.laporan import (
        baca_anak_keluarga, baca_penggunaan, ambil_tanggal, hitung_total,
    )
    hari_ini = str(datetime.now())[:10]

    for anak in baca_anak_keluarga(id_keluarga):
        total = hitung_total(ambil_tanggal(baca_penggunaan(anak["id"]), hari_ini))
        batas = anak["batas"]

        periksa_pelanggaran(anak["id"], anak["nama"], batas)

        if batas <= 0 or total * 100 < batas * 80:
            continue

        if total >= batas:
            jenis = "batas"
            awalan = anak["nama"] + " sudah mencapai "
            pesan = awalan + "batas harian"
        else:
            jenis = "peringatan"
            awalan = anak["nama"] + " sudah "
            pesan = awalan + str(round(total / batas * 100)) + "% dari batas harian"

        if not sudah_ada_hari_ini(awalan, jenis):
            tambah_notifikasi("ortu", pesan, jenis)

def jumlah_belum_dibaca():
    # Dipakai Beranda
    jumlah =  0
    for notif in baca_semua_notif():
        if notif[1] == "ortu" and notif[3] == "belum":
            jumlah = jumlah + 1
    return jumlah

# -------------- Helper tampilan ----------------

# Warna ikon tiap jenis notifikasi (mengikuti desain Figma)
WARNA_JENIS = {
    "(!)": ORANYE,      # peringatan 80%
    "(~)": HIJAU,       # istirahat
    "(Z)": UNGU,        # lewat jam tidur
    "(P)": BIRU,        # batas penuh
    "(X)": ORANYE,      # hukuman
    "(i)": BIRU,
}

# Warna lingkaran inisial anak: dipilih dari huruf pertama nama
WARNA_AVATAR = [ORANYE, HIJAU, UNGU]

def simbol_jenis(jenis):
    # ikon di sisi kanan kartu
    if jenis == "peringatan":
        return "(!)"
    elif jenis == "istirahat":
        return "(~)"
    elif jenis == "tidur":
        return "(Z)"
    elif jenis == "batas":
        return "(P)"
    elif jenis == "hukuman":
        return "(X)"
    else:
        return "(i)"

def waktu_lalu(waktu_teks):
    # mengubah "2026-12-09 21:31" menjadi "Baru saja", "10 mnt", "3 jam", "Kemarin", "4 hari"

    # Ambil potongan angka dari teks dengan slicing
    tahun = int(waktu_teks[0:4])
    bulan = int(waktu_teks[5:7])
    tanggal = int(waktu_teks[8:10])
    jam = int(waktu_teks[11:13])
    menit = int(waktu_teks[14:16])

    waktu_notif = datetime(tahun, bulan, tanggal, jam, menit)
    sekarang = datetime.now()

    tgl_notif = datetime(tahun, bulan, tanggal)
    tgl_sekarang = datetime(sekarang.year, sekarang.month, sekarang.day)
    selisih_hari = (tgl_sekarang - tgl_notif).days

    if selisih_hari == 1:
        return "Kemarin"
    elif selisih_hari > 1:
        return str(selisih_hari) + " hari"

    # sisanya: kejadian hari ini, hitung selisih menitnya
    selisih = sekarang - waktu_notif
    total_menit = selisih.seconds // 60

    if selisih_hari < 0 or total_menit < 1:
        return "Baru saja"
    elif total_menit < 60:
        return str(total_menit) + " mnt"
    else:
        return str(total_menit // 60) + " jam"

# -------------- Layar Notifikasi ----------------

def tampilkan_notifikasi():
    kunci_ctrl_c()

    clear_terminal()
    semua = baca_semua_notif()

    # Ambil notifikasi untuk orang tua saja
    milik_ortu = []
    for notif in semua:
        if notif[1] == "ortu":
            milik_ortu.append(notif)

    milik_ortu.reverse()    # balik urutan: yg terbaru di atas

    judul("Notifikasi")

    jumlah_baru = 0

    if len(milik_ortu) == 0:
        baris()
        baris("  Belum ada notifikasi.")
        baris()
        garis()
    else:
        for notif in milik_ortu:
            pesan = notif[2]
            status = notif[3]
            waktu = notif[4]
            jenis = notif[5]

            inisial = pesan[0].upper() if pesan else "-" # huruf pertama nama anak
            simbol = simbol_jenis(jenis)

            # warna avatar tergantung huruf pertama (R -> hijau, N -> oranye)
            warna_avatar = WARNA_AVATAR[ord(inisial) % len(WARNA_AVATAR)]

            if status == "belum":
                tanda = warna("*", ORANYE, tebal=True)      # penanda belum dibaca
                teks_pesan = warna(pesan[:36], BIRU, tebal=True)
                jumlah_baru = jumlah_baru + 1
            else:
                tanda = " "
                teks_pesan = pesan[:36]

            # baris 1: tanda, inisial, pesan di kiri, simbol jenis di kanan
            kiri = " " + tanda + " (" + warna(inisial, warna_avatar, tebal=True) + ") " + teks_pesan
            kanan = warna(simbol, WARNA_JENIS.get(simbol, BIRU), tebal=True) + "  "
            # panjang_tampil = panjang teks di layar (kode warna tidak dihitung)
            spasi = LEBAR - panjang_tampil(kiri) - panjang_tampil(kanan)
            baris(kiri + " " * spasi + kanan)

            # baris 2: keterangan waktu
            baris("        " + waktu_lalu(waktu))
            garis()

    if jumlah_baru > 0:
        teks_baru = warna(str(jumlah_baru) + " notifikasi baru", ORANYE, tebal=True)
    else:
        teks_baru = warna("0 notifikasi baru", HIJAU)
    baris(" " + warna("*", ORANYE, tebal=True) + " = belum dibaca    |   " + teks_baru)
    baris(" " + warna("(!)", ORANYE) + " 80%  " + warna("(~)", HIJAU) + " istirahat  "
          + warna("(Z)", UNGU) + " tidur  " + warna("(P)", BIRU) + " batas penuh")
    garis()

    # setelah layar dibuka, semua notifikasi orang tua dianggap sudah dibaca
    for notif in semua:
        if notif[1] == "ortu":
            notif[3] = "sudah"
    tulis_semua_notif(semua)

    jeda()