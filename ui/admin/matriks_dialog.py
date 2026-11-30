"""Dialog isian perbandingan berpasangan antar kriteria (format tabel isian dosen)."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

import ui.theme as tema
from core import layanan as L
from core.fahp import BATAS_CR, hitung_konsistensi

PILIHAN = ["1/9", "1/8", "1/7", "1/6", "1/5", "1/4", "1/3", "1/2", "1",
           "2", "3", "4", "5", "6", "7", "8", "9"]


def format_nilai(x: float) -> str:
    """1, 9, 2.5 untuk nilai >= 1; pecahan 1/9, 1/8 untuk nilai < 1."""
    if abs(x - 1.0) < 1e-9:
        return "1"
    if x > 1.0:
        return f"{x:g}"
    kebalikan = 1.0 / x
    if abs(kebalikan - round(kebalikan)) < 0.01:
        return f"1/{round(kebalikan)}"
    return f"{x:.3f}"


def parse_nilai(teks: str) -> float:
    """Ubah '1/9', '8', '0,5' menjadi angka; harus dalam skala 1/9 sampai 9."""
    t = teks.strip().replace(",", ".")
    try:
        if "/" in t:
            a, b = t.split("/", 1)
            x = float(a) / float(b)
        else:
            x = float(t)
    except (ValueError, ZeroDivisionError):
        raise ValueError(f"'{teks}' bukan angka yang valid") from None
    if not (1 / 9 - 1e-6 <= x <= 9 + 1e-6):
        raise ValueError(f"'{teks}' di luar skala 1/9 sampai 9")
    return x


class MatriksDialog(tk.Toplevel):
    """Isi 15 perbandingan (K1 vs K2, K1 vs K3, ...); kebalikannya otomatis."""

    def __init__(self, parent: tk.Misc, data: dict) -> None:
        super().__init__(parent)
        self.title("Edit Perbandingan Berpasangan")
        self.configure(bg=tema.BG)
        self.transient(parent.winfo_toplevel())
        self.grab_set()
        self.disimpan = False
        self._kode: list[str] = data["kode"]
        self._vars: dict[tuple[int, int], tk.StringVar] = {}
        nama = {k["kode_kriteria"]: k["nama_kriteria"]
                for k in L.ambil_kriteria_dengan_sub()}

        f = tk.Frame(self, bg=tema.CARD, padx=24, pady=18)
        f.pack(fill="both", expand=True)
        tk.Label(f, text="Edit Perbandingan Berpasangan", bg=tema.CARD,
                 fg=tema.TEXT, font=(tema.FONT_FAMILY, 13, "bold"),
                 anchor="w").pack(fill="x")
        tk.Label(
            f, bg=tema.CARD, fg=tema.TEXT_MUTED, justify="left", anchor="w",
            font=(tema.FONT_FAMILY, 10),
            text=("Isi sesuai Tabel Isian dosen. Nilai 1-9: Kriteria A lebih penting "
                  "dari B.\nNilai 1/9 sampai 1/2: Kriteria B lebih penting dari A. "
                  "Kebalikannya terisi otomatis."),
        ).pack(fill="x", pady=(2, 10))

        grid = tk.Frame(f, bg=tema.CARD)
        grid.pack(fill="x")
        for c, judul in enumerate(("No", "Kriteria A", "Kriteria B", "Nilai (1-9)")):
            tk.Label(grid, text=judul, bg=tema.MUTED, fg=tema.TEXT,
                     font=(tema.FONT_FAMILY, 10, "bold"), anchor="w",
                     padx=6, pady=4).grid(row=0, column=c, sticky="ew")
        n = len(self._kode)
        baris = 1
        for i in range(n):
            for j in range(i + 1, n):
                a, b = self._kode[i], self._kode[j]
                var = tk.StringVar(value=format_nilai(data["matriks"][i][j]))
                var.trace_add("write", lambda *_: self._hitung())
                self._vars[(i, j)] = var
                tk.Label(grid, text=str(baris), bg=tema.CARD, fg=tema.TEXT,
                         anchor="w", padx=6).grid(row=baris, column=0, sticky="w")
                tk.Label(grid, text=f"{a}  {nama.get(a, '')}", bg=tema.CARD,
                         fg=tema.TEXT, anchor="w", padx=6, width=30,
                         font=(tema.FONT_FAMILY, 10)).grid(row=baris, column=1,
                                                           sticky="w")
                tk.Label(grid, text=f"{b}  {nama.get(b, '')}", bg=tema.CARD,
                         fg=tema.TEXT, anchor="w", padx=6, width=30,
                         font=(tema.FONT_FAMILY, 10)).grid(row=baris, column=2,
                                                           sticky="w")
                ttk.Combobox(grid, textvariable=var, values=PILIHAN,
                             width=8).grid(row=baris, column=3, sticky="w",
                                           padx=6, pady=2)
                baris += 1

        self._ringkasan = tk.Label(f, text="", bg=tema.CARD,
                                   fg=tema.TEXT_SECONDARY, anchor="w",
                                   font=(tema.FONT_FAMILY, 11))
        self._ringkasan.pack(fill="x", pady=(12, 4))
        self._status = tk.Label(f, text="", bg=tema.CARD, fg=tema.TEXT,
                                font=(tema.FONT_FAMILY, 11, "bold"),
                                padx=10, pady=6)
        self._status.pack(anchor="w")

        tombol = tk.Frame(f, bg=tema.CARD)
        tombol.pack(fill="x", pady=(14, 0))
        ttk.Button(tombol, text="Simpan", style="Primary.TButton",
                   command=self._simpan).pack(side="right", padx=(8, 0))
        ttk.Button(tombol, text="Batal", style="Secondary.TButton",
                   command=self.destroy).pack(side="right")
        self.bind("<Escape>", lambda _e: self.destroy())
        self._hitung()

    def _matriks(self) -> list[list[float]]:
        """Bangun matriks penuh dari isian; ValueError bila ada yang tidak valid."""
        n = len(self._kode)
        m = [[1.0] * n for _ in range(n)]
        for (i, j), var in self._vars.items():
            x = parse_nilai(var.get())
            m[i][j] = x
            m[j][i] = 1.0 / x
        return m

    def _hitung(self):
        try:
            m = self._matriks()
        except ValueError as exc:
            self._ringkasan.config(text="")
            self._status.config(text=f"Isian belum valid: {exc}",
                                bg=tema.WARNING_LIGHT, fg=tema.WARNING_DARK)
            return None
        h = hitung_konsistensi(m)
        self._ringkasan.config(
            text=(f"\u03bbmax = {h['lambda_max']:.4f}     CI = {h['ci']:.4f}     "
                  f"RI = {h['ri']:.2f}     CR = {h['cr']:.4f}"))
        if h["konsisten"]:
            self._status.config(text=f"KONSISTEN  (CR \u2264 {BATAS_CR:.2f})",
                                bg=tema.SUCCESS_LIGHT, fg=tema.SUCCESS_DARK)
        else:
            self._status.config(text=f"TIDAK KONSISTEN  (CR > {BATAS_CR:.2f})",
                                bg=tema.DANGER_LIGHT, fg=tema.DANGER_DARK)
        return h

    def _simpan(self) -> None:
        try:
            m = self._matriks()
        except ValueError as exc:
            messagebox.showerror("Isian tidak valid", str(exc), parent=self)
            return
        h = hitung_konsistensi(m)
        if not h["konsisten"]:
            ok = messagebox.askyesno(
                "Matriks belum konsisten",
                f"CR = {h['cr']:.4f} (batas {BATAS_CR:.2f}).\n"
                "Tetap simpan matriks ini?", parent=self)
            if not ok:
                return
        pasangan = {(self._kode[i], self._kode[j]): parse_nilai(v.get())
                    for (i, j), v in self._vars.items()}
        try:
            L.simpan_matriks_pairwise(pasangan)
        except Exception as exc:
            messagebox.showerror("Gagal menyimpan", str(exc), parent=self)
            return
        try:
            L.hitung_semua_penilaian()
        except Exception as exc:
            messagebox.showwarning(
                "Perhatian",
                f"Matriks tersimpan, tetapi hitung ulang hasil gagal: {exc}",
                parent=self)
        self.disimpan = True
        self.destroy()