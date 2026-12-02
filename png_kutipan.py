"""
Pembuat PNG transparan (tanpa latar) untuk satu kutipan, bergaya scrapbook.

Hasilnya bisa ditempel di mana saja: story, poster, catatan digital, dan lain-lain.
Gaya yang tersedia: sticky note berwarna, kertas kraft sobek, atau teks saja
(hitam / putih) tanpa kertas sama sekali.

Hanya butuh Pillow (sudah ikut terpasang bersama Streamlit).

Font (urutan prioritas, otomatis dipilih yang ada di folder `fonts/`):
    kutipan : Caveat-Regular.ttf  ->  CrimsonText-Italic.ttf
    sumber  : SpecialElite-Regular.ttf  ->  AnonymousPro-Regular.ttf
"""

from __future__ import annotations

import io
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_DIR = Path(__file__).parent / "fonts"
FONT_KUTIPAN = ["Caveat-Regular.ttf", "CrimsonText-Italic.ttf"]
FONT_MESIN = ["SpecialElite-Regular.ttf", "AnonymousPro-Regular.ttf"]

S = 2  # supersampling: digambar 2x lebih besar lalu diperkecil agar tepinya halus
INK = (43, 38, 34)

# nama gaya -> (jenis, warna)
GAYA: dict[str, tuple[str, tuple[int, int, int]]] = {
    "Sticky kuning": ("sticky", (255, 241, 168)),
    "Sticky pink": ("sticky", (255, 211, 222)),
    "Sticky hijau": ("sticky", (211, 235, 217)),
    "Sticky biru": ("sticky", (209, 226, 247)),
    "Kertas kraft": ("kraft", (207, 169, 122)),
    "Teks saja (hitam)": ("teks", INK),
    "Teks saja (putih)": ("teks", (255, 255, 255)),
}
DAFTAR_GAYA = list(GAYA)


# ----------------------------------------------------------------------------
# FONT & TEKS
# ----------------------------------------------------------------------------
def _muat_font(kandidat: list[str], ukuran: int):
    for nama in kandidat:
        path = FONT_DIR / nama
        if path.exists():
            try:
                return ImageFont.truetype(str(path), ukuran)
            except OSError:
                continue
    try:
        return ImageFont.load_default(size=ukuran)
    except TypeError:  # Pillow lama
        return ImageFont.load_default()


def _bungkus(teks: str, font, lebar: float) -> list[str]:
    baris: list[str] = []
    sekarang = ""
    for kata in teks.split():
        coba = f"{sekarang} {kata}".strip()
        if not sekarang or font.getlength(coba) <= lebar:
            sekarang = coba
        else:
            baris.append(sekarang)
            sekarang = kata
    if sekarang:
        baris.append(sekarang)
    return baris


# ----------------------------------------------------------------------------
# BENTUK KERTAS
# ----------------------------------------------------------------------------
def _poligon_kraft(w: int, h: int, seed: int = 7) -> list[tuple[float, float]]:
    rnd = random.Random(seed)
    langkah = 38 * S
    j = 6 * S
    pts: list[tuple[float, float]] = []
    for x in range(0, w + 1, langkah):
        pts.append((x, rnd.uniform(0, j)))
    for y in range(0, h + 1, langkah):
        pts.append((w - rnd.uniform(0, j), y))
    for x in range(w, -1, -langkah):
        pts.append((x, h - rnd.uniform(0, j)))
    for y in range(h, -1, -langkah):
        pts.append((rnd.uniform(0, j), y))
    return pts


