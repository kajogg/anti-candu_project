"""
Menu Profil orang tua.

Isi:
  1. Info orang tua      (data/keluarga.txt, PIN di-masking)
  2. Privasi & riwayat   (data/log_perubahan.txt, data/notifikasi.txt)
  3. Ubah PIN
  4. Mode Orang Tua & keluar

Diimpor oleh orangtua/metodeOrangtua.py:
    mulai_sesi(id_keluarga)                  -> dipanggil sekali setelah login
    menu_profil(id_keluarga, nama_keluarga)  -> mengembalikan "logout" bila sesi
                                                diakhiri, selain itu None

Ctrl+C / Ctrl+Break / Ctrl+Z dikunci (lihat umum.kunci).
"""
from datetime import datetime

from umum.kunci import kunci_ctrl_c
from umum.data_helper import (
    PEMISAH, EMAIL_KOSONG, PIN_MIN, PIN_MAKS,
    baca_data, perbarui_baris, ambil_keluarga, ubah_pin, pin_valid, catat_log,
)
from umum.login import cek_exit, clear_terminal, input_pin, verifikasi_pin, MAKS_PERCOBAAN
from umum.tampilan import (
    judul, baris, atas, bawah, pemisah, jeda, pesan_kotak, format_durasi,
)

# Kunci saat modul dimuat, sehingga semua function di file ini aman dari Ctrl+C.
# Aman dipanggil berulang kali.
kunci_ctrl_c()

MAKS_RIWAYAT = 10  # jumlah baris riwayat terbaru yang ditampilkan

# Status sesi Mode Orang Tua (disimpan di memori selama aplikasi berjalan)
_sesi = {"id": None, "mulai": None}


# ---------- Sesi ----------

def mulai_sesi(id_keluarga):
    """Tandai Mode Orang Tua aktif untuk id_keluarga (dipanggil setelah login)."""
    kunci_ctrl_c()
    _sesi["id"] = id_keluarga
    _sesi["mulai"] = datetime.now()


# ---------- Utilitas input ----------

def tanya(prompt):
    """input() + strip + dukungan perintah 'exit'."""
    jawaban = input(prompt).strip()
    cek_exit(jawaban)
    return jawaban


def tanya_pin(prompt):
    """Input PIN tersamar (*). Hanya angka; Enter kosong = batal."""
    return input_pin(prompt).strip()


def tanya_yn(prompt):
    """Tanya y/n sampai jawabannya valid. Mengembalikan True untuk 'y'."""
    while True:
        jawaban = tanya(f"{prompt} (y/n): ").lower()
        if jawaban in ("y", "n"):
            return jawaban == "y"
        print("Jawab dengan y atau n!")


def konfirmasi_pin(id_keluarga):
    """
    Minta PIN saat ini (maks MAKS_PERCOBAAN kali). Enter kosong untuk berhenti.
    Mengembalikan True hanya jika PIN benar.
    """
    for percobaan in range(1, MAKS_PERCOBAAN + 1):
        pin = tanya_pin("Masukkan PIN saat ini (Enter = batal): ")
        if pin == "":
            return False
        if verifikasi_pin(id_keluarga, pin):
            return True
        sisa = MAKS_PERCOBAAN - percobaan
        if sisa > 0:
            print(f"PIN salah. Sisa percobaan: {sisa}\n")
    print("PIN salah terlalu banyak.")
    return False


# ---------- Data terkait keluarga ----------

def daftar_anak(id_keluarga):
    """Baris anak.txt milik keluarga ini."""
    return [a for a in baca_data("anak.txt") if a[3] == id_keluarga]


def id_terkait(id_keluarga):
    """
    Himpunan id (huruf kecil) milik keluarga: id keluarga + id semua anaknya.
    Dipakai menyaring log (kolom pelaku) dan notifikasi (kolom untuk).
    """
    ids = {id_keluarga.lower()}
    for a in daftar_anak(id_keluarga):
        ids.add(a[0].lower())
    return ids


