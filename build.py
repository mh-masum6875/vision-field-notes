#!/usr/bin/env python3
"""Static site builder. Reads content/ and writes the site to docs/."""
import json, os, re, shutil, math, html
from pathlib import Path
from datetime import date
import yaml, markdown
from jinja2 import Environment, BaseLoader

ROOT = Path(__file__).parent
OUT = ROOT / "docs"
S = json.loads((ROOT / "site.json").read_text())
AFF = json.loads((ROOT / "affiliates.json").read_text())
BASE = S["base_url"].rstrip("/")
BP = "/" + BASE.split("/", 3)[3] if BASE.count("/") > 2 else ""

_dim_cache = {}

def dims(src):
    """Width and height attributes for an image, read from the file itself.

    The browser needs the aspect ratio before the bytes arrive, or the text
    below the image jumps down when it loads.
    """
    name = src.rsplit("/", 1)[-1]
    if name not in _dim_cache:
        path = ROOT / "content" / "images" / name
        _dim_cache[name] = read_size(path) if path.exists() else None
    wh = _dim_cache[name]
    return f' width="{wh[0]}" height="{wh[1]}"' if wh else ""

def read_size(path):
    data = path.read_bytes()
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return (int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big"))
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
                i += 2
                continue
            length = int.from_bytes(data[i + 2:i + 4], "big")
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                return (int.from_bytes(data[i + 7:i + 9], "big"),
                        int.from_bytes(data[i + 5:i + 7], "big"))
            i += 2 + length
    return None

def video_duration(name):
    """Length of an mp4 in seconds, read from its own mvhd atom.

    Parsed here rather than shelled out to ffprobe so the build keeps working
    on a runner that has no ffmpeg installed.
    """
    path = ROOT / "content" / "videos" / name
    if not path.exists():
        return None
    data = path.read_bytes()
    i = data.find(b"mvhd")
    if i < 0:
        return None
    if data[i + 4] == 1:          # 64-bit times
        scale = int.from_bytes(data[i + 24:i + 28], "big")
        count = int.from_bytes(data[i + 28:i + 36], "big")
    else:
        scale = int.from_bytes(data[i + 16:i + 20], "big")
        count = int.from_bytes(data[i + 20:i + 24], "big")
    return count / scale if scale else None

def iso_duration(seconds):
    """Seconds as an ISO 8601 duration, which is what schema.org wants."""
    s = max(1, round(seconds))
    return f"PT{s // 60}M{s % 60}S" if s >= 60 else f"PT{s}S"

# what each clip is called and what it shows, filled in as the figures are
# built and read again when the post's structured data is written
_video_meta = {}

def video_figure(alt, src, caption):
    """A short clip that loops silently, with the still as its poster.

    The poster shares the clip's name and dimensions, so the space is reserved
    before the video loads and nothing on the page jumps.
    """
    stem = src.rsplit("/", 1)[-1].rsplit(".", 1)[0]
    _video_meta[stem] = {"alt": alt, "caption": caption}
    poster = f"{BP}/images/{stem}-poster.png"
    wh = dims(f"{stem}-poster.png")
    has_poster = (ROOT / "content" / "images" / f"{stem}-poster.png").exists()
    attrs = [f'src="{src}"']
    if wh:
        attrs.append(wh.strip())
    if has_poster:
        attrs.append(f'poster="{poster}"')
    # controls so the loop can be stopped: WCAG 2.2.2 wants that for anything
    # that moves on its own for more than five seconds
    attrs.append('autoplay muted loop playsinline controls preload="metadata"')
    if alt:
        attrs.append(f'aria-label="{alt}"')
    tag = "<video " + " ".join(attrs) + ">"
    fall = f'<p>{alt}</p>' if alt else ""
    cap = f"<figcaption>{caption}</figcaption>" if caption else ""
    return f"<figure>{tag}{fall}</video>{cap}</figure>"


def split_fm(text):
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        raise ValueError("missing front matter")
    return yaml.safe_load(m.group(1)), m.group(2)

def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

TODAY = date.fromisoformat(os.environ["BUILD_DATE"]) if os.environ.get("BUILD_DATE") else date.today()

posts, slugs, retired = [], set(), []
for f in sorted((ROOT / "content/posts").glob("*.md")):
    fm, body = split_fm(f.read_text())
    if date.fromisoformat(str(fm["date"])) > TODAY:
        continue  # scheduled, published automatically on its date
    if fm.get("retired"):
        retired.append(f.stem)  # kept in the repo, not on the site
        continue
    fm["slug"] = f.stem
    fm["body"] = body
    fm["date"] = str(fm["date"])
    if fm.get("updated"):
        fm["updated"] = str(fm["updated"])
    posts.append(fm)
    slugs.add(f.stem)
by_slug = {p["slug"]: p for p in posts}

def render_body(p):
    used_aff = [False]
    def aff(m):
        text, key = m.group(1), m.group(2)
        a = AFF.get(key)
        if not a:
            return text
        if a.get("aff_url"):
            used_aff[0] = True
            return f'[{text}]({a["aff_url"]}){{: rel="sponsored nofollow noopener" target="_blank"}}'
        if a.get("url"):
            return f'[{text}]({a["url"]}){{: rel="noopener" target="_blank"}}'
        return text
    body = re.sub(r"\[([^\]]+)\]\(aff:([a-z0-9_]+)\)", aff, p["body"])
    def link(m):
        text, slug = m.group(1), m.group(2)
        if slug not in slugs:
            return text
        return f"[{text}]({BP}/posts/{slug}/)"
    # "Related reading" lists only what is live; a link to a scheduled post appears on its date
    def related(m):
        items = [l for l in m.group(1).splitlines()
                 if (x := re.search(r"\(post:([a-z0-9-]+)\)", l)) and x.group(1) in slugs]
        return "## Related reading\n\n" + "\n".join(items) + "\n" if items else ""
    body = re.sub(r"## Related reading\n\n((?:- .*(?:\n|$))+)", related, body)
    body = re.sub(r"\[([^\]]+)\]\(post:([a-z0-9-]+)\)", link, body)
    p["images"] = re.findall(r"\]\(img:([A-Za-z0-9_.-]+)", body)
    body = re.sub(r"\]\(img:([A-Za-z0-9_.-]+)", lambda m: f"]({BP}/images/{m.group(1)}", body)
    p["videos"] = re.findall(r"\]\(vid:([A-Za-z0-9_.-]+)", body)
    body = re.sub(r"\]\(vid:([A-Za-z0-9_.-]+)", lambda m: f"]({BP}/videos/{m.group(1)}", body)
    md = markdown.Markdown(extensions=["extra", "toc", "attr_list", "sane_lists"],
                           extension_configs={"toc": {"toc_depth": "2-3", "permalink": False}})
    h = md.convert(body)
    # a video alone in a paragraph becomes a looping figure, before the image rules below
    h = re.sub(r'<p><img alt="([^"]*)" src="([^"]*/videos/[^"]+)"(?: title="([^"]*)")? /></p>',
               lambda m: video_figure(m.group(1), m.group(2), m.group(3) or ""), h)
    # an image alone in a paragraph becomes a figure; its title text is the caption
    h = re.sub(r'<p><img alt="([^"]*)" src="([^"]+)" title="([^"]*)" /></p>',
               lambda m: f'<figure><img alt="{m.group(1)}" src="{m.group(2)}"{dims(m.group(2))}'
                         f' loading="lazy"><figcaption>{m.group(3)}</figcaption></figure>', h)
    h = re.sub(r'<p><img alt="([^"]*)" src="([^"]+)" /></p>',
               lambda m: f'<figure><img alt="{m.group(1)}" src="{m.group(2)}"{dims(m.group(2))}'
                         f' loading="lazy"></figure>', h)
    return h, md.toc_tokens, used_aff[0]

def words(t): return len(re.findall(r"\w+", re.sub(r"```.*?```", "", t, flags=re.S)))

for p in posts:
    p["html"], p["toc"], p["has_aff"] = render_body(p)
    p["words"] = words(p["body"])
    p["minutes"] = max(1, round(p["words"] / 220))
    p["cat_slug"] = slugify(p["category"])
cats = {}
for p in posts: cats.setdefault(p["category"], []).append(p)
posts.sort(key=lambda p: (p["date"], p["title"]), reverse=True)

def contact_form():
    if not S.get("contact_form_key"):
        return ('<p class="note">The contact form is not set up yet. Until then, please reach me through '
                '<a href="https://github.com/mh-masum6875">GitHub</a>.</p>')
    return f"""<form class="contact" id="contact-form">
<input type="hidden" name="access_key" value="{html.escape(S['contact_form_key'])}">
<input type="hidden" name="subject" value="New message from {html.escape(S['name'])}">
<input type="checkbox" name="botcheck" class="hp" tabindex="-1" autocomplete="off">
<label>Your name<input name="name" required maxlength="100"></label>
<label>Your email (so I can reply)<input name="email" type="email" required maxlength="200"></label>
<label>Topic<select name="topic"><option>Question about an article</option><option>Correction</option><option>Project or consulting</option><option>Other</option></select></label>
<label>Message<textarea name="message" rows="7" required maxlength="5000"></textarea></label>
<button type="submit">Send message</button>
<p class="form-status" role="status"></p>
</form>
<script>
(function(){{var f=document.getElementById('contact-form'),s=f.querySelector('.form-status'),b=f.querySelector('button');
f.addEventListener('submit',function(e){{e.preventDefault();b.disabled=true;s.textContent='Sending...';
fetch('https://api.web3forms.com/submit',{{method:'POST',headers:{{'Accept':'application/json'}},body:new FormData(f)}})
.then(function(r){{return r.json()}}).then(function(j){{if(j.success){{f.reset();s.textContent='Thank you. Your message was sent, and I will reply by email.'}}else{{s.textContent='Sorry, the message could not be sent. Please try again later.'}}}})
.catch(function(){{s.textContent='Sorry, the message could not be sent. Please check your connection and try again.'}})
.finally(function(){{b.disabled=false}})}})}})();
</script>"""

pages = {}
for f in sorted((ROOT / "content/pages").glob("*.md")):
    fm, body = split_fm(f.read_text())
    body = re.sub(r"\]\(page:([a-z0-9.-]+)\)", lambda m: f"]({BP}/{m.group(1)}" + ("" if "." in m.group(1) else "/") + ")", body)
    body = re.sub(r"\[([^\]]+)\]\(post:([a-z0-9-]+)\)",
                  lambda m: f"[{m.group(1)}]({BP}/posts/{m.group(2)}/)" if m.group(2) in slugs else m.group(1), body)
    fm["html"] = markdown.markdown(body, extensions=["extra"]).replace("<p>{{CONTACT_FORM}}</p>", contact_form())
    pages[f.stem] = fm

CSS = """
:root{--bg:#fbfbf9;--fg:#1c1f23;--mut:#5b6470;--line:#e3e4df;--card:#fff;--acc:#0b6b5c;--acc2:#e8f3f0;--code:#f1f2ee}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#101315;--fg:#e6e8e6;--mut:#9aa3aa;--line:#262b2f;--card:#171b1e;--acc:#5fd0b9;--acc2:#16282a;--code:#1b2023}}
:root[data-theme=dark]{--bg:#101315;--fg:#e6e8e6;--mut:#9aa3aa;--line:#262b2f;--card:#171b1e;--acc:#5fd0b9;--acc2:#16282a;--code:#1b2023}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--fg);font:17px/1.7 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
a{color:var(--acc)}a:hover{text-decoration-thickness:2px}
.wrap{max-width:1040px;margin:0 auto;padding:0 20px}
header.site{border-bottom:1px solid var(--line);background:var(--bg);position:sticky;top:0;z-index:5}
header.site .wrap{display:flex;align-items:center;gap:20px;min-height:58px;flex-wrap:wrap}
.brand{font-weight:700;font-size:19px;color:var(--fg);text-decoration:none;letter-spacing:-.01em}
.brand span{color:var(--acc)}
nav.main{display:flex;gap:16px;flex:1;flex-wrap:wrap}
nav.main a{color:var(--mut);text-decoration:none;font-size:15px}nav.main a:hover{color:var(--fg)}
.search{position:relative}
.search input{font:inherit;font-size:15px;padding:7px 12px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--fg);width:210px;max-width:100%}
#results{position:absolute;right:0;top:42px;width:min(420px,92vw);background:var(--card);border:1px solid var(--line);border-radius:10px;box-shadow:0 8px 30px rgba(0,0,0,.12);display:none;max-height:60vh;overflow:auto}
#results a{display:block;padding:10px 14px;text-decoration:none;color:var(--fg);border-bottom:1px solid var(--line);font-size:15px;line-height:1.4}
#results a small{display:block;color:var(--mut)}#results a:last-child{border:0}#results a:hover{background:var(--acc2)}
.hero{padding:56px 0 30px}.hero h1{font-size:clamp(30px,5vw,46px);line-height:1.12;margin:0 0 14px;letter-spacing:-.025em}
.hero p{font-size:19px;color:var(--mut);max-width:640px;margin:0}
.chips{display:flex;gap:8px;flex-wrap:wrap;margin:24px 0 8px}
.chips a{font-size:14px;padding:6px 13px;border:1px solid var(--line);border-radius:99px;text-decoration:none;color:var(--fg);background:var(--card)}
.chips a:hover{border-color:var(--acc);color:var(--acc)}
h2.sec{font-size:22px;margin:42px 0 16px;letter-spacing:-.01em}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:16px}
.card{display:block;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px 18px 16px;text-decoration:none;color:var(--fg);transition:border-color .15s}
.card:hover{border-color:var(--acc)}
.card .cat{font-size:12.5px;font-weight:600;color:var(--acc);text-transform:uppercase;letter-spacing:.05em}
.card h3{font-size:18px;line-height:1.3;margin:8px 0 8px}
.card p{font-size:15px;color:var(--mut);margin:0 0 10px;line-height:1.55}
.card .meta{font-size:13px;color:var(--mut)}
article{max-width:720px;margin:0 auto;padding:40px 20px 30px}
article h1{font-size:clamp(28px,4.4vw,40px);line-height:1.15;margin:8px 0 14px;letter-spacing:-.025em}
.byline{color:var(--mut);font-size:14.5px;margin-bottom:26px}
.crumb{font-size:14px;color:var(--mut)}.crumb a{color:var(--mut)}
article h2{font-size:25px;margin:2.1em 0 .5em;line-height:1.25;letter-spacing:-.015em}
article h3{font-size:20px;margin:1.7em 0 .4em}
article p,article li{margin:0 0 1em}article ul,article ol{padding-left:1.3em}
article img{max-width:100%}
pre{background:var(--code);border:1px solid var(--line);border-radius:10px;padding:14px 16px;overflow:auto;font-size:14.5px;line-height:1.55}
code{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:.92em;background:var(--code);padding:.1em .35em;border-radius:5px}pre code{background:none;padding:0}
table{border-collapse:collapse;width:100%;font-size:15.5px;margin:1.2em 0;display:block;overflow-x:auto}
th,td{border:1px solid var(--line);padding:8px 12px;text-align:left;vertical-align:top}th{background:var(--acc2)}
blockquote{margin:1.2em 0;padding:.2em 1.1em;border-left:3px solid var(--acc);color:var(--mut)}
.toc{border:1px solid var(--line);background:var(--card);border-radius:10px;padding:12px 18px;margin:0 0 28px;font-size:15px}
.toc b{display:block;margin-bottom:4px}.toc ul{margin:0;padding-left:1.1em}.toc li{margin:2px 0}
.note{background:var(--acc2);border-radius:10px;padding:11px 15px;font-size:14.5px;margin:0 0 26px;color:var(--fg)}
.ad{margin:30px 0;min-height:90px;text-align:center}
.related{max-width:1040px;margin:10px auto 0;padding:0 20px}
footer.site{margin-top:70px;border-top:1px solid var(--line);padding:30px 0 40px;color:var(--mut);font-size:14.5px}
footer.site .wrap{display:flex;flex-wrap:wrap;gap:12px 28px;justify-content:space-between}
footer.site a{color:var(--mut)}
.cookie{position:fixed;left:12px;right:12px;bottom:12px;max-width:560px;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px;font-size:14px;box-shadow:0 8px 30px rgba(0,0,0,.15);display:none;z-index:9}
.cookie button{font:inherit;font-size:14px;padding:6px 14px;border-radius:8px;border:1px solid var(--line);background:var(--card);color:var(--fg);cursor:pointer;margin-right:8px}
.cookie button.p{background:var(--acc);color:#fff;border-color:var(--acc)}
.listen{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:-10px 0 26px}.listen[hidden],.listen [hidden]{display:none}.listen button{font:inherit;font-size:14.5px;padding:7px 15px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--fg);cursor:pointer}.listen button:hover{border-color:var(--acc)}.listen button.p{background:var(--acc);border-color:var(--acc);color:var(--bg)}.listen-note{color:var(--mut);font-size:13.5px}
.comments{margin:40px 0 0}.comments h2{margin:0 0 4px}.comments .hint{color:var(--mut);font-size:14.5px;margin:0 0 14px}
.author{margin:40px 0 0;padding:18px 20px;border:1px solid var(--line);border-radius:12px;background:var(--card);font-size:15.5px}
.author p{margin:6px 0 0}
figure{margin:1.8em 0}figure img,figure video{display:block;width:100%;height:auto;border-radius:10px;border:1px solid var(--line);background:#fff}
figcaption{font-size:14px;color:var(--mut);margin-top:8px;line-height:1.5}
form.contact{display:grid;gap:14px;max-width:560px;margin:10px 0 26px}
form.contact label{display:grid;gap:5px;font-size:15px;font-weight:600}
form.contact input,form.contact select,form.contact textarea{font:inherit;font-weight:400;padding:9px 12px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--fg)}
form.contact button{justify-self:start;font:inherit;font-weight:600;padding:9px 20px;border-radius:8px;border:0;background:var(--acc);color:#fff;cursor:pointer}
form.contact button:disabled{opacity:.6}.form-status{margin:0;font-size:15px}.hp{display:none}
.pager{display:flex;gap:10px;flex-wrap:wrap;margin:30px 0}
@media (max-width:700px){body{font-size:16.5px}header.site{position:static}header.site .wrap{gap:8px 14px;padding-top:10px;padding-bottom:10px}
.search{order:2;flex:1;min-width:140px}.search input{width:100%}nav.main{order:3;flex-basis:100%;flex-wrap:nowrap;overflow-x:auto;gap:18px;padding-bottom:2px;scrollbar-width:none}
nav.main a{white-space:nowrap}}
:focus-visible{outline:3px solid var(--acc);outline-offset:2px;border-radius:4px}
.skip{position:absolute;left:-999px;top:8px;background:var(--acc);color:var(--bg);padding:8px 14px;border-radius:8px;z-index:20}.skip:focus{left:8px}
html{scroll-behavior:smooth}@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{transition:none!important}}
h2[id],h3[id]{scroll-margin-top:76px}
.tools{display:flex;gap:8px;align-items:center}
.iconbtn{font:inherit;font-size:14px;line-height:1;padding:8px 11px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--fg);cursor:pointer}
.iconbtn:hover{border-color:var(--acc)}.menubtn{display:none}
.hero .lead{font-size:20px;color:var(--fg);max-width:680px;margin:0 0 10px}
.tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px}
.tile{display:block;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px;text-decoration:none;color:var(--fg)}
.tile:hover{border-color:var(--acc)}.tile b{display:block;font-size:17px}.tile span{color:var(--mut);font-size:14px}
.featured{display:block;background:var(--acc2);border:1px solid var(--line);border-radius:14px;padding:24px 26px;text-decoration:none;color:var(--fg)}
.featured:hover{border-color:var(--acc)}.featured h3{font-size:26px;line-height:1.2;margin:8px 0;letter-spacing:-.015em}.featured p{margin:0 0 8px;color:var(--mut)}
.path{counter-reset:p;list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:12px}
.path li{counter-increment:p;margin:0}.path a{display:flex;gap:12px;align-items:flex-start;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px;text-decoration:none;color:var(--fg);line-height:1.4;height:100%}
.path a:hover{border-color:var(--acc)}.path a:before{content:counter(p);flex:none;width:28px;height:28px;border-radius:50%;background:var(--acc);color:var(--bg);font-weight:700;font-size:14px;display:grid;place-items:center}
.byline a{color:var(--mut)}
.toc summary{cursor:pointer;font-weight:700}.toc details[open] summary{margin-bottom:6px}.featured .cat{font-size:12.5px;font-weight:600;color:var(--acc);text-transform:uppercase;letter-spacing:.05em}.featured .meta{font-size:13px;color:var(--mut)}
.author{display:flex;gap:16px;align-items:flex-start}.author .av{flex:none;width:48px;height:48px;border-radius:50%;background:var(--acc);color:var(--bg);display:grid;place-items:center;font-weight:700;font-size:18px}
.author p{margin:4px 0 0}
.prevnext{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:34px 0 0}
.prevnext a{display:block;border:1px solid var(--line);border-radius:12px;padding:12px 16px;text-decoration:none;color:var(--fg);background:var(--card);font-size:15px;line-height:1.4}
.prevnext a:hover{border-color:var(--acc)}.prevnext small{display:block;color:var(--mut);font-size:12.5px;text-transform:uppercase;letter-spacing:.05em}.prevnext .nx{text-align:right;grid-column:2}
.footgrid{display:flex;flex-wrap:wrap;gap:6px 18px}
@media (max-width:700px){.menubtn{display:inline-block}nav.main{display:none!important}nav.main.open{display:flex!important;flex-direction:column;flex-basis:100%;gap:0;order:5;overflow:visible}
nav.main.open a{padding:12px 4px;border-top:1px solid var(--line);font-size:16px}.tools{margin-left:auto}.search{order:4}.prevnext{grid-template-columns:1fr}.prevnext .nx{grid-column:1;text-align:left}
.featured{padding:18px}.featured h3{font-size:22px}}
"""

JS_SEARCH = """
(function(){var i=document.getElementById('q'),r=document.getElementById('results'),d=null;
function load(){if(d)return Promise.resolve(d);return fetch(window.BP+'/search.json').then(function(x){return x.json()}).then(function(j){d=j;return j})}
i.addEventListener('focus',load);
i.addEventListener('input',function(){var q=i.value.trim().toLowerCase();if(q.length<2){r.style.display='none';return}
load().then(function(a){var t=q.split(/\\s+/);var m=a.map(function(p){var h=(p.t+' '+p.d+' '+p.g).toLowerCase(),s=0;t.forEach(function(w){if(p.t.toLowerCase().indexOf(w)>-1)s+=3;if(h.indexOf(w)>-1)s+=1;else s-=10});return[s,p]}).filter(function(x){return x[0]>0}).sort(function(a,b){return b[0]-a[0]}).slice(0,8);
r.innerHTML=m.length?m.map(function(x){return'<a href="'+window.BP+'/posts/'+x[1].s+'/">'+x[1].t+'<small>'+x[1].c+'</small></a>'}).join(''):'<a>No matches</a>';r.style.display='block'})});
document.addEventListener('click',function(e){if(!e.target.closest('.search'))r.style.display='none'})})();
"""

JS_CONSENT = """
(function(){var k='vfn-consent',b=document.getElementById('cookie');if(!b)return;var v;try{v=localStorage.getItem(k)}catch(e){}
function load(){var s=document.createElement('script');s.async=true;s.crossOrigin='anonymous';s.src='https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client='+window.ADS;document.head.appendChild(s);
(document.querySelectorAll('.adsbygoogle')||[]).forEach(function(){try{(adsbygoogle=window.adsbygoogle||[]).push({})}catch(e){}})}
if(v==='yes'){load()}else if(!v){b.style.display='block'}
b.querySelector('.p').onclick=function(){try{localStorage.setItem(k,'yes')}catch(e){}b.style.display='none';load()};
b.querySelector('.n').onclick=function(){try{localStorage.setItem(k,'no')}catch(e){}b.style.display='none'}})();
"""

LAYOUT = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{{ title }}</title>
<meta name="description" content="{{ desc }}">
{% if not is404 %}<link rel="canonical" href="{{ canon }}">{% endif %}
<meta property="og:type" content="{{ 'article' if is_post else 'website' }}">
<meta property="og:title" content="{{ title }}"><meta property="og:description" content="{{ desc }}">
<meta property="og:url" content="{{ canon }}"><meta property="og:site_name" content="{{ s.name }}"><meta property="og:locale" content="en_US">
{% if is_post %}<meta property="article:published_time" content="{{ pub }}">{% if mod and mod != pub %}<meta property="article:modified_time" content="{{ mod }}">{% endif %}<meta property="article:author" content="{{ s.author_url }}"><meta property="article:section" content="{{ section }}">{% for t in tags %}<meta property="article:tag" content="{{ t }}">{% endfor %}{% endif %}
<link rel="alternate" type="application/atom+xml" title="{{ s.name }}" href="{{ s.base_url }}/feed.xml">
{% if noindex %}<meta name="robots" content="noindex">{% endif %}
{% if og_image %}<meta property="og:image" content="{{ og_image }}"><meta name="twitter:card" content="summary_large_image">{% else %}<meta name="twitter:card" content="summary">{% endif %}
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%230b6b5c'/%3E%3Ccircle cx='16' cy='16' r='7' fill='none' stroke='white' stroke-width='3'/%3E%3Ccircle cx='16' cy='16' r='2.5' fill='white'/%3E%3C/svg%3E">
{% if s.adsense_publisher_id %}<meta name="google-adsense-account" content="ca-pub-{{ s.adsense_publisher_id }}">{% endif %}
{% if s.google_site_verification %}<meta name="google-site-verification" content="{{ s.google_site_verification }}">{% endif %}
{% if s.bing_site_verification %}<meta name="msvalidate.01" content="{{ s.bing_site_verification }}">{% endif %}
<script>try{var t=localStorage.getItem("vfn-theme");if(t)document.documentElement.setAttribute("data-theme",t)}catch(e){}</script>
<style>{{ css|safe }}</style>
{% if jsonld %}<script type="application/ld+json">{{ jsonld|safe }}</script>{% endif %}
</head><body>
<a class="skip" href="#main">Skip to content</a>
<header class="site"><div class="wrap">
<a class="brand" href="{{ bp }}/">Vision <span>Field Notes</span></a>
<nav class="main" id="mainnav" aria-label="Main">{% for c in cats %}<a href="{{ bp }}/category/{{ c.slug }}/">{{ c.short }}</a>{% endfor %}<a href="{{ bp }}/start-here/">Start here</a><a href="{{ bp }}/about/">About</a></nav>
<div class="tools"><button class="iconbtn menubtn" id="menubtn" type="button" aria-expanded="false" aria-controls="mainnav">Menu</button><button class="iconbtn" id="themebtn" type="button" aria-label="Switch between light and dark mode">Theme</button></div>
<div class="search"><input id="q" type="search" placeholder="Search articles" aria-label="Search articles" autocomplete="off"><div id="results"></div></div>
</div></header>
<main id="main">{{ content|safe }}</main>
<footer class="site"><div class="wrap">
<div><div>© {{ year }} {{ s.author }}</div><nav class="footgrid" aria-label="Site information"><a href="{{ bp }}/about/">About</a><a href="{{ bp }}/contact/">Contact</a><a href="{{ bp }}/editorial-policy/">Editorial policy</a><a href="{{ bp }}/privacy/">Privacy policy</a><a href="{{ bp }}/disclaimer/">Disclaimer</a><a href="{{ bp }}/disclosure/">Affiliate disclosure</a><a href="{{ bp }}/feed.xml">Feed</a></nav></div>
<div><a href="{{ s.author_url }}">Portfolio</a> · <a href="{{ s.github }}">GitHub</a> · <a href="https://easiesttech.tech">Easiest Tech</a> · <a href="https://www.youtube.com/@easiesttech6875" rel="me">YouTube</a> · <a href="https://www.instagram.com/easiesttech/" rel="me">Instagram</a> · <a href="https://www.tiktok.com/@easiesttech" rel="me">TikTok</a> · <a href="https://www.facebook.com/easiesttech/" rel="me">Facebook</a></div>
</div></footer>
{% if s.adsense_client %}<div class="cookie" id="cookie" role="dialog" aria-label="Cookie notice"><p style="margin:0 0 10px">This site uses cookies for advertising. You can accept or decline. <a href="{{ bp }}/privacy/">Privacy policy</a></p><button class="p">Accept</button><button class="n">Decline</button></div>
<script>window.ADS="{{ s.adsense_client }}";{{ js_consent|safe }}</script>{% endif %}
<script>window.BP="{{ bp }}";{{ js_search|safe }}
(function(){var m=document.getElementById('menubtn'),n=document.getElementById('mainnav'),t=document.getElementById('themebtn');
m.addEventListener('click',function(){var o=n.classList.toggle('open');m.setAttribute('aria-expanded',o)});
t.addEventListener('click',function(){var d=document.documentElement,c=d.getAttribute('data-theme')||(matchMedia('(prefers-color-scheme:dark)').matches?'dark':'light'),x=c==='dark'?'light':'dark';d.setAttribute('data-theme',x);try{localStorage.setItem('vfn-theme',x)}catch(e){}})})();</script>
{% if is404 %}<script>window.goatcounter={path:function(){return "/404"+location.pathname},title:"404"}</script>{% endif %}
{% if s.goatcounter_code %}<script data-goatcounter="https://{{ s.goatcounter_code }}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>{% endif %}
{% if s.ga_measurement_id %}<script async src="https://www.googletagmanager.com/gtag/js?id={{ s.ga_measurement_id }}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag('js',new Date());gtag('config','{{ s.ga_measurement_id }}');</script>{% endif %}
</body></html>"""

env = Environment(loader=BaseLoader(), autoescape=True)
layout = env.from_string(LAYOUT)

SHORT = {"YOLO and Detection Basics": "YOLO Basics", "Datasets and Training": "Training",
         "Edge Hardware and Deployment": "Edge", "Video Analytics": "Video",
         "Tools and Workflow": "Tools", "Career and Freelancing": "Career", "AI Tools": "AI Tools"}
catlist = [{"name": c, "slug": slugify(c), "short": SHORT.get(c, c)} for c in
           ["YOLO and Detection Basics", "Datasets and Training", "Edge Hardware and Deployment",
            "Video Analytics", "Tools and Workflow", "AI Tools", "Career and Freelancing"] if c in cats]

DEFAULT_OG = f"{BASE}/images/og-default.png" if (ROOT / "content/images/og-default.png").exists() else None

def page(path, title, desc, content, canon_path, is_post=False, jsonld=None, og_image=None,
         pub=None, mod=None, section=None, tags=(), noindex=False):
    # keep the browser/search title under ~60 characters: drop the site suffix on long titles
    full_title = title if title.startswith(S["name"]) or len(title) > 44 else f"{title} | {S['name']}"
    out = layout.render(s=S, bp=BP, cats=catlist, css=CSS, js_search=JS_SEARCH, js_consent=JS_CONSENT,
                        title=full_title, desc=desc, canon=BASE + canon_path, content=content,
                        is_post=is_post, jsonld=jsonld, og_image=og_image or DEFAULT_OG, year=date.today().year,
                        pub=pub, mod=mod, section=section, tags=tags, noindex=noindex, is404=canon_path == "/404.html")
    f = OUT / path
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(out)

AUTHOR_BOX = (f'<aside class="author"><div class="av" aria-hidden="true">MM</div><div><b>About the author</b>'
              f'<p><a href="{S["author_url"]}">{html.escape(S["author"])}</a> is an AI engineer who builds and runs computer vision on live camera feeds. '
              f'He writes this blog from that work. Read more <a href="{BP}/about/">about him</a> and how articles are written in the '
              f'<a href="{BP}/editorial-policy/">editorial policy</a>, or see his <a href="{S["author_url"]}">portfolio</a>.</p></div></aside>')

# "Listen" button: reads the article with the browser's own speech engine, so there
# are no audio files to make or keep in step with the text. Hidden where unsupported.
LISTEN = r"""<div class="listen" id="listen" hidden><button type="button" class="p" id="listen-play" aria-label="Listen to this article">&#9654; Listen to this article</button><button type="button" id="listen-stop" hidden>Stop</button><span class="listen-note" id="listen-note" role="status"></span></div>
<script>
(function(){var S=window.speechSynthesis,box=document.getElementById('listen');
if(!box||!S||!window.SpeechSynthesisUtterance)return;
var play=document.getElementById('listen-play'),stop=document.getElementById('listen-stop'),note=document.getElementById('listen-note');
var parts=[],i=0,state='idle',SKIP='.toc,.author,.comments,.note,.ad,.crumb,.byline,.listen,.related,pre,table,script';
function collect(){var a=box.closest('article'),out=[],h=a.querySelector('h1');
if(h)out.push(h.textContent.trim()+'.');
a.querySelectorAll('h2,h3,p,li,figcaption').forEach(function(el){
if(el.closest(SKIP))return;
if(el.tagName==='P'&&el.closest('li'))return;
if(el.tagName==='LI'&&el.parentElement.closest('li'))return;
var c=el.cloneNode(true);c.querySelectorAll('pre,table,script').forEach(function(x){x.remove()});
var t=c.textContent.replace(/\s+/g,' ').trim();if(!t)return;
if(/^H[23]$/.test(el.tagName)){out.push(t+'.');return}
t.replace(/([.!?]["')\]]*)\s+(?=[A-Z0-9"'(])/g,'$1|~|').split('|~|').forEach(function(x){x=x.trim();if(x)out.push(x)})});
return out}
function label(){play.innerHTML=state==='playing'?'&#10073;&#10073; Pause':state==='paused'?'&#9654; Resume':'&#9654; Listen to this article';
stop.hidden=state==='idle';
note.textContent=state==='idle'?'':"Read by your device's voice. Code and tables are skipped."}
function reset(){state='idle';i=0;label()}
function speak(){if(state!=='playing')return;if(i>=parts.length){reset();return}
var u=new SpeechSynthesisUtterance(parts[i]);u.lang=document.documentElement.lang||'en';
u.onend=function(){if(state!=='playing')return;i++;speak()};
u.onerror=function(e){if(state!=='playing'||e.error==='interrupted'||e.error==='canceled')return;reset()};
S.speak(u)}
play.addEventListener('click',function(){
if(state==='idle'){S.cancel();parts=collect();i=0;state='playing';label();speak()}
else if(state==='playing'){state='paused';S.cancel();label()}
else{state='playing';label();speak()}});
stop.addEventListener('click',function(){state='idle';S.cancel();reset()});
window.addEventListener('pagehide',function(){S.cancel()});
S.cancel();box.hidden=false})();
</script>"""

G = S.get("giscus") or {}
COMMENTS = ('<section class="comments"><h2>Comments</h2>'
            '<p class="hint">Sign in with GitHub to leave a comment or a question.</p>'
            f'<script src="https://giscus.app/client.js" data-repo="{html.escape(G["repo"])}" data-repo-id="{html.escape(G["repo_id"])}" '
            f'data-category="{html.escape(G["category"])}" data-category-id="{html.escape(G["category_id"])}" '
            'data-mapping="pathname" data-strict="1" data-reactions-enabled="1" data-emit-metadata="0" '
            'data-input-position="top" data-theme="preferred_color_scheme" data-lang="en" data-loading="lazy" '
            'crossorigin="anonymous" async></script></section>') if G.get("repo_id") and G.get("category_id") else ""

AUTHOR_LD = {"@type": "Person", "name": S["author"], "url": S["author_url"],
             "sameAs": [u for u in [S["author_url"], S["github"], *S.get("same_as", [])] if u]}

def card(p):
    return (f'<a class="card" href="{BP}/posts/{p["slug"]}/"><div class="cat">{html.escape(p["category"])}</div>'
            f'<h3>{html.escape(p["title"])}</h3><p>{html.escape(p["description"])}</p>'
            f'<div class="meta">{p["minutes"]} min read</div></a>')

if OUT.exists(): shutil.rmtree(OUT)
OUT.mkdir()
if (ROOT / "content/images").exists():
    shutil.copytree(ROOT / "content/images", OUT / "images")
if (ROOT / "content/videos").exists():
    shutil.copytree(ROOT / "content/videos", OUT / "videos")

# home
START = ["what-is-yolo", "iou-and-nms-explained", "map-precision-recall-explained",
         "how-many-images-do-you-need", "train-yolo-on-a-custom-dataset", "export-yolo-to-onnx"]
GUIDES = ["export-yolo-to-onnx", "onnx-runtime-web-in-the-browser", "train-val-test-split-video-frames", "choosing-yolo-model-size", "computer-vision-engineer-roadmap", "cpu-only-inference-openvino-onnx-runtime", "train-on-google-colab", "int8-quantization-explained", "yolo-cpu-fps-measured-on-a-laptop", "detector-confidence-is-not-a-probability"]
start_posts = [by_slug[x] for x in START if x in by_slug]
feat = posts[0]
tiles = "".join(f'<a class="tile" href="{BP}/category/{c["slug"]}/"><b>{html.escape(c["name"])}</b><span>{len(cats[c["name"]])} articles</span></a>' for c in catlist)
path = "".join(f'<li><a href="{BP}/posts/{q["slug"]}/"><span>{html.escape(q["title"])}</span></a></li>' for q in start_posts)
home = (f'<div class="wrap"><section class="hero"><h1>{html.escape(S["tagline"])}</h1>'
        f'<p class="lead">Guides on training object detectors, running them on small devices and keeping video analytics reliable on real cameras.</p>'
        f'<p>Written by {html.escape(S["author"])}, an AI engineer. Every article is something I have built, measured or fixed, with the numbers I can stand behind.</p></section>'
        f'<h2 class="sec">Newest article</h2><a class="featured" href="{BP}/posts/{feat["slug"]}/"><div class="cat card-cat">{html.escape(feat["category"])}</div>'
        f'<h3>{html.escape(feat["title"])}</h3><p>{html.escape(feat["description"])}</p><div class="meta">{feat["minutes"]} min read</div></a>'
        f'<h2 class="sec">Start here</h2><p style="margin-top:-6px;color:var(--mut)">New to this? Read these six in order. <a href="{BP}/start-here/">More reading paths</a></p><ol class="path">{path}</ol>'
        f'<h2 class="sec">Browse by topic</h2><div class="tiles">{tiles}</div>')
guides = "".join(f'<li><a href="{BP}/posts/{x}/">{html.escape(by_slug[x]["title"])}</a></li>' for x in GUIDES if x in by_slug)
home += f'<h2 class="sec">Practical guides</h2><ul>{guides}</ul>'
home += '<h2 class="sec">Latest articles</h2><div class="grid">' + "".join(card(q) for q in posts[1:10]) + "</div>"
home += f'<p style="margin-top:20px"><a href="{BP}/start-here/">Reading paths</a> · <a href="{BP}/about/">About the author</a> · <a href="{BP}/editorial-policy/">How articles are written</a></p></div>'
home_ld = json.dumps([
    {"@context": "https://schema.org", "@type": "WebSite", "name": S["name"], "url": BASE + "/",
     "description": S["tagline"], "inLanguage": "en", "author": AUTHOR_LD, "publisher": AUTHOR_LD},
    {"@context": "https://schema.org", **AUTHOR_LD, "jobTitle": "Computer vision engineer"}])
page("index.html", S["name"] + ": " + "computer vision and edge AI in practice",
     "Practical guides on YOLO, datasets, edge deployment and video analytics from a computer vision engineer.", home, "/",
     jsonld=home_ld)

# categories
CAT_DESC = {
    "YOLO and Detection Basics": "How object detection works and how YOLO models behave, with measured accuracy and speed and plain explanations of the metrics.",
    "Datasets and Training": "Collecting, labelling and training for object detection: dataset checks, label errors, augmentation and fair evaluation.",
    "Edge Hardware and Deployment": "Running detection on small devices and laptops: export formats, latency measurements, memory, heat and video decoding.",
    "Video Analytics": "Counting, tracking, dwell time and zone alerts on real cameras, and the mistakes that make the numbers drift.",
    "Tools and Workflow": "Python tools and habits for computer vision work: libraries, profiling, testing and keeping pipelines reliable.",
    "AI Tools": "AI models and coding tools from a developer's chair: what changed, what it costs and what to check before switching.",
    "Career and Freelancing": "Working as a computer vision engineer or freelancer: scoping projects, clients, portfolios and learning paths.",
}
for c in catlist:
    cp = cats[c["name"]]
    body = (f'<div class="wrap"><section class="hero" style="padding-bottom:10px"><h1>{html.escape(c["name"])}</h1>'
            f'<p>{html.escape(CAT_DESC[c["name"]])}</p><p>{len(cp)} articles</p></section><div class="grid" style="margin-top:20px">' + "".join(card(p) for p in cp) + "</div></div>")
    page(f"category/{c['slug']}/index.html", c["name"], CAT_DESC[c["name"]], body, f"/category/{c['slug']}/")

# posts
by_cat_order = {c["name"]: cats[c["name"]] for c in catlist}
for p in posts:
    ptags = set(map(str, p.get("tags", [])))
    rel = sorted((q for q in posts if q["slug"] != p["slug"]),
                 key=lambda q: (len(ptags & set(map(str, q.get("tags", [])))) * 2 + (q["category"] == p["category"]),
                                q["date"]), reverse=True)[:3]
    toc = ""
    if len([t for t in p["toc"]]) >= 3:
        items = "".join(f'<li><a href="#{t["id"]}">{html.escape(t["name"])}</a></li>' for t in p["toc"])
        toc = f'<nav class="toc" aria-label="Table of contents"><details open><summary>In this article</summary><ul>{items}</ul></details></nav>'
    note = (f'<div class="note">This article contains affiliate links. If you buy through them I may earn a commission at no extra cost to you. <a href="{BP}/disclosure/">Details</a></div>'
            if p["has_aff"] else "")
    ad = ('<div class="ad"><ins class="adsbygoogle" style="display:block" data-ad-client="%s" data-ad-format="auto" data-full-width-responsive="true"></ins></div>' % S["adsense_client"]) if S["adsense_client"] else ""
    upd = (f' · <time datetime="{p["updated"]}">Updated {p["updated"]}</time>' if p.get("updated") and p["updated"] != p["date"] else "")
    k = posts.index(p)
    pn = ""
    if k + 1 < len(posts):
        o = posts[k + 1]
        pn += f'<a href="{BP}/posts/{o["slug"]}/"><small>Previous</small>{html.escape(o["title"])}</a>'
    if k > 0:
        n = posts[k - 1]
        pn += f'<a class="nx" href="{BP}/posts/{n["slug"]}/"><small>Next</small>{html.escape(n["title"])}</a>'
    pn = f'<nav class="prevnext" aria-label="More articles">{pn}</nav>' if pn else ""
    content = (f'<article><nav class="crumb" aria-label="Breadcrumb"><a href="{BP}/">Home</a> / <a href="{BP}/category/{slugify(p["category"])}/">{html.escape(p["category"])}</a> / <span aria-current="page">{html.escape(p["title"])}</span></nav>'
               f'<h1>{html.escape(p["title"])}</h1><div class="byline">By <a href="{BP}/about/">{html.escape(S["author"])}</a> · <time datetime="{p["date"]}">Published {p["date"]}</time>{upd} · {p["minutes"]} min read</div>{LISTEN}'
               f'{note}{toc}{p["html"]}{ad}{AUTHOR_BOX}{pn}{COMMENTS}</article>'
               f'<div class="related"><h2 class="sec">Related articles</h2><div class="grid">{"".join(card(q) for q in rel)}</div></div>')
    crumb = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"},
        {"@type": "ListItem", "position": 2, "name": p["category"], "item": f'{BASE}/category/{slugify(p["category"])}/'},
        {"@type": "ListItem", "position": 3, "name": p["title"]}]}
    ld = json.dumps({"@context": "https://schema.org", "@type": "Article", "headline": p["title"],
                     "description": p["description"], "datePublished": p["date"], "dateModified": p.get("updated", p["date"]),
                     "author": AUTHOR_LD, "inLanguage": "en", "wordCount": p["words"],
                     "publisher": {"@type": "Organization", "name": S["name"], "url": BASE + "/", "sameAs": S.get("same_as", [])},
                     "mainEntityOfPage": f'{BASE}/posts/{p["slug"]}/',
                     "image": f"{BASE}/images/{p['images'][0]}" if p["images"] else DEFAULT_OG,
                     "articleSection": p["category"], "keywords": ", ".join(map(str, p.get("tags", [])))})
    # a clip on the page needs its own VideoObject, or Google indexes no video
    # at all: it will not infer one from a <video> tag and a poster
    clips = []
    for v in p.get("videos", []):
        stem = v.rsplit(".", 1)[0]
        meta = _video_meta.get(stem, {})
        text = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()
        cap, shows = text(meta.get("caption")), text(meta.get("alt"))
        # the post's title reads as a title; the caption is a note about the
        # figure, so it only earns a place when one post carries several clips
        name = p["title"]
        if len(p["videos"]) > 1 and cap:
            name = f'{name}: {cap.split(". ")[0].rstrip(".")}'
        clip = {"@context": "https://schema.org", "@type": "VideoObject",
                "name": name[:110],
                "description": shows or cap or p["description"],
                "thumbnailUrl": f"{BASE}/images/{stem}-poster.png",
                "uploadDate": str(p["date"]),
                "contentUrl": f"{BASE}/videos/{v}",
                "embedUrl": f'{BASE}/posts/{p["slug"]}/',
                "isFamilyFriendly": True}
        secs = video_duration(v)
        if secs:
            clip["duration"] = iso_duration(secs)
        clips.append(clip)
    for yid, ytitle in re.findall(r'youtube-nocookie\.com/embed/([\w-]{11})" title="([^"]*)"', p["html"]):
        clips.append({"@context": "https://schema.org", "@type": "VideoObject", "name": html.unescape(ytitle)[:110],
                      "description": p["description"], "thumbnailUrl": f"https://i.ytimg.com/vi/{yid}/hqdefault.jpg",
                      "uploadDate": str(p.get("updated", p["date"])), "embedUrl": f"https://www.youtube.com/embed/{yid}",
                      "contentUrl": f"https://www.youtube.com/shorts/{yid}", "isFamilyFriendly": True})
    ld = json.dumps([json.loads(ld), crumb] + clips)
    og = f"{BASE}/images/{p['images'][0]}" if p["images"] else None
    page(f"posts/{p['slug']}/index.html", p["title"], p["description"], content, f"/posts/{p['slug']}/", True, ld, og,
         pub=p["date"], mod=str(p.get("updated", p["date"])), section=p["category"], tags=list(map(str, p.get("tags", []))))

# static pages
for k, v in pages.items():
    page(f"{k}/index.html", v["title"], v["description"],
         f'<article><h1>{html.escape(v["title"])}</h1>{v["html"]}</article>', f"/{k}/")
page("404.html", "Page not found", "Page not found.",
     f'<article><h1>Page not found</h1><p>That page does not exist. <a href="{BP}/">Go to the home page</a> or use the search box.</p></article>', "/404.html",
     noindex=True)

# old addresses that were live once
moved = {"category/free-ai-tools": "/", "category/ai-tools": "/"}
moved.update({f"posts/{x}": "/" for x in retired})
for old, new in moved.items():
    f = OUT / old / "index.html"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(f'<!doctype html><meta charset="utf-8"><title>Moved</title><meta name="robots" content="noindex">'
                 f'<meta http-equiv="refresh" content="0; url={BP}{new}"><link rel="canonical" href="{BASE}{new}">'
                 f'<a href="{BP}{new}">This page moved.</a>')

# machine files
today = TODAY.isoformat()
urls = [("/", today)] + [(f"/category/{c['slug']}/", today) for c in catlist] + \
       [(f"/posts/{p['slug']}/", str(p.get("updated", p["date"]))) for p in posts] + [(f"/{k}/", today) for k in pages]
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"<url><loc>{BASE}{u}</loc><lastmod>{m}</lastmod></url>\n" for u, m in urls) + "</urlset>\n")
if S.get("indexnow_key"):
    (OUT / f"{S['indexnow_key']}.txt").write_text(S["indexnow_key"])
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
# llms.txt: a plain index of the site for language-model crawlers (https://llmstxt.org)
_llms = [f"# {S['name']}", "", f"> {S['tagline']}", "",
         f"Written by {S['author']} ({S['author_url']}). Guides on object detection, datasets, edge deployment "
         "and video analytics, with the code and measurements behind them.", ""]
for c in catlist:
    _llms += [f"## {c['name']}", ""]
    _llms += [f"- [{p['title']}]({BASE}/posts/{p['slug']}/): {p['description']}" for p in cats[c["name"]]]
    _llms.append("")
_llms += ["## Site", "", f"- [About]({BASE}/about/)", f"- [Editorial policy]({BASE}/editorial-policy/)",
          f"- [Feed]({BASE}/feed.xml)", f"- [Sitemap]({BASE}/sitemap.xml)", ""]
(OUT / "llms.txt").write_text("\n".join(_llms), encoding="utf-8")
(OUT / ".nojekyll").write_text("")

# GitHub Pages reads the custom domain from docs/CNAME, and this script deletes
# docs/ on every build. Writing it here means a publish cannot silently drop the
# domain, which would take the site down until someone noticed.
if S.get("custom_domain"):
    domain = S["custom_domain"].strip().lower()
    if domain.startswith(("http://", "https://")) or "/" in domain:
        raise SystemExit(f'custom_domain must be a bare host, not a URL: {domain!r}')
    if not BASE.startswith(f"https://{domain}"):
        raise SystemExit(f'custom_domain {domain!r} does not match base_url {BASE!r}; '
                         f'set base_url to "https://{domain}" as well')
    (OUT / "CNAME").write_text(domain + "\n")
if S["adsense_publisher_id"]:
    (OUT / "ads.txt").write_text(f"google.com, pub-{S['adsense_publisher_id']}, DIRECT, f08c47fec0942fa0\n")
(OUT / "search.json").write_text(json.dumps([{"s": p["slug"], "t": p["title"], "d": p["description"], "c": p["category"], "g": " ".join(map(str, p.get("tags", [])))} for p in posts]))
# Atom feed of the latest posts, for feed readers and aggregators
def esc(s): return html.escape(str(s), quote=True)
entries = "".join(
    f'<entry><title>{esc(p["title"])}</title><link href="{BASE}/posts/{p["slug"]}/"/>'
    f'<id>{BASE}/posts/{p["slug"]}/</id><published>{p["date"]}T00:00:00Z</published>'
    f'<updated>{p.get("updated", p["date"])}T00:00:00Z</updated><category term="{esc(p["category"])}"/>'
    f'<summary>{esc(p["description"])}</summary></entry>\n' for p in posts[:30])
(OUT / "feed.xml").write_text('<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom">'
    f'<title>{esc(S["name"])}</title><subtitle>{esc(S["tagline"])}</subtitle>'
    f'<link href="{BASE}/"/><link rel="self" href="{BASE}/feed.xml"/><id>{BASE}/</id>'
    f'<updated>{(posts[0]["date"] if posts else today)}T00:00:00Z</updated><author><name>{esc(S["author"])}</name>'
    f'<uri>{esc(S["author_url"])}</uri></author>\n{entries}</feed>\n')
# A vid: reference only becomes a <video> when Markdown puts it in a paragraph
# of its own. Inside a list or a quote it stays an <img> pointing at an mp4,
# which renders as a broken image. Catch that here rather than in the browser.
stray = []
for f in OUT.rglob("*.html"):
    for m in re.finditer(r'<img[^>]+src="[^"]+\.(?:mp4|webm)"', f.read_text()):
        stray.append(f"{f.relative_to(OUT)}: {m.group(0)[:90]}")
if stray:
    raise SystemExit("a vid: reference did not become a <video>, usually because it "
                     "sits inside a list or quote:\n  " + "\n  ".join(stray))

missing = [v for p in posts for v in p.get("videos", [])
           if not (ROOT / "content" / "videos" / v).exists()]
if missing:
    raise SystemExit(f"posts reference missing video files: {sorted(set(missing))}")

print(f"built {len(posts)} posts, {len(pages)} pages -> {OUT}")
