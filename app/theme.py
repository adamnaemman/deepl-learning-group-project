# -*- coding: utf-8 -*-
"""Theme + HTML builders for the optional Streamlit demo (Tomato field log).

Pure Python: no `streamlit` import here, so the builders can be unit-tested.
Copy is English (design doc §10.1); palette matches the FigCraft v3 "mountain"
mock (red / soft pink / white, streamlit-ui-redesign-v3-mountain.figcraft).
"""
from __future__ import annotations

import datetime
import html as _html
from urllib.parse import quote

PALETTE = {
    "paper": "#FFFAF9",
    "paper2": "#FBE4E6",
    "kraft": "#FFF3F3",
    "card": "#FFFFFF",
    "ink": "#3A1F24",
    "muted": "#8C6B70",
    "rule": "#EFD6D9",
    "krule": "#E6BCC2",
    "tomato": "#C7243A",
    "tomato_soft": "#F9E0E3",
    "leaf": "#E39AA4",
    "sun": "#F4BCC3",
    "soil": "#9B6E73",
}

# Display names per raw dataset class (short title + italic sub-line).
SHORT_NAMES = {
    "Tomato___Bacterial_spot": ("Bacterial spot", "Tomato bacterial spot"),
    "Tomato___Early_blight": ("Early blight", "Tomato early blight"),
    "Tomato___Late_blight": ("Late blight", "Tomato late blight"),
    "Tomato___Leaf_Mold": ("Leaf mold", "Tomato leaf mold"),
    "Tomato___Septoria_leaf_spot": ("Septoria leaf spot", "Tomato septoria leaf spot"),
    "Tomato___Spider_mites Two-spotted_spider_mite": ("Spider mites", "Two-spotted spider mite"),
    "Tomato___Target_Spot": ("Target spot", "Tomato target spot"),
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": ("Yellow leaf curl virus", "Tomato yellow leaf curl virus"),
    "Tomato___Tomato_mosaic_virus": ("Mosaic virus", "Tomato mosaic virus"),
    "Tomato___healthy": ("Healthy", "Healthy leaf"),
}

TAB_SHORT = {
    "Baseline Compact CNN": "Baseline CNN",
    "ResNet-18": "ResNet-18",
    "Hybrid CNN-Transformer": "Hybrid CNN–Transformer",
}

MOUNTAIN_SVG = (
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100' preserveAspectRatio='none'>"
    "<path d='M0 62 L8 52 L16 60 L26 44 L34 55 L44 38 L54 52 L62 46 L72 58 L82 40 L92 54 L100 48 L100 100 L0 100 Z' fill='#F6D3D8'/>"
    "<path d='M0 76 L10 64 L20 72 L30 58 L42 70 L52 60 L64 73 L74 62 L86 74 L94 66 L100 72 L100 100 L0 100 Z' fill='#EFB7BF'/>"
    "<path d='M0 88 L12 78 L24 86 L36 74 L48 84 L60 78 L72 88 L84 80 L100 88 L100 100 L0 100 Z' fill='#E59AA5'/>"
    "</svg>"
)
MOUNTAIN_URI = "data:image/svg+xml," + quote(MOUNTAIN_SVG)

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter:wght@400;600&family=Space+Mono:wght@400;700&display=swap');

:root {{
  --tfl-paper:{PALETTE['paper']}; --tfl-paper2:{PALETTE['paper2']}; --tfl-kraft:{PALETTE['kraft']};
  --tfl-card:{PALETTE['card']}; --tfl-ink:{PALETTE['ink']}; --tfl-muted:{PALETTE['muted']};
  --tfl-rule:{PALETTE['rule']}; --tfl-krule:{PALETTE['krule']}; --tfl-tomato:{PALETTE['tomato']};
  --tfl-leaf:{PALETTE['leaf']}; --tfl-sun:{PALETTE['sun']}; --tfl-soil:{PALETTE['soil']};
}}

