"""Menu Aktivitas: timer misi aktif, catat kegiatan lain, bonus layar, riwayat."""
import datetime
import time

from anak import datastore as ds
from anak import integrasi, level, misi
from anak import tampilan as t
from anak.misi import ABU, BIRU, HIJAU, KUNING, TEBAL, UNGU, _isi, b, batang, kartu, tombol, w

DURASI_MIN, DURASI_MAX, LANGKAH = 5, 180, 5
PILIHAN_CEPAT = (10, 15, 20, 30)
DETIK_PER_MENIT = 60  # untuk demo/presentasi ubah jadi 1


def _bar_bonus(nama, judul="Bonus layar hari ini"):
    pakai = ds.bonus_hari_ini(nama)
    kartu([w(judul, TEBAL),
           f"{batang(pakai, ds.BONUS_MAKS, 38, KUNING)}  {pakai}/{ds.BONUS_MAKS}m"], KUNING)


def tampil_menu(nama):
    while True:
        t.kepala("Aktivitas", nama, "Aktivitas")
        aktif = next((m for m in ds.baca_misi(nama) if m["status"] == "berjalan"), None)

        if aktif:
            penuh = aktif["progres"] >= aktif["target"]
            sisa = aktif["target"] - aktif["progres"]
            waktu = f"{sisa:02}:00" if aktif["satuan"] == "menit" else f"{sisa}x"
            ring = misi.cincin(aktif["progres"], aktif["target"], waktu)
            samping = [w("MISI AKTIF", UNGU), w(aktif["nama"][:34], TEBAL),
                       "Target tercapai!" if penuh else f"Sisa {sisa} {aktif['satuan']}", "", ""]
            kartu([f"{r}   {s}" for r, s in zip(ring, samping)], UNGU)
            tombol(1, "Kirim Bukti" if penuh else "Lanjutkan Misi", BIRU)
            b("  [2]  Detail misi")
        else:
            kartu(["Belum ada misi yang berjalan."], UNGU, "tengah")
            tombol(1, "Pilih Misi", BIRU)

        _bar_bonus(nama)
        b("  " + w("Kegiatan lain", TEBAL))
        tombol(3, "+ Catat Kegiatan", BIRU)

        hari = ds.baca_aktivitas(nama, ds.hari_ini().isoformat())
        isi = [w("Riwayat hari ini", TEBAL)]
        for a in hari[-5:]:
            bonus = w(f"+{a['bonus']}m", HIJAU) if a["bonus"] else w("-", ABU)
            isi.append(_isi(f"• {a['jenis']} · {a['durasi']}m", 42) + bonus)
        if not hari:
            isi.append(w("Belum ada kegiatan.", ABU))
        kartu(isi)
        b("  [4]  Riwayat 7 hari      [0]  Kembali")
        t.penutup()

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
        else:
            t.pesan("Pilihan tidak valid!")
            t.tekan_enter()


def jalankan_misi(nama, id_misi):
    """Dipanggil dari Misi/Aktivitas: timer langsung jalan. True bila misi terkirim."""
    m = misi._cari(nama, id_misi)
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


