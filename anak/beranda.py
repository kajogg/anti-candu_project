"""Beranda / Hari Ini untuk Mode Anak."""
from anak import datastore as ds
from anak import level
from umum import tampilan as t
from umum.hukuman import periksa_pelanggaran, info_hukuman


def _status_waktu(pakai, batas):
    sisa = max(0, batas - pakai)
    persen = round(pakai / batas * 100) if batas else (100 if pakai else 0)
    return sisa, min(100, persen)


def _bagian(judul):
    """Pemisah + judul bagian di dalam kotak."""
    t.pemisah()
    t.subjudul(t.warna(judul, t.WARNA_ORANYE, tebal=True))


def tampilkan(nama):
    """Tampilkan ringkasan hari ini tanpa mengambil alih menu utama."""
    ds.siapkan_anak(nama)
    batas = ds.batas_layar_harian(nama)
    pakai = ds.total_penggunaan(nama, ds.hari_ini().isoformat())
    periksa_pelanggaran(ds.cari_id_anak(nama), nama, batas)
    sisa, persen = _status_waktu(pakai, batas)
    daftar_misi = ds.baca_misi(nama)
    misi_aktif = [m for m in daftar_misi if m["status"] != "selesai"]
    misi_aktif.sort(key=lambda m: (m["status"] != "berjalan", m["id"]))
    data_level = ds.baca_level(nama) or {"xp": 0, "lencana": []}
    nomor, judul_level, xp_awal, xp_berikut = level.info_tingkat(data_level["xp"])
    target_xp = xp_berikut or max(data_level["xp"], 1)
    progres_xp = max(0, data_level["xp"] - xp_awal)
    rentang_xp = max(1, (xp_berikut - xp_awal) if xp_berikut else target_xp)

    t.kepala_halaman("Beranda / Hari Ini", nama)
    t.baris("  " + t.warna(f"Hai, {nama}!", t.WARNA_UNGU, tebal=True))
    t.baris("  Senang melihatmu kembali.")
    t.baris("  Yuk, jalani hari dengan seimbang!")

    _bagian("Sisa waktu layar hari ini")
    # batas 0 tetapi sudah ada pemakaian -> bar penuh
    t.baris(f"  {t.progress_bar(persen, 36)}  {persen}%")
    t.baris(f"  Terpakai : {pakai} menit")
    t.baris(f"  Batas    : {batas} menit")
    t.baris(f"  Sisa     : {sisa} menit" if sisa else "  Sisa     : batas harian tercapai")

    info_hukum = info_hukuman(ds.cari_id_anak(nama))
    if info_hukum:
        _bagian("Hukuman")
        for teks in info_hukum:
            t.baris("  " + t.warna(teks, t.WARNA_ORANYE))

    _bagian("Misi aktif")
    if misi_aktif:
        for nomor_misi, m in enumerate(misi_aktif[:2]):
            if nomor_misi:
                t.baris()
            status = "Berjalan" if m["status"] == "berjalan" else "Belum dimulai"
            t.baris("  " + t.warna(m["nama"][:46], t.WARNA_BIRU, tebal=True))
            t.baris(f"  Status: {status}")
            t.baris(f"  Progres: {m['progres']}/{m['target']} {m['satuan']}")
        if len(misi_aktif) > 2:
            t.baris_tengah(f"+ {len(misi_aktif) - 2} misi lainnya")
    else:
        t.baris("  " + t.warna("Semua misi sudah selesai. Hebat!", t.WARNA_HIJAU))

    _bagian("Pintasan aktivitas")
    t.baris("  [4] Misi       - lihat dan kerjakan misi")
    t.baris("  [5] Aktivitas  - catat kegiatan offline")
    t.baris("  [3] Notifikasi - lihat pesan untukmu")

    _bagian("Poin dan level")
    t.baris("  " + t.warna(f"Level {nomor} - {judul_level}", t.WARNA_UNGU, tebal=True))
    # XP dibuat hijau terus: mendekati level berikutnya bukan peringatan
    terisi = round(min(progres_xp, rentang_xp) / rentang_xp * 36)
    bar_xp = t.warna("█" * terisi, t.WARNA_HIJAU) + "░" * (36 - terisi)
    t.baris(f"  {bar_xp}  {progres_xp}/{rentang_xp} XP")
    t.baris(f"  Total poin: {data_level['xp']} XP")
    t.baris(f"  Lencana: {len(data_level.get('lencana', []))}")
    t.bawah()