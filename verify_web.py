"""Verify the existing saved models, preprocessing, Grad-CAM and Flask routes.

Usage: pdm run python verify_web.py [optional_path_to_image]
Without an image, a deterministic synthetic image is used solely for smoke testing.
No training or modification of models/outputs is performed.
"""
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from app import create_app


def main():
    app = create_app()
    app.testing = True
    if len(sys.argv) > 1:
        raw = Path(sys.argv[1]).expanduser().read_bytes()
        filename = Path(sys.argv[1]).name
    else:
        image = Image.fromarray(np.random.default_rng(42).integers(0, 256, (190, 240, 3), dtype=np.uint8))
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        raw, filename = buffer.getvalue(), "smoke_test.png"
        print("Input sintetis: hanya pengujian teknis, bukan pengukuran akurasi.")
    with app.test_client() as client:
        for route in ("/", "/evaluation", "/visualization", "/methodology"):
            assert client.get(route).status_code == 200, f"Halaman {route} gagal"
            print(f"PASS halaman {route}")
        response = client.post("/api/predict", data={"model": "both", "image": (io.BytesIO(raw), filename)})
        assert response.status_code == 200, response.get_json()
        result = response.get_json()
        assert result["input_image"].startswith("data:image/png;base64,")
        assert len(result["results"]) == 2
        for row in result["results"]:
            assert len(row["probabilities"]) == 4
            assert np.isclose(sum(x["probability"] for x in row["probabilities"]), 1.0, atol=1e-4)
            assert row["gradcam"].startswith("data:image/png;base64,")
            print(f'PASS {row["model_name"]}: prediksi 4 kelas + Grad-CAM')
        assert client.post("/api/predict", data={"model":"both"}).status_code == 400
        assert client.post("/api/predict", data={"model":"both","image":(io.BytesIO(b"not an image"),"bad.png")}).status_code == 400
        assert client.post("/api/predict", data={"model":"unknown","image":(io.BytesIO(raw),filename)}).status_code == 400
        print("PASS validasi input")
    print("SEMUA SMOKE TEST LULUS")


if __name__ == "__main__":
    main()
