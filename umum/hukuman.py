from datetime import datetime, timedelta

from umum.data_helper import baca_data, tambah_data, tanggal_hari_ini

POTONGAN_BATAS = 15        
POTONGAN_JAM_ATURAN = 20   
POTONGAN_MAKS = 45
BATAS_LANTAI = 30

JENIS_JAM_ATURAN = ["tidur", "tenang", "sekolah", "belajar", "ibadah"]
NAMA_HARI = ["sen", "sel", "rab", "kam", "jum", "sab", "min"]
AKHIR_HARI = 24 * 60


# ---------- Baca data hukuman ----------

def _besok():
    return (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")


def _baca_hukuman(id_anak):
    hasil = []
    for k in baca_data("hukuman.txt"):
        if k[0] != id_anak:
            continue
        try:
            potongan = int(k[4])
        except ValueError:
            continue
        hasil.append({
            "tanggal": k[1], "jenis": k[2], "alasan": k[3],
            "potongan": potongan, "berlaku": k[5],
        })
    return hasil


def potongan_hari_ini(id_anak):
    hari_ini = tanggal_hari_ini()
    total = sum(h["potongan"] for h in _baca_hukuman(id_anak) if h["berlaku"] == hari_ini)
    return min(total, POTONGAN_MAKS)


def kurangi_batas(id_anak, batas):
    potongan = potongan_hari_ini(id_anak)
    if potongan == 0:
        return batas
    return max(min(batas, BATAS_LANTAI), batas - potongan)


# ---------- Deteksi pelanggaran ----------

def _menit_dari_jam(teks):
    try:
        jam, menit = teks.split(":")
        return int(jam) * 60 + int(menit)
    except ValueError:
        return None


def _hari_berlaku(teks):
    t = teks.strip().lower()
    daftar = [x.strip() for x in t.split(",")]
    if not any(h in daftar for h in NAMA_HARI):
        return True
    return NAMA_HARI[datetime.now().weekday()] in daftar


def _irisan(awal1, akhir1, awal2, akhir2):
    return max(0, min(akhir1, akhir2) - max(awal1, awal2))


def _cari_pelanggaran_jam(id_anak, hari_ini):
    sesi = []
    for k in baca_data("penggunaan.txt"):
        if k[0] != id_anak or k[1] != hari_ini or len(k) < 5:
            continue
        mulai = _menit_dari_jam(k[4])
        try:
            durasi = int(k[3])
        except ValueError:
            continue
        if mulai is None or durasi <= 0:
            continue
        sesi.append((mulai, min(mulai + durasi, AKHIR_HARI)))

    if not sesi:
        return None

    for a in baca_data("aturan.txt"):
        if a[0] != id_anak or a[1].lower() not in JENIS_JAM_ATURAN or not _hari_berlaku(a[4]):
            continue
        awal, akhir = _menit_dari_jam(a[2]), _menit_dari_jam(a[3])
        if awal is None or akhir is None or awal == akhir:
            continue
        # Aturan yang melewati tengah malam (mis. 21:00-05:30) dipecah dua
        rentang = [(awal, akhir)] if awal < akhir else [(awal, AKHIR_HARI), (0, akhir)]
        for s_awal, s_akhir in sesi:
            for r_awal, r_akhir in rentang:
                if _irisan(s_awal, s_akhir, r_awal, r_akhir) > 0:
                    return a[1], f"{s_awal // 60:02d}:{s_awal % 60:02d}"
    return None


def _kabari(nama, potongan):
    try:
        from orangtua.notifikasi import tambah_notifikasi  # lazy: hindari circular import
        tambah_notifikasi("ortu", f"{nama} melanggar, batas besok -{potongan} mnt", "hukuman")
        tambah_notifikasi("anak", f"{nama}, kamu melanggar. Batas besok -{potongan} mnt", "hukuman")
    except Exception:
        pass


def periksa_pelanggaran(id_anak, nama, batas):
    if not id_anak:
        return []

    hari_ini = tanggal_hari_ini()
    sudah = {h["jenis"] for h in _baca_hukuman(id_anak) if h["tanggal"] == hari_ini}
    temuan = []  # (jenis, alasan, potongan)

    # 1) Melebihi batas harian
    total = 0
    for k in baca_data("penggunaan.txt"):
        if k[0] == id_anak and k[1] == hari_ini and k[3].isdigit():
            total += int(k[3])
    if batas > 0 and total > batas and "batas" not in sudah:
        temuan.append(("batas", f"Melebihi batas harian ({total}/{batas} mnt)", POTONGAN_BATAS))

    # 2) Memakai gadget saat jam aturan
    if "jam" not in sudah:
        ketemu = _cari_pelanggaran_jam(id_anak, hari_ini)
        if ketemu:
            temuan.append(("jam", f"Pakai gadget saat jam {ketemu[0]} ({ketemu[1]})", POTONGAN_JAM_ATURAN))

    baru = []
    for jenis, alasan, potongan in temuan:
        if tambah_data("hukuman.txt", [id_anak, hari_ini, jenis, alasan, potongan, _besok()]):
            baru.append({"jenis": jenis, "alasan": alasan, "potongan": potongan})
            _kabari(nama, potongan)
    return baru


# ---------- Teks untuk ditampilkan di Beranda ----------

def info_hukuman(id_anak):
    hari_ini = tanggal_hari_ini()
    semua = _baca_hukuman(id_anak)
    teks = []

    aktif = [h for h in semua if h["berlaku"] == hari_ini]
    if aktif:
        teks.append(f"Hukuman aktif: batas hari ini -{potongan_hari_ini(id_anak)} menit")
        for h in aktif:
            tgl = f"{h['tanggal'][8:10]}/{h['tanggal'][5:7]}"
            teks.append(f"  - {h['alasan']}, {tgl}")

    baru = [h for h in semua if h["tanggal"] == hari_ini]
    if baru:
        for h in baru:
            teks.append(f"Pelanggaran: {h['alasan']}")
        besok = min(sum(h["potongan"] for h in baru), POTONGAN_MAKS)
        teks.append(f"Hukuman: batas besok dikurangi {besok} menit")

    return teks