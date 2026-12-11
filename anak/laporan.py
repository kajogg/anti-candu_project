"""Laporan penggunaan layar anak: hari ini dan tujuh hari terakhir."""
from anak import datastore as ds
from anak import misi as ui
from anak import tampilan as t

HARI = ("Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min")


def _durasi(menit):
    jam, sisa = divmod(menit, 60)
    if jam:
        return f"{jam} jam {sisa} menit"
    return f"{sisa} menit"


def _grafik_ascii(data, batas):
    """Grafik batang teks, skala relatif terhadap pemakaian tertinggi."""
    if not data:
        ui.kartu(["Belum ada data penggunaan."], ui.ABU)
        return
    # Skala memakai nilai terbesar atau batas harian, agar batang hari ini
    # tidak selalu tampak penuh hanya karena merupakan satu-satunya data.
    maksimum = max([nilai for _, nilai in data] + [batas, 1])
    lebar = 28
    for tanggal, nilai in data:
        try:
            label = HARI[ds.hari_ini().fromisoformat(tanggal).weekday()]
        except (ValueError, IndexError):
            label = tanggal[-5:]
        panjang = min(lebar, round(nilai / maksimum * lebar)) if maksimum else 0
        bar = "█" * panjang + "░" * (lebar - panjang)
        penanda = " *" if nilai <= batas else " !"
        ui.b(f"  {label:>3} |{bar}| {nilai:>3}m{penanda}")


def _hari_ini(nama):
    tanggal = ds.hari_ini().isoformat()
    batas = ds.batas_layar_harian(nama)
    pakai = ds.total_penggunaan(nama, tanggal)
    sisa = max(0, batas - pakai)
    berhasil = pakai <= batas
    t.subjudul("Ringkasan hari ini")
    ui.kartu([
        f"Tanggal       : {tanggal}",
        f"Penggunaan    : {_durasi(pakai)}",
        f"Batas harian  : {_durasi(batas)}",
        f"Sisa waktu    : {_durasi(sisa)}",
        f"Status        : {'Hari sukses' if berhasil else 'Batas terlampaui'}",
    ], ui.HIJAU if berhasil else ui.KUNING)
    t.subjudul("Grafik penggunaan hari ini")
    _grafik_ascii([(tanggal, pakai)], batas)


def _tujuh_hari(nama):
    data = ds.penggunaan_tujuh_hari(nama)
    batas = ds.batas_layar_harian(nama)
    daftar = list(data.items())
    total = sum(data.values())
    hari_tercatat = {item["tanggal"] for item in ds.baca_penggunaan(nama)}
    sukses = sum(1 for tanggal, nilai in data.items()
                 if tanggal in hari_tercatat and nilai <= batas)
    rata = round(total / 7)
    t.subjudul("Grafik penggunaan 7 hari terakhir")
    ui.kartu(["* = di bawah / sesuai batas harian",
              "! = melewati batas harian"], ui.ABU)
    _grafik_ascii(daftar, batas)
    t.subjudul("Ringkasan 7 hari")
    ui.kartu([
        f"Hari sukses      : {sukses} dari {len(hari_tercatat.intersection(data))} hari tercatat",
        f"Total penggunaan : {_durasi(total)}",
        f"Rata-rata harian : {_durasi(rata)}",
        f"Batas harian     : {_durasi(batas)}",
    ], ui.UNGU)


def tampilkan(nama):
    """Tab terminal: 1 = Hari ini, 2 = 7 hari terakhir, 0 = kembali."""
    pilihan = "1"
    while True:
        t.kepala("Laporan", nama)
        ui.kartu([
            ("[ Hari ini ]" if pilihan == "1" else "  Hari ini  ")
            + "       "
            + ("[ 7 hari terakhir ]" if pilihan == "2" else "  7 hari terakhir  ")
        ], ui.BIRU, "tengah")
        if pilihan == "1":
            _hari_ini(nama)
        else:
            _tujuh_hari(nama)
        t.penutup()
        pilih = t.tanya("\n1. Hari ini   2. 7 hari terakhir   0. Kembali\nPilih tab: ")
        if pilih in ("0", ""):
            return
        if pilih in ("1", "2"):
            pilihan = pilih
        else:
            t.pesan("Pilihan tidak valid!")
            t.tekan_enter()
