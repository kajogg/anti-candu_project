"""
Menu Aturan orang tua.

Ctrl+C / Ctrl+Break / Ctrl+Z dikunci (lihat umum.kunci).
"""
import re

from umum.kunci import kunci_ctrl_c
from umum.data_helper import (
    PEMISAH, baca_data, tambah_data, perbarui_baris, catat_log, teks_valid,
)
from umum.login import clear_terminal
from umum.tampilan import (
    HARI, judul, baris, atas, bawah, pemisah, jeda, pesan_kotak, centang,
    format_durasi, progress_bar,
)
from orangtua.menu_profil import tanya, tanya_yn, konfirmasi_pin

# Kunci saat modul dimuat, sehingga semua function di file ini aman dari Ctrl+C.
# Aman dipanggil berulang kali.
kunci_ctrl_c()

JENIS_ATURAN = ["Tidur", "Tenang", "Sekolah", "Belajar", "Ibadah"]
JENIS_BATAS = "Batas"
SEMUA_HARI = "Setiap hari"

BATAS_DEFAULT = 120   # harus sama dengan BATAS_DEFAULT di metodeOrangtua.py
BATAS_MIN = 30        # menit
BATAS_MAKS = 480      # menit (8 jam)
LANGKAH = 15          # menit per tekan + / -

MAKS_PENGECUALIAN = 40


class _Batal(Exception):
    """Dilempar saat pengguna mengetik 'batal' di tengah pengisian."""


# ---------- Utilitas input ----------

def tanya_batal(prompt):
    jawaban = tanya(prompt)
    if jawaban.lower() == "batal":
        raise _Batal
    return jawaban


def format_jam(teks):
    """'7:30' / '07:30' -> '07:30'. None jika bukan jam 00:00-23:59 yang valid."""
    cocok = re.fullmatch(r"([01]?\d|2[0-3]):([0-5]\d)", teks.strip())
    if not cocok:
        return None
    return f"{int(cocok.group(1)):02d}:{cocok.group(2)}"


def pesan_format_jam(teks):
    """
    Penjelasan kenapa jam yang diketik salah, supaya pengguna langsung tahu
    bagian mana yang harus diperbaiki. Return None bila jamnya valid.
    """
    teks = teks.strip()
    if format_jam(teks) is not None:
        return None
    if not teks:
        return "Jam tidak boleh kosong. Isi dengan format HH:MM, contoh 07:30."
    if ":" not in teks:
        return "Pisahkan jam dan menit dengan titik dua (:), contoh 07:30."

    bagian = teks.split(":")
    if len(bagian) != 2 or not bagian[0].isdigit() or not bagian[1].isdigit():
        return "Hanya angka dan satu titik dua (:) yang boleh dipakai, contoh 07:30."

    jam, menit = bagian
    if int(jam) > 23:
        return f"Jam '{jam}' tidak valid. Jam harus antara 00 dan 23."
    if len(menit) != 2:
        return "Menit harus 2 digit (00-59), contoh 07:05."
    if int(menit) > 59:
        return f"Menit '{menit}' tidak valid. Menit harus antara 00 dan 59."
    return "Format jam salah. Gunakan HH:MM 24 jam, contoh 07:30."


def menit_dari_jam(teks):
    jam = format_jam(teks)
    return None if jam is None else int(jam[:2]) * 60 + int(jam[3:])


def jam_dari_menit(menit):
    return f"{menit // 60:02d}:{menit % 60:02d}"


def minta_jam(label, saat_ini=None, tidak_sama=None):
    """Minta jam HH:MM. Enter = pertahankan nilai saat ini (jika ada)."""
    while True:
        petunjuk = f" [{saat_ini}]" if saat_ini else ""
        teks = tanya_batal(f"Jam {label} (HH:MM){petunjuk}: ")

        if not teks and saat_ini:
            jam = saat_ini
        else:
            jam = format_jam(teks)
            if jam is None:
                # Beritahu langsung apa yang salah, lalu ulangi pertanyaan
                print(f"\n  (!) {pesan_format_jam(teks)}")
                print("      Silakan coba lagi.\n")
                continue

        if tidak_sama and jam == tidak_sama:
            print("\n  (!) Jam selesai tidak boleh sama dengan jam mulai.")
            print("      Silakan coba lagi.\n")
            continue
        return jam