def _selotip(lebar: int, tinggi: int, warna=(234, 224, 192, 215)) -> Image.Image:
    img = Image.new("RGBA", (lebar, tinggi), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    zig = tinggi // 4
    pts = [(0, 0), (lebar, 0)]
    for k in range(4):  # tepi kanan bergerigi
        pts += [(lebar - 6 * S, k * zig + zig // 2), (lebar, (k + 1) * zig)]
    pts += [(0, tinggi)]
    for k in range(4):  # tepi kiri bergerigi
        pts += [(6 * S, tinggi - k * zig - zig // 2),
                (0, tinggi - (k + 1) * zig)]
    d.polygon(pts, fill=warna)
    return img


# ----------------------------------------------------------------------------
# API
# ----------------------------------------------------------------------------
def buat_png_kutipan(teks: str, sumber: str, gaya: str = "Sticky kuning") -> bytes:
    """Kembalikan isi file PNG transparan untuk satu kutipan."""
    jenis, warna = GAYA.get(gaya, GAYA[DAFTAR_GAYA[0]])
    pakai_caveat = (FONT_DIR / "Caveat-Regular.ttf").exists()

    n = len(teks)
    ukuran = 92 if n < 55 else 80 if n < 90 else 70
    if pakai_caveat:  # Caveat bertubuh kecil, naikkan ukurannya
        ukuran = int(ukuran * 1.3)
    f_kutipan = _muat_font(FONT_KUTIPAN, ukuran * S)
    f_sumber = _muat_font(FONT_MESIN, 30 * S)

    lebar = 1000 * S
    if jenis == "teks":
        pad, atas, bawah, gap = 30 * S, 30 * S, 30 * S, 34 * S
    else:
        pad, atas, bawah, gap = 84 * S, 104 * S, 80 * S, 46 * S

    baris = _bungkus(teks, f_kutipan, lebar - 2 * pad)
    tinggi_baris = int(ukuran * S * 1.16)
    tinggi_sumber = 34 * S
    tinggi = atas + len(baris) * tinggi_baris + gap + tinggi_sumber + bawah

    m = 80 * S  # ruang di sekeliling untuk bayangan, selotip, dan rotasi
    layer = Image.new("RGBA", (lebar + 2 * m, tinggi + 2 * m), (0, 0, 0, 0))

    # ---- kertas ----
    if jenis in ("sticky", "kraft"):
        if jenis == "kraft":
            pts = _poligon_kraft(lebar, tinggi)
        else:
            pts = [(0, 0), (lebar, 0), (lebar, tinggi), (0, tinggi)]
        pts_abs = [(x + m, y + m) for x, y in pts]

        # bayangan lembut
        bayangan = Image.new("L", layer.size, 0)
        ImageDraw.Draw(bayangan).polygon(
            [(x + 10 * S, y + 14 * S) for x, y in pts_abs], fill=100)
        bayangan = bayangan.filter(ImageFilter.GaussianBlur(14 * S))
        layer.paste((50, 35, 20, 255), mask=bayangan)

        # badan kertas
        mask = Image.new("L", (lebar, tinggi), 0)
        ImageDraw.Draw(mask).polygon(pts, fill=255)
        if jenis == "kraft":
            grad = Image.linear_gradient("L").resize((lebar, tinggi))
            atas_img = Image.new("RGBA", (lebar, tinggi), (214, 177, 132, 255))
            bawah_img = Image.new("RGBA", (lebar, tinggi),
                                  (196, 156, 108, 255))
            kertas = Image.composite(bawah_img, atas_img, grad)
        else:
            kertas = Image.new("RGBA", (lebar, tinggi), warna + (255,))
        layer.paste(kertas, (m, m), mask)

        d = ImageDraw.Draw(layer, "RGBA")
        if jenis == "sticky":  # lipatan di sudut kanan-bawah
            k = 64 * S
            d.polygon([(m + lebar, m + tinggi - k), (m + lebar - k, m + tinggi), (m + lebar, m + tinggi)],
                      fill=(0, 0, 0, 24))
    d = ImageDraw.Draw(layer, "RGBA")

    # ---- teks ----
    teks_x0 = m + pad
    y = m + atas
    if jenis == "teks":
        # bayangan tipis agar teks putih tetap terbaca di latar terang
        if warna == (255, 255, 255):
            sh = Image.new("L", layer.size, 0)
            sd = ImageDraw.Draw(sh)
            yy = y
            for b in baris:
                sd.text((m + (lebar - f_kutipan.getlength(b)) / 2 +
                        3 * S, yy + 3 * S), b, font=f_kutipan, fill=150)
                yy += tinggi_baris
            sd.text((m + (lebar - f_sumber.getlength("— " + sumber)) / 2 + 2 * S, yy + gap + 2 * S),
                    "— " + sumber, font=f_sumber, fill=150)
            sh = sh.filter(ImageFilter.GaussianBlur(4 * S))
            layer.paste((0, 0, 0, 255), mask=sh)
            d = ImageDraw.Draw(layer, "RGBA")
        for b in baris:
            d.text((m + (lebar - f_kutipan.getlength(b)) / 2, y),
                   b, font=f_kutipan, fill=warna + (255,))
            y += tinggi_baris
        label = "— " + sumber
        d.text((m + (lebar - f_sumber.getlength(label)) / 2, y + gap),
               label, font=f_sumber, fill=warna + (255,))
    else:
        for b in baris:
            d.text((teks_x0, y), b, font=f_kutipan, fill=INK + (255,))
            y += tinggi_baris
        d.text((teks_x0, y + gap), "— " + sumber,
               font=f_sumber, fill=(74, 63, 53, 255))

        # selotip di tepi atas
        tape = _selotip(250 * S, 62 * S).rotate(4,
                                                resample=Image.BICUBIC, expand=True)
        layer.alpha_composite(
            tape, (m + lebar // 2 - tape.width // 2, m - 30 * S))

    # ---- rotasi ringan agar terasa "ditempel" ----
    if jenis != "teks":
        layer = layer.rotate(2.0, resample=Image.BICUBIC, expand=True)

    # ---- potong rapat ke isi, lalu perkecil ----
    kotak = layer.getbbox()
    if kotak:
        p = 6 * S
        kotak = (max(kotak[0] - p, 0), max(kotak[1] - p, 0),
                 min(kotak[2] + p, layer.width), min(kotak[3] + p, layer.height))
        layer = layer.crop(kotak)
    hasil = layer.resize(
        (max(layer.width // S, 1), max(layer.height // S, 1)), Image.LANCZOS)

    buf = io.BytesIO()
    hasil.save(buf, format="PNG", optimize=True)
    return buf.getvalue()