/* ---- Streamlit chrome ---- */
.stApp {{ color: var(--tfl-ink); background-color: var(--tfl-paper); }}
/* v3 mountain backdrop: 3 ridge layers + sun disc + 3 blobs. Painted on the
   scroll container with background-attachment: local so the ridges sit at the
   bottom of the page content (behind the footer) on short and tall layouts
   alike; sizes/positions are the FigCraft v3 mock (mock_mountain.html). */
[data-testid="stMain"] {{
  background-color: transparent;
  background-image:
    url("{MOUNTAIN_URI}"),
    radial-gradient(circle closest-side at 50% 50%, #F4BCC3 0 99.5%, rgba(244,188,195,0) 100%),
    radial-gradient(circle closest-side at 50% 50%, rgba(249,216,221,0.55) 0 99.5%, rgba(249,216,221,0) 100%),
    radial-gradient(circle closest-side at 50% 50%, rgba(251,226,229,0.70) 0 99.5%, rgba(251,226,229,0) 100%),
    radial-gradient(circle closest-side at 50% 50%, rgba(243,186,193,0.30) 0 99.5%, rgba(243,186,193,0) 100%);
  background-repeat: no-repeat;
  background-attachment: local;
  background-size: 100% 236px, 200px 200px, 460px 460px, 330px 330px, 260px 260px;
  background-position: bottom center, right 90px bottom 90px, left -170px top -190px, right -100px top -120px, left -90px bottom -50px;
}}
.block-container {{ padding: 0 56px 1.2rem 56px; max-width: 1440px; }}
/* footer sits on the bottom edge over the ridges when the page is shorter than
   the viewport (mock: footer absolute at bottom 28px); no effect when it scrolls */
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] {{ min-height: calc(100vh - 20px); }}
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:last-child {{ margin-top: auto; }}
header[data-testid="stHeader"] {{ background: transparent; }}
#MainMenu {{ visibility: hidden; }}
[data-testid="stToolbar"] {{ display: none; }}
[data-testid="stDecoration"] {{ display: none; }}
[data-testid="stSidebar"] {{ display: none; }}
footer {{ visibility: hidden; }}
.stMarkdown, .stMarkdown p {{ margin-bottom: 0 !important; }}
[data-testid="stVerticalBlock"] {{ gap: 0.4rem; }}

/* ---- custom blocks ---- */
.tfl-head {{ display: flex; align-items: center; justify-content: space-between;
  height: 86px; border-bottom: 1px solid var(--tfl-rule); margin-bottom: 0; }}
.tfl-brand {{ display: flex; align-items: center; gap: 12px; }}
.tfl-name {{ font-family: 'Instrument Serif', Georgia, serif; font-style: italic; font-size: 30px; line-height: 1; color: var(--tfl-ink); white-space: nowrap; }}
.tfl-kick {{ font-family: 'Space Mono', Consolas, monospace; font-size: 11px; letter-spacing: 1.6px;
  text-transform: uppercase; color: var(--tfl-muted); }}
.tfl-meta {{ display: flex; align-items: center; gap: 22px; font-family: 'Space Mono', Consolas, monospace;
  font-size: 11px; letter-spacing: 1.4px; color: var(--tfl-muted); text-transform: uppercase; white-space: nowrap; }}