def milik_keluarga(referensi, ids):
    """
    True jika referensi (mis. 'ortu:K001', 'anak:A002', atau 'K001')
    menunjuk ke id milik keluarga. Nilai umum tanpa id ('ortu'/'anak')
    TIDAK dianggap milik siapa pun, supaya data keluarga lain aman.
    """
    return referensi.strip().lower().split(":")[-1] in ids


def baris_riwayat(nama_file, ids):
    """Baris riwayat milik keluarga, urut sesuai isi file (lama -> baru)."""
    kolom_acuan = 3 if nama_file == "log_perubahan.txt" else 1
    return [k for k in baca_data(nama_file) if milik_keluarga(k[kolom_acuan], ids)]


# ---------- 1. Info orang tua ----------

def info_orangtua(id_keluarga):
    tampil_pin = False

    while True:
        keluarga = ambil_keluarga(id_keluarga)
        if not keluarga:
            print("\nData keluarga tidak ditemukan.")
            jeda()
            return

        email = "(belum diisi)" if keluarga["email"] == EMAIL_KOSONG else keluarga["email"]
        pin = keluarga["pin"] if tampil_pin else "*" * len(keluarga["pin"])
        jumlah_anak = len(daftar_anak(id_keluarga))

        clear_terminal()
        judul("Info Orang Tua")
        atas()
        baris()
        baris(f"  ID keluarga    : {keluarga['id']}")
        baris(f"  Nama keluarga  : {keluarga['nama']}")
        baris(f"  Email          : {email}")
        baris(f"  PIN            : {pin}")
        baris()
        pemisah()
        baris("  Ringkasan")
        baris(f"  Profil anak terdaftar : {jumlah_anak}")
        baris()
        pemisah()
        baris("  [T] Tampilkan/sembunyikan PIN    [Enter] Kembali")
        bawah()

        pilihan = tanya("\nPilihan: ").lower()
        if pilihan == "t":
            if tampil_pin:
                tampil_pin = False
            else:
                print("\nUntuk menampilkan PIN, verifikasi dulu.")
                tampil_pin = konfirmasi_pin(id_keluarga)
                if not tampil_pin:
                    print("PIN tetap disembunyikan.")
                    jeda()
        elif pilihan == "":
            return
        else:
            print("\nPilihan tidak valid!")
            jeda()


# ---------- 2. Privasi dan riwayat ----------

def tampilkan_privasi():
    judul("Privasi Data")
    atas()
    baris()
    baris("  - Semua data disimpan lokal di perangkat ini,")
    baris("    dalam file .txt di folder data/.")
    baris("  - Tidak memakai database dan tidak dikirim ke")
    baris("    server mana pun.")
    baris(f"  - Format: satu baris = satu data, kolom dipisah '{PEMISAH}'.")
    baris("  - PIN tersimpan apa adanya di keluarga.txt, jadi")
    baris("    jaga akses ke folder data/ agar tetap aman.")
    baris()
    bawah()


def lihat_riwayat(id_keluarga, nama_file):
    ids = id_terkait(id_keluarga)
    data = baris_riwayat(nama_file, ids)
    terbaru = data[-MAKS_RIWAYAT:][::-1]  # terbaru di atas

    clear_terminal()
    if nama_file == "log_perubahan.txt":
        judul("Riwayat Perubahan", f"{len(terbaru)} dari {len(data)} catatan terbaru")
    else:
        judul("Riwayat Notifikasi", f"{len(terbaru)} dari {len(data)} notifikasi terbaru")

    atas()
    if not terbaru:
        baris()
        baris("  Belum ada data riwayat.")
        baris()
        bawah()
        jeda()
        return

    for i, k in enumerate(terbaru):
        if i > 0:
            pemisah()
        if nama_file == "log_perubahan.txt":
            # id|kategori|keterangan|pelaku|waktu
            baris(f"  {k[4][:16]}  [{k[1]}]")
            baris(f"    {k[2]}")
        else:
            # id|untuk|pesan|status_baca|waktu
            sudah = k[3].lower() in ("1", "sudah", "dibaca", "true", "y")
            tanda = " " if sudah else "*"
            baris(f"  {tanda} {k[4][:16]}  ({k[1]})")
            baris(f"    {k[2]}")

    if nama_file == "notifikasi.txt":
        pemisah()
        baris("  * = belum dibaca")
    bawah()
    jeda()


