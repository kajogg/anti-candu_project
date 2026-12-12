"""Menu Misi: daftar, detail, timer aktivitas, bukti teks, layar 'Misi selesai!'."""
import datetime

from anak import datastore
from anak import integrasi, level
from umum import tampilan

TARGET_MINGGUAN = 5
LEBAR_BATANG_DAFTAR = 30
LEBAR_BATANG_DETAIL = 44

# kategori: (ikon, label, ajakan, petunjuk)
KATEGORI = {
    "Baca": ("■", "Edukasi offline", "Matikan layar dan temani buku favoritmu.",
             ["Pilih bukumu.", "Tekan Mulai Aktivitas.", "Baca sampai timer selesai."]),
    "Olahraga": ("♣", "Berolahraga", "Matikan layar dan bermainlah di luar.",
                 ["Pilih permainanmu.", "Tekan Mulai Aktivitas.", "Bermain sampai timer selesai."]),
    "Rumah": ("♥", "Pekerjaan rumah", "Yuk, bantu pekerjaan di rumah.",
              ["Tanya orang tua tugasmu.", "Tekan Mulai Aktivitas.", "Kerjakan sampai timer selesai."]),
    "Lainnya": ("•", "Kebiasaan baik", "Kebiasaan kecil, manfaat besar.",
                ["Siapkan dirimu.", "Tekan Mulai Aktivitas.", "Catat hasilnya."]),
}

# Titik-titik cincin (baris, kolom), searah jarum jam.
TITIK_CINCIN = [(0, 4), (0, 5), (0, 6), (0, 7), (1, 8), (2, 9), (3, 8), (4, 7), (4, 6),
                (4, 5), (4, 4), (4, 3), (4, 2), (3, 1), (2, 0), (1, 1), (0, 2), (0, 3)]


# ---------- Bantuan tampilan ----------
def _tebal(teks):
    """Teks tebal tanpa warna khusus."""
    return tampilan.warna(teks, "", tebal=True)


def _cetak_baris(daftar_teks, kode_warna=None, rata_tengah=False):
    """Cetak beberapa baris di dalam kotak, dengan warna yang sama."""
    for teks in daftar_teks:
        if kode_warna:
            teks = tampilan.warna(teks, kode_warna)
        if rata_tengah:
            tampilan.baris_tengah(teks)
        else:
            tampilan.baris("  " + teks)


def _batang(nilai_sekarang, nilai_maksimal, panjang_batang, kode_warna=tampilan.WARNA_HIJAU):
    persen = nilai_sekarang / nilai_maksimal if nilai_maksimal else 0
    jumlah_terisi = max(0, min(panjang_batang, round(persen * panjang_batang)))
    return (tampilan.warna("█" * jumlah_terisi, kode_warna)
            + "░" * (panjang_batang - jumlah_terisi))


def _cetak_tombol(nomor, teks, kode_warna, aktif=True):
    if aktif:
        tampilan.baris("  " + tampilan.warna(f"[{nomor}]  {teks}", kode_warna, tebal=True))
    else:
        tampilan.baris(f"  [{nomor}]  {teks}  (terkunci)")


def _cetak_hadiah(daftar_hadiah):
    """daftar_hadiah = [(angka, label, kode_warna)], dicetak berdampingan."""
    bagian_angka = [tampilan.warna(angka, kode, tebal=True) for angka, _, kode in daftar_hadiah]
    bagian_label = [label for _, label, _ in daftar_hadiah]
    tampilan.baris_tengah("          ".join(bagian_angka))
    tampilan.baris_tengah("          ".join(bagian_label))


def _buat_cincin(nilai_sekarang, nilai_maksimal, kode_warna=tampilan.WARNA_UNGU):
    """Grafik lingkaran 5 baris x 10 kolom, terisi searah jarum jam."""
    jumlah_terisi = round(nilai_sekarang / nilai_maksimal * len(TITIK_CINCIN)) if nilai_maksimal else 0
    kanvas = [[" "] * 10 for _ in range(5)]
    for urutan, (baris_titik, kolom_titik) in enumerate(TITIK_CINCIN):
        kanvas[baris_titik][kolom_titik] = (
            tampilan.warna("█", kode_warna) if urutan < jumlah_terisi else "░"
        )
    kanvas[2][2:8] = list(f"{nilai_sekarang}/{nilai_maksimal}".center(6))
    return ["".join(baris_kanvas) for baris_kanvas in kanvas]


