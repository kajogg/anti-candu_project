"""
Aktivitas offline anak (jendela 24 jam terakhir) untuk Beranda orang tua.

Membaca data/aktivitas.txt dengan format:
    tanggal|anak|jenis|durasi_menit|bonus_menit|catatan

- tanggal      : HARI_INI | H-1 | H-2 | ... | YYYY-MM-DD | YYYY-MM-DD HH:MM
- anak         : nama anak (dicocokkan ke anak.txt, tidak peka huruf besar/kecil)
- jenis        : Baca, Olahraga, Belajar, dst.
- durasi_menit : lama aktivitas offline (menit)
- bonus_menit  : bonus waktu layar yang didapat dari aktivitas (menit)
- catatan      : bebas, boleh "-"

Baris kosong, baris berawalan '#', dan baris rusak diabaikan.
"""
import re
from datetime import datetime, timedelta

from umum.data_helper import baca_data
from umum.tampilan import format_durasi
from orangtua.menu_anak import ambil_anak

# Lamanya jendela waktu (jam).
JAM_JENDELA = 24

# Target aktivitas offline per anak dalam jendela tsb (menit).
# Dipakai sebagai 100% pada progress bar. Ubah sesuai kebutuhan.
TARGET_OFFLINE_MENIT = 120

# Jika tanggal tanpa jam, baris dianggap terjadi pada jam ini.
JAM_DEFAULT = "12:00"

_POLA_TANGGAL = re.compile(r"\d{4}-\d{2}-\d{2}(?:[ T]\d{1,2}:\d{2})?\|")


# ---------- Parsing ----------

def _perbaiki_baris(k):
    """
    Jika dua baris tidak sengaja menyatu (lupa Enter), pecah kembali.
    Contoh: '...|Ensiklopedia hewan2026-12-13|Fadli|Baca|5|2|-'
    Mengembalikan list of list kolom.
    """
    if len(k) <= 6:
        return [k]

    gabung = "|".join(k)
    # Titik pecah: tepat sebelum pola 'YYYY-MM-DD|' yang menempel di teks.
    bagian = re.split(r"(?<=[^\d|\s])(?=\d{4}-\d{2}-\d{2}\|)", gabung)
    return [b.split("|") for b in bagian if b.strip()]


def parse_waktu(teks, sekarang=None):
    """
    Ubah kolom tanggal menjadi (datetime, punya_jam).
    Mendukung: HARI_INI, H-N, YYYY-MM-DD, YYYY-MM-DD HH:MM.
    Mengembalikan None jika format salah.
    """
    sekarang = sekarang or datetime.now()
    t = teks.strip()
    if not t:
        return None

    kunci = t.upper().replace(" ", "")
    if kunci in ("HARI_INI", "HARIINI", "H"):
        selisih = 0
    elif re.fullmatch(r"H-\d+", kunci):
        selisih = int(kunci[2:])
    else:
        selisih = None

    if selisih is not None:
        jam, menit = (int(x) for x in JAM_DEFAULT.split(":"))
        tgl = sekarang.date() - timedelta(days=selisih)
        return datetime(tgl.year, tgl.month, tgl.day, jam, menit), False

    for fmt, punya_jam in (
        ("%Y-%m-%d %H:%M", True),
        ("%Y-%m-%dT%H:%M", True),
        ("%Y-%m-%d", False),
    ):
        try:
            hasil = datetime.strptime(t, fmt)
        except ValueError:
            continue
        if not punya_jam:
            jam, menit = (int(x) for x in JAM_DEFAULT.split(":"))
            hasil = hasil.replace(hour=jam, minute=menit)
        return hasil, punya_jam

    return None


def _dalam_jendela(waktu, punya_jam, sekarang):
    """
    Dengan jam   : tepat 24 jam terakhir (sekarang-24j s.d. sekarang).
    Tanpa jam    : data hanya punya tanggal, jadi dihitung bila tanggalnya
                   termasuk tanggal dari (sekarang-24j) s.d. hari ini
                   (yaitu hari ini dan kemarin).
    """
    awal = sekarang - timedelta(hours=JAM_JENDELA)
    if punya_jam:
        return awal <= waktu <= sekarang
    return awal.date() <= waktu.date() <= sekarang.date()


def _ke_int(teks):
    try:
        return max(int(str(teks).strip()), 0)
    except ValueError:
        return 0


# ---------- Data ----------

