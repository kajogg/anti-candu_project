"""
Menu Anak: daftar, tambah, detail, dan checklist kelengkapan profil.

Dependensi: umum.data_helper, umum.tampilan, umum.login, umum.kunci.
Modul ini TIDAK diimpor oleh umum/, jadi tidak ada circular import.

Ctrl+C / Ctrl+Break / Ctrl+Z dikunci (lihat umum.kunci).
"""
from umum.kunci import kunci_ctrl_c
from umum.data_helper import (
    baca_data, tambah_data, buat_id, catat_log,
    tanggal_hari_ini, teks_valid,
)
from umum.login import cek_exit, clear_terminal, loading
from umum.tampilan import (
    baris, atas, bawah, pemisah, judul, pesan_kotak, jeda,
    format_durasi, progress_bar, centang,
)

# Kunci saat modul dimuat, sehingga semua function di file ini aman dari Ctrl+C.
# Aman dipanggil berulang kali.
kunci_ctrl_c()

MAKS_NAMA = 20


# ---------- Akses data ----------

def ambil_anak(id_keluarga):
    """Daftar anak milik keluarga yang sedang login (baris rusak dilewati)."""
    daftar = []
    for k in baca_data("anak.txt"):
        if k[3] != id_keluarga:
            continue
        try:
            usia = int(k[2])
        except ValueError:
            usia = 0
        daftar.append({
            "id": k[0],
            "nama": k[1],
            "usia": usia,
            "id_keluarga": k[3],
        })
    return daftar


def ambil_level(id_anak):
    for k in baca_data("level.txt"):
        if k[0] == id_anak:
            try:
                return int(k[1]), int(k[2])
            except ValueError:
                return None
    return None


def hitung_aturan(id_anak):
    return sum(1 for k in baca_data("aturan.txt") if k[0] == id_anak)


def hitung_misi(id_anak):
    return sum(1 for k in baca_data("misi.txt") if k[1] == id_anak)


def ada_penggunaan(id_anak):
    return any(k[0] == id_anak for k in baca_data("penggunaan.txt"))


def pakai_hari_ini(id_anak):
    """Total menit penggunaan anak pada hari ini."""
    hari_ini = tanggal_hari_ini()
    total = 0
    for k in baca_data("penggunaan.txt"):
        if k[0] == id_anak and k[1] == hari_ini:
            try:
                total += int(k[3])
            except ValueError:
                pass
    return total


# ---------- Tampilan umum ----------

def tampilkan_daftar(anak_list):
    judul("Daftar Anak")
    atas()
    if not anak_list:
        baris()
        baris("  Belum ada profil anak.")
        baris("  Pilih menu 2 untuk menambahkan.")
        baris()
        bawah()
        return

    baris(f"  {'No':<4}{'ID':<8}{'Nama':<24}{'Usia':<6}")
    pemisah()
    for i, a in enumerate(anak_list, start=1):
        baris(f"  {i:<4}{a['id']:<8}{a['nama'][:22]:<24}{a['usia']} th")
    bawah()


def pilih_anak(anak_list, keterangan):
    """
    Tampilkan daftar lalu minta pilihan (nomor atau ID).
    Mengembalikan dict anak, atau None jika dibatalkan / tidak valid.
    """
    clear_terminal()
    tampilkan_daftar(anak_list)
    if not anak_list:
        jeda()
        return None

    print(f"\n{keterangan} (nomor / ID, Enter = batal)")
    pilihan = input("Pilih: ").strip()
    cek_exit(pilihan)

    if pilihan == "":
        return None

    if pilihan.isdigit() and 1 <= int(pilihan) <= len(anak_list):
        return anak_list[int(pilihan) - 1]

    for a in anak_list:
        if a["id"].lower() == pilihan.lower():
            return a

    print("\nPilihan tidak valid!")
    jeda()
    return None


# ---------- 1. Daftar ----------

def menu_daftar(id_keluarga):
    clear_terminal()
    tampilkan_daftar(ambil_anak(id_keluarga))
    jeda()


# ---------- 2. Tambah ----------

def minta_nama(id_keluarga):
    """Minta nama sampai valid. Return None jika dibatalkan (input kosong)."""
    nama_ada = {a["nama"].lower() for a in ambil_anak(id_keluarga)}

    while True:
        nama = input("Nama anak (kosong = batal): ").strip()
        cek_exit(nama)

        if not nama:
            return None
        if not teks_valid(nama):
            print("  Nama tidak boleh mengandung karakter '|'.")
        elif len(nama) > MAKS_NAMA:
            print(f"  Nama maksimal {MAKS_NAMA} karakter.")
        elif nama.lower() in nama_ada:
            print("  Nama tersebut sudah terdaftar di keluarga ini.")
        else:
            return nama


def minta_usia():
    """Minta usia anak maksimal 13 tahun."""

    while True:
        usia = input("Usia anak (kosong = batal): ").strip()
        cek_exit(usia)

        if not usia:
            return None

        if not usia.isdigit() or int(usia) <= 0:
            print("  Usia harus berupa bilangan bulat positif.")

        elif int(usia) > MAKS_USIA:
            print("\n  Maaf, anak berusia di atas 13 tahun")
            print("  tidak dapat didaftarkan ke sistem ini.")
            print("  Sistem ini ditujukan untuk anak usia maksimal 13 tahun.")

        else:
            return int(usia)


