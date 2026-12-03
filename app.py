"""
Catatan Semangat — Generator Kutipan Motivasi Belajar Harian Acak
Topik No. 37 · Python + Streamlit · Desain UI/UX bergaya scrapbook

Halaman: Kutipan · Misi · Favorit · Tentang
Jalankan lokal:  streamlit run app.py
"""

from __future__ import annotations

import html
import random
import zlib
from datetime import datetime, timedelta, timezone
from urllib.parse import quote as urlquote

import streamlit as st

try:
    from pdf_favorit import buat_pdf_favorit
    GALAT_PDF = ""
except ImportError as e:  # modul/paket tidak ditemukan -> tombol PDF dinonaktifkan
    buat_pdf_favorit = None
    GALAT_PDF = str(e)

try:
    from png_kutipan import DAFTAR_GAYA, buat_png_kutipan
except ImportError:  # png_kutipan.py tidak ada di folder -> tombol PNG dinonaktifkan
    DAFTAR_GAYA = []
    buat_png_kutipan = None

# Pilihan gaya PNG: "Sesuai tempelan" memakai warna sticky yang sama dengan di halaman Favorit
SESUAI = "Sesuai tempelan"
GAYA_PILIHAN = [SESUAI] + DAFTAR_GAYA
NAMA_STICKY = ["Sticky kuning", "Sticky pink", "Sticky hijau", "Sticky biru"]  # urutan = STICKY_WARNA

# ----------------------------------------------------------------------------
# KONFIGURASI
# ----------------------------------------------------------------------------
NAMA_PEMBUAT = "Syafiq Raihan Nafis" 

st.set_page_config(
    page_title="Catatan Semangat · Kutipan Motivasi Belajar",
    page_icon="✏️",
    layout="wide",
)

WIB = timezone(timedelta(hours=7))
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BULAN = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
]
HALAMAN = ["Kutipan", "Misi", "Favorit", "Tentang"]


