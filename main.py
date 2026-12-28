import os, uuid, subprocess
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles

ROOT = Path(__file__).parent
UPLOADS = ROOT / "uploads"
OUTPUTS = ROOT / "outputs"
UPLOADS.mkdir(exist_ok=True)
OUTPUTS.mkdir(exist_ok=True)

app = FastAPI(title="CLIPMASTER AI")
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")

@app.get("/", response_class=HTMLResponse)
def home():
    return (ROOT / "static" / "index.html").read_text(encoding="utf-8")

@app.post("/process")
async def process(video: UploadFile = File(...), count: int = Form(5), duration: int = Form(30)):
    ext = Path(video.filename or "video.mp4").suffix.lower()
    if ext not in {".mp4", ".mov", ".mkv", ".webm"}:
        return {"error": "Formato no compatible. Sube MP4, MOV, MKV o WEBM."}
    job = uuid.uuid4().hex
    source = UPLOADS / f"{job}{ext}"
    with source.open("wb") as f:
        while chunk := await video.read(1024 * 1024):
            f.write(chunk)

    # Primera versión: crea segmentos distribuidos uniformemente.
    # La selección inteligente con IA y los enlaces de plataformas se añadirán en siguientes versiones.
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(source)],
        capture_output=True, text=True
    )
    try:
        total = float(probe.stdout.strip())
    except Exception:
        return {"error": "No se pudo leer la duración del video."}

    n = max(1, min(int(count), 30))
    clip_len = max(5, min(int(duration), 90))
    results = []
    for i in range(n):
        start = max(0, (total - clip_len) * (i + 0.5) / n)
        out = OUTPUTS / f"{job}_clip_{i+1}.mp4"
        cmd = ["ffmpeg", "-y", "-ss", str(start), "-i", str(source),
               "-t", str(clip_len), "-vf",
               "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
               "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(out)]
        run = subprocess.run(cmd, capture_output=True)
        if run.returncode == 0:
            results.append({"name": out.name, "url": f"/download/{out.name}"})
    return {"message": "Clips de prueba creados. Esta versión aún no detecta automáticamente los momentos virales.", "clips": results}

@app.get("/download/{name}")
def download(name: str):
    path = OUTPUTS / Path(name).name
    if not path.exists():
        return {"error": "Archivo no encontrado"}
    return FileResponse(path, filename=path.name, media_type="video/mp4")
