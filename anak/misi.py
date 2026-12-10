"""Menu Misi: daftar, detail, timer aktivitas, bukti teks, layar 'Misi selesai!'."""
import datetime
import os
import re

from anak import datastore as ds
from anak import integrasi, level
from anak import tampilan as t

TARGET_MINGGUAN = 5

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

# ---------- Warna & bingkai ----------
if os.name == "nt":
    os.system("")  # mengaktifkan warna ANSI di terminal Windows

UNGU, BIRU, HIJAU, KUNING, ABU, TEBAL = "95", "94", "92", "93", "90", "1"
ANSI = re.compile(r"\033\[[0-9;]*m")


def w(teks, kode):
    return f"\033[{kode}m{teks}\033[0m" if t.INTERAKTIF else str(teks)


def _isi(teks, lebar, rata="kiri"):
    """Rata kiri/tengah dengan mengabaikan kode warna saat menghitung panjang."""
    sisa = max(lebar - len(ANSI.sub("", teks)), 0)
    kiri = sisa // 2 if rata == "tengah" else 0
    return " " * kiri + teks + " " * (sisa - kiri)


def b(teks="", rata="kiri"):
    print("║" + _isi(teks, t.LEBAR, rata) + "║")


def lr(kiri, kanan):
    jarak = t.LEBAR - len(ANSI.sub("", kiri)) - len(ANSI.sub("", kanan)) - 2
    b(kiri + " " * max(jarak, 1) + kanan)


def kartu(isi, warna=ABU, rata="kiri"):
    """Kartu bersudut bulat di dalam bingkai utama."""
    dalam = t.LEBAR - 6
    b("  " + w("╭" + "─" * (dalam + 2) + "╮", warna))
    for teks in isi:
        b("  " + w("│", warna) + " " + _isi(teks, dalam, rata) + " " + w("│", warna))
    b("  " + w("╰" + "─" * (dalam + 2) + "╯", warna))


def kotak_ganda(daftar):
    """1 atau 2 kotak hadiah berdampingan. daftar = [(angka, label, warna)]."""
    lebar = 22
    def susun(bagian):
        b("  ".join(bagian), "tengah")
    susun([w("╭" + "─" * lebar + "╮", c) for _, _, c in daftar])
    susun([w("│", c) + _isi(w(a, TEBAL), lebar, "tengah") + w("│", c) for a, _, c in daftar])
    susun([w("│", c) + _isi(lab, lebar, "tengah") + w("│", c) for _, lab, c in daftar])
    susun([w("╰" + "─" * lebar + "╯", c) for _, _, c in daftar])


def tombol(nomor, teks, warna, aktif=True):
    c = warna if aktif else ABU
    label = f"[{nomor}]  {teks}" + ("" if aktif else "  (terkunci)")
    b("  " + w("▐" + label.center(t.LEBAR - 6) + "▌", c))


def batang(nilai, maks, panjang, warna=HIJAU):
    return w(t.bar(nilai, maks, panjang), warna)


def cincin(nilai, maks, teks=None, warna=UNGU):
    """Grafik lingkaran: terisi searah jarum jam."""
    titik = [(0, 4), (0, 5), (0, 6), (0, 7), (1, 8), (2, 9), (3, 8), (4, 7), (4, 6),
             (4, 5), (4, 4), (4, 3), (4, 2), (3, 1), (2, 0), (1, 1), (0, 2), (0, 3)]
    isi = round(nilai / maks * len(titik)) if maks else 0
    kanvas = [[" "] * 10 for _ in range(5)]
    for i, (y, x) in enumerate(titik):
        kanvas[y][x] = w("█", warna) if i < isi else w("░", ABU)
    kanvas[2][2:8] = list((teks or f"{nilai}/{maks}").center(6))
    return ["".join(r) for r in kanvas]


# ---------- Data ----------
def _info(m):
    return KATEGORI.get(m["kategori"], KATEGORI["Lainnya"])


def _cari(nama, id_misi):
    return next((x for x in ds.baca_misi(nama) if x["id"] == id_misi), None)


def _hadiah(m):
    teks = f"+{m['xp']} XP"
    if m["bonus"]:
        teks += f" · +{m['bonus']}m bonus"
    return teks


