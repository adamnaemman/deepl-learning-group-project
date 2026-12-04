# importable file

import random
from pathlib import Path
import numpy as np
import pandas as pd
from PIL import Image, ImageEnhance, ImageOps
import torch
from torch.utils.data import Dataset, DataLoader
import torchvision.transforms.functional as TF

CWD = Path.cwd().resolve()
REPO_ROOT = CWD.parent if CWD.name == "notebooks" else CWD
SPLITS_DIR = REPO_ROOT / "data" / "splits"

SEED = 42
AUG_FACTOR = 4
IMAGE_SIZE = (256,256)
MEAN = (0.485, 0.456, 0.406)
STD = (0.229, 0.224, 0.225)
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

def set_seed(seed: int = SEED) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)

# =========================== augmentation function ======================================
def apply_aug_variant(img: Image.Image, variant_idx: int, rng: random.Random) -> Image.Image:
    img = img.convert("RGB")
    if img.size != IMAGE_SIZE:
        img = img.resize(IMAGE_SIZE, Image.Resampling.BILINEAR)

    if variant_idx == 0:
        return img

    if variant_idx == 1:
        if rng.random() < 0.5:
            img = ImageOps.mirror(img)
        if rng.random() < 0.35:
            img = ImageOps.flip(img)
        angle = rng.uniform(-20.0, 20.0)
        return img.rotate(angle, resample=Image.Resampling.BILINEAR, fillcolor=(0,0,0))

    if variant_idx == 2:
        angle = rng.uniform(-15.0, 15.0)
        scale = rng.uniform(0.92, 1.08)
        dx = int(rng.uniform(-0.06, 0.06) * IMAGE_SIZE[0])
        dy = int(rng.uniform(-0.06, 0.06) * IMAGE_SIZE[1])
        img = TF.affine(
            img, angle=angle,
            translate=(dx, dy),
            scale=scale,
            shear=[0.0, 0.0],
            interpolation=TF.InterpolationMode.BILINEAR,
            fill=(0,0,0),
        )
        img = ImageEnhance.Brightness(img).enhance(rng.uniform(0.88, 1.12))
        return ImageEnhance.Contrast(img).enhance(rng.uniform(0.90, 1.12))

    if rng.random() < 0.5:
        img = ImageOps.mirror(img)
    angle = rng.uniform(-12.0, 12.0)
    img = img.rotate(angle, resample=Image.Resampling.BILINEAR, fillcolor=(0, 0, 0))
    return ImageEnhance.Sharpness(img).enhance(rng.uniform(0.90, 1.15))

# ========================== dataset class ================================
class TomatoLeafDataset(Dataset):
    def __init__(
            self, csv_path: Path,
            repo_root: Path = REPO_ROOT,
            label_to_idx: dict [str, int] | None = None,
            augment_4x: bool = False,
            seed: int = SEED,
            normalize: bool = True,
    ) -> None:
        self.df = pd.read_csv(csv_path).reset_index(drop=True)
        self.repo_root = repo_root
        self.augment_4x = augment_4x
        self.seed = seed
        self.normalize = normalize

        classes = sorted(self.df["label"].unique())
        self.label_to_idx = label_to_idx or {cls: i for i, cls in enumerate(classes)}
        self.idx_to_label = {i: cls for cls, i in self.label_to_idx.items()}
        self.multiplier = AUG_FACTOR if augment_4x else 1


    def __len__(self) -> int:
        return len(self.df) * self.multiplier

    def __getitem__(self, index:int):
        base_idx = index // self.multiplier
        variant_idx = index % self.multiplier if self.augment_4x else 0

        row = self.df.iloc[base_idx]
        img_path = self.repo_root /row["filepath"]
        rng = random.Random(self.seed + index)

        with Image.open(img_path) as img:
            processed = apply_aug_variant(img, variant_idx=variant_idx, rng=rng)

        tensor = TF.to_tensor(processed)
        if self.normalize:
            tensor = TF.normalize(tensor, mean=MEAN, std=STD)

        target = self.label_to_idx[row["label"]]
        return tensor, target

# function for grabbing the data
def get_dataloaders(batch_size: int = 32, num_workers: int = 4):
    set_seed(SEED)
    train_ds = TomatoLeafDataset(
        SPLITS_DIR / "train.csv",
        augment_4x=True,
        seed=SEED
    )
    val_ds = TomatoLeafDataset(
        SPLITS_DIR / "val.csv",
        label_to_idx=train_ds.label_to_idx,
        augment_4x=False,
        seed=SEED,
    )
    test_ds = TomatoLeafDataset(
        SPLITS_DIR / "test.csv",
        label_to_idx=train_ds.label_to_idx,
        augment_4x=False,
        seed=SEED,
    )

    use_persistent = num_workers > 0
    train_loader = DataLoader(
        train_ds,
        batch_size = batch_size,
        shuffle = True,
        num_workers = num_workers,
        pin_memory = True,
        persistent_workers = use_persistent
    )
    val_loader = DataLoader(
        val_ds,
        batch_size = batch_size,
        shuffle = False,
        num_workers = num_workers,
        pin_memory = True,
        persistent_workers = use_persistent
    )
    test_loader = DataLoader(
        test_ds,
        batch_size = batch_size,
        shuffle = False,
        num_workers = 0,
        pin_memory = True
    )

    return train_ds, val_ds, test_ds, train_loader, val_loader, test_loader