# ---------- Data ----------
def _info_kategori(misi):
    return KATEGORI.get(misi["kategori"], KATEGORI["Lainnya"])


def _cari_misi(nama_anak, id_misi):
    return next((misi for misi in datastore.baca_misi(nama_anak) if misi["id"] == id_misi), None)


def _teks_hadiah(misi):
    teks = f"+{misi['xp']} XP"
    if misi["bonus"]:
        teks += f" · +{misi['bonus']}m bonus"
    return teks


def _teks_kapan(tanggal):
    try:
        selisih_hari = (datastore.hari_ini() - datetime.date.fromisoformat(tanggal)).days
    except ValueError:
        return tanggal
    return {0: "hari ini", 1: "kemarin"}.get(selisih_hari, f"{selisih_hari} hari lalu")


def _hitung_selesai_minggu_ini(daftar_misi):
    batas_tanggal = (datastore.hari_ini() - datetime.timedelta(days=6)).isoformat()
    return sum(1 for misi in daftar_misi
               if misi["status"] == "selesai" and misi["tanggal"] >= batas_tanggal)


# ---------- Layar daftar ----------
def tampil_daftar(nama_anak):
    while True:
        daftar_pesan_ortu = integrasi.pesan_untuk_anak(nama_anak)
        daftar_misi = datastore.baca_misi(nama_anak)
        misi_aktif = sorted((m for m in daftar_misi if m["status"] != "selesai"),
                            key=lambda m: m["status"] != "berjalan")
        misi_selesai = sorted((m for m in daftar_misi if m["status"] == "selesai"),
                              key=lambda m: m["tanggal"], reverse=True)[:3]

        tampilan.kepala_halaman("Misi", nama_anak=nama_anak, tab_aktif="Misi")
        for pesan_ortu in daftar_pesan_ortu:
            tampilan.baris("  " + tampilan.warna(
                f"(!) Dari orang tua: {pesan_ortu}"[:54], tampilan.WARNA_ORANYE))

        selesai_minggu_ini = min(_hitung_selesai_minggu_ini(daftar_misi), TARGET_MINGGUAN)
        teks_samping = ["", _tebal("Misi minggu ini"), "Selesaikan misi, kurangi layar,",
                        "naik level!", ""]
        for baris_cincin, samping in zip(_buat_cincin(selesai_minggu_ini, TARGET_MINGGUAN),
                                         teks_samping):
            tampilan.baris(f"  {baris_cincin}   {samping}")
        tampilan.pemisah()

        tampilan.baris("  " + _tebal("Misi untukmu"))
        if not misi_aktif:
            tampilan.baris("  Semua misi selesai. Hebat sekali!")
        for nomor, misi in enumerate(misi_aktif, 1):
            ikon, label = _info_kategori(misi)[:2]
            sedang_berjalan = misi["status"] == "berjalan"
            status = (tampilan.warna("● Berjalan", tampilan.WARNA_ORANYE) if sedang_berjalan
                      else tampilan.warna("● Baru", tampilan.WARNA_UNGU))
            tampilan.baris_kiri_kanan(
                "  " + _tebal(f"[{nomor}] {ikon} {misi['nama'][:28]}"), status + "  ")
            tampilan.baris(f"        {label}")
            tampilan.baris("        " + tampilan.warna(_teks_hadiah(misi), tampilan.WARNA_ORANYE))
            if sedang_berjalan:
                tampilan.baris(
                    "        " + _batang(misi["progres"], misi["target"], LEBAR_BATANG_DAFTAR,
                                         tampilan.WARNA_BIRU)
                    + f" {misi['progres']}/{misi['target']}")
            tampilan.baris()

        if misi_selesai:
            tampilan.pemisah()
            tampilan.baris("  " + _tebal("Sudah selesai"))
        for nomor, misi in enumerate(misi_selesai, len(misi_aktif) + 1):
            tampilan.baris_kiri_kanan(
                f"  [{nomor}] √ {misi['nama'][:28]}",
                tampilan.warna("Selesai", tampilan.WARNA_HIJAU) + "  ")
            tampilan.baris(f"        Selesai {_teks_kapan(misi['tanggal'])} · +{misi['xp']} XP")
        tampilan.bawah()

        daftar_pilihan = misi_aktif + misi_selesai
        if not daftar_pilihan:
            tampilan.jeda()
            return
        jawaban = tampilan.tanya(f"\nPilih misi (1-{len(daftar_pilihan)}, 0 = kembali): ")
        if jawaban in ("0", ""):
            return
        if jawaban.isdigit() and 1 <= int(jawaban) <= len(daftar_pilihan):
            tampilkan_detail(nama_anak, daftar_pilihan[int(jawaban) - 1]["id"])
        else:
            tampilan.pesan("Pilihan tidak valid!")
            tampilan.jeda()


