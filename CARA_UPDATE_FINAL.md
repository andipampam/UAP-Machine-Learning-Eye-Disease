# RetinaLab — Final UI

Pembaruan antarmuka: animasi kedip logo, tipografi dan teks yang diringkas, layout responsif untuk ponsel, tablet dan desktop. Warna premium sebelumnya dipertahankan.

## Instalasi lokal di VS Code (macOS)
1. Jika Flask masih berjalan, hentikan dengan Control+C di terminal server.
2. Ekstrak RetinaLab_Final_UI.zip ke Downloads, sehingga ada folder RetinaLab_Final_UI.
3. Di terminal VS Code jalankan:

```bash
cd "$HOME/Downloads/UAP praktikum"
cp -R "$HOME/Downloads/RetinaLab_Final_UI/." .
pdm run python verify_web.py
```

4. Jika verifikasi lulus, jalankan:

```bash
pdm run python app.py
```

5. Buka http://127.0.0.1:5000 dan muat ulang dengan Command+Shift+R.

Paket memperbarui templates dan static serta menambah panduan ini. Tidak perlu menghapus file atau folder; jangan menghapus models, outputs, dataset, notebook, atau .venv. Tidak perlu training ulang atau menginstal library baru.

## Verifikasi
- Empat halaman diuji dalam simulasi ukuran layar desktop, iPhone, Android, iPad (termasuk landscape) di Chromium, tanpa overflow horizontal.
- Animasi logo diuji; animasi nonaktif jika preferensi pengurangan gerakan aktif.
- Alur unggah dan tampilan hasil dua model diuji dengan keluaran simulasi. Uji model asli melalui verify_web.py di laptop tetap diperlukan.
- Aplikasi adalah prototipe penelitian dan edukasi, bukan alat diagnosis medis.
