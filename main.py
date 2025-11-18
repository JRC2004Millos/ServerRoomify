# app/main.py
from fastapi import FastAPI, File, UploadFile, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from model import get_best_pack, list_packs
import shutil, uuid, io, zipfile

app = FastAPI()

BASE_DIR = Path(__file__).resolve().parent
TEMP_DIR = BASE_DIR / "temp"
TEXTURE_DIR = BASE_DIR / "textures"
TEMP_DIR.mkdir(parents=True, exist_ok=True)
TEXTURE_DIR.mkdir(parents=True, exist_ok=True)

# CORS para pruebas desde Android
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # en producción, restrínge
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/packs")
def packs():
    return {"packs": list_packs()}

@app.get("/pack/{name}.zip")
def pack_zip(name: str):
    folder = (TEXTURE_DIR / name).resolve()
    if not (folder.exists() and folder.is_dir()):
        raise HTTPException(status_code=404, detail="Pack no encontrado")

    zip_path = (TEXTURE_DIR / f"{name}.zip").resolve()

    # Si ya existe el zip, devuélvelo directo
    if zip_path.exists():
        from fastapi.responses import FileResponse
        return FileResponse(zip_path, media_type="application/zip", filename=f"{name}.zip")

    # Si no existe, créalo una vez (ZIP_DEFLATED o ZIP_STORED si quieres máxima velocidad)
    import zipfile
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for p in folder.rglob("*"):
            if p.is_file():
                z.write(p, arcname=p.relative_to(folder).as_posix())

    from fastapi.responses import FileResponse
    return FileResponse(zip_path, media_type="application/zip", filename=f"{name}.zip")

@app.post("/predict/")
async def predict_texture(request: Request, file: UploadFile = File(...)):
    print("🚀 Petición recibida")
    suffix = Path(file.filename).suffix.lower()
    temp_path = TEMP_DIR / f"{uuid.uuid4().hex}{suffix}"
    with temp_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    pack, rep = get_best_pack(str(temp_path))
    base = str(request.base_url).rstrip("/")
    pack_url = f"{base}/pack/{pack}.zip" if pack else None

    # Para esta fase solo nos interesa que Android reciba el ZIP
    return {"pack": pack, "preview": rep, "pack_url": pack_url}