def minta_pengecualian(saat_ini):
    while True:
        teks = tanya_batal(f"Pengecualian ('-' = tidak ada) [{saat_ini}]: ")
        if not teks:
            return saat_ini
        if PEMISAH in teks:
            print(f"Tidak boleh mengandung karakter '{PEMISAH}'.\n")
        elif not teks_valid(teks):
            print("Pengecualian tidak valid.\n")
        elif len(teks) > MAKS_PENGECUALIAN:
            print(f"Maksimal {MAKS_PENGECUALIAN} karakter.\n")
        else:
            return teks


# ---------- Hari (checkbox) ----------

def parse_hari(teks):
    """Teks hari tersimpan -> set indeks 0..6. Kosong/'-'/'setiap hari' = semua hari."""
    t = teks.strip().lower()
    if t in ("", "-", "setiap hari", "setiap", "semua"):
        return set(range(7))
    daftar = [x.strip() for x in t.split(",")]
    hasil = {i for i, h in enumerate(HARI) if h.lower() in daftar}
    return hasil or set(range(7))


def hari_ke_teks(terpilih):
    if len(terpilih) == 7:
        return SEMUA_HARI
    return ",".join(HARI[i] for i in sorted(terpilih))


def tampil_hari(terpilih):
    for rentang in (range(0, 4), range(4, 7)):
        baris("  " + "   ".join(
            f"{i + 1}.{centang(i in terpilih)} {HARI[i]}" for i in rentang
        ))


def pilih_hari(awal):
    """
    Checkbox hari. Angka 1-7 = toggle (boleh beberapa, mis. '1 3 5'),
    a = semua hari, k = hari kerja, w = akhir pekan, Enter = selesai.
    """
    terpilih = set(awal)
    pesan = ""

    while True:
        clear_terminal()
        judul("Pilih Hari")
        atas()
        baris()
        tampil_hari(terpilih)
        baris()
        pemisah()
        baris("  1-7 : centang/hapus hari (boleh beberapa: 1 3 5)")
        baris("  a   : semua hari      k : hari kerja (Sen-Jum)")
        baris("  w   : akhir pekan     Enter : selesai")
        bawah()
        if pesan:
            print(pesan)
            pesan = ""

        perintah = tanya_batal("\nPilihan: ").lower().replace(",", " ")

        if perintah == "":
            if terpilih:
                return terpilih
            pesan = "Pilih minimal satu hari!"
        elif perintah == "a":
            terpilih = set(range(7))
        elif perintah == "k":
            terpilih = set(range(5))
        elif perintah == "w":
            terpilih = {5, 6}
        elif all(ch in "1234567 " for ch in perintah):
            for ch in set(perintah.replace(" ", "")):
                terpilih ^= {int(ch) - 1}
        else:
            pesan = "Pilihan tidak valid!"


# ---------- Akses aturan.txt ----------

def ambil_aturan(id_anak, jenis):
    """Aturan (dict) milik anak untuk jenis tertentu, atau None bila belum diatur."""
    for k in baca_data("aturan.txt"):
        if k[0] == id_anak and k[1].lower() == jenis.lower():
            return {
                "mulai": k[2],
                "selesai": k[3],
                "hari": hari_ke_teks(parse_hari(k[4])),
                "pengecualian": k[5] or "-",
            }
    return None


