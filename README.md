# ✏️ Catatan Semangat — Generator Kutipan Motivasi Belajar

Aplikasi web berbasis **Python + Streamlit** yang menampilkan kutipan motivasi belajar harian maupun acak, dengan tampilan **scrapbook** (kertas kraft, polaroid, selotip, sticky note, tulisan tangan).

## Fitur

- **Kutipan Hari Ini**: berganti otomatis tiap hari (zona waktu WIB), sama sepanjang hari.
- **Acak Kutipan**: pilih acak, bisa difilter per suasana belajar (Semangat, Fokus, Ketekunan, Ujian, Istirahat).
- **Unduh PNG transparan** (tanpa latar): sticky note berwarna, kertas kraft, atau teks saja (hitam/putih), siap ditempel di mana saja.
- **Favorit**: simpan kutipan sebagai sticky note, lepas satu per satu atau kosongkan semua.
- **Unduh Favorit** sebagai **PDF bergaya scrapbook** (sampul kraft + polaroid, lalu sticky note berwarna, 6 per halaman) atau `.txt`.
- **4 halaman** lewat menu atas: **Kutipan**, **Misi**, **Favorit**, **Tentang**.
- **Misi Hari Ini**: checklist 4 langkah + bar progres + target belajar pribadi (reset otomatis tiap hari).
- **Tips belajar**: Pomodoro, active recall, tidur & air putih.
- 100 kutipan (peribahasa, pantun lama, dan tulisan orisinal), mudah ditambah lewat list `QUOTES` di `app.py`.

## Menjalankan di komputer

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |  macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Struktur proyek

```
.
├── app.py
├── pdf_favorit.py        # pembuat PDF (reportlab)
├── png_kutipan.py        # pembuat PNG transparan (Pillow)
├── fonts/                # font untuk PNG/PDF (Crimson Text & Anonymous Pro disertakan, lisensi OFL)
├── requirements.txt
├── README.md
└── .streamlit/
    └── config.toml
```

## Deploy ke Streamlit Community Cloud

1. Upload semua file ke repo GitHub (pastikan folder `.streamlit/` ikut ter-upload).
2. Buka <https://share.streamlit.io> lalu login dengan akun GitHub.
3. Klik **Create app** → pilih repo, branch `main`, dan file utama `app.py`.
4. Klik **Deploy**. Salin tautan aplikasinya ke deskripsi video YouTube.

## Menambah kutipan

Tambahkan satu baris tuple di `QUOTES`:

```python
("Fokus", "Teks kutipan kamu di sini.", "Nama sumber"),
```

Kategori baru otomatis muncul di pilihan "suasana belajar".

## Catatan teknis

- Seluruh gambar (polaroid, bunga, stiker) dibuat dengan SVG inline, jadi tidak butuh file gambar.
- Font (Caveat, Patrick Hand, Special Elite) dimuat dari Google Fonts; jika offline, tampilan memakai font bawaan.
- Favorit tersimpan di URL (`?fav=`), jadi tetap ada saat halaman di-refresh; simpan tautannya agar bisa dibuka lagi. Misi dan target hanya tersimpan selama sesi dan di-reset otomatis tiap hari.

## Font opsional untuk PDF

Agar PDF memakai tulisan tangan seperti di aplikasi, unduh font dari Google Fonts (lisensi OFL) lalu taruh di folder `fonts/`:
`Caveat-Bold.ttf`, `Caveat-Regular.ttf`, dan `SpecialElite-Regular.ttf`. Tanpa file ini, PDF tetap dibuat dengan font bawaan (Times & Courier).

## Soal kutipan

Kutipan berkredit "Catatan Semangat" adalah tulisan orisinal untuk aplikasi ini, bukan kutipan tokoh.
Peribahasa, pantun lama, dan pepatah dicantumkan sebagai milik tradisi. Satu kutipan berlabel "Anonim"
karena asal-usulnya tidak jelas. Ubah kredit orisinal lewat konstanta `TIM` di `app.py`.
