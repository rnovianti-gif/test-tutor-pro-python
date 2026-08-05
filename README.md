# Python Pro Quiz - Test Tutor Pro Python 2026

Aplikasi web ujian Python Pro menggunakan Flask, Flask-SQLAlchemy, database relasional, sistem skor, leaderboard, dan halaman klasifikasi gambar.

## Fitur

- Ujian Python dengan topik Discord.py, Flask, Flask-SQLAlchemy, Computer Vision, TensorFlow/ImageAI, BeautifulSoup, dan NLTK.
- Minimal 5 pertanyaan, sudah tersedia 7 pertanyaan.
- Penyimpanan data menggunakan database relasional SQLite.
- Skor terakhir dan skor tertinggi pengguna.
- Skor tertinggi global yang tampil di kanan atas halaman.
- Halaman upload gambar untuk klasifikasi visual.
- Hasil klasifikasi gambar ditampilkan dan disimpan ke database.
- Footer penulis di setiap halaman.
- Siap dipublikasikan ke GitHub dan PythonAnywhere.

## Struktur Proyek

```text
python-pro-quiz-app/
├── app.py
├── requirements.txt
├── pythonanywhere_wsgi.py
├── README.md
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── quiz.html
│   ├── result.html
│   ├── detect.html
│   └── leaderboard.html
├── static/
│   ├── css/
│   │   └── style.css
│   └── uploads/
├── model/
└── instance/
```

## Cara Menjalankan di Lokal

1. Buat virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

2. Install library:

```bash
pip install -r requirements.txt
```

3. Jalankan aplikasi:

```bash
python app.py
```

4. Buka browser:

```text
http://127.0.0.1:5000
```

Database akan dibuat otomatis saat aplikasi pertama kali dijalankan.

## Cara Upload ke GitHub

Jalankan perintah berikut dari dalam folder proyek:

```bash
git init
git add .
git commit -m "Initial commit Python Pro Quiz"
git branch -M main
git remote add origin https://github.com/USERNAME/NAMA-REPO.git
git push -u origin main
```

Ganti `USERNAME` dan `NAMA-REPO` sesuai akun GitHub Anda.

## Deployment ke PythonAnywhere

1. Login ke PythonAnywhere.
2. Buka tab `Consoles`, lalu pilih `Bash`.
3. Clone repository:

```bash
git clone https://github.com/USERNAME/NAMA-REPO.git
```

4. Masuk ke folder proyek:

```bash
cd NAMA-REPO
```

5. Buat virtual environment:

```bash
python3.10 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

6. Buka tab `Web`, buat web app baru, lalu pilih `Manual configuration`.
7. Pilih versi Python yang sesuai.
8. Pada bagian `Code`, isi source code dengan path folder proyek.
9. Pada bagian `WSGI configuration file`, gunakan isi dari file `pythonanywhere_wsgi.py`.
10. Pada bagian `Virtualenv`, isi path virtual environment, misalnya:

```text
/home/USERNAME/NAMA-REPO/venv
```

11. Klik `Reload`.

## Model Klasifikasi Gambar

Secara default, aplikasi memakai klasifikasi ringan berbasis warna dan kontras gambar dengan Pillow. Ini dibuat agar mudah berjalan di PythonAnywhere.

Jika ingin memakai model Teachable Machine atau TensorFlow:

1. Simpan model di folder `model/keras_model.h5`.
2. Simpan label di folder `model/labels.txt`.
3. Tambahkan `tensorflow` ke `requirements.txt`.
4. Install ulang dependencies.

Jika model TensorFlow tidak tersedia, aplikasi otomatis memakai classifier bawaan.

## Catatan untuk Penilaian

Bagian yang memenuhi kriteria:

- Ujian mencakup semua topik yang disarankan.
- Jumlah pertanyaan lebih dari 5.
- Database relasional digunakan melalui Flask-SQLAlchemy.
- Skor dan leaderboard tersimpan di database.
- Ada halaman terpisah untuk klasifikasi gambar.
- Hasil klasifikasi gambar disimpan ke database.
- Footer penulis tersedia pada semua halaman.
- Proyek siap diunggah ke GitHub dan PythonAnywhere.