def cari_bentrok(id_anak, jenis, mulai, selesai, hari_terpilih):
    """
    Cari aturan lain milik anak (selain 'jenis' ini dan selain Batas) yang jamnya
    persis sama (mulai & selesai) DAN harinya beririsan. Jam yang sama boleh
    dipakai asal harinya berbeda. Return (jenis_lain, teks_hari_irisan, teks_hari_lain)
    atau None bila tidak ada yang bentrok.
    """
    for lain in JENIS_ATURAN:
        if lain.lower() == jenis.lower():
            continue
        aturan = ambil_aturan(id_anak, lain)
        if not aturan:
            continue
        if format_jam(aturan["mulai"]) != mulai or format_jam(aturan["selesai"]) != selesai:
            continue
        irisan = hari_terpilih & parse_hari(aturan["hari"])
        if irisan:
            return lain, hari_ke_teks(irisan), aturan["hari"]
    return None


def batas_saat_ini(id_anak):
    """Batas harian (menit) dari baris pertama jenis 'batas' yang valid, atau default."""
    for k in baca_data("aturan.txt"):
        if k[0] == id_anak and "batas" in k[1].lower():
            mulai, selesai = menit_dari_jam(k[2]), menit_dari_jam(k[3])
            if mulai is not None and selesai is not None and selesai > mulai:
                return selesai - mulai
    return BATAS_DEFAULT


def simpan_aturan(kolom_baru, cocok_jenis):
    """
    Ganti SEMUA baris anak ini yang jenisnya cocok dengan satu baris baru.
    Baris anak/jenis lain tidak disentuh. Jika penulisan gagal, baris lama
    dikembalikan. Return True jika berhasil.
    """
    id_anak = kolom_baru[0]
    lama = []

    def cocok(k):
        if k[0] == id_anak and cocok_jenis(k[1].lower()):
            lama.append(k)
            return True
        return False

    try:
        perbarui_baris("aturan.txt", cocok)  # ubah=None -> hapus baris yang cocok
    except OSError:
        return False

    if tambah_data("aturan.txt", kolom_baru):
        return True

    for k in lama:  # rollback
        tambah_data("aturan.txt", k)
    return False


# ---------- Dialog simpan ----------

def tampil_ringkasan(nama_anak, topik, perubahan):
    clear_terminal()
    judul("Ringkasan Perubahan", f"{topik} - {nama_anak}")
    atas()
    baris()
    for label, lama, baru in perubahan:
        tanda = "" if lama == baru else "  (diubah)"
        baris(f"  {label}{tanda}")
        baris(f"    Sebelum : {lama}")
        baris(f"    Sesudah : {baru}")
        baris()
    bawah()


def konfirmasi_simpan(id_keluarga):
    """'Simpan perubahan?' lalu verifikasi PIN. True hanya jika keduanya lolos."""
    print()
    if not tanya_yn("Simpan perubahan?"):
        print("\nDibatalkan. Tidak ada perubahan yang disimpan.")
        return False

    print("\nVerifikasi PIN keluarga untuk menyimpan.")
    if not konfirmasi_pin(id_keluarga):
        print("\nPIN tidak terverifikasi. Perubahan TIDAK disimpan.")
        return False
    return True


def selesaikan_simpan(berhasil, keterangan_log, pelaku):
    """Catat log bila tersimpan, lalu tampilkan hasilnya."""
    print()
    if not berhasil:
        print("Gagal menyimpan ke aturan.txt. Data lama tetap berlaku.")
        return
    if catat_log("Aturan", keterangan_log, pelaku):
        pesan_kotak("Perubahan berhasil tersimpan.")
    else:
        pesan_kotak("Tersimpan, tetapi gagal mencatat ke log.", "!")


# ---------- Batas harian ----------

