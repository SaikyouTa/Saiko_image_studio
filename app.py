import io
import os
from flask import Flask, render_template, request, send_file, jsonify
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 12 * 1024 * 1024  # 12 MB upload limit
ALLOWED = {"png", "jpg", "jpeg", "webp"}

def allowed_file(name):
    return "." in name and name.rsplit(".", 1)[1].lower() in ALLOWED

def open_image(file_storage):
    image = Image.open(file_storage.stream)
    image = ImageOps.exif_transpose(image)
    if image.mode not in ("RGB", "RGBA"):
        image = image.convert("RGB")
    return image

def upscale(image, scale=2):
    # Reliable non-AI fallback. Replace with Real-ESRGAN API when configured.
    w, h = image.size
    return image.resize((w * scale, h * scale), Image.Resampling.LANCZOS)

def studio_quality(image):
    # Conservative photographic enhancement; avoids inventing facial details.
    out = ImageOps.autocontrast(image.convert("RGB"), cutoff=1)
    out = ImageEnhance.Color(out).enhance(1.08)
    out = ImageEnhance.Contrast(out).enhance(1.06)
    out = ImageEnhance.Brightness(out).enhance(1.02)
    out = out.filter(ImageFilter.UnsharpMask(radius=1.4, percent=125, threshold=3))
    return out

def identity_lock(image):
    # A real identity-preserving face-restoration model must be connected here.
    # GFPGAN/CodeFormer can alter identity; no model can guarantee a perfect lock.
    endpoint = os.getenv("FACE_RESTORE_API_URL", "").strip()
    if not endpoint:
        raise RuntimeError(
            "Identity Lock is not connected yet. Set FACE_RESTORE_API_URL to your "
            "face-restoration API endpoint before using this mode. The app will not "
            "pretend a normal filter can guarantee facial identity."
        )
    import requests
    api_key = os.getenv("AI_API_KEY", "").strip()
    files = {"file": ("image.png", image_to_bytes(image), "image/png")}
    headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
    response = requests.post(endpoint, files=files, headers=headers, timeout=180)
    response.raise_for_status()
    return Image.open(io.BytesIO(response.content)).convert("RGB")

def image_to_bytes(image):
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer

@app.get("/")
def home():
    return render_template("index.html")

@app.post("/enhance")
def enhance():
    if "image" not in request.files:
        return jsonify(error="Choose an image first."), 400
    upload = request.files["image"]
    mode = request.form.get("mode", "")
    if not upload.filename or not allowed_file(upload.filename):
        return jsonify(error="Upload a PNG, JPG, JPEG, or WEBP image."), 400

    try:
        image = open_image(upload)
        if mode == "upscale":
            result = upscale(image, 2)
            filename = "upscaled_2x.png"
        elif mode == "studioquality":
            result = studio_quality(image)
            filename = "studio_quality.png"
        elif mode == "identitylock":
            result = identity_lock(image)
            filename = "identity_lock.png"
        else:
            return jsonify(error="Unknown enhancement mode."), 400

        output = image_to_bytes(result)
        return send_file(output, mimetype="image/png", as_attachment=True,
                         download_name=filename)
    except Exception as exc:
        return jsonify(error=str(exc)), 500

@app.errorhandler(413)
def too_large(_):
    return jsonify(error="That image is too large. Maximum upload size is 12 MB."), 413

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "7860")), debug=False)
