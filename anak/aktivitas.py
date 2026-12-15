import datetime
import msvcrt
import time

from anak import datastore as ds
from anak import integrasi, level, misi
from umum import tampilan as t

DURASI_MIN, DURASI_MAX, LANGKAH = 5, 180, 5
PILIHAN_CEPAT = (10, 15, 20, 30)
DETIK_PER_MENIT = 60  # untuk demo/presentasi ubah jadi 1
LEBAR_SEL = 16
TOMBOL_JEDA = (b"j", b"J", b" ", b"\r")


def _bar_bonus(nama, judul="Bonus layar hari ini"):
    pakai = ds.bonus_hari_ini(nama)
    t.pemisah()
    t.baris("  " + t.warna(judul, t.WARNA_ORANYE, tebal=True))
    t.baris(f"  {t.bar(pakai, ds.BONUS_MAKS, 38)}  {pakai}/{ds.BONUS_MAKS}m")
    t.pemisah()


def _tombol(kunci, label, kode_warna=t.WARNA_BIRU):
    t.baris("  " + t.warna(f"[{kunci}]  {label}", kode_warna, tebal=True))


def _validasi(judul, petunjuk):
    """Tampilkan pesan validasi dua baris, lalu tunggu Enter."""
    t.pesan(judul)
    print("  " + petunjuk)
    t.jeda()


def tampil_menu(nama):
    while True:
        t.kepala_halaman("Aktivitas", nama, "Aktivitas")
        aktif = next((m for m in ds.baca_misi(nama) if m["status"] == "berjalan"), None)

        if aktif:
            penuh = aktif["progres"] >= aktif["target"]
            sisa = aktif["target"] - aktif["progres"]
            keterangan = "Target tercapai!" if penuh else f"Sisa {sisa} {aktif['satuan']}"
            t.baris("  " + t.warna("MISI AKTIF", t.WARNA_UNGU, tebal=True))
            t.baris("  " + t.warna(aktif["nama"], t.GAYA_TEBAL))
            t.baris("  " + t.bar_persen(aktif["progres"], aktif["target"], 30))
            t.baris("  " + keterangan)
            t.baris()
            _tombol(1, "Kirim Bukti" if penuh else "Lanjutkan Misi")
            t.baris("  [2]  Detail misi")
        else:
            t.baris_tengah("Belum ada misi yang berjalan.")
            t.baris()
            _tombol(1, "Pilih Misi")

        _bar_bonus(nama)
        t.baris("  " + t.warna("Kegiatan lain", t.GAYA_TEBAL))
        _tombol(3, "+ Catat Kegiatan")
        t.pemisah()

        hari = ds.baca_aktivitas(nama, ds.hari_ini().isoformat())
        t.baris("  " + t.warna("Riwayat hari ini", t.GAYA_TEBAL))
        for a in hari[-5:]:
            bonus = t.warna(f"+{a['bonus']}m", t.WARNA_HIJAU) if a["bonus"] else "-"
            t.baris_kiri_kanan(f"  • {a['jenis']} · {a['durasi']}m", bonus)
        if not hari:
            t.baris("  Belum ada kegiatan.")
        t.pemisah()
        t.baris("  [4]  Riwayat 7 hari")
        t.baris("  [5]  Cari kegiatan       [0]  Kembali")
        t.bawah()

        pilih = t.tanya("\nPilih: ")
        if pilih in ("0", ""):
            return
        if pilih == "1" and aktif:
            jalankan_misi(nama, aktif["id"])
        elif pilih == "1":
            misi.tampil_daftar(nama)
        elif pilih == "2" and aktif:
            misi.detail(nama, aktif["id"])
        elif pilih == "3":
            catat(nama)
        elif pilih == "4":
            riwayat(nama)
        elif pilih == "5":
            cari_aktivitas(nama)
        else:
            t.pesan("Pilihan tidak valid!")
            t.jeda()


def jalankan_misi(nama, id_misi):
    """Dipanggil dari Misi/Aktivitas: timer langsung jalan. True bila misi terkirim."""
    m = misi._cari_misi(nama, id_misi)
    if m is None or m["status"] == "selesai":
        return False
    m["status"] = "berjalan"
    ds.ubah_misi(m)

    if m["progres"] < m["target"]:
        if m["satuan"] == "menit":
            _timer(nama, m)
        else:
            jawab = t.tanya(f"\nTambah berapa {m['satuan']}? (0 = batal): ")
            if jawab.isdigit():
                m["progres"] = min(m["target"], m["progres"] + int(jawab))
                ds.ubah_misi(m)

    if m["progres"] >= m["target"]:
        return misi._kirim_bukti(nama, m)
    return False


