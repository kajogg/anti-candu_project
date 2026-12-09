"""
Menu Profil (menu 5): info orang tua, privasi & riwayat, ubah PIN,
kelola Mode Orang Tua, dan keluar aplikasi.

Dependensi: umum.data_helper, umum.tampilan, umum.login, orangtua.menu_anak.
Modul ini TIDAK diimpor oleh umum/, jadi tidak ada circular import.

Nilai kembalian menu_profil():
    None      -> kembali ke beranda (sesi orang tua tetap aktif)
    "logout"  -> sesi berakhir, pemanggil harus kembali ke layar awal
"""
import textwrap

from umum.data_helper import (
    PIN_MIN, PIN_MAKS, EMAIL_KOSONG,
    baca_data, perbarui_baris, catat_log, waktu_sekarang,
    ambil_keluarga, pin_valid, ubah_pin,
)
from umum.login import (
    cek_exit, clear_terminal, loading, exit_projek, verifikasi_pin,
)
from umum.tampilan import LEBAR, baris, garis, judul, pesan_kotak, jeda
from orangtua.menu_anak import ambil_anak

MAKS_PERCOBAAN = 3
BATAS_TAMPIL = 10  # jumlah entri riwayat yang ditampilkan lebih dulu

# {id_keluarga: waktu mulai sesi}
_SESI = {}


# ---------- Sesi ----------

def mulai_sesi(id_keluarga):
    """Catat waktu mulai sesi orang tua (dipanggil setelah login berhasil)."""
    _SESI[id_keluarga] = waktu_sekarang()


def _akhiri_sesi(id_keluarga):
    _SESI.pop(id_keluarga, None)


def _pelaku(id_keluarga):
    return f"ortu:{id_keluarga}"


# ---------- Input umum ----------

def konfirmasi(pertanyaan):
    """True hanya jika jawaban persis 'y'. Jawaban lain dianggap tidak."""
    jawaban = input(f"{pertanyaan} (y/n): ").strip()
    cek_exit(jawaban)
    return jawaban.lower() == "y"


def minta_pin_sekarang(id_keluarga, boleh_batal=True):
    """
    Minta PIN saat ini, maksimal MAKS_PERCOBAAN kali.
    Return True jika cocok. Input kosong = batal (bila boleh_batal),
    jika tidak boleh batal input kosong dihitung sebagai percobaan salah.
    """
    for percobaan in range(1, MAKS_PERCOBAAN + 1):
        pin = input("Masukkan PIN saat ini: ").strip()
        cek_exit(pin)

        if not pin and boleh_batal:
            print("\nDibatalkan.")
            return False
        if verifikasi_pin(id_keluarga, pin):
            return True

        sisa = MAKS_PERCOBAAN - percobaan
        if sisa > 0:
            print(f"  PIN salah. Sisa percobaan: {sisa}\n")

    print("\nPIN salah terlalu sering.")
    return False


# ---------- Akses data riwayat ----------

def _penanda(id_keluarga):
    """
    Himpunan nilai (huruf kecil) yang menandai data milik keluarga ini:
    id keluarga, id anak, serta bentuk 'ortu:<id>' dan 'anak:<id>'.
    """
    ids_anak = {a["id"].lower() for a in ambil_anak(id_keluarga)}
    ortu = {id_keluarga.lower(), f"ortu:{id_keluarga}".lower()}
    return ortu | ids_anak | {f"anak:{i}" for i in ids_anak}


def ambil_log(id_keluarga):
    """Baris log_perubahan.txt milik keluarga (pelaku cocok), terbaru dulu."""
    sah = _penanda(id_keluarga)
    data = [k for k in baca_data("log_perubahan.txt") if k[3].lower() in sah]
    return sorted(data, key=lambda k: k[4], reverse=True)


def ambil_notifikasi(id_keluarga):
    """Baris notifikasi.txt milik keluarga (kolom 'untuk' cocok), terbaru dulu."""
    sah = _penanda(id_keluarga)
    data = [k for k in baca_data("notifikasi.txt") if k[1].lower() in sah]
    return sorted(data, key=lambda k: k[4], reverse=True)


# ---------- Tampilan profil ----------

