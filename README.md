# BICS 4343 · Group A4 · Tomato Leaf Pathogen Detection
###### Project Planning : https://www.canva.com/design/DAHb7J0M-v0/GIJEtUL5bNE_zk0ponQ4JA/edit?ui=eyJBIjp7fX0
###### Course & Rubric : https://italeemc.iium.edu.my/mod/assign/view.php?id=63625&action=view

Official repository for **Group A4** in **BICS 4343 Neural Network and Deep Learning (Semester 1, 2026/2027)** at IIUM. This project builds and compares deep learning models to classify tomato (*Solanum lycopersicum*) leaf conditions from RGB images across **10 classes** (9 foliar disease/pest conditions and 1 healthy class).

| Matric  | Name / Alias | Focus Area | Branch | Primary Deliverable |
|---------|--------------|------------|--------|---------------------|
| 2418711 | Adam         | Repo Setup, Stratified Split & Framing | `main` / `feat/repo-setup` / `feat/data-split` | Repo structure, `README.md`, `.gitignore`, fixed stratified split (`seed = 42`) & TPE |
| -       | adamidlan    | Data Audit, Preprocessing & Baseline | `exp/baseline-cnn` | 18,160-image integrity check, preprocessing, 4x train augmentation & baseline CNN |
| -       | ishkan       | Single-Arch & Hybrid Model | `exp/single-arch`, `exp/hybrid-model` | Single architecture, hybrid model (post-instructor check) & experiment log |
| -       | Adil         | Tuning, Evaluation & Final Report | `feat/eval-report` | Validation-only tuning, test evaluation, error analysis, report & AI log |

## Dataset & Stratified Split (`70/15/15`)
- **Dataset Source:** Tomato leaf subset from [PlantVillage](https://www.kaggle.com/datasets/mohitsingh1804/plantvillage) (**18,160** verified `256 x 256` RGB images across **10 classes**; raw image files under `data/PlantVillage/` are ignored locally via `.gitignore`).
- **Locked Split (`random_state = 42`):** Pooled and split `70/15/15` via `notebooks/01_data_audit_and_split.ipynb` into `data/splits/train.csv` (**12,712**), `data/splits/val.csv` (**2,724**), and `data/splits/test.csv` (**2,724**), with metadata in `data/splits/split_manifest.json`.
- **Fair Evaluation & Augmentation Rule:** All models share the exact same split (`random_state = 42`). Data augmentation (up to 4x on training samples) and hyperparameter tuning use training/validation splits only; the test set is evaluated **once** at the end.

## Models & Evaluation Pipeline
| Stage | Purpose / Problem Addressed | Data / Split Rule | Primary Metric & Output |
|-------|-----------------------------|-------------------|-------------------------|
| Baseline (Compact CNN) | Establish a benchmark before heavier models | Uses the locked stratified train/validation/test split (`random_state = 42`) | **Macro-Averaged F1-Score** + **Overall Accuracy** + validation log |
| Single-Architecture DL Model | Evaluate one full architecture (e.g., ResNet) on the same split | Trained on training split; monitored via train vs. validation curves | **Macro-Averaged F1-Score** + **Overall Accuracy** + checkpoint notes |
| Hybrid Model | Combine two or more DL architectures (after instructor confirmation) with clear justification | Trained and tuned on the same split and validation set | Metric comparison & error analysis (*false negatives* vs. *false positives*) |
| Test Set Evaluation & Error Analysis | Fair cross-model comparison and class/field confusion analysis | Test set opened **only once** after tuning is complete | Confusion matrix, misclassified classes, limitations & ethics notes |

## Quick Setup
```bash
git clone [https://github.com/adamnaemman/deepl-learning-group-project.git](https://github.com/adamnaemman/deepl-learning-group-project.git)
cd deepl-learning-group-project
pip install -r requirements.txt

deepl-learning-group-project/
├── data/       # Split manifests (`train.csv`, `val.csv`, `test.csv`, `split_manifest.json`); raw images ignored
├── src/        # Reusable Python modules (preprocessing, models, training, evaluation)
├── notebooks/  # Runnable Jupyter/Colab notebooks (`01_data_audit_and_split.ipynb`, experiments)
├── reports/    # Report draft (max 10 pages + appendix), slides & AI declaration/log
├── README.md
└── requirements.txt

