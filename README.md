# SAIKO Image Studio

A small Flask website with three enhancement modes.

## Deploy free on Render

1. Push this folder to a GitHub repository.
2. In Render, choose **New → Web Service** and connect that repository.
3. Select **Python 3**.
4. Set Build Command to `pip install -r requirements.txt`.
5. Set Start Command to `gunicorn app:app`.
6. Choose the **Free** instance plan and deploy.

Render provides an `onrender.com` URL. Free services sleep after 15 minutes of inactivity and may take about a minute to wake. Uploaded files are not stored persistently by this app.

## Run locally
```bash
python -m pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:7860

## Deploy as a Hugging Face Space
1. Create a new Space and choose **Docker** (or use a Python/Gradio-compatible environment with Flask support).
2. Upload `app.py`, `requirements.txt`, and `templates/index.html`.
3. Use this Dockerfile:

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PORT=7860
EXPOSE 7860
CMD ["python", "app.py"]
```

4. Add the Dockerfile to the repository and deploy.

## Modes and current implementation
- `/upscale`: 2x Lanczos enlargement (classic resampling, not AI super-resolution yet).
- `/studioquality`: conservative Pillow color/contrast/sharpening enhancement.
- `/identitylock`: deliberately disabled until a face-restoration API is configured. Set `FACE_RESTORE_API_URL` and optionally `AI_API_KEY` as server-side environment variables. The endpoint must accept multipart field `file` and return image bytes.

## Important
- Never put an API key in `index.html` or browser JavaScript.
- The AI key/provider is not yet known, so this starter does not guess the API format.
- GFPGAN/CodeFormer-style face restoration can change facial details; no model guarantees a perfect identity lock.
- Add authentication, rate limits, HTTPS, and proper temporary-file cleanup before public production use.
