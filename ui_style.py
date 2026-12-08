"""Look and feel: a clean website layout with three colours in a 60 / 30 / 10 ratio.

- 60 %  LIGHT  #F4F6F9  page background, cards in white
- 30 %  NAVY   #14213D  header, side menu, titles, outlines
- 10 %  ORANGE #FCA311  only for what must stand out: the main button, the microphone, the active menu item
Orange is the complementary colour of navy, so the 10 % is in clear contrast with the other two.
The same colours are in .streamlit/config.toml so Streamlit's own widgets match.
"""
import html

import streamlit as st

LIGHT = "#F4F6F9"
CARD = "#FFFFFF"
NAVY = "#14213D"
NAVY_2 = "#22345C"
ORANGE = "#FCA311"
ORANGE_DARK = "#E08E00"
LINE = "#DCE1EA"
MUTED = "#5B6478"

CSS = f"""
<style>
.stApp {{ background: {LIGHT}; color: {NAVY}; }}
.block-container {{ max-width: 1040px; padding-top: 5.2rem; padding-bottom: 4rem; }}
a {{ color: {NAVY_2}; }}

/* header: Streamlit's own top bar becomes the navy site header; the ☰ button (open/close menu) is orange */
header[data-testid="stHeader"] {{ background: {NAVY}; height: 3.6rem; box-shadow: 0 2px 10px rgba(20,33,61,.25); }}
header[data-testid="stHeader"] * {{ color: #fff; }}
/* the name sits in the middle of the bar, so it never covers the ☰ button (left) or the open menu */
.site-header {{ position: fixed; top: 0; left: 50%; transform: translateX(-50%); height: 3.6rem; z-index: 999991;
        pointer-events: none; display: flex; flex-direction: column; align-items: center; justify-content: center;
        color: #fff; white-space: nowrap; }}
.site-header .brand {{ font-weight: 800; font-size: 1.2rem; letter-spacing: .2px; }}
.site-header .tag {{ font-size: .75rem; opacity: .7; }}
@media (max-width: 1100px) {{ .site-header .tag {{ display: none; }} }}
/* on a phone the open menu covers the page: hide the name then */
@media (max-width: 900px) {{
  .stApp:has(section[data-testid="stSidebar"][data-collapsed="false"]) .site-header {{ display: none; }}
}}
div[data-testid="stExpandSidebarButton"], div[data-testid="stSidebarCollapsedControl"] button,
button[data-testid="stExpandSidebarButton"], div[data-testid="stSidebarCollapseButton"] button {{
        background: {ORANGE} !important; border-radius: 10px !important; color: {NAVY} !important; }}
div[data-testid="stExpandSidebarButton"] *, button[data-testid="stExpandSidebarButton"] *,
div[data-testid="stSidebarCollapseButton"] button * {{ color: {NAVY} !important; }}
/* the "open menu" button shows ☰ instead of » */
[data-testid="stExpandSidebarButton"] > * {{ display: none !important; }}
[data-testid="stExpandSidebarButton"]::after {{ content: "☰"; font-size: 1.15rem; font-weight: 700; color: {NAVY}; line-height: 1; }}
[data-testid="stExpandSidebarButton"] {{ width: 2.3rem !important; height: 2.3rem !important; justify-content: center; align-items: center; }}
div[data-testid="stToolbarActions"], div[data-testid="stMainMenu"] {{ display: none; }}

/* side menu (30 %) */
section[data-testid="stSidebar"] > div {{ background: {NAVY}; }}
section[data-testid="stSidebar"] {{ color: #fff; }}
section[data-testid="stSidebar"] p, section[data-testid="stSidebar"] label, section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] span {{ color: #fff !important; }}
section[data-testid="stSidebar"] .stButton > button {{ background: transparent; border: none; color: #fff;
        justify-content: flex-start; text-align: left; min-height: 2.6rem; border-radius: 10px; box-shadow: none; }}
section[data-testid="stSidebar"] .stButton > button {{ justify-content: flex-start !important; padding-left: 1rem !important; }}
section[data-testid="stSidebar"] .stButton > button > div {{ justify-content: flex-start !important; width: 100%; }}
section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] {{ gap: .2rem; }}
section[data-testid="stSidebar"] .stButton > button:hover {{ background: {NAVY_2}; color: #fff; transform: none; }}
section[data-testid="stSidebar"] .stButton > button[kind="primary"] {{ background: {ORANGE}; color: {NAVY}; }}
section[data-testid="stSidebar"] .stButton > button[kind="primary"] p {{ color: {NAVY} !important; font-weight: 700; }}
.menu-title {{ font-size: .8rem; text-transform: uppercase; letter-spacing: .12em; opacity: .7; margin: .2rem 0 .4rem .4rem; }}
.voice-title {{ font-size: .8rem; text-transform: uppercase; letter-spacing: .12em; opacity: .7; margin: 1.4rem 0 .4rem .4rem;
        border-top: 1px solid {NAVY_2}; padding-top: 1rem; }}

/* hero on the home page */
.hero {{ background: {NAVY}; color: #fff; border-radius: 18px; padding: 2rem 2.2rem; margin-bottom: 1rem;
        background-image: linear-gradient(120deg, {NAVY} 0%, {NAVY_2} 100%); }}
.hero h1 {{ font-size: 2.1rem; margin: 0 0 .5rem 0; color: #fff; }}
.hero p {{ margin: 0; color: #D7DCE6; font-size: 1.08rem; max-width: 640px; }}
.divider-title {{ display: flex; align-items: center; gap: 1rem; margin: 1.6rem 0 1rem; font-weight: 700; color: {NAVY}; }}
.divider-title::before, .divider-title::after {{ content: ""; flex: 1; height: 1px; background: {LINE}; }}
.crumb {{ font-size: .9rem; color: {MUTED}; margin: 0; }}
.st-key-back button {{ min-height: 2.3rem; padding: .3rem .8rem; border-width: 1px; }}
.crumb b {{ color: {NAVY}; }}

/* home tiles: one card per section, like category tiles on a repair site */
div[class*="st-key-tilebox_"] {{ border-top: 5px solid {NAVY} !important; transition: all .15s ease; min-height: 12.5rem; }}
div[class*="st-key-tilebox_"]:hover {{ border-top-color: {ORANGE} !important; transform: translateY(-2px);
        box-shadow: 0 8px 18px rgba(20,33,61,.12); }}
.tile-icon {{ font-size: 2rem; line-height: 1; margin-bottom: .4rem; }}
.tile-title {{ font-size: 1.15rem; font-weight: 800; color: {NAVY}; margin-bottom: .25rem; }}
.tile-desc {{ font-size: .92rem; color: {MUTED}; min-height: 2.6rem; }}

/* cards: bordered containers, expanders, chat messages */
div[data-testid="stVerticalBlockBorderWrapper"], div[data-testid="stExpander"] details,
div[data-testid="stChatMessage"] {{ background: {CARD}; border: 1px solid {LINE} !important;
        border-radius: 14px !important; box-shadow: 0 2px 8px rgba(20,33,61,.05); }}
div[data-testid="stChatMessage"] {{ padding: 1rem 1.1rem; margin-bottom: .9rem; }}
div[data-testid="stExpander"] {{ margin-bottom: .8rem; }}
div[data-testid="stExpander"] summary:hover {{ color: {NAVY_2}; }}

/* buttons: secondary = white with navy outline; primary = orange (the 10 %) */
.stButton > button, .stLinkButton > a, .stDownloadButton > button {{
        border: 2px solid {NAVY}; background: #fff; color: {NAVY}; border-radius: 10px;
        padding: .55rem 1.1rem; font-weight: 600; min-height: 2.8rem; transition: all .15s ease; }}
.stButton > button:hover, .stLinkButton > a:hover, .stDownloadButton > button:hover {{
        background: {NAVY}; color: #fff; border-color: {NAVY}; transform: translateY(-1px); }}
.stButton > button[kind="primary"] {{ background: {ORANGE}; color: {NAVY}; border-color: {ORANGE}; font-weight: 700; }}
.stButton > button[kind="primary"]:hover {{ background: {ORANGE_DARK}; border-color: {ORANGE_DARK}; color: {NAVY}; }}
.stButton > button:focus-visible {{ outline: 3px solid {ORANGE}; outline-offset: 2px; }}

/* voice in and out stand out: orange frame around the microphone, orange switches */
div[data-testid="stAudioInput"] {{ border: 3px solid {ORANGE}; border-radius: 16px; padding: .5rem .7rem;
        background: #FFF6E5; box-shadow: 0 4px 14px rgba(252,163,17,.25); }}
div[data-testid="stAudioInput"] label p {{ font-weight: 700; color: {NAVY}; }}
div[data-testid="stAudioInput"] button {{ background: {ORANGE} !important; border-radius: 999px !important; color: {NAVY} !important; }}
div[data-testid="stAudio"] {{ border: 2px solid {ORANGE}; border-radius: 12px; }}

/* section title + question */
.sec-title {{ font-size: 1.5rem; font-weight: 800; color: {NAVY}; margin: .2rem 0 .3rem 0; padding-left: .7rem;
        border-left: 6px solid {NAVY}; }}
.sec-sub {{ color: {MUTED}; margin: 0 0 1rem .7rem; }}
.question {{ background: #EEF1F6; border-left: 5px solid {NAVY}; border-radius: 10px;
        padding: .75rem 1rem; margin: .6rem 0 .8rem 0; font-weight: 600; font-size: 1.05rem; }}
.chips {{ display: flex; flex-wrap: wrap; gap: .45rem; margin: .3rem 0 .9rem 0; }}
.chip {{ background: #fff; border: 1px solid {LINE}; border-radius: 999px; padding: .3rem .8rem; font-size: .95rem;
        color: {NAVY}; text-decoration: none; }}
a.chip:hover {{ border-color: {NAVY}; }}

/* checklist rows */
div[data-testid="stCheckbox"] {{ padding: .35rem .2rem; border-bottom: 1px dashed {LINE}; }}
div[data-testid="stCheckbox"]:last-child {{ border-bottom: none; }}
div[data-testid="stCheckbox"]:hover {{ background: #EEF1F6; border-radius: 8px; }}

/* inputs */
div[data-testid="stChatInput"] > div {{ background: #fff; border: 2px solid {LINE}; border-radius: 14px; }}
div[data-testid="stChatInput"] > div:focus-within {{ border-color: {NAVY}; }}
div[data-testid="stChatInput"] textarea {{ background: transparent; }}
.stTextInput input, .stTextArea textarea {{ background: #fff; }}
div[data-testid="stFileUploaderDropzone"] {{ background: #fff; border: 2px dashed {LINE}; border-radius: 14px; }}
div[data-testid="stFileUploaderDropzone"]:hover {{ border-color: {NAVY}; }}
img {{ border-radius: 10px; }}
</style>
"""


