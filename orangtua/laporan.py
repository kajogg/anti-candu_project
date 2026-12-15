import os
from datetime import datetime, timedelta

from umum.kunci import kunci_ctrl_c
from umum.login import clear_terminal
from umum import tampilan as ui
from umum.data_helper import baca_data
from orangtua.menu_aturan import BATAS_DEFAULT

# Kunci saat modul dimuat, sehingga semua function di file ini aman dari Ctrl+C.
# Aman dipanggil berulang kali.
kunci_ctrl_c()

# Alamat file data (di folder data/ pada project)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE_ANAK = os.path.join(BASE_DIR, "data", "anak.txt")
FILE_PENGGUNAAN = os.path.join(BASE_DIR, "data", "penggunaan.txt")

LEBAR = 58
HARI = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]
KATEGORI = ["edukasi", "produktif", "sosial", "hiburan", "game", "lainnya"]
TAB = ["Hari Ini", "7 Hari"]

# Jadwal bawaan, dihitung dalam menit sejak jam 00:00.
# Nanti bisa diganti kalau halaman Aturan sudah menyimpan jadwal ke file.
TIDUR_MULAI = 21 * 60           # 21:00
TIDUR_SELESAI = 5 * 60 + 30     # 05:30
TENANG_MULAI = 19 * 60          # 19:00
TENANG_SELESAI = 20 * 60        # 20:00
AKHIR_HARI = 24 * 60            # 24:00

# Format file (dipisah tanda |):
# anak.txt        : id | nama | usia | id_keluarga
# penggunaan.txt  : id_anak | tanggal | kategori | menit [| jam mulai]
#   - tanggal ditulis 2026-12-10, jam mulai ditulis 06:40
#   - kolom jam mulai OPSIONAL. Kalau tidak ada, bagian laporan yang
#     butuh jam (per jam, pertama/terakhir, malam, tenang) disembunyikan.

# -------------- Baca dan tulis file ----------------

def jam_ke_menit(teks):
    # "06:40" -> 400 (menit sejak 00:00)
    return int(teks[0:2]) * 60 + int(teks[3:5])

def pecah_baris(teks):
    # "a | b | c" -> ["a", "b", "c"] (spasi di pinggir dibuang)
    data = teks.strip().split("|")
    for i in range(len(data)):
        data[i] = data[i].strip()
    return data

def baca_anak_keluarga(id_keluarga):
    # Daftar anak milik satu keluarga
    hasil = []

    if not os.path.exists(FILE_ANAK):
        return hasil

    with open(FILE_ANAK, "r", encoding="utf-8") as file:
        for teks in file:
            if teks.strip() == "":
                continue

            data = pecah_baris(teks)
            if len(data) < 4:
                continue
            if data[3] != str(id_keluarga):
                continue    # anak milik keluarga lain

            hasil.append({
                "id": data[0],
                "nama": data[1],
                "umur": data[2],
                "batas": ambil_batas(data[0]),
            })

    return hasil

def ambil_batas(id_anak):
    # Batas harian (menit) dari aturan.txt, aturannya sama dengan Beranda
    hari_ini = HARI[datetime.now().weekday()].lower()
    total = 0
    ada = False

    for k in baca_data("aturan.txt"):
        if len(k) < 5 or k[0] != str(id_anak) or "batas" not in k[1].lower():
            continue

        hari = k[4].lower()
        if hari not in ("", "-", "setiap hari", "semua") and hari_ini not in hari:
            continue

        try:
            mulai = jam_ke_menit(k[2])
            selesai = jam_ke_menit(k[3])
        except ValueError:
            continue

        if selesai > mulai:
            total += selesai - mulai
            ada = True

    return total if ada else BATAS_DEFAULT

