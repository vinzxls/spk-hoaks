"""Isi matriks perbandingan berpasangan dari lembar penilaian pakar.

Jalankan dari folder spk_hoaks:   python isi_matriks.py
Skrip menampilkan matriks dulu, lalu bertanya sebelum menyimpan.
"""

from __future__ import annotations

from fractions import Fraction

from core import layanan as L
from db.connection import execute, execute_many

KODE = ["K1", "K2", "K3", "K4", "K5", "K6"]

# Nilai dari lembar pakar (Kriteria A terhadap Kriteria B).
NILAI = {
    ("K1", "K2"): "1/9",
    ("K1", "K3"): "1/9",
    ("K1", "K4"): "1/9",
    ("K1", "K5"): "9",
    ("K1", "K6"): "1/9",
    ("K2", "K3"): "8",
    ("K2", "K4"): "8",
    ("K2", "K5"): "9",
    ("K2", "K6"): "8",
    ("K3", "K4"): "8",
    ("K3", "K5"): "9",
    ("K3", "K6"): "8",
    ("K4", "K5"): "9",
    ("K4", "K6"): "8",
    ("K5", "K6"): "1/9",
}


def bangun_pasangan() -> list[tuple[str, str, float]]:
    """Semua pasangan (atas dan bawah diagonal); bawah = kebalikan atas."""
    hasil = []
    for (a, b), teks in NILAI.items():
        v = Fraction(teks)
        hasil.append((a, b, round(float(v), 3)))
        hasil.append((b, a, round(float(1 / v), 3)))
    return hasil


def tampilkan(pasangan) -> None:
    peta = {(a, b): v for a, b, v in pasangan}
    print("\nMatriks perbandingan yang akan disimpan:\n")
    print("      " + "".join(f"{k:>8}" for k in KODE))
    for a in KODE:
        baris = [1.0 if a == b else peta[(a, b)] for b in KODE]
        print(f"{a:>4}  " + "".join(f"{x:>8.3f}" for x in baris))
    print()


def main() -> None:
    pasangan = bangun_pasangan()
    assert len(pasangan) == 30, f"Jumlah pasangan {len(pasangan)}, seharusnya 30"
    tampilkan(pasangan)

    jawab = input("Simpan ke database dan hitung ulang FAHP? (y/n): ").strip().lower()
    if jawab != "y":
        print("Dibatalkan. Tidak ada yang diubah.")
        return

    execute("DELETE FROM matriks_perbandingan")
    execute_many(
        "INSERT INTO matriks_perbandingan (kode_baris, kode_kolom, nilai) "
        "VALUES (%s, %s, %s)",
        pasangan,
    )
    bobot = L.jalankan_fahp()
    L.hitung_semua_penilaian()
    print("\nTersimpan. Bobot FAHP hasil perhitungan:")
    for k in KODE:
        print(f"  {k}: {bobot.get(k, 0.0):.4f}")


if __name__ == "__main__":
    main()