def _kapan(tanggal):
    try:
        selisih = (ds.hari_ini() - datetime.date.fromisoformat(tanggal)).days
    except ValueError:
        return tanggal
    return {0: "hari ini", 1: "kemarin"}.get(selisih, f"{selisih} hari lalu")


def _selesai_minggu_ini(misi):
    batas = (ds.hari_ini() - datetime.timedelta(days=6)).isoformat()
    return sum(1 for m in misi if m["status"] == "selesai" and m["tanggal"] >= batas)


# ---------- Layar daftar ----------
def tampil_daftar(nama):
    while True:
        pesan_ortu = integrasi.pesan_untuk_anak(nama)
        misi = ds.baca_misi(nama)
        aktif = sorted((m for m in misi if m["status"] != "selesai"),
                       key=lambda m: m["status"] != "berjalan")
        selesai = sorted((m for m in misi if m["status"] == "selesai"),
                         key=lambda m: m["tanggal"], reverse=True)[:3]

        t.kepala("Misi", nama, "Misi")
        for p in pesan_ortu:
            b("  " + w(f"(!) Dari orang tua: {p}"[:54], KUNING))

        minggu = min(_selesai_minggu_ini(misi), TARGET_MINGGUAN)
        samping = ["", w("Misi minggu ini", TEBAL), "Selesaikan misi, kurangi layar,",
                   "naik level!", ""]
        kartu([f"{c}   {s}" for c, s in zip(cincin(minggu, TARGET_MINGGUAN), samping)], UNGU)

        b("  " + w("Misi untukmu", TEBAL))
        if not aktif:
            b("  Semua misi selesai. Hebat sekali!")
        for no, m in enumerate(aktif, 1):
            ikon, label = _info(m)[:2]
            jalan = m["status"] == "berjalan"
            status = w("● Berjalan", KUNING) if jalan else w("● Baru", UNGU)
            judul = w(f"[{no}] {ikon} {m['nama'][:28]}", TEBAL)
            isi = [_isi(judul, 40) + status,
                   f"      {label}",
                   "      " + w(_hadiah(m), KUNING)]
            if jalan:
                isi.append(f"      {batang(m['progres'], m['target'], 30)} "
                           f"{m['progres']}/{m['target']}")
            kartu(isi, BIRU if jalan else ABU)

        for no, m in enumerate(selesai, len(aktif) + 1):
            kartu([_isi(f"[{no}] √ {m['nama'][:28]}", 40) + w("Selesai", HIJAU),
                   w(f"      Selesai {_kapan(m['tanggal'])} · +{m['xp']} XP", ABU)])
        t.penutup()

        pilihan = aktif + selesai
        if not pilihan:
            t.tekan_enter()
            return
        jawab = t.tanya(f"\nPilih misi (1-{len(pilihan)}, 0 = kembali): ")
        if jawab in ("0", ""):
            return
        if jawab.isdigit() and 1 <= int(jawab) <= len(pilihan):
            detail(nama, pilihan[int(jawab) - 1]["id"])
        else:
            t.pesan("Pilihan tidak valid!")
            t.tekan_enter()


# ---------- Layar detail ----------
def detail(nama, id_misi):
    while True:
        m = _cari(nama, id_misi)
        if m is None:
            return
        ikon, _, ajakan, petunjuk = _info(m)
        beres = m["status"] == "selesai"
        penuh = m["progres"] >= m["target"]

        t.kepala("← Misi", nama, "Misi")
        kartu([w(ikon, BIRU), w(m["nama"], TEBAL), ajakan, "",
               batang(m["progres"], m["target"], 44),
               f"{m['progres']} dari {m['target']} {m['satuan']}"], BIRU, "tengah")
        hadiah = [(f"+{m['xp']}", "XP", KUNING)]
        if m["bonus"]:
            hadiah.append((f"+{m['bonus']} Menit", "Bonus Layar", HIJAU))
        kotak_ganda(hadiah)

        if beres:
            kartu([w("√ Misi sudah selesai " + _kapan(m["tanggal"]), HIJAU),
                   "Bukti: " + m["bukti"][:43]], HIJAU)
        else:
            kartu([w("Petunjuk misi", TEBAL)]
                  + [f"{i}. {p}" for i, p in enumerate(petunjuk, 1)])
            tombol(1, "Mulai Aktivitas", KUNING, not penuh)
            tombol(2, "Selesai", HIJAU, penuh)
        b("  [0]  Kembali")
        t.penutup()

        pilih = t.tanya("\nPilih: ")
        if pilih in ("0", ""):
            return
        if not beres and pilih == "1" and not penuh:
            if _mulai_aktivitas(nama, m):
                return
        elif not beres and pilih == "2" and penuh:
            if _kirim_bukti(nama, m):
                return
        else:
            t.pesan("Selesaikan targetnya dulu, ya!" if pilih == "2" and not beres
                    else "Pilihan tidak tersedia.")
            t.tekan_enter("Tekan Enter untuk lanjut...")


