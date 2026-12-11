# Import modul dari file
from umum.login import cek_exit, clear_terminal, loading, login
from umum.register import register
from orangtua.beranda import tampilkan_beranda
from orangtua.notifikasi import tampilkan_notifikasi, jumlah_belum_dibaca
from orangtua.catatan_perubahan import tampilkan_catatan
from orangtua.laporan import tampilkan_laporan


def tampilkan_menu():
    print("  1. Beranda   2. Anak   3. Laporan   4. Aturan   5. Profil")
    baru = jumlah_belum_dibaca()
    print(" N. Notifikasi (" + str(baru) + " baru)   C. Catatan Perubahan")


def menu_utama(username):
    while True:
        clear_terminal()
        tampilkan_beranda(username)
        tampilkan_menu()

        pilihan = input("\nPilih menu (1-5): ").strip()
        cek_exit(pilihan)

        if pilihan == "1":
            continue
        elif pilihan.lower() == "n":
            tampilkan_notifikasi()
        elif pilihan.lower() == "c":
            tampilkan_catatan()
        elif pilihan == "3":
            tampilkan_laporan(username)
        elif pilihan in ("2", "4", "5"):
            print("\nMenu ini belum tersedia.")
            input("Tekan Enter untuk kembali...")
        else:
            print("\nPilihan tidak valid!")
            input("Tekan Enter untuk kembali...")


# ---------- Alur orang tua ----------

def jalankan_orangtua():
    print("Apakah anda sudah memiliki akun orang tua? (y/n)")
    jawaban = input("Jawaban: ").strip()
    cek_exit(jawaban)

    loading()
    clear_terminal()

    if jawaban.lower() == "y":
        username = login()

    elif jawaban.lower() == "n":
        register()

        loading()
        clear_terminal()

        print("Silahkan login dengan akun baru")
        username = login()

    else:
        print("Pilihan tidak valid!")
        return

    if username:
        loading()
        clear_terminal()

        print("Login berhasil!")

        loading()
        menu_utama(username)

    else:
        print("Login gagal, silahkan coba lagi")