.tfl-chip {{ border: 1px solid var(--tfl-krule); padding: 6px 10px 5px; color: var(--tfl-ink); background: #FFFFFF; }}
.tfl-spec {{ margin-top: 10px; margin-bottom: 12px; background: var(--tfl-kraft); border: 1px solid var(--tfl-krule); padding: 14px 14px 12px; max-width: 454px; }}
.tfl-spec img {{ width: 100%; display: block; aspect-ratio: 1/1; object-fit: cover; }}
.tfl-cap {{ display: flex; justify-content: space-between; font-family: 'Space Mono', Consolas, monospace;
  font-size: 10.5px; color: var(--tfl-soil); padding-top: 10px; letter-spacing: 0.4px; }}
.tfl-tagline {{ display: flex; justify-content: space-between; border-top: 1px solid var(--tfl-krule); margin-top: 8px;
  padding-top: 8px; font-family: 'Space Mono', Consolas, monospace; font-size: 10px; letter-spacing: 1px;
  color: var(--tfl-soil); text-transform: uppercase; }}
.tfl-provblock {{ margin-top: 10px; padding-top: 12px; border-top: 1px solid var(--tfl-rule);
  display: flex; flex-direction: column; gap: 6px; }}
.tfl-pr {{ display: flex; gap: 12px; align-items: baseline; }}
.tfl-pk {{ width: 84px; font-family: 'Space Mono', Consolas, monospace; font-size: 10px; letter-spacing: 1.2px;
  text-transform: uppercase; color: var(--tfl-muted); }}
.tfl-pv {{ font-family: 'Space Mono', Consolas, monospace; font-size: 10.5px; color: var(--tfl-ink); letter-spacing: 0.3px;
  word-break: break-all; }}
.tfl-diag {{ display: flex; justify-content: space-between; align-items: flex-end; margin-top: 8px; }}
.tfl-h1 {{ font-family: 'Instrument Serif', Georgia, serif; font-size: 72px; font-weight: 400; line-height: 0.95;
  letter-spacing: -0.5px; color: var(--tfl-ink); margin-top: 10px; }}
.tfl-sub {{ font-family: 'Instrument Serif', Georgia, serif; font-style: italic; font-size: 26px;
  color: var(--tfl-muted); padding-top: 6px; }}
.tfl-conf {{ text-align: right; }}
.tfl-lbl {{ font-family: 'Space Mono', Consolas, monospace; font-size: 10.5px; letter-spacing: 1.4px;
  color: var(--tfl-muted); text-transform: uppercase; padding-bottom: 6px; }}
.tfl-num {{ font-family: 'Instrument Serif', Georgia, serif; font-size: 60px; line-height: 1; color: var(--tfl-tomato); }}
.tfl-bar {{ height: 10px; background: var(--tfl-paper2); margin-top: 18px; position: relative; }}
.tfl-bar i {{ position: absolute; left: 0; top: 0; height: 10px; background: var(--tfl-tomato); display: block; }}
.tfl-barnote {{ font-family: 'Space Mono', Consolas, monospace; font-size: 10.5px; color: var(--tfl-muted);
  padding-top: 8px; letter-spacing: 0.4px; }}
.tfl-diff {{ margin-top: 18px; border-top: 1px solid var(--tfl-rule); padding-top: 14px; }}
.tfl-row {{ display: flex; align-items: center; gap: 14px; height: 44px; border-bottom: 1px solid var(--tfl-rule); }}
.tfl-rk {{ width: 22px; font-family: 'Space Mono', Consolas, monospace; font-size: 11px; color: var(--tfl-muted); }}
.tfl-nm {{ width: 290px; font-size: 15px; color: var(--tfl-ink); }}
.tfl-rb {{ flex: 1; height: 6px; background: var(--tfl-paper2); position: relative; }}
.tfl-rb i {{ position: absolute; left: 0; top: 0; height: 6px; background: var(--tfl-leaf); display: block; }}
.tfl-row.top .tfl-nm {{ font-weight: 600; }}
.tfl-row.top .tfl-rb i {{ background: var(--tfl-tomato); }}
.tfl-pc {{ width: 72px; text-align: right; font-family: 'Space Mono', Consolas, monospace; font-size: 11.5px;
  color: var(--tfl-ink); }}
.tfl-row.top .tfl-pc {{ color: var(--tfl-tomato); font-weight: 700; }}
.tfl-strip {{ margin-top: 16px; display: flex; gap: 24px; font-family: 'Space Mono', Consolas, monospace;
  font-size: 10.5px; letter-spacing: 0.4px; color: var(--tfl-muted); text-transform: uppercase; }}
.tfl-foot {{ margin-top: 18px; border-top: 2px dashed var(--tfl-krule); padding: 13px 6px 12px; padding-right: 92px; display: flex;
  justify-content: space-between; align-items: center; font-family: 'Space Mono', Consolas, monospace;
  font-size: 10.5px; letter-spacing: 0.4px; color: var(--tfl-ink);
  background: rgba(255,250,249,0.80); }}
.tfl-foot-cloud {{ justify-content: flex-start; gap: 22px; padding-right: 0; }}
.tfl-berries {{ display: flex; gap: 6px; align-items: center; }}
.tfl-berry {{ width: 9px; height: 9px; border-radius: 50%; background: var(--tfl-tomato); display: inline-block; }}

/* hero / empty */
.tfl-hero {{ padding-top: 56px; padding-bottom: 40px; max-width: 940px; }}
.tfl-hero-h1 {{ font-family: 'Instrument Serif', Georgia, serif; font-size: 86px; font-weight: 400; line-height: 0.95;
  letter-spacing: -0.6px; color: var(--tfl-ink); margin-top: 14px; }}
.tfl-hero-p {{ margin-top: 18px; font-size: 16px; color: var(--tfl-muted); max-width: 640px; line-height: 1.5; }}

/* ---- native widgets restyle ---- */
/* model tabs (container key="tabs") */
.st-key-tabs [data-testid="stHorizontalBlock"] {{ gap: 30px; }}
.st-key-tabs [data-testid="stColumn"] {{ flex: 0 0 auto; width: auto; min-width: 0; }}
.st-key-tabs .stButton button {{
  background: transparent; border: none; border-bottom: 2px solid transparent; border-radius: 0;
  padding: 6px 4px 12px; min-height: 0; width: auto; color: var(--tfl-muted); font-weight: 600; font-size: 14px;
  font-family: Inter, 'Segoe UI', sans-serif; justify-content: flex-start; box-shadow: none;
}}
.st-key-tabs .stButton button p {{ font-size: 14px; font-weight: 600; color: inherit; }}
.st-key-tabs .stButton button > div {{ width: 100%; align-items: flex-start; justify-content: flex-start; }}
.st-key-tabs .stButton button > div > span {{ width: 100%; display: block; text-align: left; }}
.st-key-tabs .stButton button [data-testid="stMarkdownContainer"] {{ width: 100%; text-align: left; }}
.st-key-tabs .stButton button:hover {{ color: var(--tfl-ink); border-bottom-color: var(--tfl-krule); }}
.st-key-tabs .stButton button[kind="primary"] {{
  border-bottom: 2px solid var(--tfl-tomato); color: var(--tfl-ink); background: transparent;
}}
.st-key-tabs .stButton button[kind="primary"] p {{ color: var(--tfl-ink); }}

/* uploader (container key="dropzone") */
.st-key-dropzone [data-testid="stFileUploaderDropzone"] {{
  background: #FFFFFF; border: 2px dashed var(--tfl-krule); border-radius: 0; box-shadow: none;
  min-height: 164px; padding: 18px 16px; display: flex; flex-direction: row; flex-wrap: nowrap;
  align-items: center; justify-content: center; gap: 26px;
}}
.st-key-dropzone [data-testid="stFileUploaderDropzone"] > span,
.st-key-dropzone [data-testid="stFileUploaderDropzone"] > div {{ display: flex; align-items: center; flex: 0 0 auto; }}
.st-key-dropzone [data-testid="stFileUploaderDropzone"] button {{
  border: none; border-radius: 0; background: transparent; box-shadow: none; padding: 0; min-height: 0;
}}
.st-key-dropzone [data-testid="stFileUploaderDropzone"] button [data-testid="stIconMaterial"] {{ display: none; }}
.st-key-dropzone [data-testid="stFileUploaderDropzone"] button p {{
  font-family: Inter, 'Segoe UI', sans-serif; font-size: 16px; font-weight: 600; color: var(--tfl-ink);
}}
.st-key-dropzone [data-testid="stFileUploaderDropzoneInstructions"] {{ display: flex; align-items: center; }}
.st-key-dropzone [data-testid="stFileUploaderDropzoneInstructions"] span {{
  font-family: 'Space Mono', Consolas, monospace; font-size: 11px; letter-spacing: 0.8px;
  color: var(--tfl-muted) !important; white-space: nowrap;
}}

/* checkbox */
[data-testid="stCheckbox"] label span {{ font-size: 13px; color: var(--tfl-muted); }}
[data-testid="stCheckbox"] [data-baseweb="checkbox"] div[aria-checked="true"] {{ background: var(--tfl-tomato) !important; }}
[data-testid="stCheckbox"] [data-baseweb="checkbox"] div[aria-checked="false"] {{ border-color: var(--tfl-tomato) !important; }}

/* model cards (container key="cards") — clickable buttons styled as kraft cards */
.st-key-cards {{ margin-top: 28px; }}
.st-key-cards [data-testid="stHorizontalBlock"] {{ max-width: 940px; gap: 22px; }}
.st-key-cards .stButton button {{
  background: var(--tfl-kraft); border: 1px solid var(--tfl-krule); border-radius: 0; min-height: 175px;
  width: 100%; padding: 20px 22px 18px; text-align: left; align-items: flex-start; white-space: normal;
  box-shadow: none; display: flex; flex-direction: column; justify-content: flex-start; gap: 0; position: relative;
}}
.st-key-cards .stButton button:hover {{ border-color: var(--tfl-soil); }}
.st-key-cards .stButton button[kind="primary"] {{ border: 2px solid var(--tfl-tomato); background: #FFFFFF; }}
.st-key-cards .stButton button > div {{ width: 100%; align-items: flex-start; justify-content: flex-start; }}
.st-key-cards .stButton button > div > span {{ width: 100%; display: block; text-align: left; }}
.st-key-cards .stButton button [data-testid="stMarkdownContainer"] {{ width: 100%; display: block; text-align: left; }}
.st-key-cards .stButton button p {{ display: block; margin: 0; text-align: left; color: var(--tfl-muted);
  font-family: 'Space Mono', Consolas, monospace; font-size: 10.5px; letter-spacing: 0.5px; line-height: 1.4; }}
.st-key-cards .stButton button p:nth-of-type(1) {{ color: var(--tfl-ink); font-family: Inter, sans-serif;
  font-size: 15px; font-weight: 600; letter-spacing: 0; }}
.st-key-cards .stButton button p:nth-of-type(2) {{ color: var(--tfl-ink); font-family: 'Instrument Serif', Georgia, serif;
  font-size: 48px; line-height: 1.1; letter-spacing: 0; padding-top: 8px; }}
.st-key-cards .stButton button[kind="primary"] p:nth-of-type(2) {{ color: var(--tfl-tomato); }}
.st-key-cards .stButton button p:nth-of-type(5) {{
  position: absolute; top: 14px; right: 14px; border: 1px solid var(--tfl-tomato); background: #FFFFFF;
  color: var(--tfl-tomato); font-family: 'Space Mono', Consolas, monospace; font-size: 9.5px;
  letter-spacing: 1.2px; line-height: 1.2; padding: 3px 7px 2px;
}}

/* small action button (container key="actions") */
.st-key-actions .stButton button {{ border: 1px solid var(--tfl-tomato); border-radius: 0; background: #FFFFFF;
  color: var(--tfl-tomato); font-family: 'Space Mono', Consolas, monospace; font-size: 11px; letter-spacing: 1.4px;
  text-transform: uppercase; padding: 10px 16px 9px; min-height: 0; }}
.st-key-actions .stButton button p {{ font-family: inherit; font-size: 11px; letter-spacing: 1.4px; color: inherit; }}
.st-key-actions .stButton button:hover {{ background: var(--tfl-paper2); border-color: var(--tfl-tomato); }}

@media (max-width: 900px) {{
  .tfl-h1 {{ font-size: 52px; }}
  .tfl-hero-h1 {{ font-size: 54px; }}
  .tfl-name {{ font-size: 24px; }}
}}

/* desktop column width from the v3 mock: result row 454px specimen column */
@media (min-width: 701px) {{
  [data-testid="stHorizontalBlock"]:has(.st-key-tabs) > [data-testid="stColumn"]:first-child {{ flex: 0 0 454px; width: 454px; max-width: 454px; }}
  [data-testid="stHorizontalBlock"]:has(.st-key-tabs) > [data-testid="stColumn"]:nth-child(2) {{ flex: 1 1 auto; }}
}}

@media (max-width: 700px) {{
  .block-container {{ padding: 0 16px 1rem 16px; }}
  [data-testid="stMain"] {{
    background-size: 100% 170px, 120px 120px, 280px 280px, 200px 200px, 160px 160px;
    background-position: bottom center, right 30px bottom 140px, left -110px top -120px, right -80px top -90px, left -80px bottom 30px;
  }}
  .tfl-head {{ height: 62px; }}
  .tfl-brand {{ flex-direction: column; align-items: flex-start; gap: 2px; }}
  .tfl-name {{ font-size: 23px; line-height: 1; }}
  .tfl-kick {{ font-size: 9.5px; letter-spacing: 1.5px; }}
  .tfl-brand .tfl-kick {{ font-size: 8.5px; letter-spacing: 1.2px; }}
  .tfl-meta {{ gap: 10px; flex-shrink: 0; }}
  .tfl-chip {{ padding: 4px 7px 3px; font-size: 9px; letter-spacing: 1.1px; }}
  .tfl-meta span:nth-child(n+2) {{ display: none; }}
  .tfl-hero {{ padding-top: 26px; padding-bottom: 14px; }}
  .tfl-hero-h1 {{ font-size: 44px; line-height: 0.98; letter-spacing: -0.4px; margin-top: 10px; }}
  .tfl-hero-p {{ font-size: 13px; line-height: 1.45; margin-top: 12px; }}
  .tfl-spec {{ padding: 10px 10px 9px; }}
  .tfl-h1 {{ font-size: 46px; }}
  .tfl-sub {{ font-size: 18px; }}
  .tfl-num {{ font-size: 40px; }}
  .tfl-lbl {{ font-size: 8px; padding-bottom: 4px; }}
  .tfl-cap, .tfl-tagline {{ font-size: 8.5px; }}
  .tfl-row {{ height: 34px; gap: 10px; }}
  .tfl-rk {{ width: 18px; font-size: 9px; }}
  .tfl-nm {{ width: 150px; font-size: 12px; }}
  .tfl-pc {{ width: 52px; font-size: 10px; }}
  .tfl-barnote, .tfl-strip {{ font-size: 8.5px; }}
  .tfl-strip {{ gap: 12px; flex-wrap: wrap; }}
  .tfl-foot {{ font-size: 9px; letter-spacing: 0.3px; flex-wrap: wrap; padding: 10px 4px; padding-right: 64px; }}
  .tfl-foot > span {{ white-space: nowrap; }}
  .tfl-foot > span:last-child {{ order: 3; flex: 1 1 100%; }}
  .tfl-foot-cloud {{ padding-right: 0; }}
  .tfl-foot-cloud > span:last-child {{ order: 0; flex: 0 1 auto; }}
  .tfl-foot-cloud > span:first-child {{ white-space: normal; }}
  .tfl-berry {{ width: 8px; height: 8px; }}
  .st-key-dropzone [data-testid="stFileUploaderDropzone"] {{ min-height: 118px; gap: 14px; }}
  .st-key-dropzone [data-testid="stFileUploaderDropzone"] button p {{ font-size: 13.5px; }}
  .st-key-dropzone [data-testid="stFileUploaderDropzoneInstructions"] span {{ font-size: 8.5px; letter-spacing: 0.6px; }}
  .st-key-cards {{ margin-top: 12px; }}
  .st-key-cards [data-testid="stHorizontalBlock"] {{ max-width: none; }}
  .st-key-cards .stButton button {{ min-height: 110px; padding: 12px 14px 11px; }}
  .st-key-cards .stButton button p {{ font-size: 8.5px; letter-spacing: 0.4px; }}
  .st-key-cards .stButton button p:nth-of-type(1) {{ font-size: 12.5px; }}
  .st-key-cards .stButton button p:nth-of-type(2) {{ font-size: 30px; line-height: 1.05; padding-top: 2px; }}
  .st-key-cards .stButton button p:nth-of-type(5) {{ top: 10px; right: 10px; font-size: 8px; letter-spacing: 1px; padding: 2px 6px; }}
  .st-key-tabs [data-testid="stHorizontalBlock"] {{ gap: 16px; flex-wrap: nowrap; }}
  .st-key-tabs [data-testid="stColumn"] {{ flex: 1 1 0; width: auto; min-width: 0; }}
  .st-key-tabs .stButton button {{ width: 100%; min-height: 42px; padding: 4px 2px 8px; }}
  .st-key-tabs .stButton button p {{ font-size: 11.5px; line-height: 1.15; }}
  .st-key-actions .stButton button {{ padding: 8px 12px 7px; font-size: 9.5px; letter-spacing: 1.2px; }}
  .st-key-actions .stButton button p {{ font-size: 9.5px; letter-spacing: 1.2px; }}
}}
</style>
"""


def today_label() -> str:
    return datetime.date.today().strftime("%d %b %Y").upper()


def kicker(text: str) -> str:
    return f'<div class="tfl-kick">{_html.escape(text)}</div>'


def header_html(plot_chip: str = "PLOT 04", val_n: int = 2724, date_label: str | None = None) -> str:
    date_label = date_label or today_label()
    return (
        '<div class="tfl-head">'
        '<div class="tfl-brand">'
        '<span class="tfl-name">Tomato field log</span>'
        '<span class="tfl-kick">GROUP A4 · BICS 4343</span></div>'
        '<div class="tfl-meta">'
        f'<span class="tfl-chip">{_html.escape(plot_chip)}</span>'
        f'<span>VAL {val_n:,}</span>'
        f'<span>{_html.escape(date_label)}</span>'
        '</div></div>'
    )


def specimen_html(img_uri: str, tagline: str, caption_left: str = "Solanum lycopersicum",
                  caption_right: str = "256 × 256 RGB") -> str:
    return (
        f'<div class="tfl-spec"><img src="{img_uri}" alt="tomato leaf">'
        f'<div class="tfl-cap"><span>{_html.escape(caption_left)}</span><span>{_html.escape(caption_right)}</span></div>'
        f'<div class="tfl-tagline"><span>{_html.escape(tagline)}</span></div></div>'
    )


def prov_html(rows: list[tuple[str, str]]) -> str:
    items = "".join(
        f'<div class="tfl-pr"><span class="tfl-pk">{_html.escape(k)}</span>'
        f'<span class="tfl-pv">{_html.escape(v)}</span></div>'
        for k, v in rows
    )
    return f'<div class="tfl-provblock">{items}</div>'


def diagnosis_html(short_name: str, sub_name: str, conf_pct: float) -> str:
    return (
        '<div class="tfl-diag"><div>'
        f'{kicker("FIELD DIAGNOSIS")}'
        f'<div class="tfl-h1">{_html.escape(short_name)}</div>'
        f'<div class="tfl-sub">{_html.escape(sub_name)}</div>'
        '</div><div class="tfl-conf">'
        '<div class="tfl-lbl">MODEL CONFIDENCE</div>'
        f'<div class="tfl-num">{conf_pct:.1f}%</div>'
        '</div></div>'
    )


def bar_html(pct: float, note: str = "Softmax over 10 classes · notebook 06 checkpoint · seed 42") -> str:
    pct = max(0.0, min(100.0, float(pct)))
    return (
        f'<div class="tfl-bar"><i style="width:{pct:.2f}%"></i></div>'
        f'<div class="tfl-barnote">{_html.escape(note)}</div>'
    )


def diff_html(rows: list[tuple[str, float]]) -> str:
    """rows: [(label, pct)] already sorted, top first. Bars are relative to the top value."""
    rows = rows[:5]
    top = rows[0][1] if rows else 0.0
    out = [f'<div class="tfl-diff">{kicker("DIFFERENTIAL — TOP FIVE")}']
    for i, (name, pct) in enumerate(rows):
        rel = (pct / top * 100) if top > 0 else 0
        rel = max(1.0, min(100.0, rel))
        cls = "tfl-row top" if i == 0 else "tfl-row"
        out.append(
            f'<div class="{cls}"><span class="tfl-rk">{i + 1:02d}</span>'
            f'<span class="tfl-nm">{_html.escape(name)}</span>'
            f'<span class="tfl-rb"><i style="width:{rel:.1f}%"></i></span>'
            f'<span class="tfl-pc">{pct:.2f}%</span></div>'
        )
    out.append("</div>")
    return "".join(out)


def strip_html(items: list[str]) -> str:
    spans = "".join(f"<span>{_html.escape(x)}</span>" for x in items)
    return f'<div class="tfl-strip">{spans}</div>'


def footer_html(left: str = "Field demo — inference on saved checkpoints",
                right: str = "Numbers from reports/model_comparison_val.csv",
                cloud: bool = False) -> str:
    if cloud:
        return (
            f'<div class="tfl-foot tfl-foot-cloud"><span>{_html.escape(left)} · {_html.escape(right)}</span>'
            '<span class="tfl-berries"><i class="tfl-berry"></i><i class="tfl-berry"></i>'
            '<i class="tfl-berry"></i></span></div>'
        )
    return (
        f'<div class="tfl-foot"><span>{_html.escape(left)}</span>'
        '<span class="tfl-berries"><i class="tfl-berry"></i><i class="tfl-berry"></i>'
        '<i class="tfl-berry"></i></span>'
        f'<span>{_html.escape(right)}</span></div>'
    )


def empty_hero_html() -> str:
    return (
        '<div class="tfl-hero">'
        f'{kicker("TOMATO FIELD · PLOT 04 · FIELD NOTES")}'
        '<div class="tfl-hero-h1">Bring a leaf in<br>from the field.</div>'
        '<div class="tfl-hero-p">JPG or PNG. The selected model returns the most likely condition '
        'and a five-class differential.</div>'
        '</div>'
    )


def diff_label(raw_class: str) -> str:
    """Display name for a differential row, e.g. 'Spider mites — two-spotted'."""
    short, sub = SHORT_NAMES.get(raw_class, (raw_class.replace("Tomato___", "").replace("_", " "), ""))
    if raw_class.startswith("Tomato___Spider_mites"):
        return "Spider mites — two-spotted"
    return short


def card_label(model_name: str, val_f1: float | None, val_acc: float | None,
               params: int, init: str, selected: bool) -> str:
    """Markdown label for a clickable model card button (st.button supports markdown)."""
    title = TAB_SHORT.get(model_name, model_name)
    f1 = f"{val_f1:.4f}" if val_f1 is not None else "—"
    meta = f"VAL MACRO-F1 · ACC {val_acc:.4f}" if val_acc is not None else "VAL MACRO-F1"
    body = f"{params:,} PARAMS · {init.upper()}"
    lines = [f"**{title}**", f1, meta, body]
    if selected:
        lines.append("SELECTED")
    return "\n\n".join(lines)