# ----------------------------------------------------------------------------
# DATA KUTIPAN  (kategori, teks, sumber)
# ----------------------------------------------------------------------------
# Kredit untuk kutipan tulisan orisinal (bukan kutipan tokoh). Boleh diganti sesuai keinginan.
TIM = "Catatan Semangat"
QUOTES: list[tuple[str, str, str]] = [
    # --- Semangat ---
    ("Semangat", "Mulai saja dulu. Rapi dan sempurna bisa menyusul di perjalanan.", TIM),
    ("Semangat", "Satu halaman hari ini lebih berharga daripada seratus rencana besok.", TIM),
    ("Semangat", "Kamu tidak harus hebat untuk memulai, tapi kamu harus memulai untuk menjadi hebat.", "Anonim"),
    ("Semangat", "Rajin pangkal pandai.", "Peribahasa"),
    ("Semangat", "Setiap ahli pernah menjadi pemula yang bingung di depan halaman pertama.", TIM),
    ("Semangat", "Belajar itu bukan lomba cepat-cepatan. Yang penting, kamu terus berjalan.", TIM),
    ("Semangat", "Hari ini mungkin belum sempurna, tapi kamu hadir. Itu sudah modal yang cukup.", TIM),
    ("Semangat", "Mimpi besar dimulai dari meja belajar yang kecil.", TIM),
    ("Semangat", "Sekali merengkuh dayung, dua tiga pulau terlampaui.", "Peribahasa"),
    ("Semangat", "Yang kamu pelajari hari ini adalah hadiah untuk dirimu di masa depan.", TIM),
    ("Semangat", "Jangan tunggu mood datang. Mulai dulu, biasanya mood menyusul.", TIM),
    ("Semangat", "Kamu lebih mampu daripada yang kamu bayangkan saat sedang lelah.", TIM),
    ("Semangat", "Belajar di waktu kecil bagai mengukir di atas batu, belajar sesudah dewasa bagai menulis di atas air.", "Peribahasa"),
    ("Semangat", "Setiap soal yang kamu kerjakan adalah satu langkah lebih dekat ke tujuanmu.", TIM),
    ("Semangat", "Jangan bandingkan bab satu ceritamu dengan bab sepuluh milik orang lain.", TIM),
    ("Semangat", "Rasa ingin tahu adalah bahan bakar paling murah dan paling tahan lama.", TIM),
    ("Semangat", "Cukup lakukan yang bisa kamu lakukan hari ini. Besok, kamu akan berterima kasih.", TIM),
    ("Semangat", "Percaya diri tumbuh dari bukti kecil: tugas selesai, soal terjawab, halaman terbaca.", TIM),
    ("Semangat", "Alah bisa karena biasa.", "Peribahasa"),
    ("Semangat", "Kamu belajar bukan karena harus, tapi karena kamu layak punya pilihan yang lebih luas.", TIM),
    # --- Fokus ---
    ("Fokus", "Matikan notifikasi, nyalakan rasa penasaran.", TIM),
    ("Fokus", "Fokus 25 menit hari ini, lalu lihat seberapa jauh kamu melangkah.", TIM),
    ("Fokus", "Satu tab, satu tugas, satu napas panjang.", TIM),
    ("Fokus", "Otak bukan mesin multitasking. Beri ia satu hal untuk dikerjakan dengan baik.", TIM),
    ("Fokus", "Ponsel boleh dibalik, cita-cita jangan ikut terbalik.", TIM),
    ("Fokus", "Perhatianmu adalah hadiah terbaik yang bisa kamu berikan pada dirimu sendiri.", TIM),
    ("Fokus", "Taruh HP di seberang ruangan, bawa pikiranmu ke halaman di depanmu.", TIM),
    ("Fokus", "Satu jam yang fokus mengalahkan tiga jam yang setengah hati.", TIM),
    ("Fokus", "Tulis dulu apa yang mau diselesaikan, lalu kerjakan satu per satu.", TIM),
    ("Fokus", "Kerjakan bagian tersulit saat energimu masih penuh.", TIM),
    ("Fokus", "Rapikan meja, rapikan pikiran. Belajar jadi terasa lebih ringan.", TIM),
    ("Fokus", "Distraksi itu pintar, tapi tekadmu lebih keras kepala.", TIM),
    ("Fokus", "Pecah tugas besar menjadi potongan kecil, lalu selesaikan satu potong setiap kali.", TIM),
    ("Fokus", "Fokus bukan soal tidak pernah terganggu, tapi soal cepat kembali.", TIM),
    ("Fokus", "Dua puluh lima menit tanpa gangguan bisa mengubah seluruh harimu.", TIM),
    ("Fokus", "Pikiran yang tenang menangkap lebih banyak daripada pikiran yang sibuk.", TIM),
    ("Fokus", "Jangan menunggu suasana sempurna. Fokus bisa dilatih di tempat yang biasa saja.", TIM),
    ("Fokus", "Satu per satu, pelan tapi pasti, begitulah gunungan tugas diselesaikan.", TIM),
    ("Fokus", "Tentukan satu hal terpenting hari ini, lalu lindungi waktunya.", TIM),
    ("Fokus", "Catat gangguan yang muncul, tunda sampai jam istirahat, dan lanjutkan belajarmu.", TIM),
    # --- Ketekunan ---
    ("Ketekunan", "Sedikit demi sedikit, lama-lama menjadi bukit.", "Peribahasa"),
    ("Ketekunan", "Berakit-rakit ke hulu, berenang-renang ke tepian. Bersakit-sakit dahulu, bersenang-senang kemudian.", "Pantun lama"),
    ("Ketekunan", "Air yang menetes terus-menerus mampu melubangi batu.", "Peribahasa"),
    ("Ketekunan", "Kegagalan bukan akhir cerita, hanya tikungan di bab yang sedang kamu tulis.", TIM),
    ("Ketekunan", "Konsistensi kecil mengalahkan semangat besar yang cuma datang sebulan sekali.", TIM),
    ("Ketekunan", "Tidak apa-apa melangkah pelan, asal tidak berhenti.", TIM),
    ("Ketekunan", "Tak ada rotan, akar pun jadi.", "Peribahasa"),
    ("Ketekunan", "Jatuh tujuh kali, bangkit delapan kali.", "Pepatah Jepang"),
    ("Ketekunan", "Bukan seberapa cepat kamu sampai, tapi seberapa pantang menyerahnya kamu di jalan.", TIM),
    ("Ketekunan", "Hasil besar adalah tumpukan hari-hari biasa yang kamu selesaikan dengan baik.", TIM),
    ("Ketekunan", "Kamu tidak gagal, kamu sedang mengumpulkan cara yang belum berhasil.", TIM),
    ("Ketekunan", "Ulangi sampai paham. Tidak ada nilai tambah untuk yang paling cepat mengerti.", TIM),
    ("Ketekunan", "Pohon yang kuat tumbuh pelan dengan akar yang dalam.", TIM),
    ("Ketekunan", "Rasa capek adalah tanda kamu sedang bertumbuh, bukan tanda kamu harus berhenti.", TIM),
    ("Ketekunan", "Lakukan lagi, sedikit lebih baik dari kemarin.", TIM),
    ("Ketekunan", "Setiap kali kamu bertahan, otot ketekunanmu bertambah kuat.", TIM),
    ("Ketekunan", "Yang membedakan adalah mereka yang tetap duduk di meja belajar saat tidak ada yang melihat.", TIM),
    ("Ketekunan", "Bukit setinggi apa pun didaki dengan cara yang sama: satu langkah demi satu langkah.", TIM),
    ("Ketekunan", "Orang berhasil bukan yang tak pernah salah, melainkan yang tak berhenti belajar dari salahnya.", TIM),
    ("Ketekunan", "Jangan berhenti karena lambat, berhentilah hanya setelah sampai.", TIM),
    # --- Ujian ---
    ("Ujian", "Ujian bukan untuk menakutimu, tapi untuk menunjukkan apa yang sudah kamu pelajari.", TIM),
    ("Ujian", "Belajar sedikit tiap hari lebih ampuh daripada begadang semalam.", TIM),
    ("Ujian", "Tarik napas, baca soal pelan-pelan, percayalah pada persiapanmu.", TIM),
    ("Ujian", "Nilai adalah potret sesaat. Ilmu adalah koleksi seumur hidup.", TIM),
    ("Ujian", "Salah di latihan itu murah, salah di ujian itu mahal. Jadi, perbanyak latihan.", TIM),
    ("Ujian", "Kamu sudah sejauh ini. Satu ujian lagi tidak akan menghentikanmu.", TIM),
    ("Ujian", "Malam sebelum ujian, tidur lebih berguna daripada membaca ulang semuanya.", TIM),
    ("Ujian", "Jawab dulu soal yang kamu yakini, lalu kembali ke yang sulit.", TIM),
    ("Ujian", "Gugup itu wajar. Artinya kamu peduli pada hasilmu.", TIM),
    ("Ujian", "Kamu tidak perlu tahu semuanya, cukup tahu cara berpikir untuk menyelesaikannya.", TIM),
    ("Ujian", "Latihan soal adalah gladi resik terbaik sebelum hari H.", TIM),
    ("Ujian", "Ujian hanya mengukur satu hari. Usahamu selama berminggu-minggu tidak hilang karenanya.", TIM),
    ("Ujian", "Sarapan, bawa pensil cadangan, tarik napas. Kamu siap.", TIM),
    ("Ujian", "Kalau lupa, tenang dulu. Jawabannya sering muncul setelah satu napas dalam.", TIM),
    ("Ujian", "Nilai yang kurang bagus bukan vonis, hanya petunjuk bagian mana yang perlu dipelajari lagi.", TIM),
    ("Ujian", "Bangga pada usahamu, apa pun angka yang tertulis di kertas.", TIM),
    ("Ujian", "Rangkum pelajaran dengan kata-katamu sendiri. Kalau bisa menjelaskan, berarti sudah paham.", TIM),
    ("Ujian", "Persiapan terbaik adalah rutinitas kecil yang kamu jaga jauh sebelum ujian tiba.", TIM),
    ("Ujian", "Hasil ujian bisa diperbaiki, pelajaran dari kesalahan tidak akan sia-sia.", TIM),
    ("Ujian", "Hadapi ujian seperti menjawab pertanyaan teman: tenang, jujur, dan sebisamu.", TIM),
    # --- Istirahat ---
    ("Istirahat", "Istirahat bukan tanda menyerah, itu cara mengisi daya untuk bab berikutnya.", TIM),
    ("Istirahat", "Minum air, regangkan badan, lalu kembali dengan kepala yang lebih jernih.", TIM),
    ("Istirahat", "Tidur cukup adalah salah satu teknik belajar yang paling diremehkan.", TIM),
    ("Istirahat", "Hari yang berat boleh ditutup dengan secangkir teh dan satu hal yang kamu syukuri.", TIM),
    ("Istirahat", "Kamu manusia, bukan baterai tanpa batas. Isi ulang dengan baik.", TIM),
    ("Istirahat", "Langkah kecil yang dilakukan dengan tenang tetap sampai juga ke tujuan.", TIM),
    ("Istirahat", "Jalan kaki sepuluh menit bisa mengembalikan fokus yang tadi hilang.", TIM),
    ("Istirahat", "Mata lelah butuh melihat yang jauh. Pandang keluar jendela sejenak.", TIM),
    ("Istirahat", "Makan dengan layak. Otakmu bekerja lebih baik saat perutmu tenang.", TIM),
    ("Istirahat", "Kamu boleh berhenti sebentar tanpa merasa bersalah.", TIM),
    ("Istirahat", "Dengarkan lagu favoritmu, lalu kembali dengan hati yang lebih ringan.", TIM),
    ("Istirahat", "Tidur siang singkat bisa menjadi tombol reset yang manjur.", TIM),
    ("Istirahat", "Belajar keras dan istirahat cukup bukan dua pilihan, keduanya satu paket.", TIM),
    ("Istirahat", "Hari libur dari belajar juga bagian dari rencana belajar.", TIM),
    ("Istirahat", "Tarik napas empat hitungan, tahan, lalu hembuskan pelan. Ulangi tiga kali.", TIM),
    ("Istirahat", "Bercerita pada teman itu perlu. Beban yang dibagi terasa lebih kecil.", TIM),
    ("Istirahat", "Rawat dirimu seperti merawat sesuatu yang berharga, karena memang begitu.", TIM),
    ("Istirahat", "Matahari pagi dan segelas air hangat adalah awal hari yang sederhana namun baik.", TIM),
    ("Istirahat", "Lelah itu manusiawi. Yang penting kamu tahu kapan harus berhenti sejenak.", TIM),
    ("Istirahat", "Akhiri hari dengan menulis tiga hal kecil yang berhasil kamu lakukan.", TIM),
]
_URUTAN = [q[0] for q in QUOTES]
KATEGORI = ["Semua"] + sorted(set(_URUTAN), key=_URUTAN.index)

