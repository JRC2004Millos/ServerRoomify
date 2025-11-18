# app/utils.py

import torch
import torchvision.transforms as transforms
from PIL import Image
from DISTS_pytorch import DISTS
import warnings
warnings.filterwarnings("ignore", category=UserWarning, module="torchvision")

# Inicializar modelo DISTS
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
dists_model = DISTS().to(device).eval()

# Preprocesamiento
transform = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.ToTensor()
])

def calculate_dists_similarity(image1: Image.Image, image2: Image.Image) -> float:
    img1 = transform(image1).unsqueeze(0).to(device)
    img2 = transform(image2).unsqueeze(0).to(device)

    with torch.no_grad():
        score = dists_model(img1, img2).item()
    return score  # Menor es mejor
