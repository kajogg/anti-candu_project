"""Menu Level: meteran waktu layar, faktor, tren, bonus waktu layar, level & lencana."""
import math

from anak import datastore
from umum import tampilan

# (nomor, nama, XP awal)
TINGKAT = [(1, "Pemula", 0), (2, "Pencoba", 50), (3, "Penjelajah", 100),
           (4, "Petualang", 200), (5, "Pahlawan", 350), (6, "Juara", 550), (7, "Legenda", 800)]

# (skor minimal, nama, pesan). Indikator kebiasaan, BUKAN diagnosis.
KATEGORI_SKOR = [
    (0, "Seimbang", "Waktu layarmu sudah seimbang. Pertahankan ya!"),
    (20, "Perlu Perhatian", "Sedikit lagi seimbang. Tambah kegiatan di luar layar!"),
    (40, "Waspada", "Waktu layar mulai banyak. Ayo istirahat dan ikut misi."),
    (60, "Tinggi", "Waktu layar tinggi. Kurangi pelan-pelan bersama keluarga."),
    (80, "Sangat Tinggi", "Ajak orang tua menyusun rencana kegiatan seru, ya."),
]

# (kode, nama lencana, syarat, kunci statistik, jumlah minimal)
LENCANA = [
    ("kutu_buku", "Kutu Buku", "Baca 3 kali", "Baca", 3),
    ("atlet_cilik", "Atlet Cilik", "Olahraga 1 kali", "Olahraga", 1),
    ("penolong", "Penolong", "Bantu rumah 2 kali", "Rumah", 2),
    ("pelajar", "Rajin Belajar", "Belajar 3 kali", "Belajar", 3),
    ("seniman", "Seniman Cilik", "Kreatif 2 kali", "Kreatif", 2),
    ("pemburu", "Pemburu Misi", "Selesaikan 5 misi", "misi", 5),
]

# Warna meteran dari kiri (aman) ke kanan (tinggi), hanya 4 warna tema.
WARNA_METERAN = [
    tampilan.WARNA_HIJAU, tampilan.WARNA_BIRU, tampilan.WARNA_UNGU,
    tampilan.WARNA_ORANYE, tampilan.WARNA_ORANYE,
]
LEBAR_METERAN = 45
TINGGI_METERAN = 12
LEBAR_TREN = 49
TINGGI_TREN = 5


# ---------------------------------------------------------------- LOGIKA
def syarat_terpenuhi(kode_lencana, statistik):
    return any(
        kode == kode_lencana and statistik.get(kunci_statistik, 0) >= jumlah_minimal
        for kode, _, _, kunci_statistik, jumlah_minimal in LENCANA
    )


def info_tingkat(xp):
    """(nomor, nama, xp_awal, xp_berikutnya atau None)."""
    indeks_tingkat = max(i for i, tingkat in enumerate(TINGKAT) if i == 0 or xp >= tingkat[2])
    xp_berikutnya = TINGKAT[indeks_tingkat + 1][2] if indeks_tingkat + 1 < len(TINGKAT) else None
    return (*TINGKAT[indeks_tingkat], xp_berikutnya)


def kategori_skor(skor):
    hasil = KATEGORI_SKOR[0]
    for kategori in KATEGORI_SKOR:
        if skor >= kategori[0]:
            hasil = kategori
    return hasil


def tambah_xp(nama_anak, jumlah_xp):
    data_level = datastore.baca_level(nama_anak)
    xp_lama = data_level["xp"]
    data_level["xp"] += jumlah_xp
    datastore.simpan_level(data_level)
    tingkat_baru = info_tingkat(data_level["xp"])
    return {
        "xp_lama": xp_lama,
        "xp_baru": data_level["xp"],
        "naik": tingkat_baru[0] > info_tingkat(xp_lama)[0],
        "tingkat": tingkat_baru,
    }


def _hitung_statistik(nama_anak):
    statistik = {jenis: 0 for jenis in datastore.JENIS}
    for aktivitas in datastore.baca_aktivitas(nama_anak):
        if aktivitas["jenis"] in statistik:
            statistik[aktivitas["jenis"]] += 1
    statistik["misi"] = sum(
        1 for misi in datastore.baca_misi(nama_anak) if misi["status"] == "selesai"
    )
    return statistik


def cek_lencana(nama_anak):
    data_level = datastore.baca_level(nama_anak)
    statistik = _hitung_statistik(nama_anak)
    lencana_baru = []
    for kode, nama_lencana, *_ in LENCANA:
        if kode not in data_level["lencana"] and syarat_terpenuhi(kode, statistik):
            data_level["lencana"].append(kode)
            lencana_baru.append(nama_lencana)
    if lencana_baru:
        datastore.simpan_level(data_level)
    return lencana_baru


