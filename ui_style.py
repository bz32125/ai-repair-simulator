"""Look and feel: Warm Milk / Cream (#FFF6E9) background, clearly separated sections,
buttons that look like buttons and change colour on hover. Colours are also set in
.streamlit/config.toml so Streamlit's own widgets match."""
import html

import streamlit as st

CREAM = "#FFF6E9"
CARD = "#FFFDF8"
SAND = "#F5E4CB"
ACCENT = "#B4602B"
ACCENT_DARK = "#8E4719"
TEXT = "#3B2E24"

CSS = f"""
<style>
.stApp {{ background: {CREAM}; color: {TEXT}; }}
.block-container {{ max-width: 920px; padding-top: 4.5rem; padding-bottom: 4rem; }}
section[data-testid="stSidebar"] > div {{ background: {SAND}; }}

/* hero */
.hero {{ background: linear-gradient(135deg, {CARD} 0%, {SAND} 100%); border: 1px solid #EAD3B2;
        border-radius: 20px; padding: 1.4rem 1.6rem; margin-bottom: 1.4rem;
        box-shadow: 0 6px 18px rgba(120, 80, 40, .08); }}
.hero h1 {{ font-size: 2rem; margin: 0 0 .3rem 0; color: {TEXT}; }}
.hero p {{ margin: 0; color: #6B5847; font-size: 1.05rem; }}

/* tabs as separate pills (Streamlit >= 1.50 uses react-aria: [data-testid=stTab]) */
div[role="tablist"] {{ gap: .55rem; flex-wrap: wrap; border-bottom: none !important; box-shadow: none !important; margin-bottom: 1.1rem; }}
div[data-testid="stTabs"] > div > div::after, div[role="tablist"]::after {{ display: none !important; }}
div[data-testid="stTab"], button[data-baseweb="tab"] {{ background: {SAND}; border-radius: 999px;
        padding: .55rem 1.1rem !important; border: 1px solid #E6CBA6; color: {TEXT}; cursor: pointer;
        transition: all .15s ease; }}
div[data-testid="stTab"] p {{ font-size: 1rem; font-weight: 600; }}
div[data-testid="stTab"]:hover, button[data-baseweb="tab"]:hover {{ background: #F0D3AC; border-color: {ACCENT};
        transform: translateY(-1px); }}
div[data-testid="stTab"][aria-selected="true"], button[data-baseweb="tab"][aria-selected="true"] {{
        background: {ACCENT}; border-color: {ACCENT}; box-shadow: 0 4px 12px rgba(180, 96, 43, .25); }}
div[data-testid="stTab"][aria-selected="true"] p, button[data-baseweb="tab"][aria-selected="true"] p {{ color: #fff; }}
.react-aria-SelectionIndicator, div[data-baseweb="tab-highlight"], div[data-baseweb="tab-border"] {{ display: none !important; }}

/* cards: bordered containers, expanders, chat messages */
div[data-testid="stVerticalBlockBorderWrapper"], div[data-testid="stExpander"] details,
div[data-testid="stChatMessage"] {{ background: {CARD}; border: 1px solid #EAD3B2 !important;
        border-radius: 16px !important; box-shadow: 0 3px 10px rgba(120, 80, 40, .06); }}
div[data-testid="stChatMessage"] {{ padding: 1rem 1.1rem; margin-bottom: .9rem; }}
div[data-testid="stExpander"] {{ margin-bottom: .8rem; }}
div[data-testid="stExpander"] summary:hover {{ color: {ACCENT}; }}

/* buttons: outlined, fill on hover; primary = filled */
.stButton > button, .stLinkButton > a, .stDownloadButton > button {{
        border: 2px solid {ACCENT}; background: #fff; color: {ACCENT_DARK}; border-radius: 12px;
        padding: .55rem 1.1rem; font-weight: 600; min-height: 2.8rem; transition: all .15s ease; }}
.stButton > button:hover, .stLinkButton > a:hover, .stDownloadButton > button:hover {{
        background: {ACCENT}; color: #fff; border-color: {ACCENT}; transform: translateY(-1px);
        box-shadow: 0 6px 14px rgba(180, 96, 43, .28); }}
.stButton > button:active {{ transform: translateY(0); box-shadow: none; }}
.stButton > button[kind="primary"] {{ background: {ACCENT}; color: #fff; }}
.stButton > button[kind="primary"]:hover {{ background: {ACCENT_DARK}; border-color: {ACCENT_DARK}; }}
.stButton > button:focus-visible {{ outline: 3px solid #F0B884; outline-offset: 2px; }}

/* section title + question */
.sec-title {{ font-size: 1.25rem; font-weight: 700; color: {TEXT}; margin: .1rem 0 .2rem 0; }}
.sec-sub {{ color: #6B5847; margin-bottom: .6rem; }}
.question {{ background: {SAND}; border-left: 5px solid {ACCENT}; border-radius: 10px;
        padding: .75rem 1rem; margin: .6rem 0 .8rem 0; font-weight: 600; font-size: 1.05rem; }}
.chips {{ display: flex; flex-wrap: wrap; gap: .45rem; margin: .3rem 0 .9rem 0; }}
.chip {{ background: #fff; border: 1px solid #E6CBA6; border-radius: 999px; padding: .3rem .8rem; font-size: .95rem; }}

/* checklist rows */
div[data-testid="stCheckbox"] {{ padding: .35rem .2rem; border-bottom: 1px dashed #EAD3B2; }}
div[data-testid="stCheckbox"]:last-child {{ border-bottom: none; }}
div[data-testid="stCheckbox"]:hover {{ background: #FFF1DC; border-radius: 8px; }}

/* inputs */
div[data-testid="stChatInput"] > div {{ background: #fff; border: 2px solid #E0C29A; border-radius: 14px; }}
div[data-testid="stChatInput"] > div:focus-within {{ border-color: {ACCENT}; }}
div[data-testid="stChatInput"] textarea {{ background: transparent; }}
.stTextInput input, .stTextArea textarea {{ background: #fff; }}
div[data-testid="stFileUploaderDropzone"] {{ background: #fff; border: 2px dashed #E0C29A; border-radius: 14px; }}
div[data-testid="stFileUploaderDropzone"]:hover {{ border-color: {ACCENT}; }}
</style>
"""


