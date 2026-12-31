# BICS 4343 · Group A4 · Tomato Leaf Pathogen Detection
###### Project Planning : https://www.canva.com/design/DAHb7J0M-v0/GIJEtUL5bNE_zk0ponQ4JA/edit?ui=eyJBIjp7fX0
###### Course & Rubric : https://italeemc.iium.edu.my/mod/assign/view.php?id=63625&action=view

Official repository for **Group A4** in **BICS 4343 Neural Network and Deep Learning (Semester 1, 2026/2027)** at IIUM. This project builds and compares deep learning models to classify tomato (*Solanum lycopersicum*) leaf conditions from RGB images across **10 classes** (9 foliar disease/pest conditions and 1 healthy class).

| Matric  | Name (GitHub) | Focus Area | Branch | Primary Deliverable |
|---------|---------------|------------|--------|---------------------|
| 2418711 | Ahmad Adam Hakimi bin Naeman (`adamnaemman`) | Repo setup, data audit & split, augmentation | `main` / `feat/data-split` | Repo structure, README, requirements, locked 70/15/15 split (seed 42), deterministic 4× augmentation (notebooks 01–02) |
| 2415935 | Adam Idlan bin Azmir (`adamidlan`) | Baseline Compact CNN | `exp/baseline-cnn-v2` | Baseline from scratch (423,562 params): architecture, training/validation loop, LR schedule, checkpointing, curves (notebook 03) |
| 2411925 | Muhammad Adam Iskandar bin Sidi (`sukisuou`) | Single architecture & hybrid model | `exp/single-arch`, `exp/hybrid-model` | ResNet-18 (notebook 04), Hybrid CNN–Transformer (notebook 05), shared dataset/dataloader module (`dataset_load.py`) |
| 2418733 | Muhammad Adil bin Sharolnizam (`adilshrlnzm`) | Evaluation & error analysis | `feat/eval-report` | Notebook 06: standardised evaluation of all three checkpoints, comparison CSVs, confusion matrices, misclassified examples, one-time test evaluation (PR #7) |

## Dataset & Stratified Split (`70/15/15`)
- **Dataset Source:** Tomato leaf subset from [PlantVillage](https://www.kaggle.com/datasets/mohitsingh1804/plantvillage) (**18,160** verified `256 x 256` RGB images across **10 classes**; raw image files under `data/PlantVillage/` are ignored locally via `.gitignore`).
- **Locked Split (`random_state = 42`):** Pooled and split `70/15/15` via `notebooks/01_data_audit_and_split.ipynb` into `data/splits/train.csv` (**12,712**), `data/splits/val.csv` (**2,724**), and `data/splits/test.csv` (**2,724**), with metadata in `data/splits/split_manifest.json`.
- **Fair Evaluation & Augmentation Rule:** All models share the exact same split (`random_state = 42`). Data augmentation (4x on training samples) and per-model checkpoint selection use training/validation splits only; the test set is evaluated **once** at the end.

## Models & Evaluation Pipeline
| Stage | Purpose / Problem Addressed | Data / Split Rule | Primary Metric & Output |
|-------|-----------------------------|-------------------|-------------------------|
| Baseline Compact CNN (from scratch, 423,562 params) | Establish a benchmark before heavier models | Locked stratified split (`random_state = 42`); best checkpoint on val Macro F1 | **Macro-Averaged F1-Score** + **Overall Accuracy** + validation log |
| Single-Architecture DL Model (ResNet-18, 11,181,642 params, ImageNet pretrained) | Evaluate one full architecture on the same split | Trained on training split; monitored via train vs. validation curves | **Macro-Averaged F1-Score** + **Overall Accuracy** + checkpoint notes |
| Hybrid Model (CNN–Transformer, 671,018 params, from scratch) | Combine CNN local features with self-attention on the same split | Trained and selected on the same split and validation set | Metric comparison & error analysis (*false negatives* vs. *false positives*) |
| Evaluation & Error Analysis (notebook 06) | Fair cross-model comparison and class/field confusion analysis | Validation for comparison; test set opened **once** after all models are frozen | Confusion matrix, misclassified examples, limitations & ethics notes |

## How to run

1. `pip install -r requirements.txt`
2. Letak dataset di `data/PlantVillage/<class>/<image>` (18,160 imej, 10 kelas) — tidak di-commit.
3. Checkpoint models sudah di-commit dalam `models/`: `baseline_compact_cnn_best.pt`, `best_resnet18.pth`, `best_hybrid.pth` — letak semula hanya jika kau retrain.
4. Jalankan notebook ikut urutan, buka folder `notebooks/` dalam Jupyter:
   `01_data_audit_and_split` → `02_train_augmentation` → `03_baseline_cnn` → `04_single_arch_resnet` → `05_hybrid_model` → `06_evaluation_and_error_analysis`.
   (04 dan 05 mengimport `dataset_load` dari cwd, jadi cwd mesti `notebooks/`.)
5. `06` mencari checkpoint dalam `models/` dahulu, kemudian `notebooks/`. Ia menilai val secara lalai (`RUN_FINAL_TEST = False`).
6. Test split dinilai SEKALI: set `RUN_FINAL_TEST = True`, run sekali, kemudian biar semula `False`.

Tested environment: Python 3.11, torch 2.7.0+cu128, torchvision, NVIDIA RTX 4050 (6 GB). CPU-only works for evaluation (use `num_workers=0`, `batch_size=64`).

## Checkpoints

The 3 trained checkpoints **are** committed in `models/`: `.gitignore` still ignores `*.pt` / `*.pth` generally, but carries the negation lines `!models/baseline_compact_cnn_best.pt`, `!models/best_resnet18.pth` and `!models/best_hybrid.pth` so exactly these three files are tracked (any other `*.pt` / `*.pth` stays ignored). They are written by the training notebooks and read by notebook 06:

| Model | File | Written by | Expected sha256 |
|---|---|---|---|
| Baseline Compact CNN | `models/baseline_compact_cnn_best.pt` | notebook 03 (`repo_root/models/`) | `412a56c5…7baa6a` |
| ResNet-18 | `best_resnet18.pth` — notebook 04 writes to `notebooks/`, place in `models/` | notebook 04 | `f7c1456c…84e2ad1` |
| Hybrid CNN-Transformer | `best_hybrid.pth` — notebook 05 writes to `notebooks/`, place in `models/` | notebook 05 | `fdd28392…346e181` |

Notebook 06 looks in `models/` first, then `notebooks/`, and stops with a clear `FileNotFoundError` if a checkpoint is missing.

## Results (validation, 2,724 images — best checkpoint per model)

| Model | Init | Params | Val Macro-F1 | Val Accuracy | Errors | Worst class (F1) |
|---|---|---|---|---|---|---|
| Baseline Compact CNN | from scratch | 423,562 | 0.9801 | 0.9860 | 38 | Tomato_mosaic_virus (0.9558) |
| ResNet-18 | ImageNet pretrained | 11,181,642 | 0.9971 | 0.9982 | 5 | Tomato_mosaic_virus (0.9912) |
| Hybrid CNN-Transformer | from scratch | 671,018 | 0.9912 | 0.9923 | 21 | Spider_mites Two-spotted_spider_mite (0.9820) |

Source: `reports/model_comparison_val.csv` (written by notebook 06).

Test-set results: [to be filled after the one-time test run — `reports/model_comparison_test.csv`].

## Limitations
- ResNet-18 uses ImageNet-pretrained weights; baseline and hybrid are trained from scratch.
- Single run per arm (seed 42) — no variance estimate.
- 7 duplicate-content image pairs exist across splits (4 train↔test, 3 train↔val; ~0.26%).
- Augmentation is deterministic per sample index (3 fixed variants per image every epoch).
- Best checkpoint selected on validation (Macro F1 for baseline; accuracy for ResNet-18 and hybrid).
- Split CSV file paths use Windows backslashes; on Linux/Colab normalise `\` to `/`.
- Notebook 04/05 must be run with cwd = `notebooks/`.
- Notebook 04's final cell is labelled "Testing" but evaluates the validation split.

## Optional demo app (Streamlit)

An optional inference-only demo lives in `app/` (it does not change any reported number):

```bash
pip install -r requirements.txt -r app/requirements.txt
streamlit run app/streamlit_app.py
```

The UI is a "tomato field log" theme (Instrument Serif + Inter + Space Mono) now on a v3 palette — white paper `#FFFAF9`, soft pink, red accent `#C7243A` — with abstract pink blobs, a sun disc and a three-layer mountain-ridge background (CSS-only, in `app/theme.py`). It is responsive down to phone width (≤700px), and `.streamlit/config.toml` holds the matching theme tokens. Pick one of the three models from the clickable model cards (empty state) or the tab row (result state), upload a leaf photo or tick "Random validation leaf", and read the predicted condition with confidence, a top-5 differential and the checkpoint provenance (path + SHA-256). Checkpoints are read from `models/` (same lookup as notebook 06).

## Live demo (Streamlit Community Cloud)

The same demo app is deployed at:

**https://bics4343-groupa4-tomato-demo.streamlit.app/**

- **Checkpoints:** the 3 checkpoints are committed in `models/` (`baseline_compact_cnn_best.pt`, `best_resnet18.pth`, `best_hybrid.pth`) so the hosted app loads the exact same frozen weights that produced the reported numbers. It is inference-only and **does not change any reported number**.
- **Requirements on Linux:** the root `requirements.txt` pins the CPU wheels for the cloud host via environment markers — `torch==2.7.0+cpu; sys_platform == "linux"` and `torchvision==0.22.0+cpu; sys_platform == "linux"` (with `--extra-index-url https://download.pytorch.org/whl/cpu`), while non-Linux keeps `torch>=2.0` / `torchvision>=0.15`. The app entry point is `app/streamlit_app.py` (Python 3.11).
- **Fresh Windows installs (GPU training):** install a CUDA torch build first, e.g. `pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128`, because the root `requirements.txt` carries `--extra-index-url https://download.pytorch.org/whl/cpu` and can resolve `torch==2.7.0+cpu` on Windows too. Existing GPU environments are unaffected.
- **Cold start:** Streamlit Community Cloud sleeps the app after ~12 hours idle; the first load can take 30–60 s. Open the URL 2–3 minutes before a demo or recording so the app is already awake.
- **Upload a leaf photo:** on the hosted app the "Random validation leaf" checkbox is disabled, because the PlantVillage validation images are not bundled in the repo (dataset is git-ignored). Upload a leaf photo instead and pick the model tab (Baseline CNN / ResNet-18 / Hybrid CNN–Transformer).
- **Local fallback:** `pip install -r requirements.txt -r app/requirements.txt` then `streamlit run app/streamlit_app.py`; with the dataset present locally, "Random validation leaf" works.

## Repository structure
```
deepl-learning-group-project/
├── data/
│   ├── splits/          # train.csv, val.csv, test.csv, split_manifest.json (locked, seed 42)
│   └── PlantVillage/    # raw images (ignored by git; not committed)
├── models/              # the 3 committed checkpoints (baseline, resnet18, hybrid)
├── app/                 # optional Streamlit demo (inference only) — theme.py + streamlit_app.py
├── .streamlit/          # config.toml theme tokens for the optional demo
├── notebooks/           # 01_data_audit_and_split … 06_evaluation_and_error_analysis,
│                        # dataset_load.py (shared Dataset/DataLoader),
│                        # models.py (architectures used by notebook 06)
├── reports/             # validation/test prediction CSVs, model_comparison_*.csv,
│                        # figures/, run_metadata.json
├── src/                 # placeholder only (guide.md); reusable modules live in notebooks/
├── README.md
└── requirements.txt
```
