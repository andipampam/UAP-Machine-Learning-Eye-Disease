"use strict";
const form = document.querySelector("#prediction-form"), input = document.querySelector("#image");
const zone = document.querySelector("#dropzone"), preview = document.querySelector("#preview");
const idle = document.querySelector("#drop-idle"), filename = document.querySelector("#filename");
const clear = document.querySelector("#clear"), button = document.querySelector("#predict-button");
const errorBox = document.querySelector("#error"), empty = document.querySelector("#empty-result");
const processing = document.querySelector("#processing"), content = document.querySelector("#result-content");
const state = document.querySelector("#result-state");
const buttonLabel = document.querySelector("#button-label");
function setStatus(label, type = "idle") {state.textContent = label; state.dataset.state = type;}
let file = null, previewURL = null, busy = false;

function error(message) { errorBox.textContent = message || ""; errorBox.hidden = !message; }
function resetResult() { content.replaceChildren(); content.hidden = true; processing.hidden = true; empty.hidden = false; setStatus("Menunggu gambar"); }
function setBusy(value) {
  busy = value; button.disabled = value || !file; clear.disabled = value; input.disabled = value;
  form.querySelectorAll('input[type="radio"]').forEach(x => x.disabled = value);
  buttonLabel.textContent = value ? "Memproses gambar" : "Analisis gambar";
}
function setFile(next) {
  if (busy) return;
  if (previewURL) URL.revokeObjectURL(previewURL);
  previewURL = null; file = null; input.value = "";
  preview.removeAttribute("src"); preview.hidden = true; idle.hidden = false; clear.hidden = true;
  filename.textContent = "Belum ada gambar"; error(""); resetResult();
  if (next) {
    if (!/\.(jpe?g|png|webp)$/i.test(next.name)) { error("Pilih file JPG, PNG, atau WebP."); setBusy(false); return; }
    if (next.size > 10 * 1024 * 1024) { error("Ukuran maksimal 10 MB."); setBusy(false); return; }
    file = next; filename.textContent = next.name; previewURL = URL.createObjectURL(next);
    preview.src = previewURL; preview.hidden = false; idle.hidden = true; clear.hidden = false;
  }
  setBusy(false);
}
input.addEventListener("change", () => { if (input.files[0]) setFile(input.files[0]); });
clear.addEventListener("click", () => setFile(null));
for (const event of ["dragenter", "dragover"]) zone.addEventListener(event, e => {e.preventDefault(); if (!busy) zone.classList.add("dragover");});
for (const event of ["dragleave", "drop"]) zone.addEventListener(event, e => {e.preventDefault(); zone.classList.remove("dragover");});
zone.addEventListener("drop", e => {if (e.dataTransfer.files[0]) setFile(e.dataTransfer.files[0]);});
form.querySelectorAll('input[type="radio"]').forEach(x => x.addEventListener("change", resetResult));
// File selection is tracked as a File object, including drag/drop, so native required validation is not used.
form.noValidate = true;

function el(tag, cls, str) {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (str !== undefined) node.textContent = str;
  return node;
}
const pct = x => (100 * x).toFixed(2) + "%";
function figure(src, desc) {
  const f = el("figure"), image = el("img");
  image.src = src; image.alt = desc; f.append(image, el("figcaption", "", desc)); return f;
}
function render(data) {
  content.replaceChildren();
  for (const result of data.results) {
    const card = el("section", "result-card");
    card.dataset.model = result.model;
    card.append(el("h4", "", result.model_name));
    const top = el("div", "prediction-top");
    top.append(el("span", "prediction-label", result.predicted_label), el("span", "confidence", pct(result.confidence))); card.append(top);
    card.append(el("p", "confidence-title", "Probabilitas prediksi"));
    const imgs = el("div", "result-images");
    imgs.append(figure(data.input_image, "Input model · 160 × 160"), figure(result.gradcam, "Grad-CAM · kelas prediksi"));
    card.append(imgs);
    if (result.gradcam_nonzero) {
      const legend = el("div", "heat-legend"); legend.append(el("span", "", "Rendah"), el("i"), el("span", "", "Tinggi")); card.append(legend);
    } else {
      card.append(el("p", "small muted", "Tidak ada aktivasi positif untuk kelas ini."));
    }
    for (const item of result.probabilities) {
      const row = el("div", "prob-row" + (item.class === result.predicted_class ? " is-maximum" : "")), track = el("div", "bar-track"), fill = el("div", "bar-fill");
      fill.style.width = Math.max(0, Math.min(100, item.probability * 100)) + "%";
      track.setAttribute("role", "img"); track.setAttribute("aria-label", item.label + " " + pct(item.probability));
      track.append(fill); row.append(el("span", "", item.label), track, el("span", "", pct(item.probability))); card.append(row);
    }
    content.append(card);
  }
  if (data.results.length === 2) {
    const same = data.results[0].predicted_class === data.results[1].predicted_class;
    content.append(el("p", "insight", same ? "Prediksi kedua model sama." : "Prediksi kedua model berbeda."));
  }
  content.hidden = false; setStatus("Analisis selesai", "success");
  if (window.matchMedia("(max-width: 850px)").matches) {
    document.querySelector(".result-panel").scrollIntoView({block:"start", behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth"});
  }
}
form.addEventListener("submit", async e => {
  e.preventDefault();
  if (!file || busy) return;
  const data = new FormData(); data.append("image", file); data.append("model", form.querySelector('input[type="radio"]:checked').value);
  resetResult(); error(""); empty.hidden = true; processing.hidden = false; setStatus("Memproses", "busy");
  setBusy(true);
  try {
    const response = await fetch("/api/predict", {method:"POST", body:data});
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Prediksi gagal.");
    render(result);
  } catch (err) {
    resetResult(); setStatus("Analisis gagal", "error"); error(err.message || "Gagal menghubungi aplikasi.");
  } finally { processing.hidden = true; setBusy(false); }
});
