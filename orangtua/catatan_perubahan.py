import os

from umum.kunci import kunci_ctrl_c
from umum.login import clear_terminal
from umum.data_helper import catat_log
from umum import tampilan as ui
from umum.login import cek_exit

# Kunci saat modul dimuat, sehingga semua function di file ini aman dari
# Ctrl+C / Ctrl+Break / Ctrl+Z (lihat umum.kunci). Aman dipanggil berulang kali.
kunci_ctrl_c()

# Alamat file data: anti-candu_project/data/log_perubahan.txt
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE_LOG = os.path.join(BASE_DIR, "data", "log_perubahan.txt")

LEBAR = 58

# Tab filter: Semua, Aturan, Anak, PIN
FILTER = ["Semua", "Aturan", "Anak", "PIN"]

BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]

# Format pelaku yang dicatat tiap menu: "ortu:<id_keluarga>", contoh "ortu:K001"
PREFIX_PELAKU = "ortu:"

# Daftar simbol: (simbol, arti). Dipakai untuk legenda di layar Catatan Perubahan.
#   (A)  = Anak            -> kategori "Anak" (tambah/ubah profil anak)
#   (K)  = Kunci / PIN     -> kategori "PIN" (ganti PIN)
#   (Z)  = Tidur           -> kategori "Aturan", keterangan memuat "tidur"
#   (<3) = Dukungan        -> kategori "Aturan", keterangan memuat "Dukungan"
#   (=)  = Lainnya         -> aturan umum dan kategori lain (mis. sesi/kunci/keluar)
LEGENDA = [
    ("(A)", "Anak"),
    ("(K)", "PIN"),
    ("(Z)", "Tidur"),
    ("(<3)", "Dukungan"),
    ("(=)", "Lainnya"),
]

# -------------- Baca dan tulis file ----------------

def baca_semua_log(id_keluarga=None):
    # Hasilnya list of list. Jika id_keluarga diisi, hanya catatan milik
    # keluarga itu (kolom pelaku == "ortu:<id_keluarga>") yang diambil.
    semua = []

    if not os.path.exists(FILE_LOG):
        return semua

    with open(FILE_LOG, "r", encoding="utf-8") as file:
        for baris in file:
            baris = baris.strip()
            if baris == "":
                continue

            data = baris.split("|")
            for i in range(len(data)):
                data[i] = data[i].strip()

            if len(data) < 5:
                continue

            if id_keluarga is not None and data[3] != PREFIX_PELAKU + id_keluarga:
                continue

            semua.append(data)

    return semua


def tambah_log(kategori, keterangan, pelaku="Ayah/Bunda"):
    # Dipertahankan agar pemanggil lama tidak error. Sekarang memakai
    # catat_log() dari data_helper supaya ID (L001, ...) dan format konsisten.
    # Agar catatan muncul di layar keluarga, isi pelaku dengan "ortu:<id_keluarga>".
    return catat_log(kategori, keterangan, pelaku)


def nama_pelaku(pelaku):
    # "ortu:K001" -> "Ayah/Bunda"
    if pelaku.startswith(PREFIX_PELAKU):
        return "Ayah/Bunda"
    return pelaku

# -------------- Helper tampilan ----------------

def garis():
    ui.garis()


def baris(teks=""):
    ui.baris(teks)


def tanggal_pendek(waktu_teks):
    # "2026-11-20 19:02" -> "20 Nov"
    try:
        tanggal = int(waktu_teks[8:10])
        bulan = int(waktu_teks[5:7])
        return str(tanggal) + " " + BULAN[bulan - 1]
    except (ValueError, IndexError):
        return waktu_teks[:10]


def tanggal_jam(waktu_teks):
    return tanggal_pendek(waktu_teks) + ", " + waktu_teks[11:16]


def simbol_log(kategori, keterangan):
    # Menentukan simbol di depan tiap catatan:
    #   kategori "PIN"    -> (K)
    #   kategori "Anak"   -> (A)
    #   kategori "Aturan" -> (Z) jika keterangan memuat "tidur",
    #                        (<3) jika memuat "Dukungan", selain itu (=)
    #   kategori lain     -> (=)   (mis. "Mode Orang Tua dikunci", "Keluar dari aplikasi")
    if kategori == "PIN":
        return "(K)"
    elif kategori == "Anak":
        return "(A)"
    else:
        if "tidur" in keterangan:
            return "(Z)"
        elif "Dukungan" in keterangan:
            return "(<3)"
        else:
            return "(=)"


