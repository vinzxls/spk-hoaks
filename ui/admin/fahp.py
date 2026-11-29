"""Perbandingan berpasangan & perhitungan Fuzzy AHP (hanya tampil, read-only)."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox

import ui.theme as tema
from core import layanan as L
from ui.widgets import DataTable, HalamanBase

MENU = (
    ("dashboard", "Dashboard"),
    ("mahasiswa", "Data Mahasiswa"),
    ("kuesioner", "Data Kuesioner"),
    ("kriteria", "Kriteria & Subkriteria"),
    ("fahp", "Perhitungan FAHP"),
    ("hasil", "Hasil Penilaian"),
    ("ranking", "Ranking Risiko"),
    ("laporan", "Laporan"),
    ("logout", "Logout"),
)


def _f3(x: float) -> str:
    return f"{x:.3f}"


def _tfn(t) -> str:
    return f"({t[0]:.3f}, {t[1]:.3f}, {t[2]:.3f})"


class FahpPage(HalamanBase):
    def __init__(self, parent, *, on_pilih, on_logout):
        super().__init__(
            parent,
            judul="Perhitungan Fuzzy AHP",
            sub_judul="Matriks perbandingan berpasangan dan tahapan perhitungan",
            menu=MENU,
            on_pilih=on_pilih,
            aksi=(("Hitung Ulang", self._hitung_ulang),),
        )
        self.refresh()

    def _hitung_ulang(self) -> None:
        try:
            L.jalankan_fahp()
            L.hitung_semua_penilaian()
        except Exception as exc:
            messagebox.showerror("Gagal", str(exc), parent=self)
            return
        self.refresh()

    def _judul(self, teks: str) -> None:
        tk.Label(
            self.konten, text=teks, bg=tema.BG, fg=tema.TEXT,
            font=(tema.FONT_FAMILY, 12, "bold"), anchor="w",
        ).pack(fill="x", padx=20, pady=(16, 6))

    def _tabel(self, kolom, baris, lebar_min: int = 80) -> None:
        t = DataTable(self.konten, kolom=kolom, lebar_min=lebar_min)
        t.pack(fill="x", padx=20)
        t.isi(baris)
        t.tree.configure(height=len(baris))

    def refresh(self) -> None:
        self.bersihkan_konten()
        try:
            r = L.ambil_rincian_fahp()
        except Exception as exc:
            tk.Label(self.konten, text=f"Gagal memuat: {exc}",
                     bg=tema.BG, fg=tema.TEXT).pack(padx=20, pady=20)
            return
        if not r:
            tk.Label(self.konten, text="Matriks perbandingan belum tersedia.",
                     bg=tema.BG, fg=tema.TEXT).pack(padx=20, pady=20)
            return

        K = r["kode"]
        n = len(K)
        kol = (("k", ""),) + tuple((k, k) for k in K)

        self._judul("1. Matriks Perbandingan Berpasangan (skala Saaty)")
        self._tabel(kol, [
            {"k": K[i], **{K[j]: _f3(r["matriks"][i][j]) for j in range(n)}}
            for i in range(n)
        ])

        self._judul("2. Matriks Fuzzy (TFN: l, m, u)")
        self._tabel(kol, [
            {"k": K[i], **{K[j]: _tfn(r["fuzzy"][i][j]) for j in range(n)}}
            for i in range(n)
        ], lebar_min=150)

        self._judul("3. Synthetic Extent (Si)")
        self._tabel(
            (("k", "Kriteria"), ("l", "l"), ("m", "m"), ("u", "u")),
            [{"k": K[i], "l": _f3(r["se"][i][0]), "m": _f3(r["se"][i][1]),
              "u": _f3(r["se"][i][2])} for i in range(n)],
        )

        self._judul("4. Degree of Possibility  V(Si >= Sj)")
        self._tabel(kol, [
            {"k": K[i], **{K[j]: _f3(r["poss"][i][j]) for j in range(n)}}
            for i in range(n)
        ])

        self._judul("5. Nilai Vektor (d') dan Bobot Akhir")
        self._tabel(
            (("k", "Kriteria"), ("d", "d' = min V"),
             ("w", "Bobot (normalisasi)"), ("p", "Persen")),
            [{"k": K[i], "d": _f3(r["priority"][i]),
              "w": f"{r['bobot'][i]:.4f}",
              "p": f"{r['bobot'][i] * 100:.2f}%"} for i in range(n)],
        )

        for w in r["warnings"]:
            tk.Label(self.konten, text="Peringatan: " + w, bg=tema.BG,
                     fg="#B45309", anchor="w").pack(fill="x", padx=20, pady=2)
        tk.Frame(self.konten, bg=tema.BG, height=20).pack()