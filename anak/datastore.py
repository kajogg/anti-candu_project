"""Baca/tulis data Mode Anak di folder data/ (format sama dengan file lain: pemisah '|').
nama file: anak/datastore.py
  data/misi.txt       id|anak|nama|kategori|target|satuan|xp|bonus_menit|status|progres|tanggal_selesai|bukti
  data/aktivitas.txt  tanggal|anak|jenis|durasi_menit|bonus_menit|catatan
  data/level.txt      anak|xp|skor_layar|f_durasi|f_malam|f_jeda|f_offline|tren_7_hari|lencana

Dibaca saja, formatnya mengikuti Mode Orang Tua:
  data/anak.txt        id|nama|usia|id_keluarga
  data/aturan.txt      id_anak|jenis_aturan|jam_mulai|jam_selesai|hari|pengecualian
  data/penggunaan.txt  id_anak|tanggal|kategori|menit[|jam_mulai]

Pada data contoh, tanggal boleh ditulis HARI_INI / H-1 / H-2 ... agar selalu terlihat baru;
setelah file ditulis ulang otomatis menjadi tanggal asli (YYYY-MM-DD).
"""
import datetime
import os

from umum.hukuman import kurangi_batas

# Lokasi file: anti-candu_project/data/  (sama pola dengan umum/login.py)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
FILE_ANAK = os.path.join(DATA_DIR, "anak.txt")
FILE_MISI = os.path.join(DATA_DIR, "misi.txt")
FILE_AKTIVITAS = os.path.join(DATA_DIR, "aktivitas.txt")
FILE_LEVEL = os.path.join(DATA_DIR, "level.txt")
FILE_ATURAN = os.path.join(DATA_DIR, "aturan.txt")
FILE_PENGGUNAAN = os.path.join(DATA_DIR, "penggunaan.txt")
FILE_PENGINGAT = os.path.join(DATA_DIR, "pengingat.txt")

PEMISAH = "|"
BONUS_MAKS = 30  # maksimal bonus menit layar per hari (sesuai README tim)
HARI_SINGKAT = ["sen", "sel", "rab", "kam", "jum", "sab", "min"]

# Tarif bonus aktivitas (sesuai README tim): bonus = durasi x tarif
TARIF = {"Baca": 0.5, "Olahraga": 0.5, "Rumah": 0.5, "Belajar": 0.3, "Kreatif": 0.4}
JENIS = ["Baca", "Olahraga", "Rumah", "Belajar", "Kreatif"]
LABEL_JENIS = {
    "Baca": "Membaca buku",
    "Olahraga": "Berolahraga",
    "Rumah": "Membantu pekerjaan rumah",
    "Belajar": "Belajar / mengerjakan PR",
    "Kreatif": "Kegiatan kreatif",
    "Lainnya": "Lainnya",
}

HEADER_MISI = "# id|anak|nama|kategori|target|satuan|xp|bonus_menit|status|progres|tanggal_selesai|bukti"
HEADER_AKTIVITAS = "# tanggal|anak|jenis|durasi_menit|bonus_menit|catatan"
HEADER_LEVEL = "# anak|xp|skor_layar|f_durasi|f_malam|f_jeda|f_offline|tren_7_hari|lencana"
HEADER_PENGINGAT = "# anak|status (aktif/nonaktif)"

# Data contoh Liandra. Aturan dan penggunaan diisi oleh Mode Orang Tua.
SEED_PENGINGAT = ["Raka|aktif"]

SEED_MISI = """1|Raka|Baca buku 20 menit|Baca|20|menit|30|10|berjalan|8|-|-
2|Raka|Main di luar 30 menit|Olahraga|30|menit|40|10|baru|0|-|-
3|Raka|Bantu orang tua 15 menit|Rumah|15|menit|20|0|baru|0|-|-
4|Raka|Tidur tepat waktu|Lainnya|1|kali|20|0|selesai|1|H-1|Tidur pukul 20.45
5|Raka|Minum air 8 gelas|Lainnya|8|gelas|20|0|selesai|8|H-3|Sudah 8 gelas
6|Raka|Rapikan mainan|Rumah|10|menit|20|0|selesai|10|H-4|Mainan sudah rapi""".splitlines()