def warna_kategori(kategori):
    # PIN = ungu, Anak = hijau, Aturan = oranye, kategori lain = biru
    if kategori == "PIN":
        return ui.UNGU
    elif kategori == "Anak":
        return ui.HIJAU
    elif kategori == "Aturan":
        return ui.ORANYE
    else:
        return ui.BIRU


def tampilkan_tab(aktif):
    teks = "  "

    for i in range(len(FILTER)):
        nama = FILTER[i]

        if nama == aktif:
            teks += ui.warna(
                "[" + str(i + 1) + " " + nama + "]",
                ui.ORANYE,
                tebal=True
            ) + "  "
        else:
            teks += ui.warna(
                str(i + 1) + " " + nama,
                ui.UNGU
            ) + "   "

    baris(teks)


def tampilkan_legenda():
    # Satu baris penjelasan simbol, contoh: (A) Anak  (K) PIN  (Z) Tidur ...
    teks = "  "

    for simbol, arti in LEGENDA:
        teks += ui.warna(simbol, ui.ORANYE, tebal=True) + " " + ui.warna(arti, ui.UNGU) + "  "

    baris(teks)

# -------------- Cuplikan untuk Beranda ----------------

def tampilkan_cuplikan(id_keluarga, jumlah=2):
    semua = baca_semua_log(id_keluarga)
    semua.reverse()

    kiri = "  Catatan Perubahan"
    kanan = "Lihat semua (C)  "

    spasi = LEBAR - len(kiri) - len(kanan)

    baris(
        ui.warna(kiri, ui.BIRU, tebal=True)
        + " " * max(1, spasi)
        + ui.warna(kanan, ui.ORANYE, tebal=True)
    )

    if len(semua) == 0:
        baris(
            ui.warna("  Belum ada catatan.", ui.UNGU)
        )
        return

    batas = min(jumlah, len(semua))

    for i in range(batas):
        log = semua[i]

        kiri = "  " + log[2][:38]
        kanan = tanggal_pendek(log[4]) + " "

        spasi = LEBAR - len(kiri) - len(kanan)

        baris(
            ui.warna(kiri, ui.HIJAU)
            + " " * max(1, spasi)
            + ui.warna(kanan, ui.ORANYE)
        )

# -------------- Layar Catatan Perubahan ----------------

def tampilkan_catatan(id_keluarga):
    kunci_ctrl_c()

    aktif = "Semua"

    while True:
        clear_terminal()
        semua = baca_semua_log(id_keluarga)

        # Ambil catatan sesuai tab yang aktif
        hasil = []

        for log in semua:
            if aktif == "Semua" or log[1] == aktif:
                hasil.append(log)

        hasil.reverse()

        # Header
        ui.judul(" <- Catatan Perubahan")

        tampilkan_tab(aktif)
        tampilkan_legenda()
        garis()

        if len(hasil) == 0:
            baris()
            baris(
                ui.warna(
                    "  Belum ada catatan.",
                    ui.ORANYE
                )
            )
            baris()
            garis()

        else:
            for log in hasil:
                kategori = log[1]
                keterangan = log[2]
                pelaku = log[3]
                waktu = log[4]

                simbol = simbol_log(kategori, keterangan)
                warna = warna_kategori(kategori)

                # Baris keterangan perubahan
                baris(
                    " "
                    + ui.warna(
                        simbol.ljust(5),
                        warna,
                        tebal=True
                    )
                    + ui.warna(
                        keterangan[:48],
                        ui.BIRU
                    )
                )

                # Baris tanggal dan pelaku
                baris(
                    "      "
                    + ui.warna(
                        tanggal_jam(waktu),
                        ui.ORANYE
                    )
                    + ui.warna(" - oleh ", ui.UNGU)
                    + ui.warna(
                        nama_pelaku(pelaku),
                        ui.HIJAU
                    )
                )

                garis()

        pilihan = input(
            "\n" + ui.warna(
                "Pilih tab (1-4), Enter untuk kembali: ",
                ui.UNGU
            )
        ).strip()
        cek_exit(pilihan)

        if pilihan == "":
            return

        elif pilihan in ("1", "2", "3", "4"):
            aktif = FILTER[int(pilihan) - 1]

        else:
            print(
                ui.warna(
                    "Pilihan tidak valid!",
                    ui.ORANYE,
                    tebal=True
                )
            )

            input(
                ui.warna(
                    "Tekan Enter untuk lanjut...",
                    ui.UNGU
                )
            )