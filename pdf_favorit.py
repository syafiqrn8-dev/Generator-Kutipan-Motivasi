"""
Pembuat PDF "Koleksi Kutipan Favorit" bergaya scrapbook untuk Catatan Semangat.

- Halaman 1  : sampul (kertas kraft sobek, polaroid, selotip, stiker smiley, doodle bunga)
- Halaman 2+ : sticky note berwarna, 6 per halaman (2 kolom x 3 baris), sedikit miring
- Hanya butuh `reportlab`. Semua gambar digambar dengan kode (tanpa file gambar).

Font tulisan tangan (opsional): taruh file berikut di folder `fonts/` di samping file ini
    Caveat-Bold.ttf, Caveat-Regular.ttf      (https://fonts.google.com/specimen/Caveat)
    SpecialElite-Regular.ttf                 (https://fonts.google.com/specimen/Special+Elite)
Jika file tidak ada, PDF tetap jadi dengan font bawaan (Times & Courier).
"""

from __future__ import annotations

import io
import math
import random
from pathlib import Path

from reportlab.lib.colors import HexColor, black, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

W, H = A4

PAPER = HexColor("#ece3cf")
INK = HexColor("#2b2622")
KRAFT_A = HexColor("#d6b184")
KRAFT_B = HexColor("#c49c6c")
CREAM = HexColor("#fff8e6")
ACCENT = HexColor("#c8553d")
PINK = HexColor("#f4a9c1")
TAPE = HexColor("#eae0c0")
STICKY = [HexColor("#fff1a8"), HexColor("#ffd3de"),
          HexColor("#d3ebd9"), HexColor("#d1e2f7")]
ROT = [-2.2, 1.6, -1.2, 2.4, -1.6, 1.2]

FONT_DIR = Path(__file__).parent / "fonts"
_FONTS: dict | None = None


# ----------------------------------------------------------------------------
# FONT
# ----------------------------------------------------------------------------
def _fonts() -> dict:
    """Daftarkan font kustom bila ada, kalau tidak pakai font bawaan PDF."""
    global _FONTS
    if _FONTS is not None:
        return _FONTS

    def coba(nama_file: str, nama_font: str) -> str | None:
        path = FONT_DIR / nama_file
        if not path.exists():
            return None
        try:
            pdfmetrics.registerFont(TTFont(nama_font, str(path)))
            return nama_font
        except Exception:
            return None

    judul = coba("Caveat-Bold.ttf", "CaveatBold")
    isi = coba("Caveat-Regular.ttf", "CaveatReg")
    mesin = coba("SpecialElite-Regular.ttf", "SpecialElite")
    _FONTS = {
        "judul": judul or "Times-BoldItalic",
        "isi": isi or judul or "Times-Italic",
        "mesin": mesin or "Courier",
        # Caveat bertubuh kecil, jadi ukurannya perlu dinaikkan agar sebanding
        "skala": 1.28 if (isi or judul) else 1.0,
    }
    return _FONTS


def _t(teks: str) -> str:
    """Pastikan teks aman untuk font bawaan PDF (WinAnsi)."""
    return teks.encode("cp1252", "replace").decode("cp1252")


# ----------------------------------------------------------------------------
# PRIMITIF GAMBAR
# ----------------------------------------------------------------------------
def _quad(p, x0, y0, cx, cy, x1, y1) -> None:
    """Kurva kuadratik -> kubik (reportlab hanya punya kubik)."""
    p.curveTo(
        x0 + 2 / 3 * (cx - x0), y0 + 2 / 3 * (cy - y0),
        x1 + 2 / 3 * (cx - x1), y1 + 2 / 3 * (cy - y1),
        x1, y1,
    )


def _bayangan(c: canvas.Canvas, alpha: float = 0.20) -> None:
    c.setFillColor(black)
    c.setFillAlpha(alpha)


