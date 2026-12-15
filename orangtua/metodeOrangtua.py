"""
Beranda & alur orang tua.

Membaca data/anak.txt (id|nama|usia|id_keluarga),
data/penggunaan.txt (id_anak|tanggal|kategori|menit) dan
data/aktivitas.txt (tanggal|anak|jenis|durasi_menit|bonus_menit|catatan).
Menu 2 (Anak)     -> orangtua.menu_anak
Menu 3 (Laporan)  -> orangtua.laporan
Menu 4 (Aturan)   -> orangtua.menu_aturan
Menu 5 (Profil)   -> orangtua.menu_profil
Menu N (Notifikasi)         -> orangtua.notifikasi
Menu C (Catatan Perubahan)  -> orangtua.catatan_perubahan

Alur masuk: jika data/keluarga.txt masih kosong, langsung register lalu login;
jika sudah ada akun, langsung login (tanpa pertanyaan y/n).

Ctrl+C / Ctrl+Break / Ctrl+Z dikunci selama alur orang tua berjalan
(lihat umum.kunci_ctrl_c).
"""
from datetime import datetime, timedelta

# Sesuaikan nama modul ini dengan lokasi file kunci Ctrl+C milikmu.
from umum.kunci import kunci_ctrl_c

from umum.login import cek_exit, clear_terminal, loading, login
from umum.register import register, register_tersedia
from umum.data_helper import baca_data, tanggal_hari_ini, ambil_keluarga
from umum.tampilan import (
    baris, atas, bawah, jeda, warna, pemisah,
    format_durasi, sapaan, progress_bar, grafik_mingguan,
    BIRU, ORANYE, HIJAU, UNGU,
)

from orangtua.menu_anak import menu_anak, ambil_anak
from orangtua.menu_aturan import menu_aturan, BATAS_DEFAULT
from orangtua.menu_profil import menu_profil, mulai_sesi
from orangtua.notifikasi import (
    tampilkan_notifikasi, jumlah_belum_dibaca, periksa_batas,
)
from orangtua.catatan_perubahan import tampilkan_catatan
from orangtua.laporan import tampilkan_laporan
from orangtua.aktivitas_offline import (
    muat_offline, ringkasan_anak, teks_rincian_anak,
    teks_aktivitas_terbaru, TARGET_OFFLINE_MENIT,
)

# Kunci langsung saat modul ini dimuat, sehingga semua function di bawah
# (dan semua menu yang dipanggil darinya) sudah aman dari Ctrl+C.
# Aman dipanggil berulang kali.
kunci_ctrl_c()

HARI_SINGKAT = ["sen", "sel", "rab", "kam", "jum", "sab", "min"]
MERAH = "\033[38;5;196m"

# Batas panjang teks penjelasan agar tidak melebihi lebar kotak.
LEBAR_TEKS = 48
# Jumlah aktivitas terbaru yang ditampilkan di kotak ringkasan offline.
MAKS_TERBARU = 3


# ---------- Data penggunaan & batas ----------
def total_per_tanggal(id_anak):
    """Dict {'YYYY-MM-DD': total_menit} dari penggunaan.txt."""
    hasil = {}
    for k in baca_data("penggunaan.txt"):
        if k[0] != id_anak:
            continue
        try:
            hasil[k[1]] = hasil.get(k[1], 0) + int(k[3])
        except ValueError:
            continue
    return hasil


def pakai_mingguan(per_tanggal):
    """Total menit Senin..Minggu pada minggu berjalan."""
    hari_ini = datetime.now().date()
    senin = hari_ini - timedelta(days=hari_ini.weekday())
    return [
        per_tanggal.get((senin + timedelta(days=i)).strftime("%Y-%m-%d"), 0)
        for i in range(7)
    ]


def menit_dari_jam(teks):
    """'HH:MM' -> menit sejak 00:00, atau None jika format salah."""
    try:
        jam, menit = teks.split(":")
        return int(jam) * 60 + int(menit)
    except ValueError:
        return None


def batas_harian(id_anak):
    """
    Batas penggunaan hari ini (menit), diambil dari aturan.txt:
    baris dengan jenis_aturan mengandung 'batas', durasi = jam_selesai - jam_mulai,
    berlaku jika kolom hari kosong/'-'/'setiap'/'semua' atau memuat hari ini.
    Jika tidak ada, pakai BATAS_DEFAULT.

    Menu Aturan menyimpan batas sebagai: id_anak|Batas|00:00|HH:MM|Setiap hari|-
    sehingga beranda otomatis mengikuti perubahan dari sana.
    """
    singkat_hari_ini = HARI_SINGKAT[datetime.now().weekday()]
    total = 0
    ada = False

    for k in baca_data("aturan.txt"):
        if k[0] != id_anak or "batas" not in k[1].lower():
            continue
        hari = k[4].lower()
        berlaku = (
            hari in ("", "-", "setiap hari", "semua")
            or singkat_hari_ini in hari
        )
        if not berlaku:
            continue

        mulai, selesai = menit_dari_jam(k[2]), menit_dari_jam(k[3])
        if mulai is None or selesai is None or selesai <= mulai:
            continue
        total += selesai - mulai
        ada = True

    return total if ada else BATAS_DEFAULT


