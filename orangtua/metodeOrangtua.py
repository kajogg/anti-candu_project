"""
Beranda & alur orang tua.

Membaca data/anak.txt (id|nama|usia|id_keluarga) dan
data/penggunaan.txt (id_anak|tanggal|kategori|menit).
Menu 2 (Anak)    -> orangtua.menu_anak
Menu 3 (Laporan) -> orangtua.laporan
Menu 4 (Aturan)  -> orangtua.menu_aturan
Menu 5 (Profil)  -> orangtua.menu_profil
"""
from umum.login import cek_exit, clear_terminal, loading, login
from umum.register import register
from umum import tampilan as ui

from orangtua.beranda import tampilkan_beranda
from orangtua.notifikasi import tampilkan_notifikasi, jumlah_belum_dibaca
from orangtua.catatan_perubahan import tampilkan_catatan
from orangtua.laporan import tampilkan_laporan

# ambil_keluarga() dan mulai_sesi() dipakai versi tim, tapi lokasinya belum
# ketahuan. Kalau gagal di-import, bagian itu dilewati supaya program tetap jalan.
# Kalau fungsinya ada di file lain, ganti "umum.login" dengan nama file yang benar
# (cari dengan Ctrl+Shift+F: "def ambil_keluarga").
try:
    from umum.login import ambil_keluarga
except ImportError:
    ambil_keluarga = None

try:
    from umum.login import mulai_sesi
except ImportError:
    mulai_sesi = None


def jeda():
    input(ui.warna("Tekan Enter untuk lanjut...", ui.UNGU))


def tampilkan_menu():
    print()

    print(
        ui.warna("  1. Beranda", ui.BIRU, tebal=True)
        + "   "
        + ui.warna("2. Anak", ui.HIJAU, tebal=True)
        + "   "
        + ui.warna("3. Laporan", ui.ORANYE, tebal=True)
    )

    print(
        ui.warna("  4. Aturan", ui.UNGU, tebal=True)
        + "   "
        + ui.warna("5. Profil", ui.BIRU, tebal=True)
    )

    baru = jumlah_belum_dibaca()

    print(
        ui.warna("  N. Notifikasi", ui.ORANYE, tebal=True)
        + " ("
        + ui.warna(str(baru), ui.HIJAU if baru == 0 else ui.ORANYE)
        + " baru)"
        + "   "
        + ui.warna("C. Catatan Perubahan", ui.UNGU, tebal=True)
    )

def menu_utama(id_keluarga, nama_keluarga):
    """
    Loop menu orang tua. Mengembalikan "logout" bila sesi diakhiri
    dari menu Profil (kunci Mode Orang Tua / ganti akun).
    """
    while True:
        # Nama bisa berubah di keluarga.txt: selalu pakai data terbaru.
        # Batas harian juga dibaca ulang dari aturan.txt setiap beranda dirender.
        if ambil_keluarga is not None:
            keluarga = ambil_keluarga(id_keluarga)
            if not keluarga:
                print("\nData keluarga tidak ditemukan. Silahkan login ulang.")
                jeda()
                return "logout"
            nama_keluarga = keluarga["nama"]

        clear_terminal()
        tampilkan_beranda(id_keluarga)
        tampilkan_menu()

        pilihan = input(
            "\n" + ui.warna("Pilih menu (1-5, N, C): ", ui.UNGU)
            ).strip()

        if pilihan == "1":
            continue
        elif pilihan.lower() == "n":
            tampilkan_notifikasi()
        elif pilihan.lower() == "c":
            tampilkan_catatan()
        elif pilihan == "3":
            tampilkan_laporan(id_keluarga)
        elif pilihan in ("2", "4", "5"):
            print("\nMenu ini belum tersedia.")
            jeda()
        else:
            print("\n" + ui.warna(
                "Pilihan tidak valid!",
                ui.ORANYE,
                tebal=True
            ))
            jeda()


# ---------- Alur orang tua ----------

def jalankan_orangtua():
    while True:
        print("Apakah anda sudah memiliki akun orang tua? (y/n)")
        jawaban = input("Jawaban: ").strip()
        cek_exit(jawaban)

        if jawaban.lower() in ("y", "n"):
            break

        print("Pilihan tidak valid! Masukkan 'y' atau 'n' (atau ketik 'exit' untuk keluar).\n")

    loading()
    clear_terminal()

    if jawaban.lower() == "y":
        hasil = login()

    else:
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

    # login() versi baru mengembalikan (id_keluarga, nama_keluarga).
    # login() versi lama hanya mengembalikan username, jadi dipakai untuk keduanya.
    if isinstance(hasil, (tuple, list)):
        id_keluarga, nama_keluarga = hasil
    else:
        id_keluarga = hasil
        nama_keluarga = hasil

    if mulai_sesi is not None:
        mulai_sesi(id_keluarga)

    loading()
    clear_terminal()

    print("Login berhasil!")

    loading()
    if menu_utama(id_keluarga, nama_keluarga) == "logout":
        clear_terminal()
        print("Sesi orang tua berakhir.")