def baca_penggunaan(id_anak):
    # Mengambil semua sesi pemakaian milik satu anak
    semua = []

    if not os.path.exists(FILE_PENGGUNAAN):
        return semua

    with open(FILE_PENGGUNAAN, "r", encoding="utf-8") as file:
        for teks in file:
            if teks.strip() == "":
                continue

            data = pecah_baris(teks)
            if len(data) < 4:
                continue
            if data[0] != str(id_anak):
                continue    # bukan milik anak ini

            try:
                sesi = {
                    "tanggal": data[1],
                    "kategori": data[2].lower(),
                    "durasi": int(data[3]),
                    "mulai": None,          # None = jam tidak dicatat
                }
                if len(data) >= 5 and data[4] != "":
                    sesi["mulai"] = jam_ke_menit(data[4])
                semua.append(sesi)
            except ValueError:
                continue    # lewati baris yang rusak

    return semua

def tambah_penggunaan(id_anak, tanggal, kategori, durasi, mulai=None):
    # Dipanggil dari Mode Anak setiap ada sesi pemakaian baru.
    # tanggal = "2026-12-10", durasi = menit (angka), mulai = "06:40" (boleh kosong)
    data_baru = [str(id_anak), tanggal, kategori, str(durasi)]
    if mulai is not None:
        data_baru.append(mulai)

    with open(FILE_PENGGUNAAN, "a", encoding="utf-8") as file:
        file.write(" | ".join(data_baru) + "\n")

# -------------- Perhitungan ----------------

def ambil_tanggal(semua, tanggal):
    # Hanya sesi pada satu tanggal
    hasil = []
    for s in semua:
        if s["tanggal"] == tanggal:
            hasil.append(s)
    return hasil

def daftar_tanggal_7_hari():
    # 7 tanggal terakhir, yang paling lama di depan, hari ini di belakang
    hasil = []
    sekarang = datetime.now()
    for i in range(6, -1, -1):
        hasil.append(str(sekarang - timedelta(days=i))[:10])
    return hasil

def nama_hari(tanggal):
    # "2026-12-10" -> "Kam". weekday(): Senin = 0 ... Minggu = 6
    tahun = int(tanggal[0:4])
    bulan = int(tanggal[5:7])
    hari = int(tanggal[8:10])
    return HARI[datetime(tahun, bulan, hari).weekday()]

def hitung_total(sesi):
    total = 0
    for s in sesi:
        total = total + s["durasi"]
    return total

def hitung_per_jam(sesi):
    # Mengembalikan list 24 angka: menit pemakaian pada jam 0 sampai 23
    per_jam = [0] * 24

    for s in sesi:
        if s["mulai"] is None:
            continue        # sesi tanpa jam tidak bisa dimasukkan ke grafik
        jam = s["mulai"] // 60
        menit_mulai = s["mulai"] % 60
        sisa = s["durasi"]

        # Sesi yang melewati pergantian jam dipecah ke jam-jam berikutnya
        while sisa > 0 and jam < 24:
            muat = 60 - menit_mulai         # sisa menit di jam ini
            ambil = min(sisa, muat)
            per_jam[jam] = per_jam[jam] + ambil
            sisa = sisa - ambil
            jam = jam + 1
            menit_mulai = 0

    return per_jam

def hitung_per_kategori(sesi):
    hasil = {}
    for nama in KATEGORI:
        hasil[nama] = 0

    for s in sesi:
        if s["kategori"] in hasil:
            hasil[s["kategori"]] += s["durasi"]
        else:
            hasil["lainnya"] += s["durasi"]     # kategori tak dikenal

    return hasil

def urutkan_kategori(per_kategori):
    # Bubble sort: kategori dengan menit terbesar paling atas
    hasil = []
    for nama in KATEGORI:
        if per_kategori[nama] > 0:
            hasil.append([nama, per_kategori[nama]])

    n = len(hasil)
    for i in range(n):
        for j in range(n - i - 1):
            if hasil[j][1] < hasil[j + 1][1]:
                hasil[j], hasil[j + 1] = hasil[j + 1], hasil[j]
    return hasil

def cari_indeks_terbesar(daftar):
    # Linear search: posisi angka terbesar di list
    terbesar = 0
    for i in range(1, len(daftar)):
        if daftar[i] > daftar[terbesar]:
            terbesar = i
    return terbesar

