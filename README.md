# BICS 4343 · Group A4 · Tomato Leaf Pathogen Detection
###### Project Planning : https://www.canva.com/design/DAHb7J0M-v0/GIJEtUL5bNE_zk0ponQ4JA/edit?ui=eyJBIjp7fX0
###### Course & Rubric : https://italeemc.iium.edu.my/mod/assign/view.php?id=63625&action=view

Official repository for **Group A4** in **BICS 4343 Neural Network and Deep Learning (Semester 1, 2026/2027)** at IIUM. This project builds and compares deep learning models to classify tomato (*Solanum lycopersicum*) leaf conditions from RGB images.

| Matric  | Name / Alias | Focus Area | Branch | Primary Deliverable |
|---------|--------------|------------|--------|---------------------|
| 2418711 | Adam         | Repo Setup, Stratified Split & Framing | `main` / `feat/repo-setup` / `feat/data-split` | Repo structure, `README.md`, `.gitignore`, fixed stratified split & TPE |
| -       | adamidlan    | Data Audit, Preprocessing & Baseline | `exp/baseline-cnn` | 10,000-image integrity check, preprocessing & baseline CNN |
| -       | ishkan       | Single-Arch & Hybrid Model | `exp/single-arch`, `exp/hybrid-model` | Single architecture, hybrid model (post-instructor check) & experiment log |
| -       | Adil         | Tuning, Evaluation & Final Report | `feat/eval-report` | Validation-only tuning, test evaluation, error analysis, report & AI log |

## Models & Evaluation Pipeline
| Stage | Purpose / Problem Addressed | Data / Split Rule | Primary Metric & Output |
|-------|-----------------------------|-------------------|-------------------------|
| Baseline (Compact CNN) | Establish a benchmark before heavier models | Uses Adam's locked stratified train/validation/test split (`random_state` fixed) | **Macro-Averaged F1-Score** + **Overall Accuracy** + validation log |
| Single-Architecture DL Model | Evaluate one full architecture (e.g., ResNet) on the same split | Trained on training split; monitored via train vs. validation curves | **Macro-Averaged F1-Score** + **Overall Accuracy** + checkpoint notes |
| Hybrid Model | Combine two or more DL architectures (after instructor confirmation) with clear justification | Trained and tuned on the same split and validation set | Metric comparison & error analysis (*false negatives* vs. *false positives*) |
| Test Set Evaluation & Error Analysis | Fair cross-model comparison and class/field confusion analysis | Test set opened **only once** after tuning is complete | Confusion matrix, misclassified classes, limitations & ethics notes |

## Repository Structure
```text
deepl-learning-group-project/
├── data/       # Split script & stratified split manifests (raw images ignored)
├── src/        # Reusable Python modules (preprocessing, models, training, evaluation)
├── notebooks/  # Runnable Jupyter/Colab notebooks (executed top-to-bottom)
├── reports/    # Report draft (max 10 pages + appendix), slides & AI declaration/log
├── README.md
└── requirements.txt