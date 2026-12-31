"""Optional Streamlit demo — tomato leaf classifier using the three checkpoints.

Run from the repo root:
    streamlit run app/streamlit_app.py

This is a demo only. The reported numbers come from notebooks/06_evaluation_and_error_analysis.ipynb.
"""
from pathlib import Path
import pandas as pd
import streamlit as st
from PIL import Image

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import inference as inf

st.set_page_config(page_title="Tomato Leaf Classifier — Group A4", page_icon="🍅", layout="wide")

REPO_ROOT = inf.REPO_ROOT
VAL_CSV = REPO_ROOT / "data" / "splits" / "val.csv"
VAL_PRED = {v["slug"]: REPO_ROOT / "reports" / f"val_predictions_{v['slug']}.csv" for v in inf.MODEL_SPECS.values()}


@st.cache_resource(show_spinner="Loading model...")
def get_model(name: str):
    return inf.load_model(name, device="cpu")


st.title("🍅 Tomato Leaf Condition Classifier")
st.caption("BICS 4343 · Group A4 · demo of the three trained checkpoints (inference only — no tuning).")

with st.sidebar:
    st.header("Model")
    model_name = st.selectbox("Choose a model", list(inf.MODEL_SPECS))
    spec = inf.MODEL_SPECS[model_name]
    st.write(f"Checkpoint: `{spec['file']}`")
    st.write(f"Init: {spec['init']} · Params: {spec['params']:,}")
    try:
        ck = inf.find_checkpoint(spec["file"])
        st.success(f"Found: {ck.relative_to(REPO_ROOT)}")
    except FileNotFoundError as e:
        st.error(str(e))
        st.stop()
    val_note = ""
    try:
        cmp = pd.read_csv(REPO_ROOT / "reports" / "model_comparison_val.csv")
        row = cmp[cmp["Model"] == model_name].iloc[0]
        val_note = f"Val Macro-F1 {row['Macro F1']:.4f} · Val Acc {row['Accuracy']:.4f}"
        st.info(val_note)
    except Exception:
        pass

col1, col2 = st.columns([1, 1.2])

with col1:
    st.subheader("1. Input image")
    uploaded = st.file_uploader("Upload a tomato leaf photo (JPG/PNG)", type=["jpg", "jpeg", "png"])
    use_sample = st.checkbox("Or use a random validation image", value=uploaded is None and VAL_CSV.exists())
    img = None
    if uploaded is not None:
        img = Image.open(uploaded)
    elif use_sample and VAL_CSV.exists():
        df_val = pd.read_csv(VAL_CSV)
        row = df_val.sample(1, random_state=None).iloc[0]
        path = REPO_ROOT / row["filepath"]
        if path.exists():
            img = Image.open(path)
            st.caption(f"Sample: `{row['label'].replace('Tomato___', '')}` (not shown to the model)")
        else:
            st.warning(f"Sample image not found: {path}")
    if img is not None:
        st.image(img, caption="Input", width="stretch")

with col2:
    st.subheader("2. Prediction")
    if img is None:
        st.info("Upload an image or tick the sample-image box in the sidebar to start.")
    else:
        model = get_model(model_name)
        probs = inf.predict_probs(img, model, device="cpu")
        order = probs.argsort()[::-1]
        top = order[0]
        st.metric("Predicted class", inf.pretty(inf.CLASSES[top]), f"{probs[top]*100:.1f}% confidence")
        chart_df = pd.DataFrame(
            {"probability": [float(probs[i]) for i in order[:5]]},
            index=[inf.pretty(inf.CLASSES[i]) for i in order[:5]],
        )
        st.bar_chart(chart_df)
        with st.expander("Top-5 detail"):
            for i in order[:5]:
                st.write(f"{inf.pretty(inf.CLASSES[i])} — {probs[i]*100:.2f}%")

st.divider()
st.caption(
    "Demo only. Reported validation/test numbers and error analysis are produced by "
    "notebooks/06_evaluation_and_error_analysis.ipynb (reports/model_comparison_val.csv, model_comparison_test.csv)."
)