def tumpang_tindih(awal1, akhir1, awal2, akhir2):
    # Berapa menit dua rentang waktu saling beririsan (0 kalau tidak)
    return max(0, min(akhir1, akhir2) - max(awal1, awal2))

def hitung_malam(sesi):
    # Menit pemakaian di jam tidur (21:00-24:00 dan 00:00-05:30)
    total = 0
    for s in sesi:
        if s["mulai"] is None:
            continue
        awal = s["mulai"]
        akhir = awal + s["durasi"]
        total += tumpang_tindih(awal, akhir, 0, TIDUR_SELESAI)
        total += tumpang_tindih(awal, akhir, TIDUR_MULAI, AKHIR_HARI)
    return total

def hitung_pelanggaran_tenang(sesi):
    # Jumlah sesi yang menyentuh blok waktu tenang
    jumlah = 0
    for s in sesi:
        if s["mulai"] is None:
            continue
        akhir = s["mulai"] + s["durasi"]
        if tumpang_tindih(s["mulai"], akhir, TENANG_MULAI, TENANG_SELESAI) > 0:
            jumlah = jumlah + 1
    return jumlah

def punya_jam(sesi):
    # True kalau minimal satu sesi mencatat jam mulai
    for s in sesi:
        if s["mulai"] is not None:
            return True
    return False

def jam_pertama(sesi):
    # Mulai pemakaian paling awal (menit). Hanya sesi yang punya jam.
    paling_awal = AKHIR_HARI
    for s in sesi:
        if s["mulai"] is not None and s["mulai"] < paling_awal:
            paling_awal = s["mulai"]
    return paling_awal

def jam_terakhir(sesi):
    # Selesai pemakaian paling akhir (menit), maksimal 23:59
    paling_akhir = 0
    for s in sesi:
        if s["mulai"] is None:
            continue
        akhir = min(s["mulai"] + s["durasi"], AKHIR_HARI - 1)
        if akhir > paling_akhir:
            paling_akhir = akhir
    return paling_akhir

# -------------- Helper tampilan ----------------

def garis():
    ui.garis()


def baris(teks=""):
    ui.baris(teks)


def judul(teks):
    ui.judul(teks)


def format_durasi(menit):
    jam = menit // 60
    sisa = menit % 60

    if jam == 0:
        return str(sisa) + "m"
    elif sisa == 0:
        return str(jam) + "j"

    return str(jam) + "j " + str(sisa) + "m"