def bersihkan_riwayat(id_keluarga, pelaku):
    """Hapus riwayat milik keluarga ini saja (setelah konfirmasi y/n)."""
    ids = id_terkait(id_keluarga)

    clear_terminal()
    judul("Bersihkan Riwayat")
    atas()
    baris()
    baris("  1. Riwayat perubahan")
    baris("  2. Riwayat notifikasi")
    baris("  3. Keduanya")
    baris("  Enter. Kembali ke beranda")
    baris()
    bawah()

    pilihan = tanya("\nPilih (1-3, Enter = kembali): ")
    target = {
        "1": ["log_perubahan.txt"],
        "2": ["notifikasi.txt"],
        "3": ["log_perubahan.txt", "notifikasi.txt"],
    }.get(pilihan)

    if pilihan == "":
        return
    if target is None:
        print("\nPilihan tidak valid!")
        jeda()
        return

    jumlah = {n: len(baris_riwayat(n, ids)) for n in target}
    if sum(jumlah.values()) == 0:
        print("\nTidak ada riwayat yang perlu dibersihkan.")
        jeda()
        return

    print("\nData yang akan dihapus (hanya milik keluarga Anda):")
    for nama_file, n in jumlah.items():
        print(f"  - {nama_file}: {n} baris")
    print("Tindakan ini tidak dapat dibatalkan.\n")

    if not tanya_yn("Yakin ingin membersihkan riwayat?"):
        print("\nDibatalkan. Tidak ada data yang dihapus.")
        jeda()
        return

    terhapus = 0
    for nama_file in target:
        kolom_acuan = 3 if nama_file == "log_perubahan.txt" else 1
        hasil = perbarui_baris(
            nama_file,
            cocok=lambda k, c=kolom_acuan: milik_keluarga(k[c], ids),
            ubah=None,
        )
        terhapus += hasil or 0

    # Dicatat SETELAH penghapusan agar catatan ini tetap ada sebagai bukti
    catat_log(
        "Riwayat",
        f"Membersihkan riwayat ({', '.join(target)}), {terhapus} baris dihapus",
        pelaku,
    )
    print()
    pesan_kotak(f"Riwayat dibersihkan ({terhapus} baris dihapus).")
    jeda()


def menu_privasi(id_keluarga):
    pelaku = f"ortu:{id_keluarga}"

    while True:
        clear_terminal()
        tampilkan_privasi()
        atas()
        baris("  1. Lihat riwayat perubahan")
        baris("  2. Lihat riwayat notifikasi")
        baris("  3. Bersihkan riwayat")
        baris("  Enter. Kembali ke beranda")
        bawah()

        pilihan = tanya("\nPilih (1-3, Enter = kembali): ")
        if pilihan == "1":
            lihat_riwayat(id_keluarga, "log_perubahan.txt")
        elif pilihan == "2":
            lihat_riwayat(id_keluarga, "notifikasi.txt")
        elif pilihan == "3":
            bersihkan_riwayat(id_keluarga, pelaku)
        elif pilihan == "":
            return
        else:
            print("\nPilihan tidak valid!")
            jeda()


# ---------- 3. Ubah PIN ----------

def minta_pin_baru(pin_lama):
    """Minta PIN baru + ulangi. Mengembalikan PIN, atau None jika dibatalkan."""
    while True:
        pin = tanya_pin(f"PIN baru ({PIN_MIN}-{PIN_MAKS} digit, Enter = batal): ")
        if pin == "":
            return None

        ok, alasan = pin_valid(pin)
        if not ok:
            print(f"{alasan}\n")
            continue
        if pin == pin_lama:
            print("PIN baru tidak boleh sama dengan PIN lama.\n")
            continue

        ulang = tanya_pin("Ulangi PIN baru: ")
        if ulang != pin:
            print("PIN tidak sama, silahkan ulangi!\n")
            continue
        return pin