# ---------- Sambungan ke menu Aktivitas ----------
def _mulai_aktivitas(nama, m):
    from anak import aktivitas  # diimpor di sini agar tidak saling impor
    return aktivitas.jalankan_misi(nama, m["id"])


# ---------- Bukti ----------
def _kirim_bukti(nama, m):
    """Layar Bukti Misi (teks). True bila terkirim."""
    bukti = ""
    while True:
        t.kepala("Bukti Misi", nama, "Misi")
        kartu([w("MISI", UNGU),
               _isi(w(m["nama"][:36], TEBAL), 40) + w(f"+{m['xp']} XP", KUNING)], UNGU)
        kartu(["", bukti[:50] or w("Belum ada catatan", ABU), bukti[50:100], ""],
              BIRU, "tengah")
        kartu(["√ Setelah terkirim, misi selesai otomatis",
               "  dan orang tua bisa membaca catatanmu."], HIJAU)
        tombol(1, "Ubah catatan" if bukti else "Tulis catatan", BIRU)
        tombol(2, "Kirim Bukti", KUNING, bool(bukti))
        b("  [0]  Batal")
        t.penutup()

        pilih = t.tanya("\nPilih: ")
        if pilih in ("0", ""):
            return False
        if pilih == "1":
            teks = t.tanya("Ceritakan singkat (0 = batal): ")
            if teks not in ("0", ""):
                bukti = ds.bersihkan(teks)
        elif pilih == "2" and bukti:
            break

    m["status"] = "selesai"
    m["tanggal"] = ds.hari_ini().isoformat()
    m["bukti"] = bukti
    ds.ubah_misi(m)

    hasil_xp = level.tambah_xp(nama, m["xp"])
    bonus = 0
    if m["satuan"] == "menit":  # semua misi berdurasi ikut tercatat
        bonus = min(m["bonus"], ds.sisa_bonus(nama))
        jenis = m["kategori"] if m["kategori"] in ds.JENIS else "Lainnya"
        ds.tambah_aktivitas(nama, jenis, m["progres"], bonus, f"Misi: {m['nama']}")
    level.perbarui_setelah_aktivitas(nama)
    lencana = level.cek_lencana(nama)
    integrasi.kabari_ortu(f"{nama} menyelesaikan misi: {m['nama']} (bukti: {bukti})", "misi")
    layar_selesai(m, hasil_xp, bonus, lencana, nama)
    return True


# ---------- Misi selesai ----------
def layar_selesai(m, hasil_xp, bonus, lencana_baru, nama):
    t.clear_terminal()
    t.konfeti(4)
    t.garis_atas()
    for seni in ["  *  .  o ", "   \\ | /  ", "    /\\  . ", "   /::\\   ", "  /::'    ", " /'       "]:
        b(w(seni, KUNING), "tengah")
    b()
    b(w("Misi selesai!", TEBAL), "tengah")
    b(m["nama"], "tengah")
    b()
    hadiah = [(f"+{m['xp']}", "XP", KUNING)]
    if m["bonus"]:
        hadiah.append((f"+{bonus}m", "bonus layar", HIJAU))
    kotak_ganda(hadiah)
    b(w("Bonus layar mengikuti batas bonus offline", ABU), "tengah")
    b(w(f"(maks. {ds.BONUS_MAKS} menit/hari).", ABU), "tengah")
    b()
    tombol(1, "Lihat Level Saya", BIRU)
    tombol(2, "Ambil misi lain", KUNING)
    t.penutup()

    if t.tanya("\nPilih: ") == "1":
        level.tampilkan(nama)