def tampilkan_profil(keluarga):
    id_keluarga = keluarga["id"]
    email = keluarga["email"]
    if email == EMAIL_KOSONG:
        email = "(belum diisi)"

    judul("Profil Orang Tua", f"Keluarga {keluarga['nama']}")
    baris()
    baris(f"  ID Keluarga : {id_keluarga}")
    baris(f"  Nama        : {keluarga['nama']}")
    baris(f"  Email       : {email}")
    baris(f"  PIN         : {'*' * len(keluarga['pin'])} (terpasang)")
    garis()
    baris(f"  Anak terdaftar     : {len(ambil_anak(id_keluarga))}")
    baris(f"  Catatan perubahan  : {len(ambil_log(id_keluarga))} entri")
    baris(f"  Notifikasi         : {len(ambil_notifikasi(id_keluarga))} entri")
    garis()
    baris()
    baris("  1. Privasi & riwayat")
    baris("  2. Ubah PIN")
    baris("  3. Mode Orang Tua")
    baris("  4. Keluar dari aplikasi")
    baris("  0. Kembali ke beranda")
    baris()
    garis()


# ---------- 1. Privasi & riwayat ----------

def tampilkan_privasi(id_keluarga):
    judul("Privasi & Riwayat")
    baris()
    baris("  Penyimpanan data")
    baris("  - Semua data tersimpan lokal di folder data/")
    baris("  - Berupa file .txt, tanpa database eksternal")
    baris("  - Satu baris = satu data, kolom dipisah '|'")
    baris("  - Data tidak dikirim ke server mana pun")
    baris()
    baris("  Perhatian")
    baris("  - PIN disimpan sebagai teks biasa di keluarga.txt")
    baris("  - Jaga akses ke folder data/ di perangkat ini")
    baris()
    garis()
    baris(f"  Catatan perubahan : {len(ambil_log(id_keluarga))} entri")
    baris(f"  Notifikasi        : {len(ambil_notifikasi(id_keluarga))} entri")
    garis()
    baris()
    baris("  1. Lihat catatan perubahan")
    baris("  2. Lihat notifikasi")
    baris("  3. Bersihkan catatan perubahan")
    baris("  4. Bersihkan notifikasi")
    baris("  0. Kembali")
    baris()
    garis()


def _cetak_entri(waktu, label, teks):
    baris(f"  {waktu}  [{label}]")
    for potong in textwrap.wrap(teks, LEBAR - 6) or ["-"]:
        baris(f"    {potong}")
    garis()


def _cetak_riwayat(judul_teks, entri):
    """entri: list (waktu, label, teks)."""
    clear_terminal()
    judul(judul_teks, f"{len(entri)} entri")
    for waktu, label, teks in entri:
        _cetak_entri(waktu, label, teks)


def lihat_riwayat(id_keluarga, jenis):
    """jenis: 'log' atau 'notifikasi'."""
    if jenis == "log":
        judul_teks = "Catatan Perubahan"
        entri = [(k[4], k[1], f"{k[2]} (oleh {k[3]})") for k in ambil_log(id_keluarga)]
    else:
        judul_teks = "Notifikasi"
        entri = [(k[4], k[3], f"{k[2]} (untuk {k[1]})") for k in ambil_notifikasi(id_keluarga)]

    clear_terminal()
    if not entri:
        judul(judul_teks, "0 entri")
        baris()
        baris("  Belum ada entri.")
        baris()
        garis()
        jeda()
        return

    _cetak_riwayat(judul_teks, entri[:BATAS_TAMPIL])
    if len(entri) > BATAS_TAMPIL:
        print(f"\nMenampilkan {BATAS_TAMPIL} entri terbaru dari {len(entri)}.")
        if konfirmasi("Tampilkan semua?"):
            _cetak_riwayat(judul_teks, entri)
    jeda()