def menu_ubah_pin(id_keluarga):
    keluarga = ambil_keluarga(id_keluarga)
    if not keluarga:
        print("\nData keluarga tidak ditemukan.")
        jeda()
        return

    clear_terminal()
    judul("Ubah PIN")
    print()

    if not konfirmasi_pin(id_keluarga):
        print("\nPerubahan PIN dibatalkan.")
        jeda()
        return

    print()
    pin_baru = minta_pin_baru(keluarga["pin"])
    if pin_baru is None:
        print("\nPerubahan PIN dibatalkan.")
        jeda()
        return

    if not ubah_pin(id_keluarga, pin_baru):
        print("\nGagal menyimpan PIN baru. PIN lama tetap berlaku.")
        jeda()
        return

    catat_log("PIN", "PIN keluarga diubah", f"ortu:{id_keluarga}")
    print()
    pesan_kotak("PIN berhasil diubah dan tersimpan.")
    jeda()


# ---------- 4. Mode Orang Tua & keluar ----------

def menu_mode(id_keluarga):
    """Mengembalikan "logout" jika mode dikunci/aplikasi ditutup, selain itu None."""
    pelaku = f"ortu:{id_keluarga}"

    while True:
        mulai = _sesi["mulai"]
        if mulai:
            menit = int((datetime.now() - mulai).total_seconds() // 60)
            sejak = mulai.strftime("%H:%M")
            durasi = format_durasi(menit)
        else:
            sejak, durasi = "-", "-"

        clear_terminal()
        judul("Mode Orang Tua")
        atas()
        baris()
        baris("  Status       : AKTIF")
        baris(f"  Aktif sejak  : {sejak}")
        baris(f"  Lama sesi    : {durasi}")
        baris()
        pemisah()
        baris("  1. Kunci Mode Orang Tua (kembali ke login)")
        baris("  2. Keluar dari aplikasi")
        baris("  Enter. Kembali ke beranda")
        bawah()

        pilihan = tanya("\nPilih (1-2, Enter = kembali): ")

        if pilihan == "1":
            catat_log("Sesi", "Mode Orang Tua dikunci", pelaku)
            _sesi["id"], _sesi["mulai"] = None, None
            print()
            pesan_kotak("Mode Orang Tua dikunci. Silahkan login kembali.")
            jeda("Tekan Enter untuk lanjut...")
            return "logout"

        elif pilihan == "2":
            if tanya_yn("\nKeluar dari aplikasi?"):
                catat_log("Sesi", "Keluar dari aplikasi", pelaku)
                clear_terminal()
                cek_exit("exit")  # mencetak pesan penutup lalu keluar bersih
            # jika n: tetap di menu ini

        elif pilihan == "":
            return None

        else:
            print("\nPilihan tidak valid!")
            jeda()


# ---------- Menu Profil ----------

def menu_profil(id_keluarga, nama_keluarga):
    """
    Loop menu Profil. Mengembalikan "logout" bila Mode Orang Tua dikunci,
    atau None bila pengguna kembali ke menu utama.
    """
    kunci_ctrl_c()

    while True:
        keluarga = ambil_keluarga(id_keluarga)
        if not keluarga:
            print("\nData keluarga tidak ditemukan. Silahkan login ulang.")
            jeda()
            return "logout"
        nama_keluarga = keluarga["nama"]

        clear_terminal()
        judul("Profil", f"Keluarga {nama_keluarga}")
        atas()
        baris()
        baris("  1. Info orang tua")
        baris("  2. Privasi dan riwayat")
        baris("  3. Ubah PIN")
        baris("  Enter. Kembali ke beranda")
        baris()
        bawah()

        pilihan = tanya("\nPilih (1-3, Enter = kembali): ")

        if pilihan == "1":
            info_orangtua(id_keluarga)
        elif pilihan == "2":
            menu_privasi(id_keluarga)
        elif pilihan == "3":
            menu_ubah_pin(id_keluarga)
        elif pilihan == "":
            return None
        else:
            print("\nPilihan tidak valid!")
            jeda()