def _tunggu_satu_detik():
    """
    Tunggu 1 detik sambil memantau keyboard.
    True jika pengguna menekan tombol jeda (J / Spasi / Enter).
    """
    akhir = time.time() + 1
    while time.time() < akhir:
        if msvcrt.kbhit():
            tombol = msvcrt.getch()
            if tombol in (b"\x00", b"\xe0"):  # tombol khusus (panah, F1, dst): buang byte keduanya
                msvcrt.getch()
            elif tombol in TOMBOL_JEDA:
                return True
        time.sleep(0.05)
    return False


def _timer(nama, m):
    total = m["target"] * DETIK_PER_MENIT
    t.kepala_halaman("Timer Misi", nama, "Aktivitas")
    t.baris_tengah(t.warna(m["nama"], t.GAYA_TEBAL))
    t.baris_tengah("Letakkan layarmu dan mulai kegiatannya.")
    t.baris_tengah("Tekan J (atau Spasi/Enter) untuk jeda.")
    t.bawah()
    print()

    dijeda = False
    try:
        for detik in range(m["progres"] * DETIK_PER_MENIT, total + 1):
            menit = detik // DETIK_PER_MENIT
            if menit > m["progres"]:  # simpan tiap menit penuh
                m["progres"] = menit
                ds.ubah_misi(m)
            mnt, dtk = divmod((total - detik) * 60 // DETIK_PER_MENIT, 60)
            print(f"\r  {t.bar(detik, total, 40)}  {mnt:02}:{dtk:02} ", end="", flush=True)
            if detik < total and _tunggu_satu_detik():
                dijeda = True
                break
        if not dijeda:
            print("\a\n\n  " + t.warna("Waktu selesai! Yuk kirim bukti.", t.WARNA_HIJAU))
    except KeyboardInterrupt:  # cadangan, kalau Ctrl+C belum terkunci
        dijeda = True

    if dijeda:
        print(f"\n\n  Dijeda. Tersimpan {m['progres']}/{m['target']} menit.")
    t.jeda("Tekan Enter untuk lanjut...")


def _grid_jenis(terpilih):
    daftar = list(enumerate(ds.JENIS, 1))
    for awal in range(0, len(daftar), 3):
        atas, tengah, bawah = [], [], []
        for no, jenis in daftar[awal:awal + 3]:
            c = t.WARNA_HIJAU if jenis == terpilih else t.WARNA_UNGU
            tanda = "√ " if jenis == terpilih else ""
            isi = f"{tanda}[{no}] {jenis}"[:LEBAR_SEL].center(LEBAR_SEL)
            atas.append(t.warna("╭" + "─" * LEBAR_SEL + "╮", c))
            tengah.append(t.warna("│", c) + isi + t.warna("│", c))
            bawah.append(t.warna("╰" + "─" * LEBAR_SEL + "╯", c))
        for bagian in (atas, tengah, bawah):
            t.baris_tengah(" ".join(bagian))


def catat(nama):
    """Satu layar: pilih jenis, atur durasi, lihat bonus, simpan."""
    jenis, durasi, catatan = None, 20, ""  # kategori wajib dipilih pengguna
    while True:
        bonus = ds.hitung_bonus(nama, jenis, durasi) if jenis else 0
        t.kepala_halaman("← Catat Aktivitas", nama, "Aktivitas")
        t.baris("  " + t.warna("Apa yang kamu lakukan?", t.GAYA_TEBAL))
        _grid_jenis(jenis)
        t.baris()
        t.baris("  " + t.warna("Berapa lama?", t.GAYA_TEBAL))
        kurang = t.warna("( - )", t.WARNA_BIRU)
        tambah = t.warna("( + )", t.WARNA_BIRU)
        t.baris_tengah(f"{kurang}    {durasi} menit    {tambah}")
        t.baris_tengah("  ".join(
            t.warna(f"[{p}]", t.WARNA_ORANYE, tebal=True) if p == durasi else f"[{p}]"
            for p in PILIHAN_CEPAT
        ))
        _bar_bonus(nama, f"Bonus kegiatan ini: +{bonus} menit")
        t.baris("  Catatan: " + (catatan[:42] or "-"))
        t.baris()
        _tombol("s", "Simpan Aktivitas", t.WARNA_ORANYE)
        t.baris(f"  1-{len(ds.JENIS)} jenis · +/- atau d durasi · c catatan · 0 batal")
        t.bawah()

        jawab = t.tanya("\nPilih: ").lower()
        if jawab == "0":  # batal, kembali ke menu Aktivitas
            return
        if jawab == "s":
            if jenis is None:
                _validasi("Aktivitas gagal disimpan: kategori wajib dipilih!",
                          f"Ketik angka 1-{len(ds.JENIS)} untuk memilih kategori.")
            elif _simpan(nama, jenis, durasi, bonus, catatan):
                return
        elif jawab == "c":
            catatan = ds.bersihkan(t.tanya("Catatan: "))
        elif jawab == "d":
            isi = t.tanya(f"Durasi ({DURASI_MIN}-{DURASI_MAX} menit): ")
            if isi.isdigit() and DURASI_MIN <= int(isi) <= DURASI_MAX:
                durasi = int(isi)
            else:
                _validasi("Durasi tidak valid!",
                          f"Isi angka {DURASI_MIN}-{DURASI_MAX} menit.")
        elif jawab == "+":
            if durasi >= DURASI_MAX:
                _validasi(f"Durasi sudah maksimal ({DURASI_MAX} menit)!",
                          "Durasi tidak bisa ditambah lagi.")
            else:
                durasi = min(DURASI_MAX, durasi + LANGKAH)
        elif jawab == "-":
            if durasi <= DURASI_MIN:
                _validasi(f"Durasi minimal {DURASI_MIN} menit!",
                          "Durasi tidak bisa dikurangi lagi.")
            else:
                durasi = max(DURASI_MIN, durasi - LANGKAH)
        elif jawab.isdigit() and 1 <= int(jawab) <= len(ds.JENIS):
            jenis = ds.JENIS[int(jawab) - 1]
        elif jawab.isdigit() and 10 <= int(jawab) <= DURASI_MAX:
            durasi = int(jawab)  # jalan pintas: ketik 10-180 langsung
        else:  # Enter kosong atau perintah yang tidak dikenal
            _validasi("Perintah tidak valid!",
                      f"Pilih: 1-{len(ds.JENIS)} (kategori), s (simpan), d (durasi), "
                      "+/-, c (catatan), 0 (batal).")


def _simpan(nama, jenis, durasi, bonus, catatan):
    # Cegah satu kegiatan dihitung dua kali (manual + misi)
    sama = next((m for m in ds.baca_misi(nama)
                 if m["status"] != "selesai" and m["kategori"] == jenis), None)
    if sama:
        print(f"\nAda misi '{sama['nama']}' yang belum selesai.")
        print("Kalau ini kegiatan misi, jalankan lewat misinya agar tidak dobel.")
        if t.tanya("Tetap simpan sebagai kegiatan lain? (y/t): ").lower() != "y":
            return False

    ds.tambah_aktivitas(nama, jenis, durasi, bonus, catatan or "-")
    level.perbarui_setelah_aktivitas(nama)
    lencana = level.cek_lencana(nama)
    pesan = f"{nama} mencatat {ds.LABEL_JENIS[jenis].lower()} {durasi} menit"
    if bonus:
        pesan += f" (+{bonus} menit bonus)"
    integrasi.kabari_ortu(pesan, "aktivitas")

    print("\n" + t.warna(f"√ Tersimpan! {jenis} {durasi} menit, bonus +{bonus} menit.",
                         t.WARNA_HIJAU))
    for nm in lencana:
        print(f"  * Lencana baru: {nm}")
    t.jeda()
    return True


def riwayat(nama):
    t.kepala_halaman("Riwayat 7 Hari", nama, "Aktivitas")
    semua = ds.baca_aktivitas(nama)
    for i in range(6, -1, -1):
        tgl = (ds.hari_ini() - datetime.timedelta(days=i)).isoformat()
        total = sum(a["durasi"] for a in semua if a["tanggal"] == tgl)
        hari = {0: "Hari ini", 1: "Kemarin"}.get(i, tgl[5:])
        t.baris(f"  {hari:<9} {t.bar(total, 60, 30)} {total:>3} mnt")
    t.bawah()
    t.jeda()

def cari_aktivitas(nama):
    """Mencari kegiatan berdasarkan jenis atau isi catatan."""
    semua = ds.baca_aktivitas(nama)

    t.kepala_halaman("Cari Kegiatan", nama, "Aktivitas")
    kata_kunci = t.tanya("Masukkan kegiatan yang dicari: ").strip().lower()

    if not kata_kunci:
        t.pesan("Kata kunci tidak boleh kosong!")
        t.jeda()
        return

    hasil = []

    # Linear Search: periksa setiap data aktivitas satu per satu.
    for a in semua:
        jenis = a["jenis"].lower()
        catatan = a["catatan"].lower()
        label = ds.LABEL_JENIS.get(a["jenis"], a["jenis"]).lower()

        if (kata_kunci in jenis
                or kata_kunci in catatan
                or kata_kunci in label):
            hasil.append(a)

    t.kepala_halaman("Hasil Pencarian", nama, "Aktivitas")

    if not hasil:
        t.baris("  Kegiatan tidak ditemukan.")
    else:
        t.baris(f"  Ditemukan {len(hasil)} kegiatan:")
        t.pemisah()

        for i, a in enumerate(hasil, 1):
            label = ds.LABEL_JENIS.get(a["jenis"], a["jenis"])

            t.baris(f"  {i}. {label}")
            t.baris(f"     Tanggal : {a['tanggal']}")
            t.baris(f"     Durasi  : {a['durasi']} menit")
            t.baris(f"     Catatan : {a['catatan']}")
            t.pemisah()

    t.jeda("Tekan Enter untuk kembali...") 