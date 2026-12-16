"""Look and feel: a clean website layout with three colours in a 60 / 30 / 10 ratio.

- 60 %  LIGHT  #F3F5F8  page background, cards in white
- 30 %  NAVY   #14213D  header, side menu, titles, outlines
- 10 %  ORANGE #FCA311  only for what must stand out: the main button, the microphone, the active menu item
Orange is the complementary colour of navy, so the 10 % is in clear contrast with the other two.
The same colours are in .streamlit/config.toml so Streamlit's own widgets match.
"""
import html

import streamlit as st

LIGHT = "#F3F5F8"
CARD = "#FFFFFF"
NAVY = "#14213D"
NAVY_2 = "#22345C"
ORANGE = "#FCA311"
ORANGE_DARK = "#E08E00"
LINE = "#DCE1EA"
MUTED = "#5B6478"

CSS = f"""
<style>
/* fonts are served by the app itself (static/fonts, SIL Open Font License): no outside site needed */
@font-face {{ font-family: 'Archivo'; font-weight: 600; font-style: normal; font-display: swap; src: url('app/static/fonts/archivo-latin-600-normal.woff2') format('woff2'); }}
@font-face {{ font-family: 'Archivo'; font-weight: 700; font-style: normal; font-display: swap; src: url('app/static/fonts/archivo-latin-700-normal.woff2') format('woff2'); }}
@font-face {{ font-family: 'Archivo'; font-weight: 800; font-style: normal; font-display: swap; src: url('app/static/fonts/archivo-latin-800-normal.woff2') format('woff2'); }}
@font-face {{ font-family: 'Atkinson Hyperlegible'; font-weight: 400; font-style: normal; font-display: swap; src: url('app/static/fonts/atkinson-hyperlegible-latin-400-normal.woff2') format('woff2'); }}
@font-face {{ font-family: 'Atkinson Hyperlegible'; font-weight: 700; font-style: normal; font-display: swap; src: url('app/static/fonts/atkinson-hyperlegible-latin-700-normal.woff2') format('woff2'); }}
/* Type: Archivo (a sturdy grotesk, like the labels on tools) for titles; Atkinson Hyperlegible for text,
   made for easy reading by everyone. Both have ë and ç. */
html, body, .stApp, .stApp p, .stApp li, .stApp label, .stApp input, .stApp textarea, .stApp button {{
        font-family: 'Atkinson Hyperlegible', 'Source Sans Pro', sans-serif; }}
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .hero h1, .tile-title, .sec-title, .site-header .brand, .step-title {{
        font-family: 'Archivo', 'Source Sans Pro', sans-serif; letter-spacing: -.01em; }}
.stApp {{ background: {LIGHT}; color: {NAVY}; }}
.block-container {{ max-width: 1000px; padding-top: 4.6rem; padding-bottom: 4rem; }}
a {{ color: {NAVY_2}; }}
@media (prefers-reduced-motion: reduce) {{ * {{ transition: none !important; }} }}

/* app bar: Streamlit's own top bar becomes the navy bar; the name sits in the middle, so it never covers ☰ */
header[data-testid="stHeader"] {{ background: {NAVY}; height: 3.6rem; box-shadow: 0 1px 0 rgba(0,0,0,.25); }}
header[data-testid="stHeader"] * {{ color: #fff; }}
.site-header {{ position: fixed; top: 0; left: 50%; transform: translateX(-50%); height: 3.6rem; z-index: 999991;
        pointer-events: none; display: flex; align-items: center; gap: .6rem; color: #fff; white-space: nowrap; }}
.site-header .mark {{ width: 1.9rem; height: 1.9rem; border-radius: 8px; background: {ORANGE}; color: {NAVY};
        display: flex; align-items: center; justify-content: center; font-size: 1.05rem; }}
.site-header .brand {{ font-weight: 800; font-size: 1.15rem; }}
.site-header .tag {{ font-size: .8rem; opacity: .65; padding-left: .7rem; margin-left: .1rem; border-left: 1px solid rgba(255,255,255,.25); }}
@media (max-width: 1100px) {{ .site-header .tag {{ display: none; }} }}
@media (max-width: 900px) {{
  .stApp:has(section[data-testid="stSidebar"][data-collapsed="false"]) .site-header {{ display: none; }}
}}
div[data-testid="stExpandSidebarButton"], div[data-testid="stSidebarCollapsedControl"] button,
button[data-testid="stExpandSidebarButton"], div[data-testid="stSidebarCollapseButton"] button {{
        background: {ORANGE} !important; border-radius: 10px !important; color: {NAVY} !important; }}
div[data-testid="stExpandSidebarButton"] *, button[data-testid="stExpandSidebarButton"] *,
div[data-testid="stSidebarCollapseButton"] button * {{ color: {NAVY} !important; }}
[data-testid="stExpandSidebarButton"] > * {{ display: none !important; }}
[data-testid="stExpandSidebarButton"]::after {{ content: "☰"; font-size: 1.15rem; font-weight: 700; color: {NAVY}; line-height: 1; }}
[data-testid="stExpandSidebarButton"] {{ width: 2.3rem !important; height: 2.3rem !important; justify-content: center; align-items: center; }}
div[data-testid="stToolbarActions"], div[data-testid="stMainMenu"], div[data-testid="stDecoration"],
footer, .stDeployButton, [data-testid="stAppDeployButton"] {{ display: none !important; }}

/* side menu (30 %) */
section[data-testid="stSidebar"] > div {{ background: {NAVY}; }}
section[data-testid="stSidebar"] {{ color: #fff; }}
section[data-testid="stSidebar"] p, section[data-testid="stSidebar"] label, section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] span {{ color: #fff !important; }}
section[data-testid="stSidebar"] .stButton > button {{ background: transparent; border: none; color: #fff;
        justify-content: flex-start !important; text-align: left; min-height: 2.5rem; border-radius: 10px;
        box-shadow: none; padding-left: .9rem !important; font-weight: 400; }}
section[data-testid="stSidebar"] .stButton > button > div {{ justify-content: flex-start !important; width: 100%; }}
section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] {{ gap: .15rem; }}
section[data-testid="stSidebar"] .stButton > button:hover {{ background: {NAVY_2}; color: #fff; transform: none; }}
section[data-testid="stSidebar"] .stButton > button[kind="primary"] {{ background: {ORANGE}; color: {NAVY}; }}
section[data-testid="stSidebar"] .stButton > button[kind="primary"] p {{ color: {NAVY} !important; font-weight: 700; }}
.menu-title {{ font-size: .85rem; opacity: .6; margin: .2rem 0 .4rem .9rem; }}
.voice-title {{ font-size: .85rem; opacity: .6; margin: 1.2rem 0 .4rem .4rem; border-top: 1px solid {NAVY_2}; padding-top: 1rem; }}

/* home: the one bold element. A navy panel that shows how a repair goes, with the start button inside it */
.st-key-herobox {{ background: {NAVY}; border-radius: 20px; padding: 2.2rem 2.4rem 2rem; margin-bottom: .6rem; gap: 1.2rem; }}
.hero h1 {{ font-size: 2.5rem; line-height: 1.08; font-weight: 800; margin: 0 0 .7rem 0; color: #fff; max-width: 15ch; }}
.hero p.lead {{ margin: 0 0 1.6rem 0; color: #C9D1E0; font-size: 1.08rem; max-width: 58ch; line-height: 1.55; }}
.steps {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 0; border-top: 1px solid rgba(255,255,255,.18); }}
.step {{ padding: 1rem 1.2rem 0 0; position: relative; }}
.step + .step {{ padding-left: 1.2rem; border-left: 1px solid rgba(255,255,255,.18); }}
.step-n {{ display: inline-flex; width: 1.7rem; height: 1.7rem; border-radius: 50%; background: {ORANGE}; color: {NAVY};
        font-weight: 800; align-items: center; justify-content: center; font-family: 'Archivo', sans-serif; font-size: .9rem; }}
.step-title {{ color: #fff; font-weight: 700; font-size: 1.05rem; margin: .5rem 0 .2rem; }}
.step-desc {{ color: #AEB8CC; font-size: .92rem; line-height: 1.45; }}
.st-key-herobox .stButton {{ margin-top: .4rem; }}
.st-key-herobox .stButton > button[kind="primary"] {{ min-height: 3.1rem; padding: .6rem 1.6rem; font-size: 1.05rem; }}
@media (max-width: 700px) {{
  .st-key-herobox {{ padding: 1.6rem 1.3rem; }}
  .hero h1 {{ font-size: 1.9rem; }}
  .steps {{ grid-template-columns: 1fr; }}
  .step + .step {{ padding-left: 0; border-left: none; border-top: 1px solid rgba(255,255,255,.12); }}
  .step {{ padding: .8rem 0 .6rem; display: grid; grid-template-columns: 2.3rem 1fr; column-gap: .2rem; }}
  .step-n {{ grid-row: span 2; margin-top: .45rem; }}
  .step-title {{ margin-top: .45rem; }}
}}
.divider-title {{ font-family: 'Archivo', sans-serif; font-size: 1.25rem; font-weight: 800; color: {NAVY}; margin: 2rem 0 .8rem; }}
.st-key-crumbrow {{ margin-bottom: .4rem; align-items: center; }}
.st-key-crumbrow [data-testid="stMarkdownContainer"] > div, .st-key-crumbrow .crumb {{ margin: 0; }}
.st-key-crumbrow [data-testid="stElementContainer"] {{ width: auto !important; margin: 0; }}
.crumb {{ font-size: .92rem; color: {MUTED}; margin: 0; }}
.crumb b {{ color: {NAVY}; }}
.st-key-back button {{ min-height: 2.2rem !important; padding: .25rem .9rem !important; border-width: 1px !important;
        border-color: {LINE} !important; font-weight: 600; white-space: nowrap; }}

/* home tiles: an icon in a tinted square, a title, one line; the whole card lifts on hover */
div[class*="st-key-tilebox_"] {{ min-height: 11.5rem; transition: box-shadow .15s ease, border-color .15s ease; padding-bottom: .4rem; }}
div[class*="st-key-tilebox_"]:hover {{ border-color: {NAVY} !important; box-shadow: 0 10px 24px rgba(20,33,61,.10); }}
.tile-icon {{ width: 2.8rem; height: 2.8rem; border-radius: 12px; background: #E9EDF4; display: flex; align-items: center;
        justify-content: center; font-size: 1.5rem; margin-bottom: .7rem; }}
.tile-title {{ font-size: 1.15rem; font-weight: 800; color: {NAVY}; margin-bottom: .25rem; }}
.tile-desc {{ font-size: .95rem; color: {MUTED}; min-height: 2.8rem; line-height: 1.45; }}
div[class*="st-key-tile_"] button {{ border: none !important; background: transparent !important; padding: .2rem 0 !important;
        min-height: 1.8rem !important; color: {NAVY} !important; font-weight: 700; box-shadow: none !important; }}
div[class*="st-key-tile_"] button p::after {{ content: "  ›"; color: {ORANGE_DARK}; font-weight: 800; }}
div[class*="st-key-tile_"] button:hover {{ background: transparent !important; color: {NAVY_2} !important; text-decoration: underline; transform: none !important; }}

/* cards: bordered containers, expanders, chat messages */
div[data-testid="stVerticalBlockBorderWrapper"], div[data-testid="stExpander"] details,
div[data-testid="stChatMessage"] {{ background: {CARD}; border: 1px solid {LINE} !important;
        border-radius: 16px !important; box-shadow: 0 1px 3px rgba(20,33,61,.05); }}
div[data-testid="stChatMessage"] {{ padding: 1.1rem 1.2rem; margin-bottom: .9rem; }}
/* what the user wrote: a light navy bubble, so the conversation reads as a chat */
div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {{ background: #E9EDF4; border-color: #E9EDF4 !important;
        box-shadow: none; margin-left: auto; max-width: 85%; }}
[data-testid="stChatMessageAvatarAssistant"] {{ background: {NAVY} !important; color: #fff !important; }}
[data-testid="stChatMessageAvatarUser"] {{ background: {NAVY_2} !important; color: #fff !important; }}
div[data-testid="stChatMessage"] h4 {{ font-size: 1.25rem; font-weight: 800; margin: 0 0 .4rem 0; }}
div[data-testid="stExpander"] {{ margin-bottom: .8rem; }}
div[data-testid="stExpander"] summary:hover {{ color: {NAVY_2}; }}

/* buttons: secondary = white with a navy outline; primary = orange (the 10 %) */
.stButton > button, .stLinkButton > a, .stDownloadButton > button {{
        border: 1.5px solid {NAVY}; background: #fff; color: {NAVY}; border-radius: 12px;
        padding: .55rem 1.1rem; font-weight: 600; min-height: 2.8rem; transition: background .12s ease, color .12s ease; }}
.stButton > button:hover, .stLinkButton > a:hover, .stDownloadButton > button:hover {{
        background: {NAVY}; color: #fff; border-color: {NAVY}; }}
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {{ background: {ORANGE}; color: {NAVY}; border-color: {ORANGE}; font-weight: 700; }}
.stButton > button[kind="primary"]:hover {{ background: {ORANGE_DARK}; border-color: {ORANGE_DARK}; color: {NAVY}; }}
.stButton > button:focus-visible, .stDownloadButton > button:focus-visible {{ outline: 3px solid {ORANGE}; outline-offset: 2px; }}
/* answers to a question: left-aligned options, like a list you tap */
div[class*="st-key-ans_"] button {{ justify-content: flex-start; text-align: left; border-color: {LINE}; }}
div[class*="st-key-ans_"] button:hover {{ border-color: {NAVY}; }}

/* voice in and out stand out: orange frame around the microphone */
div[data-testid="stAudioInput"] {{ border: 2px solid {ORANGE}; border-radius: 16px; padding: .5rem .7rem; background: #FFF8EB; }}
div[data-testid="stAudioInput"] label p {{ font-weight: 700; color: {NAVY}; }}
div[data-testid="stAudioInput"] button {{ background: {ORANGE} !important; border-radius: 999px !important; color: {NAVY} !important; }}
div[data-testid="stAudio"] {{ border: 2px solid {ORANGE}; border-radius: 12px; }}

/* page title + question */
.sec-title {{ font-size: 1.6rem; font-weight: 800; color: {NAVY}; margin: .1rem 0 .3rem 0; }}
.sec-sub {{ color: {MUTED}; margin: 0 0 1rem 0; max-width: 65ch; }}
.question {{ background: #F1F4F9; border-radius: 12px; padding: .8rem 1rem; margin: .6rem 0 .8rem 0;
        font-weight: 700; font-size: 1.08rem; }}
.chips {{ display: flex; flex-wrap: wrap; gap: .45rem; margin: .3rem 0 .9rem 0; }}
.chip {{ background: #fff; border: 1px solid {LINE}; border-radius: 999px; padding: .3rem .8rem; font-size: .95rem;
        color: {NAVY}; text-decoration: none; }}
a.chip:hover {{ border-color: {NAVY}; }}

/* checklist rows */
div[data-testid="stCheckbox"] {{ padding: .4rem .3rem; border-bottom: 1px solid #EDF0F5; }}
div[data-testid="stCheckbox"]:last-child {{ border-bottom: none; }}
div[data-testid="stCheckbox"]:hover {{ background: #F1F4F9; border-radius: 8px; }}

/* inputs */
div[data-testid="stChatInput"] > div {{ background: #fff; border: 1.5px solid {LINE}; border-radius: 14px; }}
div[data-testid="stChatInput"] > div:focus-within {{ border-color: {NAVY}; }}
div[data-testid="stChatInput"] textarea {{ background: transparent; }}
.stTextInput input, .stTextArea textarea {{ background: #fff; }}
div[data-testid="stFileUploaderDropzone"] {{ background: #FAFBFD; border: 1.5px dashed #C5CDDA; border-radius: 14px; }}
div[data-testid="stFileUploaderDropzone"]:hover {{ border-color: {NAVY}; }}
img {{ border-radius: 10px; }}
</style>
"""