def ambil_aktivitas(id_keluarga, sekarang=None):
    """
    Dict {id_anak: [aktivitas, ...]} untuk anak pada keluarga ini,
    hanya yang masuk jendela 24 jam, urut terbaru -> terlama.
    Tiap aktivitas: dict(waktu, punya_jam, jenis, durasi, bonus, catatan).
    """
    sekarang = sekarang or datetime.now()
    anak_list = ambil_anak(id_keluarga)
    per_nama = {a["nama"].strip().lower(): a["id"] for a in anak_list}
    hasil = {a["id"]: [] for a in anak_list}

    if not per_nama:
        return hasil

    try:
        baris_data = baca_data("aktivitas.txt")
    except Exception:
        return hasil

    for mentah in baris_data:
        if not mentah or not str(mentah[0]).strip():
            continue
        if str(mentah[0]).strip().startswith("#"):
            continue

        for k in _perbaiki_baris(list(mentah)):
            if len(k) < 5:
                continue

            id_anak = per_nama.get(k[1].strip().lower())
            if id_anak is None:
                continue

            parsed = parse_waktu(k[0], sekarang)
            if parsed is None:
                continue
            waktu, punya_jam = parsed
            if not _dalam_jendela(waktu, punya_jam, sekarang):
                continue

            catatan = k[5].strip() if len(k) > 5 else ""
            hasil[id_anak].append({
                "waktu": waktu,
                "punya_jam": punya_jam,
                "jenis": k[2].strip() or "Aktivitas",
                "durasi": _ke_int(k[3]),
                "bonus": _ke_int(k[4]),
                "catatan": "" if catatan == "-" else catatan,
            })

    for daftar in hasil.values():
        daftar.sort(key=lambda x: x["waktu"], reverse=True)
    return hasil


def ringkasan_anak(daftar):
    """Ringkasan satu anak: total menit, bonus, jumlah, persen, dan per jenis."""
    total = sum(x["durasi"] for x in daftar)
    bonus = sum(x["bonus"] for x in daftar)
    per_jenis = {}
    for x in daftar:
        per_jenis[x["jenis"]] = per_jenis.get(x["jenis"], 0) + x["durasi"]

    persen = round(total / TARGET_OFFLINE_MENIT * 100) if TARGET_OFFLINE_MENIT else 0
    return {
        "total": total,
        "bonus": bonus,
        "jumlah": len(daftar),
        "persen": min(persen, 100),
        "persen_asli": persen,
        "per_jenis": per_jenis,
    }


def muat_offline(id_keluarga, sekarang=None):
    """
    Semua data siap pakai untuk Beranda:
    {
      "per_anak": {id_anak: {"daftar": [...], **ringkasan_anak}},
      "total": menit, "bonus": menit, "jumlah": n,
      "terbaru": [ {nama, ...aktivitas}, ... ]  # semua anak, terbaru dulu
    }
    """
    sekarang = sekarang or datetime.now()
    anak_list = ambil_anak(id_keluarga)
    nama_anak = {a["id"]: a["nama"] for a in anak_list}
    aktivitas = ambil_aktivitas(id_keluarga, sekarang)

    per_anak = {}
    semua = []
    for id_anak, daftar in aktivitas.items():
        per_anak[id_anak] = {"daftar": daftar, **ringkasan_anak(daftar)}
        for x in daftar:
            semua.append({**x, "nama": nama_anak.get(id_anak, "?")})

    semua.sort(key=lambda x: x["waktu"], reverse=True)
    return {
        "per_anak": per_anak,
        "total": sum(v["total"] for v in per_anak.values()),
        "bonus": sum(v["bonus"] for v in per_anak.values()),
        "jumlah": len(semua),
        "terbaru": semua,
    }


# ---------- Formatter ----------

def format_waktu(x, sekarang=None):
    """'Hari ini 08:30' / 'Kemarin' / '13 Des' tergantung data."""
    sekarang = sekarang or datetime.now()
    selisih = (sekarang.date() - x["waktu"].date()).days
    if selisih == 0:
        hari = "Hari ini"
    elif selisih == 1:
        hari = "Kemarin"
    else:
        hari = x["waktu"].strftime("%d-%m")
    return f"{hari} {x['waktu'].strftime('%H:%M')}" if x["punya_jam"] else hari


def teks_rincian_anak(info, maks=3):
    """
    Penjelasan singkat satu anak, mis:
    'Baca 20m, Olahraga 30m (+20m bonus)'
    Mengembalikan string, atau pesan kosong bila belum ada aktivitas.
    """
    if not info["jumlah"]:
        return "Belum ada aktivitas offline."

    urut = sorted(info["per_jenis"].items(), key=lambda p: p[1], reverse=True)
    bagian = [f"{j} {format_durasi(m)}" for j, m in urut[:maks]]
    if len(urut) > maks:
        bagian.append(f"+{len(urut) - maks} lainnya")
    teks = ", ".join(bagian)
    if info["bonus"]:
        teks += f" (+{format_durasi(info['bonus'])} bonus)"
    return teks


def teks_aktivitas_terbaru(x, sekarang=None):
    """Satu baris ringkas: 'Raka - Baca 20m (Hari ini)'."""
    return (
        f"{x['nama']} - {x['jenis']} {format_durasi(x['durasi'])}"
        f" ({format_waktu(x, sekarang)})"
    )