# ✏️ Catatan Semangat — Generator Kutipan Motivasi Belajar

Aplikasi web berbasis **Python + Streamlit** yang menampilkan kutipan motivasi belajar harian maupun acak, dengan tampilan **scrapbook** (kertas kraft, polaroid, selotip, sticky note, tulisan tangan).

## Fitur

- **Kutipan Hari Ini**: berganti otomatis tiap hari (zona waktu WIB), sama sepanjang hari.
- **Acak Kutipan**: pilih acak, bisa difilter per suasana belajar (Semangat, Fokus, Ketekunan, Ujian, Istirahat).
- **Favorit**: simpan kutipan sebagai sticky note, lepas satu per satu atau kosongkan semua.
- **Unduh Favorit** sebagai **PDF bergaya scrapbook** (sampul kraft + polaroid, lalu sticky note berwarna, 6 per halaman) atau `.txt`.
- **4 halaman** lewat menu atas: **Kutipan**, **Misi**, **Favorit**, **Tentang**.
- **Misi Hari Ini**: checklist 4 langkah + bar progres + target belajar pribadi (reset otomatis tiap hari).
- **Tips belajar**: Pomodoro, active recall, tidur & air putih.
- 30 kutipan (peribahasa + tulisan orisinal), mudah ditambah lewat list `QUOTES` di `app.py`.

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
├── fonts/                # opsional: Caveat-Bold.ttf, Caveat-Regular.ttf, SpecialElite-Regular.ttf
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
- Data favorit dan misi tersimpan di `st.session_state`, jadi hilang saat halaman di-refresh.

## Font opsional untuk PDF

Agar PDF memakai tulisan tangan seperti di aplikasi, unduh font dari Google Fonts (lisensi OFL) lalu taruh di folder `fonts/`:
`Caveat-Bold.ttf`, `Caveat-Regular.ttf`, dan `SpecialElite-Regular.ttf`. Tanpa file ini, PDF tetap dibuat dengan font bawaan (Times & Courier).# Generator-Kutipan-Motivasi
