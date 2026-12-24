"""RetinaLab: multi-page Flask UI. Start with pdm run python app.py."""
from __future__ import annotations

import os
from pathlib import Path

from flask import Flask, abort, jsonify, render_template, request, send_from_directory
from werkzeug.exceptions import RequestEntityTooLarge

from inference import LABELS, MAX_IMAGE_BYTES, MODEL_NAMES, Predictor, image_uri, prepare_image, project_root, read_metadata

FIGURES = {
    "comparison": ("evaluation", "model_comparison.png"),
    "mobile_curves": ("evaluation", "mobilenetv2_learning_curves.png"),
    "efficient_curves": ("evaluation", "efficientnetb0_learning_curves.png"),
    "mobile_matrix": ("evaluation", "mobilenetv2_confusion_matrix.png"),
    "efficient_matrix": ("evaluation", "efficientnetb0_confusion_matrix.png"),
    "mobile_gradcam": ("gradcam", "mobilenetv2_gradcam_grid.png"),
    "efficient_gradcam": ("gradcam", "efficientnetb0_gradcam_grid.png"),
    "split": ("audit", "split_distribution.png"),
}


def create_app(root=None, predictor=None):
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = MAX_IMAGE_BYTES + 1024 * 1024
    root = Path(root).resolve() if root else project_root()
    meta = read_metadata(root)
    engine = predictor if predictor is not None else Predictor(root, meta)
    eval_rows = [{"name": MODEL_NAMES[e["model"]], **e} for e in meta["evaluation"]]
    recommended = meta["recommended_by_validation_loss"]
    best_test = max(eval_rows, key=lambda e: e["accuracy"])
    files = {key: (root / "models" / value).is_file() for key, value in meta["model_files"].items()}
    if not all(files.values()):
        missing = [MODEL_NAMES[k] for k, exists in files.items() if not exists]
        raise FileNotFoundError(f"File model tidak ditemukan: {', '.join(missing)}")
    figure_keys = [key for key, (folder, filename) in FIGURES.items() if (root / "outputs" / folder / filename).is_file()]

    @app.after_request
    def response_security(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        if request.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    def page(template, section):
        return render_template(template, section=section, metadata=meta, model_names=MODEL_NAMES,
                               labels=LABELS, rows=eval_rows, recommended=recommended,
                               best_test=best_test, figure_keys=figure_keys)

    @app.get("/")
    def home():
        return page("index.html", "analysis")

    @app.get("/evaluation")
    def evaluation():
        return page("evaluation.html", "evaluation")

    @app.get("/visualization")
    def visualization():
        return page("visualization.html", "visualization")

    @app.get("/methodology")
    def methodology():
        return page("methodology.html", "methodology")

    @app.get("/figures/<key>")
    def figure(key):
        if key not in figure_keys:
            abort(404)
        folder, filename = FIGURES[key]
        return send_from_directory(root / "outputs" / folder, filename)

    @app.post("/api/predict")
    def predict():
        upload = request.files.get("image")
        if upload is None or not upload.filename:
            return jsonify(error="Unggah gambar terlebih dahulu."), 400
        choice = request.form.get("model", recommended)
        if choice not in (*MODEL_NAMES, "both"):
            return jsonify(error="Model tidak dikenal."), 400
        names = list(MODEL_NAMES) if choice == "both" else [choice]
        try:
            image = prepare_image(upload.stream.read(MAX_IMAGE_BYTES + 1), tuple(meta["image_size"]))
        except ValueError as exc:
            return jsonify(error=str(exc)), 400
        try:
            results = engine.predict(image, names)
        except Exception:
            app.logger.exception("Model inference failed")
            return jsonify(error="Prediksi gagal. Periksa pesan error di terminal VS Code."), 500
        return jsonify(input_image=image_uri(image), results=results)

    @app.errorhandler(RequestEntityTooLarge)
    def too_large(_):
        return jsonify(error="Ukuran file melebihi batas 10 MB."), 413

    return app


app = create_app()

if __name__ == "__main__":
    app.run(
        host=os.environ.get("HOST", "127.0.0.1"),
        port=int(os.environ.get("PORT", "5000")),
        debug=False,
        use_reloader=False
    )
