"""Menu Level: meteran waktu layar, faktor, tren, bonus waktu layar, level & lencana."""
import math

from anak import datastore as ds
from anak import tampilan as t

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


# ---------------------------------------------------------------- LOGIKA
def syarat_terpenuhi(kode, stat):
    return any(k == kode and stat.get(kunci, 0) >= n for k, _, _, kunci, n in LENCANA)


def info_tingkat(xp):
    """(nomor, nama, xp_awal, xp_berikutnya atau None)."""
    idx = max(i for i, tk in enumerate(TINGKAT) if i == 0 or xp >= tk[2])
    berikut = TINGKAT[idx + 1][2] if idx + 1 < len(TINGKAT) else None
    return (*TINGKAT[idx], berikut)


def kategori_skor(skor):
    hasil = KATEGORI_SKOR[0]
    for k in KATEGORI_SKOR:
        if skor >= k[0]:
            hasil = k
    return hasil


def tambah_xp(nama, jumlah):
    d = ds.baca_level(nama)
    xp_lama = d["xp"]
    d["xp"] += jumlah
    ds.simpan_level(d)
    tk = info_tingkat(d["xp"])
    return {"xp_lama": xp_lama, "xp_baru": d["xp"],
            "naik": tk[0] > info_tingkat(xp_lama)[0], "tingkat": tk}


def _statistik(nama):
    stat = {jenis: 0 for jenis in ds.JENIS}
    for a in ds.baca_aktivitas(nama):
        if a["jenis"] in stat:
            stat[a["jenis"]] += 1
    stat["misi"] = sum(1 for m in ds.baca_misi(nama) if m["status"] == "selesai")
    return stat


def cek_lencana(nama):
    d = ds.baca_level(nama)
    stat = _statistik(nama)
    baru = []
    for kode, judul, *_ in LENCANA:
        if kode not in d["lencana"] and syarat_terpenuhi(kode, stat):
            d["lencana"].append(kode)
            baru.append(judul)
    if baru:
        ds.simpan_level(d)
    return baru


def perbarui_setelah_aktivitas(nama):
    """Kegiatan offline menaikkan faktor 'offline' dan menurunkan skor layar sedikit."""
    d = ds.baca_level(nama)
    d["offline"] = min(100, d["offline"] + 5)
    d["skor"] = max(0, d["skor"] - 1)
    if d["tren"]:
        d["tren"][-1] = d["skor"]
    ds.simpan_level(d)