def _selotip(c: canvas.Canvas, cx: float, cy: float, lebar: float, rot: float,
             warna=TAPE, alpha: float = 0.85) -> None:
    c.saveState()
    c.translate(cx, cy)
    c.rotate(rot)
    tinggi = 20
    _bayangan(c, 0.12)
    c.rect(-lebar / 2 + 1.5, -tinggi / 2 - 1.5,
           lebar, tinggi, stroke=0, fill=1)
    c.setFillColor(warna)
    c.setFillAlpha(alpha)
    p = c.beginPath()
    p.moveTo(-lebar / 2, -tinggi / 2)
    p.lineTo(lebar / 2, -tinggi / 2)
    for k in range(4):  # tepi kanan bergerigi
        y = -tinggi / 2 + (k + 0.5) * tinggi / 4
        p.lineTo(lebar / 2 - 2.5, y)
        p.lineTo(lebar / 2, y + tinggi / 8)
    p.lineTo(lebar / 2, tinggi / 2)
    p.lineTo(-lebar / 2, tinggi / 2)
    for k in range(4):  # tepi kiri bergerigi
        y = tinggi / 2 - (k + 0.5) * tinggi / 4
        p.lineTo(-lebar / 2 + 2.5, y)
        p.lineTo(-lebar / 2, y - tinggi / 8)
    p.close()
    c.drawPath(p, stroke=0, fill=1)
    c.restoreState()


def _smiley(c: canvas.Canvas, cx: float, cy: float, r: float, rot: float) -> None:
    c.saveState()
    c.translate(cx, cy)
    c.rotate(rot)
    s = r / 50
    c.scale(s, s)
    _bayangan(c, 0.22)
    c.circle(3, -4, 48, stroke=0, fill=1)
    c.setFillAlpha(1)
    c.setFillColor(PINK)
    c.circle(0, 0, 48, stroke=0, fill=1)
    c.setStrokeColor(white)
    c.setStrokeAlpha(0.5)
    c.setLineWidth(4)
    c.setLineCap(1)
    c.arc(-40, -40, 40, 40, 30, 70)
    c.setStrokeAlpha(1)
    c.setStrokeColor(INK)
    c.setLineWidth(4.5)
    for ex in (-16, 16):  # mata
        p = c.beginPath()
        p.moveTo(ex - 4, 8)
        _quad(p, ex - 4, 8, ex, 16, ex + 4, 8)
        c.drawPath(p, stroke=1, fill=0)
    p = c.beginPath()  # senyum
    p.moveTo(-22, -8)
    _quad(p, -22, -8, 0, -32, 22, -8)
    c.drawPath(p, stroke=1, fill=0)
    c.restoreState()


def _bunga(c: canvas.Canvas, x: float, y: float, tinggi: float) -> None:
    """Doodle bunga garis tipis; (x, y) = pangkal batang."""
    c.saveState()
    c.translate(x, y)
    s = tinggi / 200
    c.scale(s, s)
    c.setStrokeColor(INK)
    c.setLineWidth(2.4)
    c.setLineCap(1)
    c.setLineJoin(1)
    p = c.beginPath()  # batang
    p.moveTo(0, 0)
    p.curveTo(-3, 45, 5, 85, 0, 135)
    c.drawPath(p, stroke=1, fill=0)
    for arah, yy in ((-1, 48), (1, 78)):  # daun
        p = c.beginPath()
        p.moveTo(0, yy)
        p.curveTo(arah * 22, yy + 8, arah * 30, yy + 26, arah * 30, yy + 40)
        p.curveTo(arah * 12, yy + 36, arah * 2, yy + 20, 0, yy)
        c.drawPath(p, stroke=1, fill=0)
    c.circle(0, 150, 6, stroke=1, fill=0)  # kepala bunga
    for k in range(4):
        a = math.radians(90 * k + 45)
        c.circle(math.cos(a) * 15, 150 + math.sin(a)
                 * 15, 10, stroke=1, fill=0)
    c.restoreState()