def bersihkan_riwayat(id_keluarga, jenis):
    """
    Hapus entri milik keluarga ini saja (entri keluarga lain tidak disentuh),
    dengan konfirmasi y/n, lalu catat ke log_perubahan.txt.
    """
    if jenis == "log":
        nama_file, idx, label = "log_perubahan.txt", 3, "catatan perubahan"
    else:
        nama_file, idx, label = "notifikasi.txt", 1, "notifikasi"

    sah = _penanda(id_keluarga)

    def cocok(k):
        return k[idx].lower() in sah

    jumlah = sum(1 for k in baca_data(nama_file) if cocok(k))

    clear_terminal()
    judul(f"Bersihkan {label.capitalize()}")
    print()

    if jumlah == 0:
        pesan_kotak(f"Tidak ada {label} untuk dibersihkan.", "!")
        jeda()
        return

    print(f"Akan menghapus {jumlah} entri {label} milik keluarga ini.")
    print("Tindakan ini tidak dapat dibatalkan.")
    if not konfirmasi("Lanjutkan?"):
        print("\nDibatalkan.")
        jeda()
        return

    try:
        terkena = perbarui_baris(nama_file, cocok=cocok, ubah=None)
    except OSError:
        terkena = None

    if not terkena:
        print()
        pesan_kotak(f"Gagal membersihkan {label}!", "!")
        jeda()
        return

    catat_log(
        "Riwayat",
        f"Membersihkan {terkena} entri {label}",
        _pelaku(id_keluarga),
    )

    print()
    pesan_kotak(f"{terkena} entri {label} dihapus.")
    if jenis == "log":
        print("Pembersihan ini sendiri tetap dicatat sebagai entri baru.")
    jeda()


def menu_privasi(id_keluarga):
    aksi = {
        "1": lambda: lihat_riwayat(id_keluarga, "log"),
        "2": lambda: lihat_riwayat(id_keluarga, "notifikasi"),
        "3": lambda: bersihkan_riwayat(id_keluarga, "log"),
        "4": lambda: bersihkan_riwayat(id_keluarga, "notifikasi"),
    }

    while True:
        clear_terminal()
        tampilkan_privasi(id_keluarga)

        pilihan = input("\nPilih menu (0-4): ").strip()
        cek_exit(pilihan)

        if pilihan == "0":
            return
        elif pilihan in aksi:
            aksi[pilihan]()
        else:
            print("\nPilihan tidak valid!")
            jeda()


# ---------- 2. Ubah PIN ----------

def minta_pin_baru(pin_lama):
    """Minta PIN baru yang valid dan berbeda dari PIN lama. None = batal."""
    while True:
        pin = input(f"PIN baru ({PIN_MIN}-{PIN_MAKS} digit angka): ").strip()
        cek_exit(pin)

        if not pin:
            return None

        ok, alasan = pin_valid(pin)
        if not ok:
            print(f"  {alasan}\n")
        elif pin == pin_lama:
            print("  PIN baru tidak boleh sama dengan PIN lama.\n")
        else:
            return pin


def menu_ubah_pin(id_keluarga):
    clear_terminal()
    judul("Ubah PIN", f"Angka {PIN_MIN}-{PIN_MAKS} digit. Input kosong = batal")
    print()

    # Langkah 1: verifikasi PIN lama
    print("Langkah 1/3 - PIN lama")
    if not minta_pin_sekarang(id_keluarga):
        jeda()
        return

    keluarga = ambil_keluarga(id_keluarga)
    if not keluarga:
        print("\nData keluarga tidak ditemukan!")
        jeda()
        return

    # Langkah 2 & 3: PIN baru + ulangi
    pin_baru = None
    for percobaan in range(1, MAKS_PERCOBAAN + 1):
        print("\nLangkah 2/3 - PIN baru")
        pin = minta_pin_baru(keluarga["pin"])
        if pin is None:
            print("\nDibatalkan.")
            jeda()
            return

        print("\nLangkah 3/3 - Ulangi PIN baru")
        ulang = input("Ulangi PIN baru: ").strip()
        cek_exit(ulang)

        if ulang == pin:
            pin_baru = pin
            break

        sisa = MAKS_PERCOBAAN - percobaan
        if sisa > 0:
            print(f"  PIN tidak sama. Ulangi dari PIN baru (sisa {sisa}x).")

    if pin_baru is None:
        print("\nPIN tidak sama terlalu sering. Perubahan dibatalkan.")
        jeda()
        return

    # Tulis ulang baris keluarga ini saja
    if not ubah_pin(id_keluarga, pin_baru):
        print()
        pesan_kotak("Gagal menyimpan PIN baru!", "!")
        jeda()
        return

    # PIN sendiri tidak pernah ditulis ke log
    catat_log("PIN", "PIN keluarga diubah", _pelaku(id_keluarga))

    loading()
    clear_terminal()
    judul("Berhasil Tersimpan")
    baris()
    baris("  PIN baru sudah aktif.")
    baris("  Gunakan PIN baru saat login berikutnya.")
    baris("  Dicatat di Catatan Perubahan.")
    baris()
    garis()
    jeda("Tekan Enter untuk kembali ke Profil...")