SEED_AKTIVITAS = """HARI_INI|Raka|Baca|20|10|Baca komik sebelum makan
HARI_INI|Raka|Olahraga|30|10|Bersepeda di taman
H-1|Raka|Belajar|40|10|PR matematika
H-2|Raka|Baca|15|7|Buku dongeng
H-2|Raka|Kreatif|25|10|Menggambar kucing
H-3|Raka|Rumah|15|7|Menyapu teras
H-5|Raka|Baca|20|10|Ensiklopedia hewan""".splitlines()

SEED_LEVEL = ["Raka|120|32|60|25|45|70|55,48,52,44,40,36,32|kutu_buku,atlet_cilik"]


def hari_ini():
    return datetime.date.today()


def tanggal_nyata(token):
    token = (token or "").strip()
    if token == "HARI_INI":
        return hari_ini().isoformat()
    if token.startswith("H-") and token[2:].isdigit():
        return (hari_ini() - datetime.timedelta(days=int(token[2:]))).isoformat()
    return token


def bersihkan(teks):
    """Teks bebas aman disimpan (tanpa '|' dan baris baru)."""
    return " ".join(str(teks).replace(PEMISAH, "/").split()) or "-"


def _tulis_mentah(path, header, baris):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(path, "w", encoding="utf-8") as file:
        file.write(header + "\n")
        for b in baris:
            file.write(b + "\n")


def _baca_mentah(path, kolom):
    hasil = []
    if not os.path.exists(path):
        return hasil
    with open(path, "r", encoding="utf-8") as file:
        for baris in file:
            baris = baris.strip()
            if not baris or baris.startswith("#"):
                continue
            bagian = [p.strip() for p in baris.split(PEMISAH)]
            bagian += ["-"] * (kolom - len(bagian))
            hasil.append(bagian[:kolom])
    return hasil


def siapkan_file():
    """Buat file data contoh bila belum ada."""
    if not os.path.exists(FILE_MISI):
        _tulis_mentah(FILE_MISI, HEADER_MISI, SEED_MISI)
    if not os.path.exists(FILE_AKTIVITAS):
        _tulis_mentah(FILE_AKTIVITAS, HEADER_AKTIVITAS, SEED_AKTIVITAS)
    if not os.path.exists(FILE_LEVEL):
        _tulis_mentah(FILE_LEVEL, HEADER_LEVEL, SEED_LEVEL)
    if not os.path.exists(FILE_PENGINGAT):
        _tulis_mentah(FILE_PENGINGAT, HEADER_PENGINGAT, SEED_PENGINGAT)


# ------------------------------------------------------------------ MISI
def baca_semua_misi():
    misi = []
    for p in _baca_mentah(FILE_MISI, 12):
        try:
            misi.append({
                "id": int(p[0]), "anak": p[1], "nama": p[2], "kategori": p[3],
                "target": int(p[4]), "satuan": p[5], "xp": int(p[6]),
                "bonus": int(p[7]), "status": p[8], "progres": int(p[9]),
                "tanggal": tanggal_nyata(p[10]) if p[10] != "-" else "-",
                "bukti": p[11],
            })
        except ValueError:
            continue  # lewati baris rusak
    return misi


def simpan_semua_misi(misi):
    baris = []
    for m in misi:
        baris.append(PEMISAH.join(str(x) for x in [
            m["id"], m["anak"], bersihkan(m["nama"]), m["kategori"], m["target"],
            m["satuan"], m["xp"], m["bonus"], m["status"], m["progres"],
            m["tanggal"] or "-", bersihkan(m["bukti"]) if m["bukti"] != "-" else "-",
        ]))
    _tulis_mentah(FILE_MISI, HEADER_MISI, baris)


def baca_misi(anak):
    return [m for m in baca_semua_misi() if m["anak"].lower() == anak.lower()]


def ubah_misi(misi_baru):
    """Simpan perubahan satu misi (dicocokkan lewat id)."""
    semua = baca_semua_misi()
    for i, m in enumerate(semua):
        if m["id"] == misi_baru["id"]:
            semua[i] = misi_baru
    simpan_semua_misi(semua)