def perbarui_setelah_aktivitas(nama_anak):
    """Kegiatan offline menaikkan faktor 'offline' dan menurunkan skor layar sedikit."""
    data_level = datastore.baca_level(nama_anak)
    data_level["offline"] = min(100, data_level["offline"] + 5)
    data_level["skor"] = max(0, data_level["skor"] - 1)
    if data_level["tren"]:
        data_level["tren"][-1] = data_level["skor"]
    datastore.simpan_level(data_level)


# ---------------------------------------------------------------- BANTUAN TAMPILAN
def _tebal(teks):
    """Teks tebal tanpa warna khusus."""
    return tampilan.warna(teks, "", tebal=True)


def _cetak_kartu(daftar_teks, kode_warna=None):
    """Cetak beberapa baris di dalam kotak, dengan warna yang sama."""
    for teks in daftar_teks:
        if kode_warna:
            teks = tampilan.warna(teks, kode_warna)
        tampilan.baris("  " + teks)


def _batang(nilai_sekarang, nilai_maksimal, panjang_batang, kode_warna):
    """Batang progres satu warna: ████░░░░"""
    persen = nilai_sekarang / nilai_maksimal if nilai_maksimal else 0
    jumlah_terisi = max(0, min(panjang_batang, round(persen * panjang_batang)))
    return (tampilan.warna("█" * jumlah_terisi, kode_warna)
            + "░" * (panjang_batang - jumlah_terisi))