def apply():
    st.markdown(CSS, unsafe_allow_html=True)


def header(brand, tagline):
    """The fixed navy bar at the top of every page (sits on Streamlit's own header, next to the ☰ button)."""
    st.markdown(f'<div class="site-header"><span class="brand">{html.escape(brand)}</span>'
                f'<span class="tag">{html.escape(tagline)}</span></div>', unsafe_allow_html=True)


def tile(key, icon, title, desc, button, on_click, args):
    """A home-page card for one section: icon, title, one line, and a button that opens the section."""
    with st.container(border=True, key=f"tilebox_{key}"):
        st.markdown(f'<div class="tile-icon">{icon}</div><div class="tile-title">{html.escape(title)}</div>'
                    f'<div class="tile-desc">{html.escape(desc)}</div>', unsafe_allow_html=True)
        st.button(button, key=f"tile_{key}", on_click=on_click, args=args, width="stretch")


def breadcrumb(home, page):
    st.markdown(f'<div class="crumb">{html.escape(home)} › <b>{html.escape(page)}</b></div>', unsafe_allow_html=True)


def divider_title(text):
    st.markdown(f'<div class="divider-title">{html.escape(text)}</div>', unsafe_allow_html=True)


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
                     f'style="width:100%;border-radius:12px;border:1px solid #DCE1EA"></a>'
                     f'<div style="font-size:.9rem;margin-top:.3rem"><a href="{url}" target="_blank" rel="noopener">▶ {title}</a></div>',
                     unsafe_allow_html=True)


def guide_cards(guides):
    """iFixit guides: photo, title and difficulty, each a link to the full guide on iFixit."""
    cols = st.columns(min(len(guides), 3))
    for col, g in zip(cols, guides[:3]):
        url, title = html.escape(g["url"], quote=True), html.escape(g["title"])
        img = (f'<img src="{html.escape(g["thumb"], quote=True)}" alt="{title}" '
               'style="width:100%;border-radius:12px;border:1px solid #DCE1EA">') if g.get("thumb") else ""
        diff = f'<div style="font-size:.8rem;opacity:.75">Vështirësia: {html.escape(g["difficulty"])}</div>' if g.get("difficulty") else ""
        col.markdown(f'<a href="{url}" target="_blank" rel="noopener">{img}</a>'
                     f'<div style="font-size:.9rem;margin-top:.3rem"><a href="{url}" target="_blank" rel="noopener">🔧 {title}</a></div>{diff}',
                     unsafe_allow_html=True)


def chips(items):
    inner = "".join(f'<span class="chip">🧰 {html.escape(i)}</span>' for i in items)
    st.markdown(f'<div class="chips">{inner}</div>', unsafe_allow_html=True)
