"""Optional Streamlit demo — Tomato field log (inference only).

Run from the repo root:
    streamlit run app/streamlit_app.py

UI: "tomato field log" look (see streamlit-ui-redesign-v2-field.figcraft).
Reported numbers (val macro-F1 / accuracy) are read from reports/model_comparison_val.csv;
all model predictions come from app/inference.py and the checkpoints in models/.
"""
import base64
import hashlib
import io
import os
import random
import sys
from pathlib import Path

import pandas as pd
import streamlit as st
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inference as inf  # noqa: E402
import theme  # noqa: E402

REPO_ROOT = inf.REPO_ROOT
VAL_CSV = REPO_ROOT / "data" / "splits" / "val.csv"
CMP_CSV = REPO_ROOT / "reports" / "model_comparison_val.csv"
MODELS = list(inf.MODEL_SPECS)
DEFAULT_MODEL = "Hybrid CNN-Transformer"
# True on Streamlit Community Cloud (its badge overlays the bottom-right corner),
# False on a local Windows run.
IS_CLOUD = os.environ.get("USER") == "appuser" or Path("/home/appuser").exists()

st.set_page_config(page_title="Tomato field log — Group A4", layout="wide")


# ---------------------------------------------------------------- cached data
@st.cache_data(show_spinner=False)
def val_metrics() -> dict:
    """{model_name: (macro_f1, accuracy)} from reports/model_comparison_val.csv (empty if missing)."""
    try:
        df = pd.read_csv(CMP_CSV)
        return {r["Model"]: (float(r["Macro F1"]), float(r["Accuracy"])) for _, r in df.iterrows()}
    except Exception:
        return {}


@st.cache_data(show_spinner=False)
def val_table():
    try:
        df = pd.read_csv(VAL_CSV)
        df["label"] = df["label"].astype(str)
        return df
    except Exception:
        return None


@st.cache_resource(show_spinner="Loading checkpoint...")
def get_model(name: str):
    return inf.load_model(name, device="cpu")


# ---------------------------------------------------------------- helpers
def image_to_data_uri(img: Image.Image, max_side: int = 512) -> str:
    img = img.convert("RGB")
    if max(img.size) > max_side:
        img = img.copy()
        img.thumbnail((max_side, max_side))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=88)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def short_sha(path: Path) -> str:
    h = hashlib.sha256(path.read_bytes()).hexdigest()
    return f"{h[:8]}…{h[-7:]}"


def ckpt_rel(name: str) -> str:
    return str(inf.find_checkpoint(inf.MODEL_SPECS[name]["file"]).relative_to(REPO_ROOT))


def select_model(name: str) -> None:
    st.session_state["model"] = name


def clear_pick() -> None:
    for k in ("uploader", "sample_chk", "sample_idx"):
        st.session_state.pop(k, None)


st.session_state.setdefault("model", DEFAULT_MODEL)
active = st.session_state["model"]
metrics = val_metrics()
df_val = val_table()
# dataset images are gitignored, so the hosted demo has no validation leaves
val_imgs_ok = bool(df_val is not None and len(df_val) and (REPO_ROOT / df_val["filepath"].iloc[0]).exists())

st.markdown(theme.CSS, unsafe_allow_html=True)
st.markdown(theme.header_html(), unsafe_allow_html=True)

# Hero only when there is no image yet (uses the previous-run widget state so the
# hero can sit above the dropzone, as in the approved mockup).
prev_has_input = (st.session_state.get("uploader") is not None) or bool(st.session_state.get("sample_chk"))
if not prev_has_input:
    st.markdown(theme.empty_hero_html(), unsafe_allow_html=True)

# ---------------------------------------------------------------- input row
in_col, chk_col = st.columns([0.66, 0.34], gap="medium")
with in_col:
    with st.container(key="dropzone"):
        uploaded = st.file_uploader(
            "Upload a leaf photo", type=["jpg", "jpeg", "png"],
            key="uploader", label_visibility="collapsed",
        )
with chk_col:
    st.markdown('<div style="height:14px"></div>', unsafe_allow_html=True)
    sample_on = st.checkbox("Random validation leaf", key="sample_chk", disabled=not val_imgs_ok,
                            help=None if val_imgs_ok else "Hosted demo: validation images are not bundled — upload a leaf photo.")
    if not val_imgs_ok:
        st.caption("Hosted demo: upload a leaf photo (validation images not bundled).")

img = None          # PIL image to classify
source_kind = None  # "sample" | "upload"
sample_row_idx = None

if uploaded is not None:
    img = Image.open(uploaded)
    source_kind = "upload"