# ---------- Layar detail ----------
def tampilkan_detail(nama_anak, id_misi):
    while True:
        misi = _cari_misi(nama_anak, id_misi)
        if misi is None:
            return
        ikon, _, ajakan, daftar_petunjuk = _info_kategori(misi)
        sudah_selesai = misi["status"] == "selesai"
        target_tercapai = misi["progres"] >= misi["target"]

        tampilan.kepala_halaman("Detail Misi", nama_anak=nama_anak, tab_aktif="Misi")
        tampilan.baris_tengah(tampilan.warna(ikon, tampilan.WARNA_BIRU))
        tampilan.baris_tengah(_tebal(misi["nama"]))
        tampilan.baris_tengah(ajakan)
        tampilan.baris()
        tampilan.baris_tengah(_batang(misi["progres"], misi["target"], LEBAR_BATANG_DETAIL,
                                      tampilan.WARNA_BIRU))
        tampilan.baris_tengah(f"{misi['progres']} dari {misi['target']} {misi['satuan']}")
        tampilan.pemisah()

        daftar_hadiah = [(f"+{misi['xp']} XP", "Hadiah", tampilan.WARNA_ORANYE)]
        if misi["bonus"]:
            daftar_hadiah.append((f"+{misi['bonus']} Menit", "Bonus Layar", tampilan.WARNA_HIJAU))
        _cetak_hadiah(daftar_hadiah)
        tampilan.pemisah()

        if sudah_selesai:
            _cetak_baris(["√ Misi sudah selesai " + _teks_kapan(misi["tanggal"])],
                         tampilan.WARNA_HIJAU)
            tampilan.baris("  Bukti: " + misi["bukti"][:43])
        else:
            tampilan.baris("  " + _tebal("Petunjuk misi"))
            for nomor, petunjuk in enumerate(daftar_petunjuk, 1):
                tampilan.baris(f"  {nomor}. {petunjuk}")
            tampilan.pemisah()
            _cetak_tombol(1, "Mulai Aktivitas", tampilan.WARNA_ORANYE, not target_tercapai)
            _cetak_tombol(2, "Selesai", tampilan.WARNA_HIJAU, target_tercapai)
        tampilan.baris("  [0]  Kembali")
        tampilan.bawah()

        pilihan = tampilan.tanya("\nPilih: ")
        if pilihan in ("0", ""):
            return
        if not sudah_selesai and pilihan == "1" and not target_tercapai:
            if _mulai_aktivitas(nama_anak, misi):
                return
        elif not sudah_selesai and pilihan == "2" and target_tercapai:
            if _kirim_bukti(nama_anak, misi):
                return
        else:
            tampilan.pesan("Selesaikan targetnya dulu, ya!"
                           if pilihan == "2" and not sudah_selesai
                           else "Pilihan tidak tersedia.")
            tampilan.jeda("Tekan Enter untuk lanjut...")


# alias lama, kalau file lain masih memanggil misi.detail(...)
detail = tampilkan_detail


# ---------- Sambungan ke menu Aktivitas ----------
def _mulai_aktivitas(nama_anak, misi):
    from anak import aktivitas  # diimpor di sini agar tidak saling impor
    return aktivitas.jalankan_misi(nama_anak, misi["id"])


