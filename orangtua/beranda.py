import os
from datetime import datetime

from orangtua.notifikasi import jumlah_belum_dibaca
from orangtua.catatan_perubahan import tampilkan_cuplikan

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
    print("|" + "-" * LEBAR + "|")

def baris(teks=""):
    print("|" + teks.ljust(LEBAR) + "|")

def sapaan():
    jam = datetime.now().hour
    if jam < 11:
        return "Selamat Pagi"
    elif jam < 15:
        return " Selamat Siang"
    elif jam < 18:
        return "Selamat Sore"
    else:
        return "Selamat Malam"

def format_durasi(menit):
    # 155 -> "2j 23m", 240 -> "4j", 35 -> "35m"
    jam = menit // 60
    sisa = menit % 60

    if jam == 0:
        return str(sisa) + "m"
    elif sisa == 0:
        return str(jam) + "j"
    else:
        return str(jam) + "j " + str(sisa) + "m"

def progress_bar(persen, panjang=24):
    if persen >  100:
        persen = 100
    if persen < 100:
        persen = 0

    isi = round(persen / 100 * panjang)     # banyaknya kotak terisi
    return "█" * isi + "░" * (panjang - isi)

def hitung_persen(pakai, batas):
    if batas == 0:
        return 0
    return round(pakai/ batas * 100)

def grafik_mingguan(total_mingguan):
    # Grafik batang 4 tingkat, satu batang per hari 
    tinggi = 4
    maks = 1
    for nilai in total_mingguan:
        if nilai > maks:
            maks = nilai

    # Tinggi tiap batang: 0 sampai 4
    batang = []
    for nilai in total_mingguan:
        t = nilai * tinggi // maks
        if nilai > 0 and t == 0:
            t = 1       # supaya hari yang ada pemakaiannya tetap kelihatan
        batang.append(t)

    # Cetak dari tingkat paling atas ke bawah
    for level in range(tinggi, 0, -1):
        teks = "   "
        for t in batang:
            if t >= level:
                teks = teks + "███  "
            else:
                teks = teks + "     "
        baris(teks)

    # baris nama hari
    teks = "    "
    for nama in HARI:
        teks = teks + nama + "  "
    baris(teks)

# -------------- Bagian-bagian Beranda ----------------

def tampilkan_header(username):
    baru = jumlah_belum_dibaca()
    lonceng = "(N) Notifikasi"
    if baru > 0:
        lonceng = lonceng + " *" + str(baru)

    print("|" + "=" * LEBAR + "|")
    kiri = "  Keluarga " + username
    baris(kiri.ljust(LEBAR - len(lonceng) -2) + lonceng)
    baris(" " + sapaan() + ", Ayah/Bunda!")
    print("|" + "=" * LEBAR + "|") 

def tampilkan_ringkasan(anak_list, data_pakai):
    total_pakai = 0
    total_batas = 0
    daftar_id = []

    for anak in anak_list:
        total_pakai = total_pakai + pakai_hari_ini(anak["id"], data_pakai)
        total_batas = total_batas + anak["batas"]
        daftar_id.append(anak["id"])

    sisa = total_batas - total_pakai
    if sisa < 0:
        sisa = 0

    persen = hitung_persen(total_pakai, total_batas)

    baris()
    kanan = str(persen) + "%  "
    baris("  Penggunaan hari ini".ljust(LEBAR - len(kanan)) + kanan)
    baris("  [" + progress_bar(persen) + "]")
    baris("  Terpakai " + format_durasi(total_pakai)
          + "   Sisa " + format_durasi(sisa)
          + "   Batas " + format_durasi(total_batas))
    baris()

    grafik_mingguan(hitung_mingguan(daftar_id, data_pakai))
    baris()
    garis()

def tampilkan_kartu_anak(anak_list, data_pakai):
    # Satu kartu per anak: inisial, nama, usia, durasi pakai, progress
    for anak in anak_list:
        pakai = pakai_hari_ini(anak["id"], data_pakai)
        persen = hitung_persen(pakai, anak["batas"])

        inisial = anak["nama"][0].upper()
        baris("  (" + inisial + ") " + anak["nama"] + " - " + anak["usia"] + " th")
        baris("      " + format_durasi(pakai) + " / " + format_durasi(anak["batas"])
              + "   [" + progress_bar(persen, 20) + "] " + str(persen) + "%")
        garis()

# ---------- Layar Beranda ----------

def tampilkan_beranda(username):
    anak_list = baca_anak(username)
    data_pakai = baca_tabel(FILE_PENGGUNAAN, 4)

    tampilkan_header(username)

    if len(anak_list) == 0:
        baris()
        baris("  Belum ada profil anak.")
        baris("  Tambahkan profil anak lewat menu Anak.")
        baris()
        garis()
    else:
        tampilkan_ringkasan(anak_list, data_pakai)
        tampilkan_kartu_anak(anak_list, data_pakai)

    tampilkan_cuplikan()
    garis()




