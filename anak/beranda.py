"""Beranda / Hari Ini untuk Mode Anak (bagian Liandra)."""
from anak import datastore as ds
from anak import level
from anak import misi as ui
from anak import tampilan as t


def _status_waktu(pakai, batas):
    sisa = max(0, batas - pakai)
    persen = round(pakai / batas * 100) if batas else (100 if pakai else 0)
    return sisa, min(100, persen)


def tampilkan(nama):
    """Tampilkan ringkasan hari ini tanpa mengambil alih menu utama."""
    ds.siapkan_anak(nama)
    batas = ds.batas_layar_harian(nama)
    pakai = ds.total_penggunaan(nama, ds.hari_ini().isoformat())
    sisa, persen = _status_waktu(pakai, batas)
    daftar_misi = ds.baca_misi(nama)
    misi_aktif = [m for m in daftar_misi if m["status"] != "selesai"]
    misi_aktif.sort(key=lambda m: (m["status"] != "berjalan", m["id"]))
    data_level = ds.baca_level(nama) or {"xp": 0, "lencana": []}
    nomor, judul_level, xp_awal, xp_berikut = level.info_tingkat(data_level["xp"])
    target_xp = xp_berikut or max(data_level["xp"], 1)
    progres_xp = max(0, data_level["xp"] - xp_awal)
    rentang_xp = max(1, (xp_berikut - xp_awal) if xp_berikut else target_xp)

    t.kepala("Beranda / Hari Ini", nama)
    ui.kartu([
        ui.w(f"Hai, {nama}!", ui.TEBAL),
        "Senang melihatmu kembali.",
        "Yuk, jalani hari dengan seimbang!",
    ], ui.UNGU)

    t.subjudul("Sisa waktu layar hari ini")
    ui.kartu([
        f"{t.bar(pakai, batas, 36)}  {persen}%",
        f"Terpakai : {pakai} menit",
        f"Batas    : {batas} menit",
        f"Sisa     : {sisa} menit" if sisa else "Sisa     : batas harian tercapai",
    ], ui.HIJAU)

    t.subjudul("Misi aktif")
    if misi_aktif:
        for m in misi_aktif[:2]:
            status = "Berjalan" if m["status"] == "berjalan" else "Belum dimulai"
            ui.kartu([
                ui.w(m["nama"][:46], ui.TEBAL),
                f"Status: {status}",
                f"Progres: {m['progres']}/{m['target']} {m['satuan']}",
            ], ui.BIRU)
        if len(misi_aktif) > 2:
            ui.b(f"  + {len(misi_aktif) - 2} misi lainnya", "tengah")
    else:
        ui.kartu(["Semua misi sudah selesai. Hebat!"], ui.HIJAU)

    t.subjudul("Pintasan aktivitas")
    ui.kartu([
        "[4] Misi       - lihat dan kerjakan misi",
        "[5] Aktivitas  - catat kegiatan offline",
        "[3] Notifikasi - lihat pesan untukmu",
    ], ui.KUNING)

    t.subjudul("Poin dan level")
    ui.kartu([
        ui.w(f"Level {nomor} - {judul_level}", ui.TEBAL),
        f"{t.bar(progres_xp, rentang_xp, 36)}  {progres_xp}/{rentang_xp} XP",
        f"Total poin: {data_level['xp']} XP",
        f"Lencana: {len(data_level.get('lencana', []))}",
    ], ui.UNGU)
    t.penutup()
