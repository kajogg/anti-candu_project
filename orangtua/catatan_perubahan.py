import os
from datetime import datetime

from umum.login import clear_terminal
from umum import tampilan as ui

# Alamat file data: anti-candu_project/data/log_perubahan.txt
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE_LOG = os.path.join(BASE_DIR, "data", "log_perubahan.txt")

LEBAR = 58

# Tab filter: Semua, Aturan, Anak, PIN
FILTER = ["Semua", "Aturan", "Anak", "PIN"]

BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]

# -------------- Baca dan tulis file ----------------

def baca_semua_log():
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

            if len(data) >= 5:
                semua.append(data)

    return semua

def tambah_log(kategori, keterangan, pelaku="Ayah/Bunda"):
    # Dipanggil dari layar lain (Aturan, Profil Anak, Profil) setiap ada perubahan.
    # kategori = "Aturan", "Anak", atau "PIN"

    semua = baca_semua_log()

    if len(semua) == 0:
        id_baru = 1
    else:
        id_baru = int(semua[-1][0]) + 1

    waktu = str(datetime.now())[:16]    # Contoh "2026-11-14 19:02"
    data_baru = [str(id_baru), kategori, keterangan, pelaku, waktu]

    with open(FILE_LOG, "a", encoding="utf-8") as file:
        file.write(" | ".join(data_baru) + "\n")

# -------------- Helper tampilan ----------------

def garis():
    ui.garis()


def baris(teks=""):
    ui.baris(teks)


def tanggal_pendek(waktu_teks):
    # "2026-11-20 19:02" -> "20 Nov"
    tanggal = int(waktu_teks[8:10])
    bulan = int(waktu_teks[5:7])

    return str(tanggal) + " " + BULAN[bulan - 1]


def tanggal_jam(waktu_teks):
    return tanggal_pendek(waktu_teks) + ", " + waktu_teks[11:16]


def simbol_log(kategori, keterangan):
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

# -------------- Cuplikan untuk Beranda ----------------

def tampilkan_cuplikan(jumlah=2):
    semua = baca_semua_log()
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

def tampilkan_catatan():
    aktif = "Semua"

    while True:
        clear_terminal()
        semua = baca_semua_log()

        # Ambil catatan sesuai tab yang aktif
        hasil = []

        for log in semua:
            if aktif == "Semua" or log[1] == aktif:
                hasil.append(log)

        hasil.reverse()

        # Header
        ui.judul(" <- Catatan Perubahan")

        tampilkan_tab(aktif)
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
                        pelaku,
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
