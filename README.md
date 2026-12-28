# RetinaLab — Klasifikasi Penyakit Mata Menggunakan MobileNetV2 dan EfficientNet-B0 dengan Grad-CAM

**Andi Tri Hanggoro Pamungkas**  
NIM: 202310370311343  
UAP Praktikum Machine Learning 

## Live Demo

**Akses aplikasi:** [RetinaLab](https://retinalab.vercel.app)

Aplikasi di-deploy menggunakan Vercel Hobby dan dapat diakses melalui desktop maupun perangkat seluler.

## Deskripsi proyek

Prototipe web AI untuk klasifikasi empat kelas citra fundus mata: cataract, diabetic retinopathy, glaucoma dan normal. Tujuan: membandingkan dua arsitektur pretrained dan menampilkan interpretasi visual Grad-CAM terhadap kelas yang diprediksi. Aplikasi hanya untuk penelitian/edukasi dan bukan diagnosis medis.

## Dataset dan metodologi

Sumber: [Eye Diseases Classification — Kaggle](https://www.kaggle.com/datasets/gunavenkatdoddi/eye-diseases-classification).

Dataset awal: 4.217 gambar valid; 4 dikecualikan pada audit duplikasi identik, tersisa 4.213. Dataset mentah di bawah 5.000 tetapi melampaui batas pengecualian minimum 3.000 pada modul UAP apabila dataset 5.000 tidak ditemukan. Audit menghasilkan 933 pasangan near-duplicate; split memperhatikan pengelompokan duplikasi, tetapi metadata pasien tidak terverifikasi. Pemisahan train/validation/test masing-masing 3.031/580/602 citra.

Preprocessing RGB, 160 × 160 piksel, resize bilinear dengan padding hitam, input float 0–255, dan preprocessing khusus arsitektur di dalam model. Augmentasi hanya untuk train. Dua model pretrained ImageNet menggunakan classifier empat kelas, GlobalAveragePooling, dropout 0,2. Eksperimen head-only (maksimum 5 epoch) dan fine-tuning (maksimum 3 epoch, 20 layer terakhir kecuali BatchNormalization), batch 8. Checkpoint dipilih berdasarkan validation loss, bukan test set.

## Instalasi

Python 3.11 dan PDM untuk pengembangan lokal. Deployment Vercel menggunakan Python 3.12. Model terlatih dan hasil evaluasi sudah tersedia di repository. Jalankan dari root repository:

```bash
pdm use "$(command -v python3.11)"
pdm install
pdm run python verify_web.py
pdm run python app.py
```

Gunakan http://127.0.0.1:5000 di browser. Keras 3.14.1 harus konsisten di konfigurasi PDM dan requirements. Tidak diperlukan database atau training ulang untuk demo dari file .keras.

## Training ulang (opsional)

Unduh dataset Kaggle dan ekstrak ke folder `Eye diases klasifikasi/`.
Buka `UAP_Eye_Disease_Classification.ipynb` di VS Code, pilih kernel Python `.venv`, lalu jalankan sel secara berurutan.

Training ulang tidak diperlukan untuk menjalankan website.

## Hasil eksperimen

Metrik test set (602 citra, macro averaging untuk precision, recall, F1):

| Model | Accuracy | Precision | Recall | Macro F1 | Validation loss terpilih | Parameter | Waktu training |
|---|---:|---:|---:|---:|---:|---:|---:|
| MobileNetV2 | 84,55% | 85,03% | 84,46% | 84,55% | 0,4616 | 2.263.108 | 766,4 s |
| EfficientNet-B0 | 83,06% | 85,43% | 82,92% | 82,96% | 0,4347 | 4.054.695 | 3.532,44 s |

Kedua model memiliki validation loss lebih baik pada checkpoint fine-tuning daripada head-only. EfficientNet-B0 menjadi default berdasarkan validation loss yang lebih rendah. MobileNetV2 memiliki akurasi dan macro F1 lebih tinggi pada test set serta biaya training dan jumlah parameter lebih kecil. Tidak dilakukan pemilihan checkpoint berdasarkan test set. Perbandingan ini bersifat deskriptif pada split yang digunakan, bukan bukti signifikansi statistik atau validasi klinis.

![Perbandingan model](outputs/evaluation/model_comparison.png)

| MobileNetV2 | EfficientNet-B0 |
|---|---|
| ![Learning curves MobileNetV2](outputs/evaluation/mobilenetv2_learning_curves.png) | ![Learning curves EfficientNet-B0](outputs/evaluation/efficientnetb0_learning_curves.png) |
| ![Confusion matrix MobileNetV2](outputs/evaluation/mobilenetv2_confusion_matrix.png) | ![Confusion matrix EfficientNet-B0](outputs/evaluation/efficientnetb0_confusion_matrix.png) |
| ![Grad-CAM MobileNetV2](outputs/gradcam/mobilenetv2_gradcam_grid.png) | ![Grad-CAM EfficientNet-B0](outputs/gradcam/efficientnetb0_gradcam_grid.png) |

## Kesimpulan

Berdasarkan pengujian terhadap 602 citra, MobileNetV2 memperoleh accuracy sebesar 84,55% dan macro F1-score sebesar 84,55%, sedangkan EfficientNet-B0 memperoleh accuracy sebesar 83,06% dan macro F1-score sebesar 82,96%.

MobileNetV2 memberikan performa klasifikasi yang lebih baik berdasarkan accuracy, macro recall, dan macro F1-score pada test set, dengan jumlah parameter serta waktu pelatihan yang lebih rendah. Sementara itu, EfficientNet-B0 menghasilkan macro precision yang lebih tinggi dan validation loss yang lebih rendah.

Grad-CAM digunakan untuk memvisualisasikan area citra yang berkontribusi terhadap prediksi masing-masing model. Visualisasi ini membantu interpretasi model, tetapi tidak membuktikan ketepatan diagnosis atau kesesuaian dengan anotasi klinis.

Kedua model telah diintegrasikan ke dalam RetinaLab berbasis Flask, HTML, CSS, dan JavaScript. Aplikasi mendukung pengujian citra baru, perbandingan model, serta visualisasi hasil prediksi.

Hasil penelitian terbatas pada dataset dan pembagian data yang digunakan. Validasi eksternal serta verifikasi berdasarkan identitas pasien diperlukan sebelum mempertimbangkan penggunaan klinis.

## Fitur web

Upload JPG/PNG/WebP, pemilihan model, perbandingan prediksi dua model, probabilitas softmax, Grad-CAM kelas prediksi, grafik evaluasi dan metodologi. Flask + HTML/CSS/JavaScript tanpa database. Gambar unggahan diproses dalam memori dan tidak disimpan oleh aplikasi. Model selalu menghasilkan salah satu dari empat kelas dan tidak dilengkapi deteksi gambar di luar domain.

Repository: https://github.com/andipampam/UAP-Machine-Learning-Eye-Disease
