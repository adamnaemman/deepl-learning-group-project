"""Inference helpers for the optional Streamlit demo (app/streamlit_app.py).

Reuses notebooks/models.py (architectures) and the checkpoint files in models/.
Preprocessing matches notebooks/dataset_load.py exactly: resize 256x256 (BILINEAR),
to_tensor, ImageNet mean/std normalisation. No training or tuning happens here.
"""
from pathlib import Path
import sys

import numpy as np
from PIL import Image
import torch
import torch.nn as nn
from torchvision.models import resnet18
import torchvision.transforms.functional as TF

REPO_ROOT = Path(__file__).resolve().parent.parent
_NB_DIR = REPO_ROOT / "notebooks"
if str(_NB_DIR) not in sys.path:
    sys.path.insert(0, str(_NB_DIR))

from models import BaselineCompactCNN, HybridModel  # noqa: E402

IMAGE_SIZE = (256, 256)
MEAN = (0.485, 0.456, 0.406)
STD = (0.229, 0.224, 0.225)

CLASSES = [
    "Tomato___Bacterial_spot",
    "Tomato___Early_blight",
    "Tomato___Late_blight",
    "Tomato___Leaf_Mold",
    "Tomato___Septoria_leaf_spot",
    "Tomato___Spider_mites Two-spotted_spider_mite",
    "Tomato___Target_Spot",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus",
    "Tomato___Tomato_mosaic_virus",
    "Tomato___healthy",
]

MODEL_SPECS = {
    "Baseline Compact CNN": {"file": "baseline_compact_cnn_best.pt", "slug": "baseline", "init": "from scratch", "params": 423562},
    "ResNet-18": {"file": "best_resnet18.pth", "slug": "resnet18", "init": "ImageNet pretrained", "params": 11181642},
    "Hybrid CNN-Transformer": {"file": "best_hybrid.pth", "slug": "hybrid", "init": "from scratch", "params": 671018},
}


def find_checkpoint(filename: str) -> Path:
    """Same lookup order as notebook 06: models/ first, then notebooks/."""
    for d in (REPO_ROOT / "models", _NB_DIR):
        p = d / filename
        if p.exists():
            return p
    raise FileNotFoundError(
        f"Checkpoint '{filename}' not found in {REPO_ROOT / 'models'} or {_NB_DIR}. "
        "Checkpoints are not committed; put the three files in models/."
    )


def build_model(name: str) -> nn.Module:
    if name == "Baseline Compact CNN":
        return BaselineCompactCNN()
    if name == "ResNet-18":
        m = resnet18(weights=None)
        m.fc = nn.Linear(m.fc.in_features, len(CLASSES))
        return m
    if name == "Hybrid CNN-Transformer":
        return HybridModel()
    raise ValueError(f"Unknown model: {name}")


def load_model(name: str, device: str = "cpu") -> nn.Module:
    model = build_model(name)
    path = find_checkpoint(MODEL_SPECS[name]["file"])
    model.load_state_dict(torch.load(path, map_location=device, weights_only=True))
    return model.to(device).eval()


def preprocess(img: Image.Image) -> torch.Tensor:
    img = img.convert("RGB")
    if img.size != IMAGE_SIZE:
        img = img.resize(IMAGE_SIZE, Image.Resampling.BILINEAR)
    x = TF.to_tensor(img)
    x = TF.normalize(x, mean=MEAN, std=STD)
    return x.unsqueeze(0)


@torch.no_grad()
def predict_probs(img: Image.Image, model: nn.Module, device: str = "cpu") -> np.ndarray:
    logits = model(preprocess(img).to(device))
    return torch.softmax(logits, dim=1)[0].cpu().numpy()


def pretty(label: str) -> str:
    return label.replace("Tomato___", "").replace("_", " ")