# ---------- 3. Mode Orang Tua ----------

def kunci_mode(id_keluarga):
    """
    Layar kunci: PIN harus dimasukkan lagi.
    Return True jika terbuka, False jika gagal (sesi harus diakhiri).
    """
    clear_terminal()
    judul("Mode Orang Tua Terkunci", "Masukkan PIN untuk membuka kembali")
    print()

    if minta_pin_sekarang(id_keluarga, boleh_batal=False):
        return True

    catat_log(
        "Keamanan",
        f"PIN salah {MAKS_PERCOBAAN}x saat membuka kunci Mode Orang Tua",
        _pelaku(id_keluarga),
    )
    print("Sesi diakhiri demi keamanan.")
    jeda()
    return False


def menu_mode(id_keluarga, nama_keluarga):
    """Return 'logout' bila sesi harus diakhiri, selain itu None."""
    while True:
        clear_terminal()
        judul("Mode Orang Tua")
        baris()
        baris("  Status       : Aktif (terverifikasi PIN)")
        baris(f"  Akun         : {nama_keluarga} ({id_keluarga})")
        baris(f"  Masuk sejak  : {_SESI.get(id_keluarga, '-')}")
        baris()
        garis()
        baris("  1. Kunci Mode Orang Tua (minta PIN lagi)")
        baris("  2. Ganti akun / keluar dari sesi")
        baris("  0. Kembali ke Profil")
        baris()
        garis()

        pilihan = input("\nPilih menu (0-2): ").strip()
        cek_exit(pilihan)

        if pilihan == "0":
            return None
        elif pilihan == "1":
            if not kunci_mode(id_keluarga):
                _akhiri_sesi(id_keluarga)
                return "logout"
        elif pilihan == "2":
            print()
            if konfirmasi("Akhiri sesi dan kembali ke layar awal?"):
                _akhiri_sesi(id_keluarga)
                return "logout"
        else:
            print("\nPilihan tidak valid!")
            jeda()


# ---------- 4. Keluar aplikasi ----------

def keluar_aplikasi(id_keluarga, nama_keluarga):
    print()
    if not konfirmasi("Yakin ingin keluar dari aplikasi?"):
        return

    _akhiri_sesi(id_keluarga)
    clear_terminal()
    judul("Sampai Jumpa", f"Sesi keluarga {nama_keluarga} berakhir")
    print()
    exit_projek()


# ---------- Titik masuk ----------

def menu_profil(id_keluarga, nama_keluarga):
    """
    Titik masuk menu Profil. Dipanggil dari menu_utama() (pilihan 5).
    Return None (kembali ke beranda) atau "logout" (sesi berakhir).
    """
    _SESI.setdefault(id_keluarga, waktu_sekarang())

    while True:
        keluarga = ambil_keluarga(id_keluarga)
        if not keluarga:
            clear_terminal()
            pesan_kotak("Data keluarga tidak ditemukan di keluarga.txt!", "!")
            jeda()
            _akhiri_sesi(id_keluarga)
            return "logout"

        nama_keluarga = keluarga["nama"]  # selalu ikut data terbaru

        clear_terminal()
        tampilkan_profil(keluarga)

        pilihan = input("\nPilih menu (0-4): ").strip()
        cek_exit(pilihan)

        if pilihan == "0":
            return None
        elif pilihan == "1":
            menu_privasi(id_keluarga)
        elif pilihan == "2":
            menu_ubah_pin(id_keluarga)
        elif pilihan == "3":
            if menu_mode(id_keluarga, nama_keluarga) == "logout":
                return "logout"
        elif pilihan == "4":
            keluar_aplikasi(id_keluarga, nama_keluarga)
        else:
            print("\nPilihan tidak valid!")
            jeda()