def apply():
    st.markdown(CSS, unsafe_allow_html=True)


def hero(title, subtitle):
    st.markdown(f'<div class="hero"><h1>{html.escape(title)}</h1><p>{html.escape(subtitle)}</p></div>',
                unsafe_allow_html=True)


def section(title, subtitle=None):
    sub = f'<div class="sec-sub">{html.escape(subtitle)}</div>' if subtitle else ""
    st.markdown(f'<div class="sec-title">{html.escape(title)}</div>{sub}', unsafe_allow_html=True)


def question(text):
    st.markdown(f'<div class="question">{html.escape(text)}</div>', unsafe_allow_html=True)


def link_chips(items):
    """Chips that are hyperlinks: (label, url) -> opens the url in a new tab (e.g. photos of a tool)."""
    inner = "".join(f'<a class="chip" href="{html.escape(u, quote=True)}" target="_blank" rel="noopener">🧰 {html.escape(t)} 🖼️</a>'
                    for t, u in items)
    st.markdown(f'<div class="chips">{inner}</div>', unsafe_allow_html=True)


def video_cards(videos):
    """YouTube videos as clickable thumbnails with their title under them."""
    cols = st.columns(min(len(videos), 3))
    for col, v in zip(cols, videos):
        url, thumb, title = (html.escape(v[k], quote=True) for k in ("url", "thumb", "title"))
        col.markdown(f'<a href="{url}" target="_blank" rel="noopener"><img src="{thumb}" alt="{title}" '
                     f'style="width:100%;border-radius:12px;border:1px solid #EAD3B2"></a>'
                     f'<div style="font-size:.9rem;margin-top:.3rem"><a href="{url}" target="_blank" rel="noopener">▶ {title}</a></div>',
                     unsafe_allow_html=True)


def guide_cards(guides):
    """iFixit guides: photo, title and difficulty, each a link to the full guide on iFixit."""
    cols = st.columns(min(len(guides), 3))
    for col, g in zip(cols, guides[:3]):
        url, title = html.escape(g["url"], quote=True), html.escape(g["title"])
        img = (f'<img src="{html.escape(g["thumb"], quote=True)}" alt="{title}" '
               'style="width:100%;border-radius:12px;border:1px solid #EAD3B2">') if g.get("thumb") else ""
        diff = f'<div style="font-size:.8rem;opacity:.75">Vështirësia: {html.escape(g["difficulty"])}</div>' if g.get("difficulty") else ""
        col.markdown(f'<a href="{url}" target="_blank" rel="noopener">{img}</a>'
                     f'<div style="font-size:.9rem;margin-top:.3rem"><a href="{url}" target="_blank" rel="noopener">🔧 {title}</a></div>{diff}',
                     unsafe_allow_html=True)


def chips(items):
    inner = "".join(f'<span class="chip">🧰 {html.escape(i)}</span>' for i in items)
    st.markdown(f'<div class="chips">{inner}</div>', unsafe_allow_html=True)