def _timer(nama, m):
    total = m["target"] * DETIK_PER_MENIT
    t.kepala("Timer Misi", nama, "Aktivitas")
    kartu([w(m["nama"], TEBAL), "Letakkan layarmu dan mulai kegiatannya.",
           "Tekan Ctrl+C untuk jeda."], BIRU, "tengah")
    t.penutup()
    print()
    try:
        for detik in range(m["progres"] * DETIK_PER_MENIT, total + 1):
            menit = detik // DETIK_PER_MENIT
            if menit > m["progres"]:  # simpan tiap menit penuh
                m["progres"] = menit
                ds.ubah_misi(m)
            mnt, dtk = divmod((total - detik) * 60 // DETIK_PER_MENIT, 60)
            print(f"\r  {batang(detik, total, 40)}  {mnt:02}:{dtk:02} ", end="", flush=True)
            if detik < total:
                time.sleep(1)
        print("\a\n\n  " + w("Waktu selesai! Yuk kirim bukti.", HIJAU))
    except KeyboardInterrupt:
        print(f"\n\n  Dijeda. Tersimpan {m['progres']}/{m['target']} menit.")
    t.tekan_enter("Tekan Enter untuk lanjut...")


def _grid_jenis(terpilih):
    daftar = list(enumerate(ds.JENIS, 1))
    for awal in range(0, len(daftar), 3):
        atas, tengah, bawah = [], [], []
        for no, jenis in daftar[awal:awal + 3]:
            c = HIJAU if jenis == terpilih else ABU
            tanda = "√ " if jenis == terpilih else ""
            atas.append(w("╭" + "─" * 16 + "╮", c))
            tengah.append(w("│", c) + _isi(f"{tanda}[{no}] {jenis}"[:16], 16, "tengah") + w("│", c))
            bawah.append(w("╰" + "─" * 16 + "╯", c))
        for bagian in (atas, tengah, bawah):
            b(" ".join(bagian), "tengah")


def catat(nama):
    """Satu layar: pilih jenis, atur durasi, lihat bonus, simpan."""
    jenis, durasi, catatan = ds.JENIS[0], 20, ""
    while True:
        bonus = ds.hitung_bonus(nama, jenis, durasi)
        t.kepala("← Catat Aktivitas", nama, "Aktivitas")
        b("  " + w("Apa yang kamu lakukan?", TEBAL))
        _grid_jenis(jenis)
        b("  " + w("Berapa lama?", TEBAL))
        ring = misi.cincin(min(durasi, 60), 60, str(durasi))
        ring[3] = ring[3][:]
        for i, r in enumerate(ring):
            kiri = w("( - )", BIRU) if i == 2 else "     "
            kanan = w("( + )", BIRU) if i == 2 else "     "
            b(f"{kiri}    {r}    {kanan}", "tengah")
        b("menit", "tengah")
        b("  ".join(w(f"[{p}]", BIRU if p == durasi else ABU) for p in PILIHAN_CEPAT), "tengah")
        _bar_bonus(nama, f"Bonus kegiatan ini: +{bonus} menit")
        b("  Catatan: " + (catatan[:42] or "-"))
        tombol("s", "Simpan Aktivitas", KUNING)
        b(f"  1-{len(ds.JENIS)} jenis · +/- atau 10-180 durasi · c catatan · 0 batal")
        t.penutup()

        jawab = t.tanya("\nPilih: ").lower()
        if jawab == "0":
            return
        if jawab == "s":
            if _simpan(nama, jenis, durasi, bonus, catatan):
                return
        elif jawab == "c":
            catatan = ds.bersihkan(t.tanya("Catatan: "))
        elif jawab == "+":
            durasi = min(DURASI_MAX, durasi + LANGKAH)
        elif jawab == "-":
            durasi = max(DURASI_MIN, durasi - LANGKAH)
        elif jawab.isdigit() and 1 <= int(jawab) <= len(ds.JENIS):
            jenis = ds.JENIS[int(jawab) - 1]
        elif jawab.isdigit() and 10 <= int(jawab) <= DURASI_MAX:
            durasi = int(jawab)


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

    print("\n" + w(f"√ Tersimpan! {jenis} {durasi} menit, bonus +{bonus} menit.", HIJAU))
    for nm in lencana:
        print(f"  * Lencana baru: {nm}")
    t.tekan_enter()
    return True


def riwayat(nama):
    t.kepala("Riwayat 7 Hari", nama, "Aktivitas")
    semua = ds.baca_aktivitas(nama)
    for i in range(6, -1, -1):
        tgl = (ds.hari_ini() - datetime.timedelta(days=i)).isoformat()
        total = sum(a["durasi"] for a in semua if a["tanggal"] == tgl)
        hari = {0: "Hari ini", 1: "Kemarin"}.get(i, tgl[5:])
        b(f"    {hari:<9} {batang(total, 60, 30)} {total:>3} mnt")
    t.penutup()
    t.tekan_enter()