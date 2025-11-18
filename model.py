# app/model.py
from pathlib import Path
from PIL import Image
from utils import calculate_dists_similarity

BASE_DIR = Path(__file__).resolve().parent
TEXTURE_DIR = BASE_DIR / "textures"

# 1) Regla estricta: prioriza EXACTAMENTE *_Color.png y luego *_Albedo*.png
PREFERRED_FILES = ["_Color.png", "_Albedo.png"]
# 2) Si no hay coincidencia exacta, busca por estas palabras clave en el nombre
PREFERRED_KEYS = ["color", "albedo", "basecolor", "base_color", "diffuse"]

def _pick_rep_image(pack_dir: Path) -> Path | None:
    """
    Devuelve la imagen "representativa" para comparar contra la foto de entrada.
    Prioriza *_Color.png, luego *_Albedo.png, luego por palabras clave; si no, la primera imagen.
    """
    if not pack_dir.exists() or not pack_dir.is_dir():
        return None

    imgs = [p for p in pack_dir.iterdir() if p.suffix.lower() in {".png", ".jpg", ".jpeg"}]
    if not imgs:
        return None

    # 1) Coincidencia exacta por sufijo típico
    for suf in PREFERRED_FILES:
        for p in imgs:
            if p.name.endswith(suf):
                return p

    # 2) Palabras clave en el nombre (case-insensitive, sin depender del sufijo exacto)
    for key in PREFERRED_KEYS:
        for p in imgs:
            if key in p.stem.lower():
                return p

    # 3) Último recurso: la primera imagen del pack
    return imgs[0]

def list_packs() -> list[str]:
    if not TEXTURE_DIR.exists():
        return []
    return [p.name for p in TEXTURE_DIR.iterdir() if p.is_dir()]

def get_best_pack(input_path: str) -> tuple[str | None, str | None]:
    """
    Compara la foto de entrada contra la imagen representativa de cada pack usando DISTS.
    Devuelve (nombre_del_pack, nombre_de_la_imagen_representativa).
    """
    input_image = Image.open(input_path).convert("RGB")

    best_score = float("inf")
    best_pack = None
    best_rep_img = None

    for pack in list_packs():
        pack_dir = TEXTURE_DIR / pack
        rep = _pick_rep_image(pack_dir)
        if rep is None:
            continue

        rep_img = Image.open(rep).convert("RGB")

        try:
            similarity = calculate_dists_similarity(input_image, rep_img)
        except Exception as e:
            print(f"⚠️ Error comparando con {pack}/{rep.name}: {e}")
            continue

        print(f"🔍 DISTS con {pack}/{rep.name}: {similarity:.4f}")
        if similarity < best_score:
            best_score = similarity
            best_pack = pack
            best_rep_img = rep.name

    print(f"🎯 Pack final: {best_pack} (preview: {best_rep_img})")
    return best_pack, best_rep_img
