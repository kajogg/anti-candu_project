"""Laporan penggunaan layar anak: hari ini dan tujuh hari terakhir."""
from anak import datastore
from umum import tampilan

NAMA_HARI_SINGKAT = ("Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min")
LEBAR_GRAFIK = 28


def _format_durasi(total_menit):
    jam, sisa_menit = divmod(total_menit, 60)
    if jam:
        return f"{jam} jam {sisa_menit} menit"
    return f"{sisa_menit} menit"


def _cetak_kartu(daftar_teks, kode_warna=None):
    """Cetak beberapa baris di dalam kotak, dengan warna yang sama."""
    for teks in daftar_teks:
        if kode_warna:
            teks = tampilan.warna(teks, kode_warna)
        tampilan.baris("  " + teks)


def _cetak_grafik(daftar_penggunaan, batas_harian):
    """Grafik batang teks, skala relatif terhadap pemakaian tertinggi."""
    if not daftar_penggunaan:
        _cetak_kartu(["Belum ada data penggunaan."])
        return

    # Skala memakai nilai terbesar atau batas harian, agar batang hari ini
    # tidak selalu tampak penuh hanya karena merupakan satu-satunya data.
    nilai_maksimum = max([menit for _, menit in daftar_penggunaan] + [batas_harian, 1])

    for tanggal, menit in daftar_penggunaan:
        try:
            label_hari = NAMA_HARI_SINGKAT[datastore.hari_ini().fromisoformat(tanggal).weekday()]
        except (ValueError, IndexError):
            label_hari = tanggal[-5:]

        panjang_isi = min(LEBAR_GRAFIK, round(menit / nilai_maksimum * LEBAR_GRAFIK))
        di_bawah_batas = menit <= batas_harian
        kode_warna = tampilan.WARNA_HIJAU if di_bawah_batas else tampilan.WARNA_ORANYE
        batang = tampilan.warna("█" * panjang_isi, kode_warna) + "░" * (LEBAR_GRAFIK - panjang_isi)
        penanda = tampilan.warna("*", tampilan.WARNA_HIJAU) if di_bawah_batas \
            else tampilan.warna("!", tampilan.WARNA_ORANYE, tebal=True)
        tampilan.baris(f"  {label_hari:>3} |{batang}| {menit:>3}m {penanda}")


def _tampilkan_hari_ini(nama_anak):
    tanggal = datastore.hari_ini().isoformat()
    batas_harian = datastore.batas_layar_harian(nama_anak)
    total_pakai = datastore.total_penggunaan(nama_anak, tanggal)
    sisa_waktu = max(0, batas_harian - total_pakai)
    hari_sukses = total_pakai <= batas_harian

    tampilan.subjudul("Ringkasan hari ini")
    _cetak_kartu([
        f"Tanggal       : {tanggal}",
        f"Penggunaan    : {_format_durasi(total_pakai)}",
        f"Batas harian  : {_format_durasi(batas_harian)}",
        f"Sisa waktu    : {_format_durasi(sisa_waktu)}",
        f"Status        : {'Hari sukses' if hari_sukses else 'Batas terlampaui'}",
    ], tampilan.WARNA_HIJAU if hari_sukses else tampilan.WARNA_ORANYE)

    tampilan.pemisah()
    tampilan.subjudul("Grafik penggunaan hari ini")
    _cetak_grafik([(tanggal, total_pakai)], batas_harian)


def _tampilkan_tujuh_hari(nama_anak):
    penggunaan_per_hari = datastore.penggunaan_tujuh_hari(nama_anak)
    batas_harian = datastore.batas_layar_harian(nama_anak)
    daftar_penggunaan = list(penggunaan_per_hari.items())
    total_menit = sum(penggunaan_per_hari.values())
    tanggal_tercatat = {item["tanggal"] for item in datastore.baca_penggunaan(nama_anak)}
    jumlah_hari_sukses = sum(
        1 for tanggal, menit in penggunaan_per_hari.items()
        if tanggal in tanggal_tercatat and menit <= batas_harian
    )
    jumlah_hari_tercatat = len(tanggal_tercatat.intersection(penggunaan_per_hari))
    rata_rata_harian = round(total_menit / 7)

    tampilan.subjudul("Grafik penggunaan 7 hari terakhir")
    _cetak_kartu([
        "* = di bawah / sesuai batas harian",
        "! = melewati batas harian",
    ])
    _cetak_grafik(daftar_penggunaan, batas_harian)

    tampilan.pemisah()
    tampilan.subjudul("Ringkasan 7 hari")
    _cetak_kartu([
        f"Hari sukses      : {jumlah_hari_sukses} dari {jumlah_hari_tercatat} hari tercatat",
        f"Total penggunaan : {_format_durasi(total_menit)}",
        f"Rata-rata harian : {_format_durasi(rata_rata_harian)}",
        f"Batas harian     : {_format_durasi(batas_harian)}",
    ], tampilan.WARNA_UNGU)


def _teks_tab(tab_aktif):
    """Teks tab: yang aktif diberi kurung dan warna oranye."""
    def satu_tab(nomor, nama_tab):
        if tab_aktif == nomor:
            return tampilan.warna(f"[ {nama_tab} ]", tampilan.WARNA_ORANYE, tebal=True)
        return f"  {nama_tab}  "

    return satu_tab("1", "Hari ini") + "       " + satu_tab("2", "7 hari terakhir")


def tampilkan(nama_anak):
    """Tab terminal: 1 = Hari ini, 2 = 7 hari terakhir, 0 = kembali."""
    tab_aktif = "1"
    while True:
        tampilan.kepala_halaman("Laporan", nama_anak=nama_anak)
        tampilan.baris_tengah(_teks_tab(tab_aktif))
        tampilan.pemisah()

        if tab_aktif == "1":
            _tampilkan_hari_ini(nama_anak)
        else:
            _tampilkan_tujuh_hari(nama_anak)
        tampilan.bawah()

        pilihan_tab = tampilan.tanya("\n1. Hari ini   2. 7 hari terakhir   0. Kembali\nPilih tab: ")
        if pilihan_tab in ("0", ""):
            return
        if pilihan_tab in ("1", "2"):
            tab_aktif = pilihan_tab
        else:
            tampilan.pesan("Pilihan tidak valid!")
            tampilan.jeda()