def menu_tambah(id_keluarga):
    clear_terminal()
    judul("Tambah Anak")
    print()

    nama = minta_nama(id_keluarga)
    if nama is None:
        print("\nDibatalkan.")
        jeda()
        return

    usia = minta_usia()
    if usia is None:
        print("\nDibatalkan.")
        jeda()
        return

    id_anak = buat_id("anak.txt", "A")

    if not tambah_data("anak.txt", [id_anak, nama, usia, id_keluarga]):
        print()
        pesan_kotak("Gagal menyimpan data anak!", "!")
        jeda()
        return

    # Inisialisasi data awal (level & penggunaan)
    level_ok = tambah_data("level.txt", [id_anak, 1, 0])
    pakai_ok = tambah_data("penggunaan.txt", [id_anak, tanggal_hari_ini(), "Umum", 0])

    catat_log(
        "Anak",
        f"Menambah profil anak {id_anak} ({nama}, {usia} th)",
        f"ortu:{id_keluarga}",
    )

    loading()
    clear_terminal()
    judul("Tambah Anak")
    atas()
    baris()
    baris(f"  ID    : {id_anak}")
    baris(f"  Nama  : {nama}")
    baris(f"  Usia  : {usia} th")
    baris()
    bawah()
    pesan_kotak("Profil anak berhasil disimpan ke data/anak.txt")
    if not (level_ok and pakai_ok):
        pesan_kotak("Data level/penggunaan awal belum lengkap.", "!")
    jeda()


# ---------- 3. Detail ----------

def menu_detail(id_keluarga):
    anak = pilih_anak(ambil_anak(id_keluarga), "Lihat detail anak")
    if not anak:
        return

    level = ambil_level(anak["id"])
    clear_terminal()
    judul(f"Detail Anak: {anak['nama']}")
    atas()
    baris()
    baris(f"  ID          : {anak['id']}")
    baris(f"  Nama        : {anak['nama']}")
    baris(f"  Usia        : {anak['usia']} th")
    baris(f"  ID Keluarga : {anak['id_keluarga']}")
    pemisah()
    if level:
        baris(f"  Level       : {level[0]}")
        baris(f"  Poin        : {level[1]}")
    else:
        baris("  Level/Poin  : belum ada data")
    baris(f"  Jumlah aturan : {hitung_aturan(anak['id'])}")
    baris(f"  Jumlah misi   : {hitung_misi(anak['id'])}")
    baris(f"  Pakai hari ini: {format_durasi(pakai_hari_ini(anak['id']))}")
    bawah()
    jeda()


# ---------- 4. Checklist ----------

def susun_checklist(anak):
    """Kembalikan list (label, terpenuhi: bool)."""
    return [
        ("Nama terisi", bool(anak["nama"].strip())),
        ("Usia valid (bilangan bulat positif)", anak["usia"] > 0),
        ("Terhubung ke ID keluarga", bool(anak["id_keluarga"].strip())),
        ("Memiliki aturan di aturan.txt", hitung_aturan(anak["id"]) > 0),
        ("Memiliki data level awal", ambil_level(anak["id"]) is not None),
        ("Memiliki data penggunaan awal", ada_penggunaan(anak["id"])),
    ]


def menu_checklist(id_keluarga):
    anak = pilih_anak(ambil_anak(id_keluarga), "Cek kelengkapan profil")
    if not anak:
        return

    items = susun_checklist(anak)
    terpenuhi = sum(1 for _, ok in items if ok)
    persen = round(terpenuhi / len(items) * 100)

    clear_terminal()
    judul(f"Checklist Profil: {anak['nama']}", f"ID {anak['id']}")
    atas()
    baris()
    for label, ok in items:
        baris(f"  {centang(ok)} {label}")
    baris()
    pemisah()
    baris(f"  Kelengkapan : {terpenuhi}/{len(items)} ({persen}%)")
    baris(f"  [{progress_bar(persen)}]")
    if persen < 100:
        baris("  Lengkapi item bertanda [ ] (mis. tambah aturan).")
    else:
        baris("  Profil sudah lengkap.")
    bawah()
    jeda()


# ---------- Menu utama Anak ----------

def tampilkan_menu_anak(id_keluarga):
    jumlah = len(ambil_anak(id_keluarga))
    judul("Menu Anak", f"Keluarga {id_keluarga}  -  {jumlah} anak terdaftar")
    atas()
    baris()
    baris("  1. Daftar anak")
    baris("  2. Tambah anak")
    baris("  3. Detail anak")
    baris("  4. Checklist kelengkapan profil")
    baris("  Enter. Kembali ke beranda")
    baris()
    bawah()


def menu_anak(id_keluarga):
    """Titik masuk menu Anak. Dipanggil dari menu_utama() (pilihan 2)."""
    kunci_ctrl_c()

    aksi = {
        "1": menu_daftar,
        "2": menu_tambah,
        "3": menu_detail,
        "4": menu_checklist,
    }

    while True:
        clear_terminal()
        tampilkan_menu_anak(id_keluarga)

        pilihan = input("\nPilih menu (1-4, Enter = kembali): ").strip()
        cek_exit(pilihan)

        if pilihan == "":
            return
        elif pilihan in aksi:
            aksi[pilihan](id_keluarga)
        else:
            print("\nPilihan tidak valid!")
            jeda()