def muat_anak(id_keluarga):
    """Anak milik keluarga + pemakaian hari ini, batas, dan data mingguan."""
    hari_ini = tanggal_hari_ini()
    daftar = []
    for a in ambil_anak(id_keluarga):
        per_tanggal = total_per_tanggal(a["id"])
        daftar.append({
            **a,
            "pakai": per_tanggal.get(hari_ini, 0),
            "batas": batas_harian(a["id"]),
            "mingguan": pakai_mingguan(per_tanggal),
        })
    return daftar


# ---------- Aktivitas offline (tampilan) ----------

def _potong(teks, maks=LEBAR_TEKS):
    """Potong teks panjang dengan '...' agar kotak tidak melebar."""
    return teks if len(teks) <= maks else teks[:maks - 3] + "..."


def _data_offline(id_keluarga):
    """
    Muat data aktivitas offline. Jika file bermasalah, beranda tetap tampil
    (dianggap belum ada aktivitas) dan tidak sampai error.
    """
    try:
        return muat_offline(id_keluarga)
    except Exception:
        return {"per_anak": {}, "total": 0, "bonus": 0, "jumlah": 0, "terbaru": []}


def _kotak_offline(offline):
    """Kotak ringkasan 'Aktivitas Offline (24 Jam)' untuk seluruh anak."""
    atas()
    baris("  " + warna("Aktivitas Offline (24 Jam)", HIJAU, tebal=True))

    if not offline["jumlah"]:
        baris()
        baris("  Belum ada aktivitas offline dalam 24 jam terakhir.")
        baris()
        bawah()
        return

    baris()
    baris(f"  Total offline : {format_durasi(offline['total'])}")
    baris(f"  Aktivitas     : {offline['jumlah']}")
    if offline["bonus"]:
        baris(f"  Bonus waktu   : +{format_durasi(offline['bonus'])}")
    baris()
    pemisah()
    baris("  Terbaru:")
    for x in offline["terbaru"][:MAKS_TERBARU]:
        baris("   - " + _potong(teks_aktivitas_terbaru(x), LEBAR_TEKS))
    sisa = offline["jumlah"] - MAKS_TERBARU
    if sisa > 0:
        baris(f"   ... dan {sisa} aktivitas lain")
    baris()
    bawah()


# ---------- Beranda ----------

def tampilkan_beranda(id_keluarga, nama_keluarga):
    anak_list = muat_anak(id_keluarga)

    # Kotak header
    atas()
    baris(f"  Keluarga {nama_keluarga}")
    baris(f"  {sapaan()}, Ayah/Bunda!")
    bawah()

    if not anak_list:
        atas()
        baris()
        baris("  Belum ada profil anak.")
        baris("  Tambahkan profil anak lewat menu Anak.")
        baris()
        bawah()
        return

    offline = _data_offline(id_keluarga)

    total_pakai = sum(a["pakai"] for a in anak_list)
    total_batas = sum(a["batas"] for a in anak_list)
    sisa = max(total_batas - total_pakai, 0)
    persen = round(total_pakai / total_batas * 100) if total_batas else 0

    total_mingguan = [0] * 7
    for a in anak_list:
        for i, nilai in enumerate(a["mingguan"]):
            total_mingguan[i] += nilai

    # Kotak ringkasan + grafik
    atas()
    baris()
    baris(f"  Penggunaan hari ini  {persen}%")
    baris(f"  [{progress_bar(persen)}]")
    baris(f"  Terpakai : {format_durasi(total_pakai)}")
    baris(f"  Sisa     : {format_durasi(sisa)}")
    baris(f"  Batas    : {format_durasi(total_batas)}")
    baris()
    grafik_mingguan(total_mingguan)
    baris()
    bawah()

    # Satu kotak per anak: bar penggunaan layar + bar aktivitas offline
    for a in anak_list:
        persen_anak = round(a["pakai"] / a["batas"] * 100) if a["batas"] else 0

        info = offline["per_anak"].get(a["id"]) or {
            "daftar": [], **ringkasan_anak([]),
        }

        atas()
        baris(f"  ({a['nama'][0].upper()}) {a['nama']}  -  {a['usia']} th")
        baris()
        baris("      " + warna("Penggunaan layar", BIRU, tebal=True))
        baris(f"      {format_durasi(a['pakai'])} / {format_durasi(a['batas'])}")
        baris(f"      [{progress_bar(persen_anak, 20)}] {persen_anak}%")
        baris()
        baris("      " + warna("Aktivitas offline (24 jam)", HIJAU, tebal=True))
        baris(
            f"      {format_durasi(info['total'])} / "
            f"{format_durasi(TARGET_OFFLINE_MENIT)}"
        )
        baris(f"      [{progress_bar(info['persen'], 20)}] {info['persen']}%")
        baris("      " + _potong(teks_rincian_anak(info, maks=2)))
        bawah()

    # Kotak ringkasan aktivitas offline seluruh anak (sebelum menu)
    _kotak_offline(offline)