# ---------------------------------------------------------------- GRAFIK
def _meteran(ui, skor):
    """Setengah lingkaran 5 warna dengan jarum."""
    warna = [ui.HIJAU, ui.KUNING, "38;5;208", ui.UNGU, ui.BIRU]
    kanvas = [[" "] * 45 for _ in range(12)]

    def titik(derajat, r, isi):
        x = round(22 + 22 * r * math.cos(math.radians(derajat)))
        y = round(11 - 11 * r * math.sin(math.radians(derajat)))
        kanvas[y][x] = isi

    for sudut in range(0, 181, 2):
        c = warna[min(4, (180 - sudut) // 36)]
        for r in (1.0, 0.93, 0.86):
            titik(sudut, r, ui.w("█", c))
    for i in range(1, 14):
        titik(180 - skor * 1.8, i / 20, ui.w("•", ui.TEBAL))
    kanvas[11][22] = ui.w("●", ui.TEBAL)
    for baris in kanvas:
        ui.b("".join(baris), "tengah")


def _faktor(ui, d):
    """Empat cincin kecil dalam susunan 2 x 2."""
    data = [("Durasi", d["durasi"], "38;5;208"), ("Malam", d["malam"], ui.HIJAU),
            ("Istirahat", d["jeda"], ui.KUNING), ("Offline", d["offline"], ui.HIJAU)]
    for awal in (0, 2):
        kotak = []
        for judul, nilai, c in data[awal:awal + 2]:
            ring = ui.cincin(nilai, 100, f"{nilai}%", c)
            isi = [f"{r}  " + ui._isi(judul if i == 2 else "", 12) for i, r in enumerate(ring)]
            kotak.append(["╭" + "─" * 24 + "╮"] + [f"│{x}│" for x in isi]
                         + ["╰" + "─" * 24 + "╯"])
        for kiri, kanan in zip(*kotak):
            ui.b(f"{kiri}  {kanan}", "tengah")


def _tren(ui, tren):
    """Grafik garis 7 hari. Makin rendah makin baik."""
    tren = tren[-7:]
    if not tren:
        ui.kartu(["Belum ada data tren."])
        return
    kecil, rentang = min(tren), (max(tren) - min(tren)) or 1
    y = [round((max(tren) - v) / rentang * 4) for v in tren]
    kanvas = [[" "] * 49 for _ in range(5)]
    for i in range(len(tren) - 1):
        for s in range(1, 8):
            kanvas[round(y[i] + (y[i + 1] - y[i]) * s / 8)][i * 8 + s] = ui.w("·", ui.UNGU)
    for i, baris in enumerate(y):
        c = ui.HIJAU if i == len(tren) - 1 else ui.UNGU
        kanvas[baris][i * 8] = ui.w("●", c)
    ui.kartu([ui.w("Tren level", ui.TEBAL)] + ["".join(r) for r in kanvas]
             + [f"7 hari: {tren[0]} -> {tren[-1]} (terendah {kecil})"], ui.UNGU)


# ---------------------------------------------------------------- TAMPILAN
def _saran(nama):
    misi = ds.baca_misi(nama)
    for status in ("berjalan", "baru"):
        for m in misi:
            if m["status"] == status:
                return m
    return None


def _ringkasan(nama, saran):
    from anak import misi as ui  # diimpor di sini agar tidak saling impor
    d = ds.baca_level(nama)
    _, label, pesan = kategori_skor(d["skor"])

    _meteran(ui, max(0, min(100, d["skor"])))
    ui.b(ui.w(f"{d['skor']}/100", ui.TEBAL), "tengah")
    ui.b(ui.w(f"[ {label} ]", ui.KUNING), "tengah")
    ui.b("Seimbang" + " " * 30 + "Sangat Tinggi", "tengah")
    ui.b(pesan, "tengah")
    _faktor(ui, d)
    _tren(ui, d["tren"])

    pakai = ds.bonus_hari_ini(nama)
    sisa = ds.sisa_bonus(nama)
    ui.kartu([ui.w(f"Tambahan waktu layar hari ini: +{pakai} menit", ui.TEBAL),
              f"{ui.batang(pakai, ds.BONUS_MAKS, 38)}  {pakai}/{ds.BONUS_MAKS}m",
              f"Masih bisa tambah {sisa} menit lagi." if sisa
              else "Batas wajar hari ini sudah tercapai. Hebat!"], ui.HIJAU)

    nomor, judul, _, berikut = info_tingkat(d["xp"])
    ui.kartu([ui.w(f"Level {nomor} - {judul}", ui.TEBAL),
              f"{ui.batang(d['xp'], berikut or d['xp'] or 1, 34, ui.UNGU)}  "
              f"{d['xp']}/{berikut or d['xp']} XP"], ui.UNGU)
    if saran:
        ui.tombol(1, f"{saran['nama'][:34]} yuk!", ui.HIJAU)
    ui.b("  [2]  Lencana & pencapaian      [0]  Kembali")
    ui.b(ui.w("Indikator kebiasaan, bukan diagnosis.", ui.ABU), "tengah")


def _lencana(nama):
    from anak import misi as ui
    d = ds.baca_level(nama)
    stat = _statistik(nama)
    t.kepala("← Lencana & Pencapaian", nama, "Level")
    for kode, judul, syarat, kunci, n in LENCANA:
        punya = kode in d["lencana"]
        jumlah = min(stat.get(kunci, 0), n)
        ui.kartu([ui._isi(("★ " if punya else "  ") + judul, 22) + syarat,
                  f"  {ui.batang(n if punya else jumlah, n, 30)}  "
                  + ("Didapat" if punya else f"{jumlah}/{n}")],
                 ui.KUNING if punya else ui.ABU)
    t.penutup()
    t.tekan_enter()


def tampilkan(nama):
    while True:
        saran = _saran(nama)
        t.kepala("Level Layar", nama, "Level")
        _ringkasan(nama, saran)
        t.penutup()
        pilih = t.tanya("\nPilih: ")
        if pilih == "1" and saran:
            from anak import aktivitas
            aktivitas.jalankan_misi(nama, saran["id"])
        elif pilih == "2":
            _lencana(nama)
        elif pilih in ("0", ""):
            return
        else:
            t.pesan("Pilihan tidak valid!")
            t.tekan_enter()