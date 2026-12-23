# RetinaLab — Panduan menjalankan website UAP

**Andi Tri Hanggoro Pamungkas — 202310370311343**

## 1. Penempatan folder

Ekstrak folder `UAP_Web_Flask` ke dalam folder proyek yang sudah ada. Jangan pindah atau ganti nama model maupun folder output.

```
UAP praktikum/
├── .venv/
├── pyproject.toml
├── pdm.lock
├── UAP_Eye_Disease_Classification.ipynb
├── Eye diases klasifikasi/
├── models/
│   ├── mobilenetv2.keras
│   ├── efficientnetb0.keras
│   └── metadata.json
├── outputs/
│   ├── audit/
│   ├── evaluation/
│   └── gradcam/
└── UAP_Web_Flask/
    ├── app.py
    ├── inference.py
    ├── verify_web.py
    ├── templates/
    └── static/
```

## 2. Verifikasi dan jalankan

Dari terminal VS Code pada folder **UAP praktikum**:

```bash
pdm run python UAP_Web_Flask/verify_web.py
```

Verifikasi memuat kedua model terlatih, menguji probabilitas serta Grad-CAM, dengan input sintetis jika tidak diberikan file. Ini bukan pengukuran akurasi model. Bila semua PASS, jalankan:

```bash
pdm run python UAP_Web_Flask/app.py
```

Akses http://127.0.0.1:5000. Hentikan server dengan Ctrl+C. Jika port 5000 dipakai aplikasi lain (misalnya AirPlay Receiver macOS), gunakan:

```bash
PORT=5001 pdm run python UAP_Web_Flask/app.py
```

Akses http://127.0.0.1:5001.

Tidak perlu melatih model ulang. Flask, TensorFlow/Keras, NumPy, dan Pillow memakai dependency yang sudah diinstal melalui PDM. Pastikan `requirements.txt` (bila digunakan untuk deployment) konsisten dengan `pyproject.toml` dan `pdm.lock`, termasuk Keras 3.14.1 yang sudah diperbarui setelah menemukan bug EfficientNet-B0.

## 3. Demo

1. Unggah citra fundus valid yang belum digunakan untuk melatih model (bila asalnya diketahui).
2. Pilih salah satu model atau bandingkan keduanya.
3. Klik Analisis gambar; periksa label, probabilitas dan Grad-CAM untuk kelas prediksi.
4. Buka bagian Evaluasi model untuk metrik test set, learning curves, confusion matrix dan contoh Grad-CAM.
5. Buka bagian Metodologi dan jelaskan audit, pembagian data, fine-tuning dan keterbatasan.

Tidak perlu database. Gambar diproses dalam memori; aplikasi tidak menyimpan foto unggahan. Model dimuat ketika diperlukan, satu model pada satu waktu. Website lokal tidak membutuhkan internet saat library dan model sudah tersedia.

## 4. Sebelum pengumpulan UAP

- Salin `README_PROJECT.md` dari folder ini sebagai `README.md` di root repo jika belum ada README, atau gabungkan dengan README yang sudah ada.
- Isi bagian live demo dengan URL deployment yang benar-benar berfungsi; URL localhost bukan URL publik.
- Commit kode, notebook, model/metadata, PDM config dan lockfile, serta grafik & metrik evaluasi yang relevan.
- Jangan commit `.venv`, cache, dataset mentah ZIP, checkpoint yang tidak diperlukan atau file pribadi. Cek izin redistribusi model/dataset, dan hindari mengirim citra pasien atau path absolut berisi nama pribadi; audit CSV yang memuat path lokal bisa disiapkan versi publik terpisah.
- Untuk deployment publik, WSGI server dan konfigurasi hosting perlu disiapkan serta diuji terpisah. Server bawaan Flask di sini khusus demo lokal.

## Batasan

Prototipe edukasi, bukan alat diagnosis. Selalu mengeluarkan satu dari empat kelas; tidak memiliki detektor gambar non-fundus, tidak menjamin generalisasi ke klinik lain. Grad-CAM menjelaskan kontribusi relatif terhadap prediksi, bukan anotasi patologi. Tidak ada pelatihan ulang otomatis.