# ---------- Bukti ----------
def _kirim_bukti(nama_anak, misi):
    """Layar Bukti Misi (teks). True bila terkirim."""
    teks_bukti = ""
    while True:
        tampilan.kepala_halaman("Bukti Misi", nama_anak=nama_anak, tab_aktif="Misi")
        tampilan.baris_kiri_kanan(
            "  " + _tebal(misi["nama"][:36]),
            tampilan.warna(f"+{misi['xp']} XP", tampilan.WARNA_ORANYE) + "  ")
        tampilan.pemisah()
        tampilan.baris_tengah(teks_bukti[:50] or "Belum ada catatan")
        if teks_bukti[50:100]:
            tampilan.baris_tengah(teks_bukti[50:100])
        tampilan.pemisah()
        _cetak_baris(["√ Setelah terkirim, misi selesai otomatis",
                      "  dan orang tua bisa membaca catatanmu."], tampilan.WARNA_HIJAU)
        tampilan.pemisah()
        _cetak_tombol(1, "Ubah catatan" if teks_bukti else "Tulis catatan", tampilan.WARNA_BIRU)
        _cetak_tombol(2, "Kirim Bukti", tampilan.WARNA_ORANYE, bool(teks_bukti))
        tampilan.baris("  [0]  Batal")
        tampilan.bawah()

        pilihan = tampilan.tanya("\nPilih: ")
        if pilihan in ("0", ""):
            return False
        if pilihan == "1":
            catatan = tampilan.tanya("Ceritakan singkat (0 = batal): ")
            if catatan not in ("0", ""):
                teks_bukti = datastore.bersihkan(catatan)
        elif pilihan == "2" and teks_bukti:
            break

    misi["status"] = "selesai"
    misi["tanggal"] = datastore.hari_ini().isoformat()
    misi["bukti"] = teks_bukti
    datastore.ubah_misi(misi)

    hasil_xp = level.tambah_xp(nama_anak, misi["xp"])
    bonus_didapat = 0
    if misi["satuan"] == "menit":  # semua misi berdurasi ikut tercatat
        bonus_didapat = min(misi["bonus"], datastore.sisa_bonus(nama_anak))
        jenis_aktivitas = misi["kategori"] if misi["kategori"] in datastore.JENIS else "Lainnya"
        datastore.tambah_aktivitas(nama_anak, jenis_aktivitas, misi["progres"],
                                   bonus_didapat, f"Misi: {misi['nama']}")
    level.perbarui_setelah_aktivitas(nama_anak)
    lencana_baru = level.cek_lencana(nama_anak)
    integrasi.kabari_ortu(
        f"{nama_anak} menyelesaikan misi: {misi['nama']} (bukti: {teks_bukti})", "misi")
    tampilkan_misi_selesai(misi, hasil_xp, bonus_didapat, lencana_baru, nama_anak)
    return True


# ---------- Misi selesai ----------
def tampilkan_misi_selesai(misi, hasil_xp, bonus_didapat, lencana_baru, nama_anak):
    tampilan.clear_terminal()
    tampilan.konfeti(4)
    tampilan.atas()
    for baris_seni in ["  *  .  o ", "   \\ | /  ", "    /\\  . ", "   /::\\   ",
                       "  /::'    ", " /'       "]:
        tampilan.baris_tengah(tampilan.warna(baris_seni, tampilan.WARNA_ORANYE))
    tampilan.baris()
    tampilan.baris_tengah(tampilan.warna("Misi selesai!", tampilan.WARNA_HIJAU, tebal=True))
    tampilan.baris_tengah(misi["nama"])
    tampilan.pemisah()

    daftar_hadiah = [(f"+{misi['xp']} XP", "Hadiah", tampilan.WARNA_ORANYE)]
    if misi["bonus"]:
        daftar_hadiah.append((f"+{bonus_didapat}m", "Bonus layar", tampilan.WARNA_HIJAU))
    _cetak_hadiah(daftar_hadiah)
    tampilan.baris_tengah("Bonus layar mengikuti batas bonus offline")
    tampilan.baris_tengah(f"(maks. {datastore.BONUS_MAKS} menit/hari).")
    if lencana_baru:
        tampilan.pemisah()
        tampilan.baris_tengah(tampilan.warna(
            "★ Lencana baru: " + ", ".join(lencana_baru), tampilan.WARNA_UNGU, tebal=True))
    tampilan.pemisah()
    _cetak_tombol(1, "Lihat Level Saya", tampilan.WARNA_BIRU)
    _cetak_tombol(2, "Ambil misi lain", tampilan.WARNA_ORANYE)
    tampilan.bawah()

    if tampilan.tanya("\nPilih: ") == "1":
        level.tampilkan(nama_anak)


# alias lama, kalau file lain masih memanggil misi.layar_selesai(...)
layar_selesai = tampilkan_misi_selesai