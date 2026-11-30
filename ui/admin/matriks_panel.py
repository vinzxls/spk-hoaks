"""Panel matriks perbandingan berpasangan + hasil uji konsistensi (CR)."""

from __future__ import annotations

import tkinter as tk

import ui.theme as tema
from core import layanan as L
from core.fahp import BATAS_CR
from ui.widgets import DataTable


def format_nilai(x: float) -> str:
    if abs(x - 1.0) < 1e-9:
        return "1"
    if x > 1.0:
        return f"{x:g}"
    kebalikan = 1.0 / x
    if abs(kebalikan - round(kebalikan)) < 0.01:
        return f"1/{round(kebalikan)}"
    return f"{x:.3f}"


class MatriksPanel(tk.Frame):
    def __init__(self, parent: tk.Misc) -> None:
        super().__init__(parent, bg=tema.CARD,
                         highlightbackground=tema.BORDER, highlightthickness=1)
        tk.Label(self, text="Matriks Perbandingan Berpasangan & Uji Konsistensi",
                 bg=tema.CARD, fg=tema.TEXT,
                 font=(tema.FONT_FAMILY, 12, "bold"),
                 anchor="w").pack(fill="x", padx=16, pady=(14, 2))
        self._wadah = tk.Frame(self, bg=tema.CARD)
        self._wadah.pack(fill="x", padx=16, pady=(8, 8))
        self._ringkasan = tk.Label(
            self, text="", bg=tema.CARD, fg=tema.TEXT_SECONDARY,
            font=(tema.FONT_FAMILY, 11), anchor="w")
        self._ringkasan.pack(fill="x", padx=16, pady=(0, 6))
        self._status = tk.Label(
            self, text="", bg=tema.CARD, fg=tema.TEXT,
            font=(tema.FONT_FAMILY, 11, "bold"), padx=10, pady=6)
        self._status.pack(anchor="w", padx=16, pady=(0, 14))

    def refresh(self) -> None:
        for anak in self._wadah.winfo_children():
            anak.destroy()
        try:
            data = L.ambil_konsistensi_matriks()
        except Exception as exc:
            tk.Label(self._wadah, text=f"Gagal memuat matriks: {exc}",
                     bg=tema.CARD, fg=tema.DANGER).pack(anchor="w")
            return
        kode = data["kode"]
        if not kode:
            tk.Label(self._wadah, text="Belum ada kriteria.", bg=tema.CARD,
                     fg=tema.TEXT_MUTED).pack(anchor="w")
            return

        kolom = [("kode", "")] + [(k, k) for k in kode] + [("bobot", "Bobot FAHP")]
        tabel = DataTable(self._wadah, kolom=kolom, lebar_min=70)
        tabel.tree.configure(height=len(kode))
        tabel.pack(fill="x")
        baris = []
        for i, k in enumerate(kode):
            item = {"kode": k, "bobot": f"{data['bobot'].get(k, 0.0):.4f}"}
            for j, kk in enumerate(kode):
                item[kk] = format_nilai(data["matriks"][i][j])
            baris.append(item)
        tabel.isi(baris)

        h = data["konsistensi"]
        self._ringkasan.config(
            text=(f"\u03bbmax = {h['lambda_max']:.4f}     CI = {h['ci']:.4f}     "
                  f"RI = {h['ri']:.2f}     CR = {h['cr']:.4f}"))
        if h["konsisten"]:
            self._status.config(text=f"KONSISTEN  (CR \u2264 {BATAS_CR:.2f})",
                                bg=tema.SUCCESS_LIGHT, fg=tema.SUCCESS_DARK)
        else:
            self._status.config(
                text=f"TIDAK KONSISTEN  (CR > {BATAS_CR:.2f})",
                bg=tema.DANGER_LIGHT, fg=tema.DANGER_DARK)