def format_jam(menit):
    return str(menit // 60).zfill(2) + ":" + str(menit % 60).zfill(2)


def progress_bar(persen, panjang=24):
    return ui.progress_bar(persen, panjang)


def tampilkan_tab(aktif):
    teks = "  "

    for nama in TAB:
        if nama == aktif:
            teks += ui.warna("[" + nama + "]", ui.ORANYE, tebal=True) + "   "
        else:
            teks += ui.warna(nama, ui.UNGU) + "       "

    baris(teks)


def label_jam():
    baris(ui.warna(
        "     00          06          12          18          24",
        ui.UNGU
    ))


def grafik_per_jam(per_jam, tinggi=4):
    maks = max(per_jam)

    if maks == 0:
        maks = 1

    for level in range(tinggi, 0, -1):
        teks = "     "

        for nilai in per_jam:
            if nilai > 0 and (nilai / maks * tinggi >= level - 0.5 or level == 1):
                teks += ui.warna("█ ", ui.UNGU)
            elif level == 1:
                teks += ui.warna("_ ", ui.BIRU)
            else:
                teks += "  "

        baris(teks)

    label_jam()


def grafik_7_hari(total_harian, label, batas, tinggi=5):
    skala = max(batas, max(total_harian))

    if skala == 0:
        skala = 1

    level_batas = max(1, round(batas / skala * tinggi))

    for level in range(tinggi, 0, -1):
        teks = "    "

        for nilai in total_harian:
            if nilai / skala * tinggi >= level - 0.5 and nilai > 0:
                if nilai > batas:
                    teks += ui.warna("▒▒▒  ", ui.ORANYE)
                else:
                    teks += ui.warna("███  ", ui.HIJAU)
            elif level == level_batas:
                teks += ui.warna("---  ", ui.BIRU)
            else:
                teks += "     "

        baris(teks)

    angka = "    "
    nama = "    "

    for i in range(len(total_harian)):
        angka += str(total_harian[i]).ljust(5)

        warna_hari = ui.ORANYE if i == len(label) - 1 else ui.UNGU
        nama += ui.warna(label[i].ljust(5), warna_hari)

    baris(ui.warna(angka, ui.HIJAU))
    baris(nama)


def peta_jam(per_jam):
    maks = max(per_jam)
    teks = "     "

    for nilai in per_jam:
        if nilai == 0 or maks == 0:
            teks += ui.warna("· ", ui.BIRU)
        else:
            tingkat = int(nilai / maks * 3.99)
            teks += ui.warna("░▒▓█"[tingkat] + " ", ui.UNGU)

    baris(teks)
    label_jam()

# -------------- Tab Hari Ini ----------------

def layar_hari_ini(anak, semua_sesi):
    hari_ini = str(datetime.now())[:10]
    sesi = ambil_tanggal(semua_sesi, hari_ini)

    total = hitung_total(sesi)
    batas = anak["batas"]
    persen = round(total / batas * 100) if batas else 0

    per_kategori = urutkan_kategori(hitung_per_kategori(sesi))

    if persen >= 100:
        status = "Melewati batas"
        keterangan = "Lewat " + format_durasi(total - batas)
        warna_status = ui.ORANYE
    elif persen >= 80:
        status = "Hampir batas"
        keterangan = "Sisa " + format_durasi(batas - total)
        warna_status = ui.ORANYE
    else:
        status = "Aman"
        keterangan = "Sisa " + format_durasi(batas - total)
        warna_status = ui.HIJAU

    baris()

    baris(
        "  "
        + ui.warna(format_durasi(total), ui.BIRU, tebal=True)
        + " / "
        + ui.warna(format_durasi(batas), ui.UNGU)
        + "   "
        + ui.warna("(" + str(persen) + "%)", ui.warna_persen(persen), tebal=True)
        + "   "
        + ui.warna(status, warna_status, tebal=True)
    )

    baris("  [" + progress_bar(persen) + "]")

    kiri = "  " + ui.warna(str(len(per_kategori)) + " kategori", ui.UNGU)
    kanan = ui.warna(keterangan, warna_status) + "  "

    baris(kiri.ljust(LEBAR - len(kanan)) + kanan)

    baris()
    garis()

    # Rincian per kategori
    for item in per_kategori:
        persen_kat = round(item[1] / total * 100)

        baris(
            "  "
            + ui.warna(item[0].capitalize().ljust(10), ui.ORANYE)
            + "["
            + progress_bar(persen_kat, 20)
            + "] "
            + ui.warna(format_durasi(item[1]), ui.UNGU)
        )

    if len(per_kategori) == 0:
        baris(ui.warna("  Belum ada pemakaian hari ini.", ui.ORANYE))

    garis()

    # Bagian yang membutuhkan jam mulai
    if len(sesi) > 0 and not punya_jam(sesi):
        baris(ui.warna("  Rincian per jam belum tersedia", ui.ORANYE))
        baris(ui.warna("  (data pemakaian belum mencatat jam mulai).", ui.UNGU))
        garis()
        return

    baris(ui.warna("  Per jam", ui.BIRU, tebal=True))

    grafik_per_jam(hitung_per_jam(sesi))
    garis()

    # Kartu pertama, terakhir, malam
    if len(sesi) > 0:
        pertama = format_jam(jam_pertama(sesi))
        terakhir = format_jam(jam_terakhir(sesi))
    else:
        pertama = "-"
        terakhir = "-"

    baris(
        "  Pertama: "
        + ui.warna(pertama, ui.HIJAU)
        + "   Terakhir: "
        + ui.warna(terakhir, ui.ORANYE)
        + "   Malam: "
        + ui.warna(format_durasi(hitung_malam(sesi)), ui.UNGU)
    )

    baris(
        "  Waktu tenang: "
        + ui.warna(str(hitung_pelanggaran_tenang(sesi)) + " pelanggaran", ui.ORANYE)
    )

    garis()

# -------------- Tab 7 Hari ----------------

def layar_7_hari(anak, semua_sesi):
    tanggal_list = daftar_tanggal_7_hari()
    batas = anak["batas"]

    total_harian = []
    label = []
    sesi_7 = []
    hari_lewat = 0

    for tanggal in tanggal_list:
        sesi_hari = ambil_tanggal(semua_sesi, tanggal)

        total = hitung_total(sesi_hari)

        total_harian.append(total)
        label.append(nama_hari(tanggal))
        sesi_7 = sesi_7 + sesi_hari

        if total > batas:
            hari_lewat += 1

    baris(
        "  "
        + ui.warna("Menit per hari", ui.BIRU, tebal=True)
        + " (batas "
        + ui.warna(str(batas) + " mnt", ui.ORANYE)
        + ")"
    )

    grafik_7_hari(total_harian, label, batas)

    baris(
        "  "
        + ui.warna("█ sesuai batas", ui.HIJAU)
        + "  "
        + ui.warna("▒ lewat batas", ui.ORANYE)
        + "  "
        + ui.warna("--- batas", ui.BIRU)
    )

    baris(
        "  Melewati batas: "
        + ui.warna(
            str(hari_lewat) + " dari 7 hari",
            ui.ORANYE if hari_lewat > 0 else ui.HIJAU,
            tebal=True
        )
    )

    garis()

    if len(sesi_7) == 0:
        baris()
        baris(ui.warna("  Belum ada data pemakaian 7 hari terakhir.", ui.ORANYE))
        baris()
        garis()
        return

    if punya_jam(sesi_7):
        # Jam tersibuk
        per_jam = hitung_per_jam(sesi_7)
        sibuk = cari_indeks_terbesar(per_jam)

        baris(
            "  Jam tersibuk: "
            + ui.warna(
                format_jam(sibuk * 60) + "-" + format_jam((sibuk + 1) * 60),
                ui.ORANYE,
                tebal=True
            )
        )

        peta_jam(per_jam)
        garis()

        # Mulai, malam, dan waktu tenang
        baris(
            "  Mulai: "
            + ui.warna(format_jam(jam_pertama(sesi_7)), ui.HIJAU)
            + "   Malam: "
            + ui.warna(format_durasi(hitung_malam(sesi_7)), ui.UNGU)
            + "   Tenang: "
            + ui.warna(str(hitung_pelanggaran_tenang(sesi_7)) + "x", ui.ORANYE)
        )

        garis()

    else:
        baris(ui.warna("  Jam tersibuk belum tersedia", ui.ORANYE))
        baris(ui.warna("  (data pemakaian belum mencatat jam mulai).", ui.UNGU))
        garis()

    # Persentase kategori
    total_7 = hitung_total(sesi_7)

    for item in urutkan_kategori(hitung_per_kategori(sesi_7)):
        persen_kat = round(item[1] / total_7 * 100)

        baris(
            "  "
            + ui.warna(item[0].capitalize().ljust(10), ui.ORANYE)
            + "["
            + progress_bar(persen_kat, 20)
            + "] "
            + ui.warna(str(persen_kat) + "%", ui.UNGU)
        )

    garis()

def layar_cari_kegiatan(anak, semua_sesi):
    """Mencari riwayat penggunaan berdasarkan kategori."""
    clear_terminal()
    judul(" Cari Kegiatan - " + anak["nama"])
    garis()

    kata_kunci = input(
        ui.warna("Masukkan kategori yang dicari: ", ui.UNGU)
    ).strip().lower()

    if not kata_kunci:
        baris(ui.warna("Kata kunci tidak boleh kosong!", ui.ORANYE))
        input("\nTekan Enter untuk kembali...")
        return

    hasil = []

    # Linear Search: memeriksa kategori setiap sesi penggunaan.
    for sesi in semua_sesi:
        if kata_kunci in sesi["kategori"].lower():
            hasil.append(sesi)

    clear_terminal()
    judul(" Hasil Pencarian - " + anak["nama"])
    garis()

    if not hasil:
        baris(ui.warna("  Kegiatan tidak ditemukan.", ui.ORANYE))
    else:
        baris(f"  Ditemukan {len(hasil)} catatan penggunaan:")
        garis()

        for i, sesi in enumerate(hasil, 1):
            baris(f"  {i}. {sesi['kategori'].capitalize()}")
            baris(f"     Tanggal : {sesi['tanggal']}")
            baris(f"     Durasi  : {format_durasi(sesi['durasi'])}")

            if sesi["mulai"] is not None:
                baris(f"     Mulai   : {format_jam(sesi['mulai'])}")

            garis()

    input(ui.warna("\nTekan Enter untuk kembali...", ui.UNGU))

# -------------- Layar Laporan ----------------

def pilih_anak(anak_list):
    if len(anak_list) == 1:
        return anak_list[0]

    while True:
        clear_terminal()
        judul(" Laporan - Pilih Anak")

        for i in range(len(anak_list)):
            a = anak_list[i]

            baris(
                "  "
                + ui.warna(str(i + 1) + ".", ui.ORANYE, tebal=True)
                + " "
                + ui.warna(a["nama"], ui.BIRU, tebal=True)
                + " - "
                + ui.warna(str(a["umur"]) + " th", ui.UNGU)
            )

        garis()

        pilihan = input(
            "\n" + ui.warna("Pilih anak (nomor), Enter untuk kembali: ", ui.UNGU)
        ).strip()

        if pilihan == "":
            return None
        elif pilihan.isdigit() and 1 <= int(pilihan) <= len(anak_list):
            return anak_list[int(pilihan) - 1]
        else:
            print(ui.warna("Pilihan tidak valid!", ui.ORANYE, tebal=True))
            input(ui.warna("Tekan Enter untuk lanjut...", ui.UNGU))

def tampilkan_laporan(id_keluarga):
    kunci_ctrl_c()

    anak_list = baca_anak_keluarga(id_keluarga)

    if len(anak_list) == 0:
        clear_terminal()
        judul(" Laporan")
        baris()
        baris(ui.warna("  Belum ada profil anak.", ui.ORANYE))
        baris()
        garis()

        input(ui.warna("\nTekan Enter untuk kembali...", ui.UNGU))
        return

    anak = pilih_anak(anak_list)
    aktif = "Hari Ini"

    while anak is not None:
        clear_terminal()

        semua_sesi = baca_penggunaan(anak["id"])

        judul(" <- Laporan - " + anak["nama"] + " (" + str(anak["umur"]) + " th)")

        tampilkan_tab(aktif)
        garis()

        if aktif == "Hari Ini":
            layar_hari_ini(anak, semua_sesi)
        else:
            layar_7_hari(anak, semua_sesi)

        if len(anak_list) > 1:
            prompt = (
                "\nPilih tab (1-2), 3 ganti anak,  "
                "4 cari kegiatan, Enter kembali: ")
        else:
            prompt = ("\nPilih tab (1-2), 4 cari kegiatan, "
                      "Enter untuk kembali: ")


        pilihan = input(ui.warna(prompt, ui.UNGU)).strip()

        if pilihan == "":
            return
        elif pilihan == "1":
            aktif = "Hari Ini"
        elif pilihan == "2":
            aktif = "7 Hari"
        elif pilihan == "3" and len(anak_list) > 1:
            anak = pilih_anak(anak_list)
        elif pilihan == "4":
            layar_cari_kegiatan(anak, semua_sesi)
        else:
            print(ui.warna("Pilihan tidak valid!", ui.ORANYE, tebal=True))
            input(ui.warna("Tekan Enter untuk lanjut...", ui.UNGU))