# ---------------------------------------------------------------- GRAFIK
def _cetak_meteran(skor):
    """Setengah lingkaran 5 warna dengan jarum."""
    kanvas = [[" "] * LEBAR_METERAN for _ in range(TINGGI_METERAN)]

    def taruh_titik(derajat, radius, isi):
        kolom = round(22 + 22 * radius * math.cos(math.radians(derajat)))
        baris_kanvas = round(11 - 11 * radius * math.sin(math.radians(derajat)))
        kanvas[baris_kanvas][kolom] = isi

    for sudut in range(0, 181, 2):
        kode_warna = WARNA_METERAN[min(4, (180 - sudut) // 36)]
        for radius in (1.0, 0.93, 0.86):
            taruh_titik(sudut, radius, tampilan.warna("█", kode_warna))
    for langkah in range(1, 14):
        taruh_titik(180 - skor * 1.8, langkah / 20, _tebal("•"))
    kanvas[11][22] = _tebal("●")

    for baris_kanvas in kanvas:
        tampilan.baris_tengah("".join(baris_kanvas))


def _cetak_faktor(data_level):
    """Empat faktor penilaian, satu baris per faktor."""
    daftar_faktor = [
        ("Durasi", data_level["durasi"], tampilan.WARNA_ORANYE),
        ("Malam", data_level["malam"], tampilan.WARNA_HIJAU),
        ("Istirahat", data_level["jeda"], tampilan.WARNA_BIRU),
        ("Offline", data_level["offline"], tampilan.WARNA_UNGU),
    ]
    tampilan.subjudul("Faktor penilaian")
    for nama_faktor, nilai, kode_warna in daftar_faktor:
        tampilan.baris(f"  {nama_faktor:<10} {_batang(nilai, 100, 26, kode_warna)} {nilai:>3}%")


def _cetak_tren(daftar_tren):
    """Grafik garis 7 hari. Makin rendah makin baik."""
    daftar_tren = daftar_tren[-7:]
    tampilan.subjudul("Tren level")
    if not daftar_tren:
        _cetak_kartu(["Belum ada data tren."])
        return

    nilai_terendah = min(daftar_tren)
    rentang = (max(daftar_tren) - nilai_terendah) or 1
    posisi_baris = [round((max(daftar_tren) - nilai) / rentang * (TINGGI_TREN - 1))
                    for nilai in daftar_tren]

    kanvas = [[" "] * LEBAR_TREN for _ in range(TINGGI_TREN)]
    for i in range(len(daftar_tren) - 1):
        for langkah in range(1, 8):
            baris_titik = round(
                posisi_baris[i] + (posisi_baris[i + 1] - posisi_baris[i]) * langkah / 8
            )
            kanvas[baris_titik][i * 8 + langkah] = tampilan.warna("·", tampilan.WARNA_UNGU)
    for i, baris_titik in enumerate(posisi_baris):
        kode_warna = tampilan.WARNA_HIJAU if i == len(daftar_tren) - 1 else tampilan.WARNA_UNGU
        kanvas[baris_titik][i * 8] = tampilan.warna("●", kode_warna)

    for baris_kanvas in kanvas:
        tampilan.baris_tengah("".join(baris_kanvas))
    _cetak_kartu(
        [f"7 hari: {daftar_tren[0]} -> {daftar_tren[-1]} (terendah {nilai_terendah})"],
        tampilan.WARNA_UNGU,
    )


# ---------------------------------------------------------------- TAMPILAN
def _cari_misi_saran(nama_anak):
    """Misi yang disarankan: yang sedang berjalan dulu, lalu yang baru."""
    daftar_misi = datastore.baca_misi(nama_anak)
    for status in ("berjalan", "baru"):
        for misi in daftar_misi:
            if misi["status"] == status:
                return misi
    return None


def _tampilkan_ringkasan(nama_anak, misi_saran):
    data_level = datastore.baca_level(nama_anak)
    skor = max(0, min(100, data_level["skor"]))
    _, label_kategori, pesan_kategori = kategori_skor(data_level["skor"])

    _cetak_meteran(skor)
    tampilan.baris_tengah(_tebal(f"{data_level['skor']}/100"))
    tampilan.baris_tengah(tampilan.warna(f"[ {label_kategori} ]", tampilan.WARNA_ORANYE, tebal=True))
    tampilan.baris_tengah("Seimbang" + " " * 30 + "Sangat Tinggi")
    tampilan.baris_tengah(pesan_kategori)
    tampilan.pemisah()

    _cetak_faktor(data_level)
    tampilan.pemisah()

    _cetak_tren(data_level["tren"])
    tampilan.pemisah()

    bonus_terpakai = datastore.bonus_hari_ini(nama_anak)
    sisa_bonus = datastore.sisa_bonus(nama_anak)
    tampilan.baris("  " + _tebal(f"Tambahan waktu layar hari ini: +{bonus_terpakai} menit"))
    tampilan.baris(
        "  " + _batang(bonus_terpakai, datastore.BONUS_MAKS, 38, tampilan.WARNA_HIJAU)
        + f"  {bonus_terpakai}/{datastore.BONUS_MAKS}m"
    )
    _cetak_kartu(
        [f"Masih bisa tambah {sisa_bonus} menit lagi." if sisa_bonus
         else "Batas wajar hari ini sudah tercapai. Hebat!"],
        tampilan.WARNA_HIJAU,
    )
    tampilan.pemisah()

    nomor_tingkat, nama_tingkat, _, xp_berikutnya = info_tingkat(data_level["xp"])
    xp_target = xp_berikutnya or data_level["xp"]
    tampilan.baris("  " + _tebal(f"Level {nomor_tingkat} - {nama_tingkat}"))
    tampilan.baris(
        "  " + _batang(data_level["xp"], xp_target or 1, 34, tampilan.WARNA_UNGU)
        + f"  {data_level['xp']}/{xp_target} XP"
    )
    tampilan.pemisah()

    if misi_saran:
        tampilan.baris("  " + tampilan.warna(
            f"[1]  {misi_saran['nama'][:34]} yuk!", tampilan.WARNA_HIJAU, tebal=True))
    tampilan.baris("  [2]  Lencana & pencapaian      [0]  Kembali")
    tampilan.baris_tengah("Indikator kebiasaan, bukan diagnosis.")


def _tampilkan_lencana(nama_anak):
    data_level = datastore.baca_level(nama_anak)
    statistik = _hitung_statistik(nama_anak)
    tampilan.kepala_halaman("Lencana & Pencapaian", nama_anak=nama_anak, tab_aktif="Level")

    for kode, nama_lencana, syarat, kunci_statistik, jumlah_minimal in LENCANA:
        sudah_punya = kode in data_level["lencana"]
        jumlah_sekarang = min(statistik.get(kunci_statistik, 0), jumlah_minimal)
        penanda = "★ " if sudah_punya else "  "
        kode_warna = tampilan.WARNA_ORANYE if sudah_punya else None

        judul_lencana = f"{penanda}{nama_lencana:<20}{syarat}"
        status = "Didapat" if sudah_punya else f"{jumlah_sekarang}/{jumlah_minimal}"
        tampilan.baris("  " + (tampilan.warna(judul_lencana, kode_warna, tebal=True)
                              if kode_warna else judul_lencana))
        tampilan.baris(
            "    " + _batang(jumlah_minimal if sudah_punya else jumlah_sekarang,
                             jumlah_minimal, 30,
                             tampilan.WARNA_ORANYE if sudah_punya else tampilan.WARNA_BIRU)
            + f"  {status}"
        )
        tampilan.pemisah()

    tampilan.bawah()
    tampilan.jeda()


def tampilkan(nama_anak):
    while True:
        misi_saran = _cari_misi_saran(nama_anak)
        tampilan.kepala_halaman("Level Layar", nama_anak=nama_anak, tab_aktif="Level")
        _tampilkan_ringkasan(nama_anak, misi_saran)
        tampilan.bawah()

        pilihan = tampilan.tanya("\nPilih: ")
        if pilihan == "1" and misi_saran:
            from anak import aktivitas  # diimpor di sini agar tidak saling impor
            aktivitas.jalankan_misi(nama_anak, misi_saran["id"])
        elif pilihan == "2":
            _tampilkan_lencana(nama_anak)
        elif pilihan in ("0", ""):
            return
        else:
            tampilan.pesan("Pilihan tidak valid!")
            tampilan.jeda()