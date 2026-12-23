# RetinaLab — pembaruan tampilan website UAP

Paket ini hanya memperbarui antarmuka Flask, navigasi, dan pengujian website. 
Model terlatih, metadata, dataset, notebook, hasil evaluasi, dan inference.py tetap digunakan dari proyek sebelumnya.

## Cara memasang (macOS)
1. Hentikan Flask yang sedang berjalan dengan Control+C.
2. Ekstrak RetinaLab_UI_Update.zip di Downloads.
3. Buka terminal VS Code dan jalankan:

    cd "$HOME/Downloads/UAP praktikum"
    cp -R "$HOME/Downloads/RetinaLab_UI_Update/." .

Perintah tersebut menyalin isi paket pembaruan ke proyek. File app.py, verify_web.py, template, dan CSS/JS yang relevan akan ditimpa. Jika ingin menyimpan desain lama, salin file tersebut ke folder cadangan sebelum memperbarui.

4. Jalankan pemeriksaan:

    pdm run python verify_web.py

5. Jika seluruh pemeriksaan PASS, jalankan server:

    pdm run python app.py

6. Buka http://127.0.0.1:5000 dan refresh browser dengan Command+Shift+R.

Jika port 5000 sudah digunakan, jalankan PORT=5001 pdm run python app.py dan buka http://127.0.0.1:5001.

## Menu
- Analisis citra: unggah citra fundus baru, pilih model atau bandingkan kedua model, tampilkan prediksi, probabilitas, dan Grad-CAM untuk citra yang diunggah.
- Evaluasi model: metrik dari test set sebelumnya, bukan pengukuran akurasi dari satu foto baru.
- Visualisasi: grafik learning curves, confusion matrix, dan contoh Grad-CAM dari eksperimen yang sudah tersimpan di outputs.
- Metodologi: dataset, audit, pembagian data, strategi training, dan keterbatasan.

Tidak perlu melakukan training ulang, memasang database, atau mengubah kernel.
Website ini adalah prototipe penelitian, bukan alat diagnosis medis.