def _hati(c: canvas.Canvas, cx: float, cy: float, r: float) -> None:
    """Doodle hati garis tipis berpusat di (cx, cy)."""
    c.saveState()
    c.translate(cx, cy)
    c.scale(r / 20, r / 20)
    c.setStrokeColor(INK)
    c.setLineWidth(2.4)
    c.setLineCap(1)
    c.setLineJoin(1)
    p = c.beginPath()
    p.moveTo(0, -15)
    p.curveTo(-27, 4, -13, 25, 0, 10)
    p.curveTo(13, 25, 27, 4, 0, -15)
    p.close()
    c.drawPath(p, stroke=1, fill=0)
    c.restoreState()


def _bintang(c: canvas.Canvas, cx: float, cy: float, r: float) -> None:
    c.saveState()
    c.setStrokeColor(INK)
    c.setLineWidth(1.6)
    c.setLineCap(1)
    for k in range(4):
        a = math.radians(45 * k)
        c.line(cx - math.cos(a) * r, cy - math.sin(a) * r,
               cx + math.cos(a) * r, cy + math.sin(a) * r)
    c.restoreState()


def _foto(c: canvas.Canvas, x: float, y: float, w: float, h: float) -> None:
    """Ilustrasi pemandangan (sama dengan polaroid di aplikasi). (x, y) = pojok kiri-bawah."""
    c.saveState()
    clip = c.beginPath()
    clip.rect(x, y, w, h)
    c.clipPath(clip, stroke=0, fill=0)
    c.linearGradient(
        x, y + h, x, y, (HexColor("#bcd6df"), HexColor("#f4e8cd")))
    c.translate(x, y + h)
    c.scale(w / 300, -h / 230)  # pakai koordinat SVG (y ke bawah)
    c.setFillColor(HexColor("#fbe9b7"))
    c.circle(228, 62, 26, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFillAlpha(0.7)
    c.ellipse(36, 43, 104, 61, stroke=0, fill=1)
    c.ellipse(71, 36, 119, 52, stroke=0, fill=1)
    c.setFillAlpha(1)
    for warna, kurva in (
        ("#8d9c6c", [(0, 140), (50, 95, 90, 100, 140, 125),
         (190, 85, 250, 90, 300, 120)]),
        ("#6f8049", [(0, 175), (60, 150, 120, 165, 180, 160),
         (230, 156, 270, 165, 300, 172)]),
    ):
        p = c.beginPath()
        p.moveTo(*kurva[0])
        for seg in kurva[1:]:
            p.curveTo(*seg)
        p.lineTo(300, 230)
        p.lineTo(0, 230)
        p.close()
        c.setFillColor(HexColor(warna))
        c.drawPath(p, stroke=0, fill=1)
    c.setFillColor(HexColor("#3a312b"))
    c.circle(148, 150, 7, stroke=0, fill=1)
    c.roundRect(142, 157, 13, 34, 5, stroke=0, fill=1)
    p = c.beginPath()
    p.moveTo(0, 205)
    p.curveTo(80, 195, 200, 215, 300, 200)
    p.lineTo(300, 230)
    p.lineTo(0, 230)
    p.close()
    c.setFillColor(HexColor("#5d6e3d"))
    c.drawPath(p, stroke=0, fill=1)
    c.restoreState()


def _kertas_sobek(c: canvas.Canvas, cx: float, cy: float, w: float, h: float, rot: float, seed: int = 7) -> None:
    """Kertas kraft bertepi tidak rata; titik (cx, cy) = pusat. Setelah dipanggil, koordinat
    lokal (pusat kertas) sudah aktif di dalam canvas.saveState() -> pemanggil harus restoreState()."""
    rnd = random.Random(seed)
    pts: list[tuple[float, float]] = []
    langkah = 16
    for x in range(0, int(w) + 1, langkah):
        pts.append((x - w / 2, h / 2 + rnd.uniform(-3, 3)))
    for y in range(0, int(h) + 1, langkah):
        pts.append((w / 2 + rnd.uniform(-3, 3), h / 2 - y))
    for x in range(0, int(w) + 1, langkah):
        pts.append((w / 2 - x, -h / 2 + rnd.uniform(-3, 3)))
    for y in range(0, int(h) + 1, langkah):
        pts.append((-w / 2 + rnd.uniform(-3, 3), -h / 2 + y))

    def jalur(dx: float = 0, dy: float = 0):
        p = c.beginPath()
        p.moveTo(pts[0][0] + dx, pts[0][1] + dy)
        for px, py in pts[1:]:
            p.lineTo(px + dx, py + dy)
        p.close()
        return p

    c.saveState()
    c.translate(cx, cy)
    c.rotate(rot)
    _bayangan(c, 0.22)
    c.drawPath(jalur(5, -7), stroke=0, fill=1)
    c.setFillAlpha(1)
    c.saveState()
    c.clipPath(jalur(), stroke=0, fill=0)
    c.linearGradient(-w / 2, h / 2, w / 2, -h / 2, (KRAFT_A, KRAFT_B))
    c.restoreState()


# ----------------------------------------------------------------------------
# LATAR HALAMAN
# ----------------------------------------------------------------------------
def _latar(c: canvas.Canvas) -> None:
    c.setFillColor(PAPER)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setFillColor(HexColor("#8a7458"))
    c.setFillAlpha(0.16)
    for gx in range(24, int(W), 22):
        for gy in range(24, int(H), 22):
            c.circle(gx, gy, 0.7, stroke=0, fill=1)
    c.setFillAlpha(1)


def _header(c: canvas.Canvas, tanggal: str) -> None:
    f = _fonts()
    c.setFillColor(INK)
    c.setFont(f["judul"], 22 * f["skala"])
    c.drawString(40, H - 56, "Catatan Semangat")
    lebar = pdfmetrics.stringWidth(_t(tanggal), f["mesin"], 8.5) + 22
    c.saveState()
    c.translate(W - 40 - lebar / 2, H - 50)
    c.rotate(-1.5)
    c.setFillColor(CREAM)
    c.setStrokeColor(INK)
    c.setLineWidth(1.2)
    c.roundRect(-lebar / 2, -9, lebar, 18, 9, stroke=1, fill=1)
    c.setFillColor(INK)
    c.setFont(f["mesin"], 8.5)
    c.drawCentredString(0, -3, _t(tanggal))
    c.restoreState()
    c.setStrokeColor(HexColor("#8a7a68"))
    c.setLineWidth(1.4)
    c.setDash(4, 4)
    c.line(40, H - 72, W - 40, H - 72)
    c.setDash()


def _footer(c: canvas.Canvas, nomor: int) -> None:
    f = _fonts()
    c.setFillColor(PINK)
    c.circle(W / 2, 30, 12, stroke=0, fill=1)
    c.setFillColor(INK)
    c.setFont(f["mesin"], 9)
    c.drawCentredString(W / 2, 27, str(nomor))


# ----------------------------------------------------------------------------
# SAMPUL
# ----------------------------------------------------------------------------
def _sampul(c: canvas.Canvas, jumlah: int, nama: str, tanggal: str, tanggal_singkat: str) -> None:
    f = _fonts()
    s = f["skala"]
    _latar(c)

    # --- kertas kraft ---
    kw, kh = 470, 330
    # state lokal aktif (pusat kertas)
    _kertas_sobek(c, W / 2, 610, kw, kh, -1.5)
    label = "KOLEKSI KUTIPAN FAVORIT"
    lw = pdfmetrics.stringWidth(label, f["mesin"], 9) + 22
    c.saveState()
    c.translate(-kw / 2 + 36 + lw / 2, kh / 2 - 48)
    c.rotate(-1)
    _bayangan(c, 0.18)
    c.rect(-lw / 2 + 1.5, -10, lw, 20, stroke=0, fill=1)
    c.setFillAlpha(1)
    c.setFillColor(CREAM)
    c.rect(-lw / 2, -8.5, lw, 20, stroke=0, fill=1)
    c.setFillColor(INK)
    c.setFont(f["mesin"], 9)
    c.drawCentredString(0, -2, label)
    c.restoreState()

    c.setFillColor(HexColor("#2b2018"))
    c.setFont(f["judul"], 62 * s)
    c.drawString(-kw / 2 + 40, 32, "Catatan")
    c.drawString(-kw / 2 + 40, -34, "Semangat")
    c.setFillColor(INK)
    c.rect(-kw / 2 + 42, -56, 170, 4.5, stroke=0, fill=1)
    c.setFont(f["mesin"], 11)
    c.drawString(-kw / 2 + 42, -80, _t(f"{jumlah} kutipan pilihan"))
    c.drawString(-kw / 2 + 42, -96, _t(tanggal))
    c.setFont(f["isi"], 21 * s)
    c.drawString(-kw / 2 + 42, -134, _t("Kumpulkan semangat, bukan alasan."))
    c.restoreState()  # keluar dari koordinat kertas

    _selotip(c, W / 2 - 10, 610 + kh / 2 - 2, 120, -4)
    _selotip(c, W / 2 + 150, 610 - kh / 2 + 6, 96, 5, warna=PINK, alpha=0.7)
    _smiley(c, W / 2 + kw / 2 - 18, 610 + kh / 2 - 6, 36, 12)
    _bintang(c, W / 2 + kw / 2 + 4, 610 - 40, 14)

    # --- catatan kecil kiri-bawah ---
    nx, ny, nw, nh = 170, 215, 170, 120
    c.saveState()
    c.translate(nx, ny)
    c.rotate(-4)
    _bayangan(c, 0.22)
    c.rect(-nw / 2 + 4, -nh / 2 - 5, nw, nh, stroke=0, fill=1)
    c.setFillAlpha(1)
    c.setFillColor(HexColor("#d8c9a4"))
    c.rect(-nw / 2, -nh / 2, nw, nh, stroke=0, fill=1)
    c.setFillColor(INK)
    ukuran = 17 * s
    c.setFont(f["isi"], ukuran)
    baris = simpleSplit(
        _t("Hal kecil yang rutin, hasilnya besar."), f["isi"], ukuran, nw - 28)
    y = nh / 2 - 28
    for b in baris:
        c.drawString(-nw / 2 + 14, y, b)
        y -= ukuran * 1.15
    c.setFont(f["mesin"], 7.5)
    c.drawRightString(nw / 2 - 12, -nh / 2 + 12, _t("- Catatan Semangat"))
    c.restoreState()
    _selotip(c, nx - 4, ny + nh / 2 - 2, 70, -6)
    _bunga(c, 62, 90, 190)

    # --- polaroid kanan-bawah ---
    px, py, pw, ph = 400, 235, 222, 262
    c.saveState()
    c.translate(px, py)
    c.rotate(3)
    _bayangan(c, 0.25)
    c.rect(-pw / 2 + 5, -ph / 2 - 6, pw, ph, stroke=0, fill=1)
    c.setFillAlpha(1)
    c.setFillColor(HexColor("#fffdf7"))
    c.rect(-pw / 2, -ph / 2, pw, ph, stroke=0, fill=1)
    _foto(c, -pw / 2 + 12, -ph / 2 + 56, pw - 24, ph - 56 - 12)
    c.setFillColor(INK)
    cap = _t(f"{tanggal_singkat}, hari baik untuk belajar")
    ukuran_cap = 19 * s
    while ukuran_cap > 8 and pdfmetrics.stringWidth(cap, f["isi"], ukuran_cap) > pw - 30:
        ukuran_cap -= 0.5  # kecilkan sampai muat di dalam bingkai polaroid
    c.setFont(f["isi"], ukuran_cap)
    c.drawCentredString(0, -ph / 2 + 22, cap)
    c.restoreState()
    _selotip(c, px - 6, py + ph / 2 - 2, 90, 4)

    c.setFillColor(INK)
    c.setFont(f["mesin"], 8)
    c.drawCentredString(
        W / 2, 36, _t(f"Dibuat dengan Python & Streamlit oleh {nama}"))


# ----------------------------------------------------------------------------
# STICKY NOTE
# ----------------------------------------------------------------------------
def _fit(teks: str, font: str, lebar: float, tinggi: float, maks: float, min_: float):
    ukuran = maks
    while ukuran >= min_:
        baris = simpleSplit(teks, font, ukuran, lebar)
        if len(baris) * ukuran * 1.14 <= tinggi:
            return ukuran, baris
        ukuran -= 1
    return min_, simpleSplit(teks, font, min_, lebar)


def _sticky(c: canvas.Canvas, cx: float, cy: float, w: float, h: float, warna, rot: float,
            _nomor: int, kategori: str, teks: str, sumber: str) -> None:
    f = _fonts()
    s = f["skala"]
    c.saveState()
    c.translate(cx, cy)
    c.rotate(rot)
    # bayangan
    _bayangan(c, 0.20)
    c.rect(-w / 2 + 4, -h / 2 - 5, w, h, stroke=0, fill=1)
    c.setFillAlpha(1)
    # kertas
    c.setFillColor(warna)
    c.rect(-w / 2, -h / 2, w, h, stroke=0, fill=1)
    # sudut kanan-bawah sedikit melengkung (lipatan)
    c.setFillColor(black)
    c.setFillAlpha(0.06)
    p = c.beginPath()
    p.moveTo(w / 2, -h / 2)
    p.lineTo(w / 2 - 22, -h / 2)
    p.lineTo(w / 2, -h / 2 + 22)
    p.close()
    c.drawPath(p, stroke=0, fill=1)
    c.setFillAlpha(1)

    # label kecil
    c.setFillColor(INK)
    c.setFillAlpha(0.7)
    c.setFont(f["mesin"], 7.5)
    c.setFillAlpha(1)
    _hati(c, w / 2 - 24, h / 2 - 19, 7)

    # kutipan
    lebar = w - 34
    ukuran, baris = _fit(_t(teks), f["isi"],
                         lebar, h - 28 - 44, 24 * s, 12 * s)
    c.setFillColor(INK)
    c.setFont(f["isi"], ukuran)
    y = h / 2 - 40 - ukuran * 0.8
    for b in baris:
        c.drawString(-w / 2 + 17, y, b)
        y -= ukuran * 1.14

    # sumber
    c.setFont(f["mesin"], 8)
    c.setFillColor(HexColor("#4a3f35"))
    c.drawString(-w / 2 + 17, -h / 2 + 15, _t("- " + sumber))
    c.restoreState()

    _selotip(c, cx + math.sin(math.radians(rot)) *
             4, cy + h / 2 + 1, 62, rot * 1.5 - 3)


# ----------------------------------------------------------------------------
# API
# ----------------------------------------------------------------------------
def buat_pdf_favorit(
    items: list[tuple[int, str, str, str]],
    nama_pembuat: str,
    tanggal: str,
    tanggal_singkat: str,
) -> bytes:
    """
    items: daftar (nomor, kategori, teks, sumber) sesuai urutan tempelan.
    Mengembalikan isi file PDF dalam bentuk bytes.
    """
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    c.setTitle("Kutipan Favorit - Catatan Semangat")
    c.setAuthor(_t(nama_pembuat))
    c.setSubject("Koleksi kutipan motivasi belajar")

    _sampul(c, len(items), nama_pembuat, tanggal, tanggal_singkat)
    c.showPage()

    per_halaman = 6
    nw, nh = 232, 188
    kolom_x = [150, 445]
    baris_y = [648, 428, 208]
    halaman = 2
    for awal in range(0, len(items), per_halaman):
        _latar(c)
        _header(c, tanggal)
        for k, (nomor, kategori, teks, sumber) in enumerate(items[awal:awal + per_halaman]):
            idx = awal + k
            rnd = random.Random(idx * 31 + 5)
            cx = kolom_x[k % 2] + rnd.uniform(-7, 7)
            cy = baris_y[k // 2] + rnd.uniform(-6, 6)
            _sticky(c, cx, cy, nw, nh, STICKY[idx % 4], ROT[idx % len(
                ROT)], nomor, kategori, teks, sumber)
        _footer(c, halaman)
        c.showPage()
        halaman += 1

    c.save()
    return buf.getvalue()