# ID stabil per kutipan (dari isi teksnya), supaya favorit di URL tetap benar walau daftar kutipan bertambah.
ID_KUTIPAN = [format(zlib.crc32(q[1].encode("utf-8")) & 0xFFFFFF, "06x") for q in QUOTES]
INDEKS_DARI_ID = {kid: i for i, kid in enumerate(ID_KUTIPAN)}

MISI = [
    "Baca satu kutipan",
    "Tulis satu target belajar",
    "Belajar 25 menit tanpa HP",
    "Minum air & regangkan badan",
]

TIPS = [
    ("Pomodoro 25/5", "Belajar penuh 25 menit, lalu istirahat 5 menit. Setelah empat putaran, ambil istirahat panjang 15–30 menit."),
    ("Active recall", "Tutup bukunya, lalu coba jelaskan ulang dengan kata-katamu sendiri. Mengingat aktif lebih kuat daripada sekadar membaca ulang."),
    ("Tidur & air putih", "Otak butuh tidur cukup dan tubuh yang terhidrasi untuk menyimpan apa yang baru kamu pelajari."),
]

# ----------------------------------------------------------------------------
# ASET VISUAL (SVG inline, tanpa file gambar eksternal)
# ----------------------------------------------------------------------------
def svg_uri(svg: str) -> str:
    return "data:image/svg+xml;utf8," + urlquote(svg.strip())


NOISE = svg_uri(
    "<svg xmlns='http://www.w3.org/2000/svg' width='160' height='160'>"
    "<filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.8' numOctaves='2' stitchTiles='stitch'/>"
    "<feColorMatrix values='0 0 0 0 .35  0 0 0 0 .25  0 0 0 0 .15  0 0 0 .16 0'/></filter>"
    "<rect width='100%' height='100%' filter='url(#n)'/></svg>"
)

FOTO = svg_uri(
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 300 230'>"
    "<defs><linearGradient id='s' x1='0' y1='0' x2='0' y2='1'>"
    "<stop offset='0' stop-color='#bcd6df'/><stop offset='1' stop-color='#f4e8cd'/></linearGradient></defs>"
    "<rect width='300' height='230' fill='url(#s)'/>"
    "<circle cx='228' cy='62' r='26' fill='#fbe9b7' opacity='.9'/>"
    "<ellipse cx='70' cy='52' rx='34' ry='9' fill='#fff' opacity='.7'/>"
    "<ellipse cx='95' cy='44' rx='24' ry='8' fill='#fff' opacity='.7'/>"
    "<path d='M0 140 C50 95 90 100 140 125 C190 85 250 90 300 120 L300 230 L0 230Z' fill='#8d9c6c'/>"
    "<path d='M0 175 C60 150 120 165 180 160 C230 156 270 165 300 172 L300 230 L0 230Z' fill='#6f8049'/>"
    "<circle cx='148' cy='150' r='7' fill='#3a312b'/>"
    "<rect x='142' y='157' width='13' height='34' rx='5' fill='#3a312b'/>"
    "<path d='M0 205 C80 195 200 215 300 200 L300 230 L0 230Z' fill='#5d6e3d'/></svg>"
)

BUNGA = svg_uri(
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 80 210' fill='none' stroke='#2b2622' "
    "stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'>"
    "<path d='M40 206 C37 160 45 118 40 74'/>"
    "<path d='M40 158 C20 148 12 132 10 118 C27 121 38 137 40 158Z'/>"
    "<path d='M41 130 C58 124 66 112 68 100 C52 102 43 114 41 130Z'/>"
    "<circle cx='40' cy='58' r='6'/>"
    "<path d='M40 52 C28 28 52 28 40 52 M46 58 C70 46 70 70 46 58 M40 64 C52 90 28 90 40 64 M34 58 C10 70 10 46 34 58'/>"
    "</svg>"
)

BINTANG = svg_uri(
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40' fill='none' stroke='#2b2622' "
    "stroke-width='2' stroke-linecap='round'>"
    "<path d='M20 3 L20 37 M3 20 L37 20 M8 8 L32 32 M32 8 L8 32'/></svg>"
)

HATI = svg_uri(
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 60 56' fill='none' stroke='#2b2622' "
    "stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'>"
    "<path d='M30 50 C6 34 4 14 17 9 C24 6 30 11 30 17 C30 11 37 6 44 9 C57 14 54 34 30 50Z'/>"
    "<path d='M30 3 L30 -1 M45 -2 L43 3 M16 -2 L18 3' transform='translate(0 4)'/></svg>"
)

SMILEY = svg_uri(
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'>"
    "<path d='M50 4 C76 3 97 24 96 51 C95 78 75 97 49 96 C22 95 3 76 4 49 C5 23 25 5 50 4Z' fill='#f4a9c1'/>"
    "<path d='M50 8 C73 8 92 27 91 50' fill='none' stroke='#fff' stroke-width='4' opacity='.45' stroke-linecap='round'/>"
    "<path d='M30 40 Q34 32 38 40' fill='none' stroke='#2b2622' stroke-width='4' stroke-linecap='round'/>"
    "<path d='M62 40 Q66 32 70 40' fill='none' stroke='#2b2622' stroke-width='4' stroke-linecap='round'/>"
    "<path d='M28 58 Q50 82 72 58' fill='none' stroke='#2b2622' stroke-width='4.5' stroke-linecap='round'/></svg>"
)

# ----------------------------------------------------------------------------
# CSS SCRAPBOOK
# ----------------------------------------------------------------------------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Caveat:wght@500;700&family=Patrick+Hand&family=Special+Elite&display=swap');

:root{
  --ink:#2b2622; --paper:#ece3cf; --kraft:#cfa97a; --kraft-dark:#b88f5e;
  --tape:rgba(236,226,196,.82); --accent:#c8553d;
  --hand:'Caveat',cursive; --body:'Patrick Hand',cursive; --type:'Special Elite',monospace;
}
.stApp{ background:url("__NOISE__"), var(--paper); color:var(--ink); }
header[data-testid="stHeader"]{ background:transparent; }
#MainMenu, footer{ visibility:hidden; }
.block-container{ max-width:1120px; margin-left:auto; margin-right:auto; padding-top:1.2rem; padding-bottom:3rem; }
.stApp p, .stApp label, .stApp li{ font-family:var(--body); }