# ---------- Menu ----------

def tampilkan_menu():
    baru = jumlah_belum_dibaca()

    atas()
    baris(
        "  " + warna("1. Beranda", BIRU, tebal=True)
        + "   " + warna("2. Anak", HIJAU, tebal=True)
        + "   " + warna("3. Laporan", ORANYE, tebal=True)
    )
    baris(
        "  " + warna("4. Aturan", UNGU, tebal=True)
        + "   " + warna("5. Profil", BIRU, tebal=True)
    )
    baris(
        "  " + warna("N. Notifikasi", ORANYE, tebal=True)
        + " (" + warna(str(baru), HIJAU if baru == 0 else ORANYE) + " baru)"
        + "   " + warna("C. Catatan Perubahan", UNGU, tebal=True)
    )
    baris("  " + warna("0. Logout", MERAH, tebal=True))
    bawah()


def menu_utama(id_keluarga, nama_keluarga):
    """
    Loop menu orang tua. Mengembalikan "logout" bila sesi diakhiri
    dari menu 0 (Logout) atau menu Profil (kunci Mode Orang Tua / ganti akun).
    """
    kunci_ctrl_c()

    while True:
        # Nama bisa berubah di keluarga.txt: selalu pakai data terbaru.
        # Batas harian juga dibaca ulang dari aturan.txt setiap beranda dirender.
        keluarga = ambil_keluarga(id_keluarga)
        if not keluarga:
            print("\nData keluarga tidak ditemukan. Silahkan login ulang.")
            jeda()
            return "logout"
        nama_keluarga = keluarga["nama"]

        # Buat peringatan 80% / batas penuh sebelum jumlah notifikasi dihitung.
        periksa_batas(id_keluarga)

        clear_terminal()
        tampilkan_beranda(id_keluarga, nama_keluarga)
        tampilkan_menu()

        pilihan = input(
            "\n" + warna("Pilih menu (0-5, N, C): ", UNGU)
        ).strip()
        cek_exit(pilihan)

        if pilihan == "0":
            return "logout"
        elif pilihan == "1":
            continue
        elif pilihan == "2":
            menu_anak(id_keluarga)
        elif pilihan == "3":
            tampilkan_laporan(id_keluarga)
        elif pilihan == "4":
            menu_aturan(id_keluarga, nama_keluarga)
        elif pilihan == "5":
            if menu_profil(id_keluarga, nama_keluarga) == "logout":
                return "logout"
        elif pilihan.lower() == "n":
            tampilkan_notifikasi()
        elif pilihan.lower() == "c":
            tampilkan_catatan(id_keluarga)
        else:
            print("\n" + warna("Pilihan tidak valid!", ORANYE, tebal=True))
            jeda()


# ---------- Alur orang tua ----------

def jalankan_orangtua():
    kunci_ctrl_c()

    # Tentukan alur otomatis dari isi data/keluarga.txt:
    #   kosong       -> register dulu, lalu login
    #   sudah ada    -> langsung login
    belum_ada_akun = register_tersedia()

    loading()
    clear_terminal()

    if belum_ada_akun:
        print("Belum ada akun keluarga. Silahkan register terlebih dahulu.\n")

        if not register():
            print("Registrasi gagal, silahkan coba lagi")
            return

        loading()
        clear_terminal()

        print("Silahkan login dengan akun baru")

    hasil = login()

    if not hasil:
        print("Login gagal, silahkan coba lagi")
        return

    # login() mengembalikan (id_keluarga, nama_keluarga)
    id_keluarga, nama_keluarga = hasil
    mulai_sesi(id_keluarga)

    loading()
    clear_terminal()

    print("Login berhasil!")

    loading()
    if menu_utama(id_keluarga, nama_keluarga) == "logout":
        clear_terminal()
        print("Sesi orang tua berakhir.")