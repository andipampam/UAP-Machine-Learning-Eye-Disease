# RetinaLab — Modern Medical Premium
Pembaruan tampilan untuk website RetinaLab empat halaman yang telah lolos verify_web.py.

## Pasang
1. Hentikan server Flask menggunakan Control+C.
2. Ekstrak RetinaLab_Premium_UI.zip ke Downloads.
3. Jalankan di terminal VS Code:

```bash
cd "$HOME/Downloads/UAP praktikum"
cp -R "$HOME/Downloads/RetinaLab_Premium_UI/." .
pdm run python verify_web.py
```

4. Jika verifikasi PASS, jalankan:

```bash
pdm run python app.py
```

5. Buka http://127.0.0.1:5000. Muat ulang dengan Command+Shift+R.

Paket hanya memuat templates, static, dan panduan ini. Tidak perlu menghapus folder apa pun. File dengan nama sama di templates dan static akan diperbarui. app.py, inference.py, verify_web.py, models, outputs, dataset, notebook, dependency dan lingkungan Python tetap utuh.

## Tampilan baru
- Palet navy, teal, dan biru dengan gradasi.
- Halaman Analisis Citra, Evaluasi Model, Visualisasi, dan Metodologi tetap memiliki URL terpisah.
- Hasil analisis otomatis dibawa ke area hasil pada layar kecil.
- Desain warna tidak mengubah prediksi, probabilitas, Grad-CAM atau angka eksperimen.
- Verifikasi di komputer pengguna tetap diperlukan untuk model terlatih asli.

Aplikasi adalah prototipe edukasi penelitian, bukan alat diagnosis medis.