# ------------------------------------------------------------- AKTIVITAS
def baca_aktivitas(anak, tanggal=None):
    hasil = []
    for p in _baca_mentah(FILE_AKTIVITAS, 6):
        if p[1].lower() != anak.lower():
            continue
        tgl = tanggal_nyata(p[0])
        if tanggal and tgl != tanggal:
            continue
        try:
            hasil.append({"tanggal": tgl, "anak": p[1], "jenis": p[2],
                          "durasi": int(p[3]), "bonus": int(p[4]), "catatan": p[5]})
        except ValueError:
            continue
    return hasil


def tambah_aktivitas(anak, jenis, durasi, bonus, catatan="-"):
    """Tambah satu baris ke aktivitas.txt (append)."""
    siapkan_file()
    with open(FILE_AKTIVITAS, "a", encoding="utf-8") as file:
        file.write(PEMISAH.join([hari_ini().isoformat(), anak, jenis, str(durasi), str(bonus), bersihkan(catatan)]) + "\n")


def bonus_hari_ini(anak):
    return sum(a["bonus"] for a in baca_aktivitas(anak, hari_ini().isoformat()))


def sisa_bonus(anak):
    return max(0, BONUS_MAKS - bonus_hari_ini(anak))


def hitung_bonus(anak, jenis, durasi):
    """Bonus = durasi x tarif jenis, dibatasi sisa kuota harian (maks. 30 menit)."""
    return min(int(durasi * TARIF.get(jenis, 0)), sisa_bonus(anak))


# ----------------------------------------------------------------- LEVEL
def baca_semua_level():
    hasil = []
    for p in _baca_mentah(FILE_LEVEL, 9):
        try:
            hasil.append({
                "anak": p[0], "xp": int(p[1]), "skor": int(p[2]),
                "durasi": int(p[3]), "malam": int(p[4]), "jeda": int(p[5]), "offline": int(p[6]),
                "tren": [int(x) for x in p[7].split(",") if x.strip().isdigit()],
                "lencana": [x for x in p[8].split(",") if x and x != "-"],
            })
        except ValueError:
            continue
    return hasil


def simpan_semua_level(data):
    baris = []
    for d in data:
        baris.append(PEMISAH.join([
            d["anak"], str(d["xp"]), str(d["skor"]), str(d["durasi"]), str(d["malam"]),
            str(d["jeda"]), str(d["offline"]), ",".join(str(x) for x in d["tren"]) or "0",
            ",".join(d["lencana"]) or "-",
        ]))
    _tulis_mentah(FILE_LEVEL, HEADER_LEVEL, baris)


def baca_level(anak):
    for d in baca_semua_level():
        if d["anak"].lower() == anak.lower():
            return d
    return None


def simpan_level(satu):
    semua = baca_semua_level()
    for i, d in enumerate(semua):
        if d["anak"].lower() == satu["anak"].lower():
            semua[i] = satu
            break
    else:
        semua.append(satu)
    simpan_semua_level(semua)


def siapkan_anak(anak):
    """Pastikan anak baru punya data awal (level + 3 misi pemula)."""
    siapkan_file()
    if baca_level(anak) is None:
        simpan_level({"anak": anak, "xp": 0, "skor": 30, "durasi": 50, "malam": 30,
                      "jeda": 50, "offline": 30, "tren": [30] * 7, "lencana": []})
    if not baca_misi(anak):
        semua = baca_semua_misi()
        nomor = max([m["id"] for m in semua] + [0])
        awal = [("Baca buku 15 menit", "Baca", 15, "menit", 30, 10),
                ("Main di luar 20 menit", "Olahraga", 20, "menit", 30, 10),
                ("Bantu orang tua 10 menit", "Rumah", 10, "menit", 20, 0)]
        for i, (nama, kat, tgt, sat, xp, bonus) in enumerate(awal, 1):
            semua.append({"id": nomor + i, "anak": anak, "nama": nama, "kategori": kat,
                          "target": tgt, "satuan": sat, "xp": xp, "bonus": bonus,
                          "status": "baru", "progres": 0, "tanggal": "-", "bukti": "-"})
        simpan_semua_misi(semua)


