"""
Register akun orang tua baru.

Hanya bisa dilakukan satu kali: register tersedia selama data/keluarga.txt
masih kosong. Setelah ada satu keluarga terdaftar, register ditutup.

Menulis satu baris ke data/keluarga.txt dengan format:
    id|nama_keluarga|email|pin
"""
from umum.data_helper import (
    PEMISAH, EMAIL_KOSONG, PIN_MIN, PIN_MAKS,
    buat_id, tambah_data, catat_log, baca_data,
    cari_keluarga, teks_valid, email_valid, pin_valid,
)
from umum.login import cek_exit
from umum.tampilan import judul

MAKS_NAMA = 30


def sudah_ada_keluarga():
    """True jika sudah ada akun keluarga terdaftar (register ditutup)."""
    return len(baca_data("keluarga.txt")) > 0


def register_tersedia():
    """True jika register masih boleh dilakukan (data keluarga masih kosong).
    Dipakai menu awal (main.py) untuk menampilkan/menyembunyikan opsi Register."""
    return not sudah_ada_keluarga()


def minta_nama():
    """Minta nama keluarga sampai valid dan belum dipakai (id/nama/email lain)."""
    while True:
        nama = input("Masukkan nama keluarga/orang tua: ").strip()
        cek_exit(nama)

        if not nama:
            print("Nama tidak boleh kosong!\n")
        elif not teks_valid(nama):
            print(f"Nama tidak boleh mengandung karakter '{PEMISAH}'!\n")
        elif len(nama) > MAKS_NAMA:
            print(f"Nama maksimal {MAKS_NAMA} karakter!\n")
        elif nama == EMAIL_KOSONG:
            print("Nama tidak valid, gunakan nama lain!\n")
        elif cari_keluarga(nama):
            print("Nama sudah terdaftar, gunakan nama lain!\n")
        else:
            return nama


def minta_email():
    """Minta email sampai valid dan belum dipakai."""
    while True:
        email = input("Masukkan email: ").strip()
        cek_exit(email)

        if not email:
            print("Email tidak boleh kosong!\n")
        elif not email_valid(email):
            print("Format email tidak valid (contoh: nama@email.com)!\n")
        elif cari_keluarga(email):
            print("Email sudah terdaftar, gunakan email lain!\n")
        else:
            return email


def minta_pin():
    """Minta PIN lalu konfirmasi ulang. Ulangi sampai keduanya valid dan sama."""
    while True:
        pin = input(f"Masukkan pin ({PIN_MIN}-{PIN_MAKS} digit angka): ").strip()
        cek_exit(pin)

        ok, alasan = pin_valid(pin)
        if not ok:
            print(f"{alasan}\n")
            continue

        ulang = input("Ulangi pin: ").strip()
        cek_exit(ulang)

        if ulang != pin:
            print("PIN tidak sama, silahkan ulangi!\n")
            continue

        return pin


def register():
    """
    Alur registrasi. Mengembalikan True jika akun tersimpan, False jika gagal
    atau register sudah ditutup (keluarga sudah terdaftar).
    """
    # Register hanya boleh satu kali: tolak jika sudah ada data keluarga.
    if sudah_ada_keluarga():
        print("\nRegister sudah ditutup, akun keluarga sudah terdaftar.")
        print("Silakan login dengan akun yang ada.")
        return False

    judul("Register akun baru")
    print()

    nama = minta_nama()
    email = minta_email()
    pin = minta_pin()

    id_keluarga = buat_id("keluarga.txt", "K")

    if not tambah_data("keluarga.txt", [id_keluarga, nama, email, pin]):
        print("\nRegistrasi gagal, data tidak dapat disimpan!")
        return False

    catat_log(
        "Akun",
        f"Registrasi akun keluarga {id_keluarga} ({nama})",
        f"ortu:{id_keluarga}",
    )

    print(f"\nRegistrasi berhasil! ID keluarga Anda: {id_keluarga}")
    print("Login dengan nama keluarga atau email, lalu PIN.")
    return True