# UAP Eye Disease — tahap notebook
Salin seluruh isi ZIP (termasuk .gitignore) ke dalam folder **UAP praktikum** tanpa membuat folder tambahan. Biarkan folder Eye diases klasifikasi tetap di tempat semula.
Pilih salah satu metode instalasi:
- PDM (tercantum pada persiapan modul): `pdm use "$PWD/.venv/bin/python"` lalu `pdm install`.
- Jika resolver PDM bermasalah: `./.venv/bin/python -m pip install -r requirements.txt` (tetap environment lokal). Jangan jalankan kedua metode tanpa alasan.
Buka notebook, pilih kernel Python .venv dan jalankan berurutan. Sediakan koneksi internet untuk bobot ImageNet. Tidak perlu memasang tensorflow-metal untuk mulai.
Jika ada error, hentikan dan kirim traceback. Jangan gunakan test untuk memilih hyperparameter. File raw tidak diubah.
Notebook belum diuji training pada MacBook/dataset asli. Setelah training, website Flask dan README hasil final dibuat berdasarkan model yang dihasilkan. Bila model diabaikan .gitignore, sediakan melalui release/deployment yang sesuai nanti agar proyek dapat direproduksi.