elif sample_on and df_val is not None and len(df_val):
    if st.session_state.get("sample_idx") is None:
        st.session_state["sample_idx"] = random.randrange(len(df_val))
    sample_row_idx = int(st.session_state["sample_idx"])
    p = REPO_ROOT / df_val["filepath"].iloc[sample_row_idx]
    if p.exists():
        img = Image.open(p)
        source_kind = "sample"

# ---------------------------------------------------------------- empty state cards
if img is None:
    with st.container(key="cards"):
        cols = st.columns(3)
        for i, name in enumerate(MODELS):
            spec = inf.MODEL_SPECS[name]
            f1, acc = metrics.get(name, (None, None))
            label = theme.card_label(name, f1, acc, spec["params"], spec["init"], name == active)
            with cols[i]:
                st.button(label, key=f"card-{spec['slug']}",
                          type="primary" if name == active else "secondary",
                          on_click=select_model, args=(name,), width="stretch")
    st.markdown(theme.footer_html(cloud=IS_CLOUD), unsafe_allow_html=True)
    st.stop()

# uploader hidden while a result is shown — "PICK ANOTHER LEAF" brings it back
st.markdown("<style>.st-key-dropzone { display: none; }</style>", unsafe_allow_html=True)

# ---------------------------------------------------------------- result state
left, right = st.columns([0.42, 0.58], gap="large")

with left:
    st.markdown(theme.kicker("SPECIMEN · TOMATO LEAF"), unsafe_allow_html=True)
    if source_kind == "sample":
        tagline = f"PLANT 04-118 · PLOT 04 · VAL {sample_row_idx + 1:,} / {len(df_val):,}"
    else:
        fname = (uploaded.name if uploaded is not None else "image")[:26].upper()
        tagline = f"UPLOAD · {fname} · NO VAL ROW"
    st.markdown(theme.specimen_html(image_to_data_uri(img), tagline), unsafe_allow_html=True)

    with st.container(key="actions"):
        st.button("PICK ANOTHER LEAF", key="pick_btn", on_click=clear_pick)

    spec = inf.MODEL_SPECS[active]
    try:
        sha = short_sha(inf.find_checkpoint(spec["file"]))
        ckpt = ckpt_rel(active)
    except FileNotFoundError:
        sha, ckpt = "missing", spec["file"]
    prov_rows = [
        ("SOURCE", f"val.csv row {sample_row_idx + 1:,} of {len(df_val):,}" if source_kind == "sample"
         else f"uploaded file ({uploaded.name if uploaded is not None else 'image'})"),
        ("CHECKPOINT", ckpt),
        ("SHA-256", sha),
    ]
    st.markdown(theme.prov_html(prov_rows), unsafe_allow_html=True)

with right:
    with st.container(key="tabs"):
        tcols = st.columns([0.36, 0.28, 0.36], gap="small")
        for i, name in enumerate(MODELS):
            f1 = metrics.get(name, (None, None))[0]
            label = f"{theme.TAB_SHORT[name]} · {f1:.4f}" if f1 is not None else theme.TAB_SHORT[name]
            with tcols[i]:
                st.button(label, key=f"tab-{inf.MODEL_SPECS[name]['slug']}",
                          type="primary" if name == active else "secondary",
                          on_click=select_model, args=(name,), width="stretch")

    try:
        model = get_model(active)
        probs = inf.predict_probs(img, model, device="cpu")
    except FileNotFoundError as e:
        st.error(str(e))
        st.stop()

    order = probs.argsort()[::-1][:5]
    top_raw = inf.CLASSES[int(order[0])]
    short, sub = theme.SHORT_NAMES.get(top_raw, (inf.pretty(top_raw), inf.pretty(top_raw)))
    conf = float(probs[order[0]] * 100.0)

    st.markdown(theme.diagnosis_html(short, sub, conf), unsafe_allow_html=True)
    st.markdown(theme.bar_html(conf), unsafe_allow_html=True)
    rows = [(theme.diff_label(inf.CLASSES[int(j)]), float(probs[j] * 100.0)) for j in order]
    st.markdown(theme.diff_html(rows), unsafe_allow_html=True)

    f1 = metrics.get(active, (None, None))[0]
    strip = [theme.TAB_SHORT[active].upper(), f"{spec['params']:,} PARAMS", spec["init"].upper()]
    if f1 is not None:
        strip.append(f"VAL MACRO-F1 {f1:.4f}")
    st.markdown(theme.strip_html(strip), unsafe_allow_html=True)

st.markdown(theme.footer_html(cloud=IS_CLOUD), unsafe_allow_html=True)