def apply():
    st.markdown(CSS, unsafe_allow_html=True)


def header(brand, tagline):
    """The fixed navy bar at the top of every page (sits on Streamlit's own header, next to the ☰ button)."""
    st.markdown(f'<div class="site-header" role="banner"><span class="mark" aria-hidden="true">🔧</span>'
                f'<span class="brand">{html.escape(brand)}</span>'
                f'<span class="tag">{html.escape(tagline)}</span></div>', unsafe_allow_html=True)


def tile(key, icon, title, desc, button, on_click, args):
    """A home-page card for one section: icon, title, one line, and a button that opens the section."""
    with st.container(border=True, key=f"tilebox_{key}"):
        st.markdown(f'<div class="tile-icon">{icon}</div><div class="tile-title">{html.escape(title)}</div>'
                    f'<div class="tile-desc">{html.escape(desc)}</div>', unsafe_allow_html=True)
        st.button(button, key=f"tile_{key}", on_click=on_click, args=args)


def breadcrumb(home, page):
    st.markdown(f'<div class="crumb">{html.escape(home)} › <b>{html.escape(page)}</b></div>', unsafe_allow_html=True)


def divider_title(text):
    st.markdown(f'<div class="divider-title">{html.escape(text)}</div>', unsafe_allow_html=True)


def hero(title, subtitle, steps=()):
    """Home page: the title, one sentence, and the three steps of a repair (a real sequence, so numbered)."""
    inner = "".join(f'<div class="step"><span class="step-n">{i}</span><div class="step-title">{html.escape(t)}</div>'
                    f'<div class="step-desc">{html.escape(d)}</div></div>' for i, (t, d) in enumerate(steps, 1))
    st.markdown(f'<div class="hero"><h1>{html.escape(title)}</h1><p class="lead">{html.escape(subtitle)}</p>'
                f'<div class="steps">{inner}</div></div>', unsafe_allow_html=True)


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