def edit_batas(id_keluarga, anak):
    pelaku = f"ortu:{id_keluarga}"
    lama = batas_saat_ini(anak["id"])
    baru = lama
    pesan = ""

    while True:
        clear_terminal()
        judul("Batas Harian", f"{anak['nama']} ({anak['usia']} th)")
        atas()
        baris()
        baris(f"  Saat ini  : {format_durasi(lama)} ({lama} menit)")
        if baru != lama:
            baris(f"  Diubah ke : {format_durasi(baru)} ({baru} menit)")
        baris(f"  [{progress_bar(round(baru / BATAS_MAKS * 100))}]")
        baris(f"  Rentang   : {BATAS_MIN}-{BATAS_MAKS} menit, langkah {LANGKAH}")
        baris()
        pemisah()
        baris(f"  [+] Tambah {LANGKAH} menit    [-] Kurangi {LANGKAH} menit")
        baris("  [S] Simpan                [B] Kembali tanpa simpan")
        bawah()
        if pesan:
            print(pesan)
            pesan = ""

        perintah = tanya("\nPilihan: ").lower()

        if perintah == "+":
            if baru + LANGKAH > BATAS_MAKS:
                pesan = f"Sudah mencapai batas maksimum ({BATAS_MAKS} menit)."
            else:
                baru += LANGKAH
        elif perintah == "-":
            if baru - LANGKAH < BATAS_MIN:
                pesan = f"Sudah mencapai batas minimum ({BATAS_MIN} menit)."
            else:
                baru -= LANGKAH
        elif perintah == "s":
            if baru == lama:
                pesan = "Belum ada perubahan untuk disimpan."
            else:
                break
        elif perintah in ("b", ""):
            return
        else:
            pesan = "Pilihan tidak valid! Gunakan +, -, S, atau B."

    tampil_ringkasan(anak["nama"], "Batas harian", [
        ("Batas harian", format_durasi(lama), format_durasi(baru)),
    ])
    if not konfirmasi_simpan(id_keluarga):
        jeda()
        return

    kolom = [anak["id"], JENIS_BATAS, "00:00", jam_dari_menit(baru), SEMUA_HARI, "-"]
    berhasil = simpan_aturan(kolom, lambda jenis: "batas" in jenis)
    selesaikan_simpan(
        berhasil,
        f"Batas harian {anak['nama']} ({anak['id']}): "
        f"{format_durasi(lama)} -> {format_durasi(baru)}",
        pelaku,
    )
    jeda()


# ---------- Aturan Tidur / Tenang / Sekolah / Belajar / Ibadah ----------

def edit_aturan(id_keluarga, anak, jenis):
    pelaku = f"ortu:{id_keluarga}"
    lama = ambil_aturan(anak["id"], jenis)

    clear_terminal()
    judul(f"Aturan {jenis}", f"{anak['nama']} ({anak['usia']} th)")
    atas()
    baris()
    if lama:
        baris(f"  Saat ini : {lama['mulai']}-{lama['selesai']}")
        baris(f"  Hari     : {lama['hari']}")
        baris(f"  Pengecualian : {lama['pengecualian']}")
    else:
        baris("  Aturan ini belum diatur.")
    baris()
    baris("  Enter = pertahankan nilai saat ini")
    baris("  Ketik 'batal' kapan saja untuk membatalkan")
    baris()
    bawah()
    print()

    awal_mulai = lama["mulai"] if lama else None
    awal_selesai = lama["selesai"] if lama else None
    awal_hari = parse_hari(lama["hari"]) if lama else set(range(7))

    try:
        while True:
            mulai = minta_jam("mulai", awal_mulai)
            selesai = minta_jam("selesai", awal_selesai, tidak_sama=mulai)
            hari_set = pilih_hari(awal_hari)

            bentrok = cari_bentrok(anak["id"], jenis, mulai, selesai, hari_set)
            if bentrok is None:
                break

            # Jam sama dengan aturan lain di hari yang sama: beri tahu, isi ulang
            lain, hari_irisan, hari_lain = bentrok
            clear_terminal()
            judul(f"Aturan {jenis}", f"{anak['nama']} ({anak['usia']} th)")
            print(f"\n  (!) Jam {mulai}-{selesai} sama dengan aturan {lain} "
                  f"pada hari: {hari_irisan}.")
            print(f"      Aturan {lain} berlaku: {hari_lain}.")
            print("      Ubah jamnya, atau pilih hari yang berbeda.\n")
            awal_mulai, awal_selesai, awal_hari = mulai, selesai, hari_set

        hari = hari_ke_teks(hari_set)
        clear_terminal()
        judul(f"Aturan {jenis}", f"{anak['nama']} ({anak['usia']} th)")
        print()
        pengecualian = minta_pengecualian(lama["pengecualian"] if lama else "-")
    except _Batal:
        print("\nDibatalkan. Tidak ada perubahan yang disimpan.")
        jeda()
        return

    baru = {"mulai": mulai, "selesai": selesai, "hari": hari, "pengecualian": pengecualian}
    if lama == baru:
        print("\nTidak ada perubahan.")
        jeda()
        return

    kosong = "(belum diatur)"
    tampil_ringkasan(anak["nama"], f"Aturan {jenis}", [
        ("Jam", f"{lama['mulai']}-{lama['selesai']}" if lama else kosong, f"{mulai}-{selesai}"),
        ("Hari", lama["hari"] if lama else kosong, hari),
        ("Pengecualian", lama["pengecualian"] if lama else kosong, pengecualian),
    ])
    if not konfirmasi_simpan(id_keluarga):
        jeda()
        return

    kolom = [anak["id"], jenis, mulai, selesai, hari, pengecualian]
    berhasil = simpan_aturan(kolom, lambda j: j == jenis.lower())
    selesaikan_simpan(
        berhasil,
        f"Aturan {jenis} {anak['nama']} ({anak['id']}): {mulai}-{selesai}, "
        f"hari {hari}, pengecualian {pengecualian}",
        pelaku,
    )
    jeda()