/* ---------- header ---------- */
.brand{ font-family:var(--hand); font-weight:700; font-size:2rem; line-height:.9; color:var(--ink); }
.date-chip-wrap{ text-align:right; }
.date-chip{ display:inline-block; font-family:var(--type); font-size:.8rem; background:#fff8e6; padding:.35rem .8rem;
  border:1.5px solid var(--ink); border-radius:999px; transform:rotate(-1.5deg); }
.topline{ border-bottom:2px dashed rgba(43,38,34,.35); margin:.5rem 0 1.6rem; }

/* ---------- kertas kraft ---------- */
.kraft-wrap{ position:relative; transform:rotate(-1.2deg); filter:drop-shadow(4px 8px 7px rgba(70,45,20,.30)); margin:.6rem 0 1.4rem; }
.kraft{ position:relative; background:url("__NOISE__"), linear-gradient(135deg,#d6b184,#c49c6c);
  padding:2.4rem 2.2rem 2rem 5.6rem; min-height:330px;
  clip-path:polygon(0 2%,3% 0,8% 1.5%,14% 0,22% 1%,30% 0,40% 1.6%,50% 0,60% 1%,70% 0,80% 1.6%,90% 0,100% 1%,99% 30%,100% 60%,98.6% 100%,90% 99%,80% 100%,70% 98.6%,60% 100%,50% 99%,40% 100%,30% 98.6%,20% 100%,10% 99%,0 100%,1% 70%,0 40%); }
.kraft.plain{ padding-left:2.2rem; min-height:0; }
.tape{ position:absolute; width:128px; height:32px; background:var(--tape); z-index:3; box-shadow:0 1px 3px rgba(0,0,0,.18);
  clip-path:polygon(0 0,100% 0,98% 25%,100% 50%,98% 75%,100% 100%,0 100%,2% 75%,0 50%,2% 25%); }
.tape.t1{ top:-12px; left:42%; transform:rotate(-4deg); }
.tape.t2{ bottom:-10px; right:10%; transform:rotate(5deg); width:100px; background:rgba(244,169,193,.65); }
.mode-tag{ display:inline-block; font-family:var(--type); font-size:.74rem; letter-spacing:.12em; text-transform:uppercase;
  background:#fff8e6; padding:.25rem .7rem; transform:rotate(-1deg); box-shadow:1px 2px 3px rgba(0,0,0,.18); }
.quote{ font-family:var(--hand); font-weight:700; font-size:clamp(1.9rem,3.4vw,3rem); line-height:1.08; margin:1.1rem 0 .9rem; color:#2b2018; }
.rule{ width:210px; height:5px; background:var(--ink); border-radius:3px; transform:rotate(-.6deg); margin-bottom:.9rem; }
.src{ font-family:var(--type); font-size:.9rem; color:#3b2f25; }
.doodle-heart{ position:absolute; right:2rem; bottom:1.3rem; width:62px; transform:rotate(-9deg); opacity:.9; pointer-events:none; }
/* Bunga berukuran tetap di pojok kiri bawah, tidak ikut melebar saat kutipan panjang */
.doodle-flower{ position:absolute; left:1rem; bottom:1.4rem; width:52px; height:auto; opacity:.95; pointer-events:none; }
.sticker{ position:absolute; top:-26px; right:-18px; width:78px; z-index:4; transform:rotate(12deg); filter:drop-shadow(2px 3px 3px rgba(0,0,0,.25)); }
.doodle-star{ position:absolute; right:-10px; bottom:34%; width:44px; z-index:4; }

/* ---------- polaroid ---------- */
.polaroid-wrap{ position:relative; transform:rotate(2.4deg); margin:1rem 0 1.6rem; padding:0 .6rem; }
.polaroid{ background:#fffdf7; padding:12px 12px 14px; box-shadow:3px 7px 14px rgba(60,40,20,.32); }
.polaroid img{ width:100%; display:block; border:1px solid rgba(0,0,0,.08); }
.polaroid .cap{ font-family:var(--hand); font-size:1.45rem; text-align:center; padding-top:.5rem; color:var(--ink); }
.tape.t3{ top:-14px; left:30%; transform:rotate(3deg); }
.note-small{ position:relative; margin:-14px 0 0 -4px; width:82%; background:#d8c9a4 url("__NOISE__"); padding:.8rem 1rem;
  transform:rotate(-2.5deg); box-shadow:2px 4px 8px rgba(60,40,20,.28); font-family:var(--hand); font-size:1.35rem; line-height:1.1; }
.note-small small{ display:block; font-family:var(--type); font-size:.72rem; text-align:right; margin-top:.3rem; }

/* ---------- misi (kertas bergaris) ---------- */
.st-key-misi, .st-key-misipage{ background:repeating-linear-gradient(#fffdf6 0,#fffdf6 31px,#c9d8ea 31px,#c9d8ea 32px);
  border-left:3px solid #e8a0a0; padding:.9rem 1rem .8rem 1.2rem; transform:rotate(-1.4deg);
  box-shadow:2px 5px 10px rgba(60,40,20,.25); clip-path:polygon(0 0,100% 2%,99% 100%,3% 98%); margin-top:.4rem; }
.st-key-misipage{ transform:rotate(-.6deg); padding:1.2rem 1.6rem 1rem 1.8rem; }
.misi-title{ font-family:var(--hand); font-weight:700; font-size:1.7rem; line-height:1; margin-bottom:.3rem; }
.st-key-misi label p, .st-key-misipage label p{ font-family:var(--hand) !important; font-size:1.4rem !important; line-height:1.05; color:var(--ink); }
.st-key-misi [data-testid="stCheckbox"], .st-key-misipage [data-testid="stCheckbox"]{ margin-bottom:-.35rem; }
.misi-done{ font-family:var(--hand); font-size:1.4rem; color:var(--accent); }
.progress{ height:20px; border:2px solid var(--ink); border-radius:12px; background:#fff8e6; overflow:hidden; margin:.3rem 0 .5rem; }
.progress>div{ height:100%; background:repeating-linear-gradient(45deg,#c8553d 0 10px,#d9705a 10px 20px); transition:width .3s; }
.progress-label{ font-family:var(--type); font-size:.85rem; }

/* ---------- kontrol ---------- */
.stButton>button, .stDownloadButton>button{
  background:var(--ink); color:#f4ecd8; border:2px solid var(--ink); border-radius:6px; padding:.55rem 1rem;
  font-family:var(--type); letter-spacing:.06em; box-shadow:3px 3px 0 rgba(43,38,34,.25); transition:transform .12s, box-shadow .12s; width:100%; }
.stButton>button:hover, .stDownloadButton>button:hover{ background:#4a403a; color:#fff; border-color:var(--ink); transform:translate(-1px,-2px); box-shadow:5px 6px 0 rgba(43,38,34,.25); }
.stButton>button:active{ transform:translate(1px,1px); box-shadow:1px 1px 0 rgba(43,38,34,.25); }
.stButton>button p, .stDownloadButton>button p{ font-family:var(--type) !important; color:inherit !important; }
/* Teks tombol boleh turun baris (tidak terpotong "..."), tinggi seragam, lebar penuh kolom */
[data-testid="stButton"], [data-testid="stDownloadButton"]{ width:100%; }
.stButton>button, .stDownloadButton>button{ min-height:3.1rem; height:auto; padding:.5rem .7rem; font-size:.88rem; letter-spacing:.03em; line-height:1.15; }
.stButton>button, .stButton>button *, .stDownloadButton>button, .stDownloadButton>button *{
  white-space:normal !important; overflow:visible !important; text-overflow:clip !important; }
.stButton>button[data-testid="stBaseButton-primary"]{ background:var(--accent); border-color:var(--ink); }
/* Label di atas input ("Apa yang ingin kamu selesaikan hari ini?") */
.stSelectbox label p, .stTextInput label p{ font-family:var(--type) !important; font-size:.85rem; letter-spacing:.05em; color:var(--ink) !important; }
.stSelectbox div[data-baseweb="select"]>div{ background:#fff8e6; border:2px solid var(--ink); border-radius:6px; font-family:var(--body); font-size:1.05rem; color:var(--ink); }
/* Kolom isian: warna latar & teks yang diketik */
.stTextInput input{ background:#fff8e6; border:2px solid var(--ink); border-radius:6px; font-family:var(--body); font-size:1.1rem; color:var(--ink) !important; }
/* Teks placeholder ("contoh: selesaikan 10 soal Matematika") */
.stTextInput input::placeholder{ color:#8a7a68 !important; opacity:1; }

.hint{ font-family:var(--type); font-size:.78rem; opacity:.8; margin-top:.5rem; }

/* ---------- kotak peringatan/info ---------- */
[data-testid="stAlert"]{ background:#fff1a8 !important; border:2px dashed var(--ink) !important; border-radius:6px !important; }
[data-testid="stAlert"], [data-testid="stAlert"] *{ color:var(--ink) !important; font-family:var(--body); }

/* ---------- navigasi (tombol tampil seperti menu teks) ---------- */
.st-key-nav .stButton>button{
  background:transparent !important; color:var(--ink) !important; border:none !important;
  border-bottom:2px solid transparent !important; border-radius:0 !important;
  box-shadow:none !important; transform:none !important; padding:.35rem .9rem; min-height:0 !important; width:auto; }
.st-key-nav .stButton>button p{ font-size:.82rem; letter-spacing:.1em; text-transform:uppercase; white-space:nowrap !important; }
.st-key-nav [data-testid="stHorizontalBlock"]{ flex-wrap:wrap; justify-content:center; gap:.2rem .4rem !important; }
.st-key-nav [data-testid="stColumn"], .st-key-nav [data-testid="column"]{ flex:0 0 auto !important; width:auto !important; min-width:0 !important; }
.st-key-nav [data-testid="stButton"]{ width:auto; }
.st-key-nav .stButton>button:hover{ background:rgba(43,38,34,.07) !important; }
.st-key-nav .stButton>button[data-testid="stBaseButton-primary"]{ border-bottom-color:var(--accent) !important; }
.st-key-nav .stButton>button[data-testid="stBaseButton-primary"] p{ font-weight:700; }

/* ---------- halaman umum ---------- */
.section-title{ font-family:var(--hand); font-weight:700; font-size:2.6rem; margin:.4rem 0 .1rem; }
.section-sub{ font-family:var(--type); font-size:.85rem; margin-bottom:1.1rem; opacity:.8; }
.sticky{ position:relative; padding:1.5rem 1.1rem 1rem; box-shadow:2px 5px 10px rgba(60,40,20,.25); min-height:150px; margin-bottom:.8rem; }
.sticky::before{ content:""; position:absolute; top:-10px; left:38%; width:70px; height:22px; background:var(--tape); transform:rotate(-3deg); box-shadow:0 1px 2px rgba(0,0,0,.15); }
.sticky .q{ font-family:var(--hand); font-size:1.55rem; line-height:1.08; font-weight:500; }
.sticky .t{ font-family:var(--hand); font-size:1.7rem; font-weight:700; line-height:1; margin-bottom:.3rem; }
.sticky .b{ font-family:var(--body); font-size:1.08rem; line-height:1.3; }
.sticky .s{ font-family:var(--type); font-size:.72rem; margin-top:.6rem; opacity:.75; }
.empty{ border:2.5px dashed rgba(43,38,34,.45); padding:1.6rem; text-align:center; font-family:var(--hand); font-size:1.6rem; transform:rotate(-.6deg); background:rgba(255,253,246,.4); }

.paper{ position:relative; background:#fffdf6; padding:1.5rem 1.7rem 1.2rem; box-shadow:2px 5px 12px rgba(60,40,20,.25); margin-bottom:1.8rem; }
.paper.taped::before{ content:""; position:absolute; top:-12px; left:40%; width:100px; height:26px; background:var(--tape); transform:rotate(-3deg); box-shadow:0 1px 2px rgba(0,0,0,.15); }
.paper h3{ font-family:var(--hand); font-size:2.1rem; margin:0 0 .4rem; font-weight:700; line-height:1; }
.paper p, .paper li{ font-family:var(--body); font-size:1.15rem; line-height:1.4; }
.paper ol, .paper ul{ padding-left:1.4rem; margin:.2rem 0 .2rem; }
.paper.kraftbg{ background:url("__NOISE__"), #d6b184; }
.chips span{ display:inline-block; font-family:var(--type); font-size:.78rem; border:1.5px solid var(--ink); border-radius:999px;
  padding:.15rem .7rem; margin:.2rem .25rem .2rem 0; background:#fff8e6; }

.footer{ margin-top:2.6rem; padding-top:1rem; border-top:2px dashed rgba(43,38,34,.35); text-align:center; font-family:var(--type); font-size:.78rem; opacity:.8; }

@media (max-width:640px){ .kraft{ padding-left:3.8rem; } .kraft.plain{ padding-left:1.4rem; } .doodle-flower{ width:34px; left:.6rem; opacity:.6; } .date-chip-wrap{ text-align:left; } }
</style>
""".replace("__NOISE__", NOISE)

# ----------------------------------------------------------------------------
# LOGIKA & STATE
# ----------------------------------------------------------------------------
def tanggal_wib() -> datetime:
    return datetime.now(WIB)


def format_tanggal(d: datetime) -> str:
    return f"{HARI[d.weekday()]}, {d.day} {BULAN[d.month - 1]} {d.year}"


def kutipan_hari_ini() -> int:
    """Indeks kutipan harian: sama sepanjang hari, berganti tiap hari (zona WIB)."""
    return random.Random(tanggal_wib().date().toordinal()).randrange(len(QUOTES))


def favorit_dari_url() -> list[int]:
    """Baca daftar favorit dari parameter ?fav=... pada URL (bertahan saat halaman di-refresh)."""
    hasil: list[int] = []
    for kid in st.query_params.get("fav", "").split("."):
        i = INDEKS_DARI_ID.get(kid)
        if i is not None and i not in hasil:
            hasil.append(i)
    return hasil


def sinkron_url() -> None:
    """Tulis favorit saat ini ke URL."""
    favs: list[int] = st.session_state.favs
    if favs:
        st.query_params["fav"] = ".".join(ID_KUTIPAN[i] for i in favs)
    elif "fav" in st.query_params:
        del st.query_params["fav"]


def init_state() -> None:
    ss = st.session_state
    ss.setdefault("qid", kutipan_hari_ini())
    ss.setdefault("mode", "Kutipan Hari Ini")
    if "favs" not in ss:
        ss.favs = favorit_dari_url()
    ss.setdefault("halaman", "Kutipan")
    ss.setdefault("kat_pilih", "Semua")
    ss.setdefault("gaya_png", SESUAI)
    ss.setdefault("target", "")
    # Misi di-reset otomatis setiap ganti hari (WIB)
    hari_ini = tanggal_wib().date().isoformat()
    if ss.get("misi_tanggal") != hari_ini:
        ss.misi_tanggal = hari_ini
        kosongkan_misi()


def h(markup: str) -> str:
    """Rapatkan HTML jadi satu baris agar tidak dianggap blok kode oleh Markdown."""
    return " ".join(line.strip() for line in markup.splitlines() if line.strip())


# ---- callbacks ----
def buka_halaman(nama: str) -> None:
    st.session_state.halaman = nama


def aksi_hari_ini() -> None:
    st.session_state.qid = kutipan_hari_ini()
    st.session_state.mode = "Kutipan Hari Ini"


def aksi_acak() -> None:
    kategori = st.session_state.kat_pilih
    pool = [i for i, q in enumerate(QUOTES) if kategori == "Semua" or q[0] == kategori]
    pilihan = [i for i in pool if i != st.session_state.qid] or pool
    st.session_state.qid = random.choice(pilihan)
    st.session_state.mode = "Kutipan Acak"


def simpan_kategori() -> None:
    st.session_state.kat_pilih = st.session_state.kategori_widget


def aksi_favorit() -> None:
    favs: list[int] = st.session_state.favs
    qid = st.session_state.qid
    if qid in favs:
        favs.remove(qid)
    else:
        favs.append(qid)
    sinkron_url()


def aksi_lepas(qid: int) -> None:
    if qid in st.session_state.favs:
        st.session_state.favs.remove(qid)
    sinkron_url()


def aksi_kosongkan() -> None:
    st.session_state.favs = []
    sinkron_url()


def ubah_misi(i: int, key: str) -> None:
    st.session_state.misi[i] = st.session_state[key]


def simpan_target(key: str) -> None:
    st.session_state.target = st.session_state[key].strip()


def kosongkan_misi() -> None:
    """Kosongkan misi dan target, termasuk status kotak centang dan kolom teks di layar.

    Widget Streamlit yang punya key menyimpan statusnya sendiri, jadi mengubah
    st.session_state.misi saja tidak cukup: key widgetnya harus ikut di-reset.
    """
    ss = st.session_state
    ss.misi = [False] * len(MISI)
    ss.target = ""
    for prefix in ("home_misi", "page_misi"):
        for i in range(len(MISI)):
            key = f"{prefix}_{i}"
            if key in ss:
                ss[key] = False
    if "target_widget" in ss:
        ss["target_widget"] = ""


def reset_misi() -> None:
    kosongkan_misi()


# ----------------------------------------------------------------------------
# UNDUH PNG TRANSPARAN
# ----------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def png_bytes(qid: int, gaya: str) -> bytes:
    _, teks, sumber = QUOTES[qid]
    return buat_png_kutipan(teks, sumber, gaya)


def simpan_gaya(key: str) -> None:
    st.session_state.gaya_png = st.session_state[key]


def pilih_gaya(key: str) -> None:
    st.selectbox(
        "Gaya PNG (latar transparan)",
        GAYA_PILIHAN,
        index=GAYA_PILIHAN.index(st.session_state.gaya_png) if st.session_state.gaya_png in GAYA_PILIHAN else 0,
        key=key,
        on_change=simpan_gaya,
        args=(key,),
    )


def tombol_png(qid: int, key: str, label: str = "Unduh PNG", posisi: int = 0) -> None:
    gaya = st.session_state.gaya_png
    if gaya == SESUAI:  # samakan dengan warna tempelan di layar
        gaya = NAMA_STICKY[posisi % len(NAMA_STICKY)]
    try:
        data = png_bytes(qid, gaya)
    except Exception:
        st.warning("PNG gagal dibuat.")
        return
    st.download_button(label, data=data, file_name=f"kutipan-{qid + 1}.png", mime="image/png", key=key)


# ----------------------------------------------------------------------------
# KOMPONEN BERSAMA
# ----------------------------------------------------------------------------
def render_header() -> None:
    aktif = st.session_state.halaman
    jumlah_fav = len(st.session_state.favs)

    kiri, tengah, kanan = st.columns([1.1, 3.4, 1.5], vertical_alignment="center")
    kiri.markdown('<div class="brand">Catatan<br>Semangat</div>', unsafe_allow_html=True)
    with tengah:
        with st.container(key="nav"):
            kolom = st.columns(len(HALAMAN))
            for col, nama in zip(kolom, HALAMAN):
                label = f"{nama} ({jumlah_fav})" if nama == "Favorit" and jumlah_fav else nama
                col.button(
                    label,
                    key=f"nav_{nama}",
                    on_click=buka_halaman,
                    args=(nama,),
                    type="primary" if nama == aktif else "secondary",
                )
    kanan.markdown(
        f'<div class="date-chip-wrap"><span class="date-chip">{format_tanggal(tanggal_wib())}</span></div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="topline"></div>', unsafe_allow_html=True)


def render_checklist(prefix: str) -> None:
    """Checklist misi. Status disimpan di st.session_state.misi agar tidak hilang saat pindah halaman."""
    for i, teks in enumerate(MISI):
        key = f"{prefix}_{i}"
        st.checkbox(teks, value=st.session_state.misi[i], key=key, on_change=ubah_misi, args=(i, key))


def render_polaroid(keterangan: str | None = None) -> None:
    d = tanggal_wib()
    cap = keterangan or f"{d.day} {BULAN[d.month - 1]} &middot; hari yang baik untuk belajar"
    st.markdown(
        h(f"""
        <div class="polaroid-wrap">
          <div class="tape t3"></div>
          <div class="polaroid">
            <img src="{FOTO}" alt="Ilustrasi pemandangan">
            <div class="cap">{cap}</div>
          </div>
          <div class="note-small">&ldquo;Hal kecil yang rutin, hasilnya besar.&rdquo;<small>&mdash; {TIM}</small></div>
        </div>"""),
        unsafe_allow_html=True,
    )


def render_footer() -> None:
    st.markdown(
        f'<div class="footer">Dibuat dengan Python &amp; Streamlit oleh {html.escape(NAMA_PEMBUAT)} '
        f'&middot; ✎ kumpulkan semangat, bukan alasan</div>',
        unsafe_allow_html=True,
    )


# ----------------------------------------------------------------------------
# HALAMAN 1: KUTIPAN
# ----------------------------------------------------------------------------
def render_kutipan_utama() -> None:
    _, teks, sumber = QUOTES[st.session_state.qid]
    st.markdown(
        h(f"""
        <div class="kraft-wrap">
          <div class="tape t1"></div>
          <div class="kraft">
            <img class="doodle-flower" src="{BUNGA}" alt="">
            <span class="mode-tag">{html.escape(st.session_state.mode)}</span>
            <div class="quote">&ldquo;{html.escape(teks)}&rdquo;</div>
            <div class="rule"></div>
            <div class="src">&mdash; {html.escape(sumber)}</div>
            <img class="doodle-heart" src="{HATI}" alt="">
          </div>
          <div class="tape t2"></div>
          <img class="sticker" src="{SMILEY}" alt="">
          <img class="doodle-star" src="{BINTANG}" alt="">
        </div>"""),
        unsafe_allow_html=True,
    )


def render_kontrol() -> None:
    st.selectbox(
        "Pilih suasana belajarmu",
        KATEGORI,
        index=KATEGORI.index(st.session_state.kat_pilih),
        key="kategori_widget",
        on_change=simpan_kategori,
    )
    c1, c2, c3 = st.columns(3)
    c1.button("Kutipan Hari Ini", on_click=aksi_hari_ini, key="btn_hari_ini")
    c2.button("Acak Kutipan", on_click=aksi_acak, type="primary", key="btn_acak")
    sudah = st.session_state.qid in st.session_state.favs
    c3.button(
        "Lepas dari Favorit" if sudah else "Simpan ke Favorit",
        on_click=aksi_favorit,
        key="btn_fav",
    )


def halaman_kutipan() -> None:
    kiri, kanan = st.columns([1.25, 1], gap="large")
    with kiri:
        render_kutipan_utama()
        render_kontrol()
    with kanan:
        render_polaroid()
        with st.container(key="misi"):
            st.markdown('<div class="misi-title">Misi hari ini:</div>', unsafe_allow_html=True)
            render_checklist("home_misi")
            if all(st.session_state.misi):
                st.markdown('<div class="misi-done">Semua misi selesai, keren! ✿</div>', unsafe_allow_html=True)


# ----------------------------------------------------------------------------
# HALAMAN 2: MISI
# ----------------------------------------------------------------------------
def halaman_misi() -> None:
    selesai = sum(st.session_state.misi)
    total = len(MISI)
    persen = int(selesai / total * 100)

    st.markdown('<div class="section-title">Misi Hari Ini</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">Empat langkah kecil supaya hari belajarmu terasa berhasil. '
        'Misi di-reset otomatis setiap ganti hari.</div>',
        unsafe_allow_html=True,
    )

    kiri, kanan = st.columns([1.2, 1], gap="large")
    with kiri:
        with st.container(key="misipage"):
            st.markdown('<div class="misi-title">Checklist belajar</div>', unsafe_allow_html=True)
            render_checklist("page_misi")
        st.write("")
        st.markdown(
            h(f"""
            <div class="progress-label">Progres: {selesai} dari {total} misi selesai ({persen}%)</div>
            <div class="progress"><div style="width:{persen}%"></div></div>"""),
            unsafe_allow_html=True,
        )
        if selesai == total:
            st.markdown('<div class="misi-done">Semua misi selesai. Kamu hebat hari ini! ✿</div>', unsafe_allow_html=True)
        st.button("Reset Misi", on_click=reset_misi, key="reset_misi")

    with kanan:
        st.markdown('<div class="section-title" style="font-size:2rem">Target belajarku</div>', unsafe_allow_html=True)
        st.text_input(
            "Apa yang ingin kamu selesaikan hari ini?",
            value=st.session_state.target,
            key="target_widget",
            max_chars=80,
            placeholder="contoh: selesaikan 10 soal Matematika",
            on_change=simpan_target,
            args=("target_widget",),
        )
        if st.session_state.target:
            st.markdown(
                h(f"""
                <div class="sticky" style="background:#fff1a8;transform:rotate(1.6deg);min-height:0">
                  <div class="s" style="margin:0 0 .3rem">TARGET HARI INI</div>
                  <div class="q">{html.escape(st.session_state.target)}</div>
                </div>"""),
                unsafe_allow_html=True,
            )
        else:
            st.markdown('<div class="empty" style="font-size:1.3rem">Tulis targetmu, lalu tekan Enter ✎</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-title" style="font-size:2.2rem;margin-top:1.8rem">Tips belajar</div>', unsafe_allow_html=True)
    kolom = st.columns(3, gap="large")
    warna = ["#d3ebd9", "#ffd3de", "#d1e2f7"]
    putar = [-1.5, 1.2, -0.8]
    for i, (judul, isi) in enumerate(TIPS):
        with kolom[i]:
            st.markdown(
                h(f"""
                <div class="sticky" style="background:{warna[i]};transform:rotate({putar[i]}deg)">
                  <div class="t">{html.escape(judul)}</div>
                  <div class="b">{html.escape(isi)}</div>
                </div>"""),
                unsafe_allow_html=True,
            )


# ----------------------------------------------------------------------------
# HALAMAN 3: FAVORIT
# ----------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def pdf_favorit_bytes(ids: tuple[int, ...], nama: str, tanggal: str, tanggal_singkat: str) -> bytes:
    items = [(i + 1, *QUOTES[i]) for i in ids]
    return buat_pdf_favorit(items, nama, tanggal, tanggal_singkat)


STICKY_WARNA = ["#fff1a8", "#ffd3de", "#d3ebd9", "#d1e2f7"]
STICKY_PUTAR = [-2.0, 1.6, -1.1, 2.4]


def halaman_favorit() -> None:
    st.markdown('<div class="section-title">Tempelan Favorit</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">Favoritmu tersimpan di tautan halaman ini, jadi tetap ada saat di-refresh. Simpan (bookmark) tautannya untuk membukanya lagi nanti.</div>',
        unsafe_allow_html=True,
    )
    favs: list[int] = st.session_state.favs
    if not favs:
        st.markdown(
            '<div class="empty">Belum ada yang ditempel. Buka halaman Kutipan, lalu tekan &ldquo;Simpan ke Favorit&rdquo; ✎</div>',
            unsafe_allow_html=True,
        )
        st.write("")
        st.button("Ke halaman Kutipan", on_click=buka_halaman, args=("Kutipan",), key="ke_kutipan")
        return

    if buat_png_kutipan is not None:
        gaya_kol, _ = st.columns([1, 2])
        with gaya_kol:
            pilih_gaya("gaya_widget_favorit")

    for baris in range(0, len(favs), 3):
        kolom = st.columns(3, gap="large")
        for offset, qid in enumerate(favs[baris:baris + 3]):
            pos = baris + offset
            _, teks, sumber = QUOTES[qid]
            with kolom[offset]:
                st.markdown(
                    h(f"""
                    <div class="sticky" style="background:{STICKY_WARNA[pos % 4]};transform:rotate({STICKY_PUTAR[pos % 4]}deg)">
                      <div class="q">{html.escape(teks)}</div>
                      <div class="s">&mdash; {html.escape(sumber)}</div>
                    </div>"""),
                    unsafe_allow_html=True,
                )
                tb1, tb2 = st.columns(2)
                tb1.button("Lepas", key=f"lepas_{qid}", on_click=aksi_lepas, args=(qid,))
                if buat_png_kutipan is not None:
                    with tb2:
                        tombol_png(qid, f"png_{qid}", "PNG", pos)

    st.write("")
    d1, d2, d3 = st.columns(3)

    # --- PDF bergaya scrapbook ---
    if buat_pdf_favorit is None:
        if "pdf_favorit" in GALAT_PDF:
            d1.warning("File pdf_favorit.py tidak ditemukan. Pastikan namanya persis pdf_favorit.py dan satu folder dengan app.py.")
        else:
            d1.warning("Paket reportlab belum terpasang. Jalankan: py -m pip install \"reportlab<5\" \"pillow<13\"")
    else:
        try:
            d = tanggal_wib()
            pdf = pdf_favorit_bytes(tuple(favs), NAMA_PEMBUAT, format_tanggal(d), f"{d.day} {BULAN[d.month - 1]}")
            d1.download_button(
                "Unduh Favorit (.pdf)",
                data=pdf,
                file_name="kutipan_favorit.pdf",
                mime="application/pdf",
                type="primary",
                key="unduh_pdf",
            )
        except Exception:
            d1.warning("PDF gagal dibuat. Coba lagi atau gunakan unduhan .txt.")

    # --- teks polos ---
    isi = "CATATAN SEMANGAT - KUTIPAN FAVORIT\n" + "=" * 36 + "\n\n"
    for n, qid in enumerate(favs, 1):
        _, teks, sumber = QUOTES[qid]
        isi += f"{n}. \"{teks}\"\n   - {sumber}\n\n"
    d2.download_button(
        "Unduh Favorit (.txt)",
        data=isi,
        file_name="kutipan_favorit.txt",
        mime="text/plain",
        key="unduh_fav",
    )
    d3.button("Kosongkan Tempelan", on_click=aksi_kosongkan, key="kosongkan")


# ----------------------------------------------------------------------------
# HALAMAN 4: TENTANG
# ----------------------------------------------------------------------------
def halaman_tentang() -> None:
    st.markdown('<div class="section-title">Tentang Catatan Semangat</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">Sedikit cerita di balik halaman-halaman yang kamu lihat.</div>',
        unsafe_allow_html=True,
    )

    kiri, kanan = st.columns([1.3, 1], gap="large")
    with kiri:
        st.markdown(
            h(f"""
            <div class="kraft-wrap" style="transform:rotate(-.8deg)">
              <div class="tape t1"></div>
              <div class="kraft plain">
                <span class="mode-tag">Apa ini?</span>
                <p style="font-family:var(--hand);font-size:1.9rem;font-weight:700;line-height:1.15;margin:.9rem 0 .4rem">
                  Satu kutipan kecil untuk menemani belajarmu, setiap hari.</p>
                <p style="font-size:1.15rem;line-height:1.4;margin:0">
                  Catatan Semangat adalah aplikasi web sederhana yang memberi kutipan motivasi belajar,
                  baik kutipan harian yang berganti tiap hari maupun kutipan acak kapan pun kamu butuh dorongan.
                  Aplikasi ini dibuat untuk memberikan kalimat motivasi agar bisa terus semangat dalam belajar melalui "Generator Kutipan Motivasi Belajar Harian Acak".</p>
              </div>
            </div>"""),
            unsafe_allow_html=True,
        )

        st.markdown(
            h("""
            <div class="paper taped">
              <h3>Cara memakainya</h3>
              <ol>
                <li>Buka halaman <b>Kutipan</b> untuk melihat kutipan hari ini.</li>
                <li>Pilih suasana belajar (Semangat, Fokus, Ketekunan, Ujian, atau Istirahat), lalu tekan <b>Acak Kutipan</b>.</li>
                <li>Suka dengan kutipannya? Tekan <b>Simpan ke Favorit</b>.</li>
                <li>Buka <b>Misi</b> untuk mencentang tugas kecil dan menulis target belajarmu.</li>
                <li>Di <b>Favorit</b>, kamu bisa melepas kutipan atau mengunduhnya sebagai PDF atau file .txt.</li>
                <li>Mau menempelkan kutipan di tempat lain? Di <b>Favorit</b>, tekan <b>PNG</b> pada tempelan untuk mengunduh gambar tanpa latar.</li>
              </ol>
            </div>"""),
            unsafe_allow_html=True,
        )

        st.markdown(
            h("""
            <div class="paper">
              <h3>Cara kerja kutipan harian</h3>
              <p>Tanggal hari ini (zona waktu WIB) dipakai sebagai patokan untuk memilih satu kutipan.
              Jadi semua orang yang membuka aplikasi pada hari yang sama melihat kutipan harian yang sama,
              dan besoknya otomatis berganti. Tombol <b>Acak Kutipan</b> memilih kutipan secara acak
              dan tidak akan mengulang kutipan yang sedang tampil.</p>
            </div>"""),
            unsafe_allow_html=True,
        )

    with kanan:
        render_polaroid("catatan kecil, semangat besar")
        st.markdown(
            h(f"""
            <div class="paper taped" style="transform:rotate(1.2deg)">
              <h3>Dibuat dengan</h3>
              <div class="chips">
                <span>Python</span><span>Streamlit</span><span>CSS kustom</span>
                <span>SVG inline</span><span>Google Fonts</span><span>GitHub</span>
              </div>
              <p style="margin-top:.6rem">Dipublikasikan lewat Streamlit Community Cloud.</p>
            </div>"""),
            unsafe_allow_html=True,
        )
        st.markdown(
            h(f"""
            <div class="paper" style="background:#fff1a8;transform:rotate(-1.6deg)">
              <h3>Pembuat</h3>
              <p>Dibuat oleh <b>{html.escape(NAMA_PEMBUAT)}</b>.</p>
            </div>"""),
            unsafe_allow_html=True,
        )
        st.markdown(
            h(f"""
            <div class="paper" style="background:#d3ebd9;transform:rotate(1deg)">
              <h3>Catatan</h3>
              <ul>
                <li>Aplikasi memuat {len(QUOTES)} kutipan: peribahasa, pantun lama, pepatah, dan tulisan orisinal.</li>
                <li>Favorit tersimpan di tautan halaman, jadi tetap ada saat di-refresh (simpan tautannya agar bisa dibuka lagi). Misi dan target hanya tersimpan selama sesi dan di-reset tiap hari.</li>
              </ul>
            </div>"""),
            unsafe_allow_html=True,
        )


# ----------------------------------------------------------------------------
# MAIN
# ----------------------------------------------------------------------------
HALAMAN_FUNGSI = {
    "Kutipan": halaman_kutipan,
    "Misi": halaman_misi,
    "Favorit": halaman_favorit,
    "Tentang": halaman_tentang,
}


def main() -> None:
    init_state()
    st.markdown(CSS, unsafe_allow_html=True)
    render_header()
    HALAMAN_FUNGSI[st.session_state.halaman]()
    render_footer()


main()