# ------------------------------------------------------ DATA HARIAN (LIANDRA)
def cari_id_anak(anak):
    """Cocokkan nama anak ke id_anak di anak.txt. None jika tidak terdaftar.
    Jika ada nama kembar, yang dipakai baris pertama.
    """
    for p in _baca_mentah(FILE_ANAK, 4):
        if p[1].lower() == anak.lower():
            return p[0]
    return None


def _menit_dari_jam(teks):
    """'HH:MM' -> menit sejak 00:00, atau None jika format salah."""
    try:
        jam, menit = teks.split(":")
        return int(jam) * 60 + int(menit)
    except ValueError:
        return None


def _batas_bawaan():
    """Samakan dengan BATAS_DEFAULT milik Menu Aturan."""
    try:
        from orangtua.menu_aturan import BATAS_DEFAULT
        return BATAS_DEFAULT
    except ImportError:
        return 120


def batas_layar_harian(anak):
    """Batas layar hari ini (menit), dihitung sama seperti Beranda orang tua:
    jumlah (jam_selesai - jam_mulai) semua aturan 'Batas' yang berlaku hari ini.
    """
    id_anak = cari_id_anak(anak)
    singkat = HARI_SINGKAT[hari_ini().weekday()]
    total = 0
    ada = False

    for p in _baca_mentah(FILE_ATURAN, 6):
        if p[0] != id_anak or "batas" not in p[1].lower():
            continue
        hari = p[4].lower()
        if hari not in ("", "-", "setiap hari", "semua") and singkat not in hari:
            continue
        mulai, selesai = _menit_dari_jam(p[2]), _menit_dari_jam(p[3])
        if mulai is None or selesai is None or selesai <= mulai:
            continue
        total += selesai - mulai
        ada = True

    return kurangi_batas(id_anak, total if ada else _batas_bawaan())


def baca_penggunaan(anak, tanggal=None):
    """Baca catatan waktu layar anak dari data/penggunaan.txt."""
    id_anak = cari_id_anak(anak)
    hasil = []
    for p in _baca_mentah(FILE_PENGGUNAAN, 4):
        if p[0] != id_anak:
            continue
        tgl = tanggal_nyata(p[1])
        try:
            durasi = max(0, int(p[3]))
        except ValueError:
            continue
        if tanggal and tgl != tanggal:
            continue
        hasil.append({"tanggal": tgl, "anak": anak, "durasi": durasi})
    return hasil


def total_penggunaan(anak, tanggal=None):
    """Jumlahkan seluruh catatan penggunaan anak pada tanggal tertentu."""
    return sum(x["durasi"] for x in baca_penggunaan(anak, tanggal))


def penggunaan_tujuh_hari(anak):
    """Kembalikan tujuh total harian, dari enam hari lalu sampai hari ini."""
    hari = hari_ini()
    total = {}
    for i in range(6, -1, -1):
        tgl = (hari - datetime.timedelta(days=i)).isoformat()
        total[tgl] = total_penggunaan(anak, tgl)
    return total


def status_pengingat(anak):
    """Baca status pengingat anak dari data/pengingat.txt (aktif/nonaktif)."""
    siapkan_file()
    for p in _baca_mentah(FILE_PENGINGAT, 2):
        if p[0].lower() == anak.lower():
            return p[1].lower() != "nonaktif"
    return True


def ubah_status_pengingat(anak, aktif):
    """Simpan status toggle pengingat tanpa mengubah notifikasi.txt."""
    siapkan_file()
    semua = _baca_mentah(FILE_PENGINGAT, 2)
    status = "aktif" if aktif else "nonaktif"
    ditemukan = False
    for p in semua:
        if p[0].lower() == anak.lower():
            p[1] = status
            ditemukan = True
    if not ditemukan:
        semua.append([anak, status])
    _tulis_mentah(FILE_PENGINGAT, HEADER_PENGINGAT,
                  [PEMISAH.join(p[:2]) for p in semua])