# ---------- Menu ----------

def daftar_anak(id_keluarga):
    return [
        {"id": a[0], "nama": a[1], "usia": a[2]}
        for a in baca_data("anak.txt") if a[3] == id_keluarga
    ]


def menu_aturan_anak(id_keluarga, anak):
    while True:
        clear_terminal()
        judul("Aturan Anak", f"{anak['nama']} ({anak['usia']} th)")
        atas()
        baris()
        baris(f"  1. Batas harian : {format_durasi(batas_saat_ini(anak['id']))}")
        for nomor, jenis in enumerate(JENIS_ATURAN, start=2):
            aturan = ambil_aturan(anak["id"], jenis)
            ringkas = f"{aturan['mulai']}-{aturan['selesai']}  {aturan['hari']}" if aturan else "belum diatur"
            baris(f"  {nomor}. {jenis.ljust(8)}    : {ringkas}")
        baris()
        baris("  Enter. Kembali ke beranda")
        baris()
        bawah()

        pilihan = tanya("\nPilih (1-6, Enter = kembali): ")

        if pilihan == "1":
            edit_batas(id_keluarga, anak)
        elif pilihan in ("2", "3", "4", "5", "6"):
            edit_aturan(id_keluarga, anak, JENIS_ATURAN[int(pilihan) - 2])
        elif pilihan == "":
            return
        else:
            print("\nPilihan tidak valid!")
            jeda()


def menu_aturan(id_keluarga, nama_keluarga):
    """Pilih anak milik keluarga, lalu kelola aturannya."""
    kunci_ctrl_c()

    while True:
        anak_list = daftar_anak(id_keluarga)

        clear_terminal()
        judul("Aturan", f"Keluarga {nama_keluarga}")
        atas()
        if not anak_list:
            baris()
            baris("  Belum ada profil anak.")
            baris("  Tambahkan profil anak lewat menu Anak.")
            baris()
            bawah()
            jeda()
            return

        baris()
        baris("  Pilih anak:")
        for i, a in enumerate(anak_list, start=1):
            baris(f"  {i}. {a['nama']} ({a['usia']} th)")
        baris()
        baris("  Enter. Kembali ke beranda")
        baris()
        bawah()

        pilihan = tanya(f"\nPilih (1-{len(anak_list)}, Enter = kembali): ")

        if pilihan == "":
            return
        if pilihan.isdigit() and 1 <= int(pilihan) <= len(anak_list):
            menu_aturan_anak(id_keluarga, anak_list[int(pilihan) - 1])
        else:
            print("\nPilihan tidak valid!")
            jeda()