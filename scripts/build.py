"""profile.json + data.json dosyalarından assets/*.svg ve README.md üretir. Ek paket gerekmez."""
import datetime as dt, hashlib, json, pathlib, random, re
from html import escape

root = pathlib.Path(__file__).resolve().parent.parent
P = json.loads((root / "profile.json").read_text(encoding="utf-8"))
D = json.loads((root / "data.json").read_text(encoding="utf-8"))
ICONS = json.loads((root / "scripts/icons.json").read_text(encoding="utf-8"))  # simple-icons (CC0)
W, CYCLE = 800, 18
THEMES = {
    "dark": dict(ink="#f0f6fc", mute="#9198a1", line="#3d444d", hot="#a78bfa", flash="#ffffff",
                 ramp=["#161b22", "#24407f", "#3f6be0", "#7f6df5", "#bb9cff"]),
    "light": dict(ink="#1f2328", mute="#59636e", line="#d1d9e0", hot="#5b3fd0", flash="#b9a8ff",
                  ramp=["#ebedf0", "#bcd0ff", "#6f93f7", "#6a4fe0", "#3f1f99"]),
}
FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01111 10000 10000 10000 10000 10000 01111", "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111", "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01111 10000 10000 10011 10001 10001 01111", "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "11111 00100 00100 00100 00100 00100 11111", "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110", "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101", "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110", "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 11011 10001", "X": "10001 10001 01010 00100 01010 10001 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100", "Z": "11111 00001 00010 00100 01000 10000 11111",
}


class Card:
    def __init__(self, theme, height, title):
        self.t, self.h, self.title, self.out = THEMES[theme], height, title, []

    def sq(self, x, y, s, level, delay=None, r=2):
        anim = f' class="l{level}"' if delay is None else f' class="l{level} q" style="animation-delay:{delay:.2f}s"'
        self.out.append(f'<rect x="{x:g}" y="{y:g}" width="{s}" height="{s}" rx="{r}"{anim}/>')

    def text(self, x, y, s, size=15, color="ink", bold=False, anchor="start", delay=0.2):
        w = ' font-weight="700"' if bold else ""
        a = "" if anchor == "start" else f' text-anchor="{anchor}"'
        self.out.append(f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{self.t[color]}"{w}{a} class="t" style="animation-delay:{delay:.2f}s">{escape(s)}</text>')

    def head(self, name, cmd="", x=0):
        self.out.append(f'<rect x="{x}" y="8" width="11" height="11" rx="2" fill="{self.t["hot"]}"/>')
        self.text(x + 20, 19, name, 16, bold=True, delay=0)
        if cmd:
            self.text(x + 20 + len(name) * 10 + 14, 19, cmd, 14, "mute", delay=0.1)

    def svg(self):
        css = (f'text{{font-family:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace}}'
               f'.q{{animation:q {CYCLE}s linear infinite backwards}}.t{{animation:t .5s ease-out backwards}}'
               f'@keyframes q{{0%{{opacity:0;fill:{self.t["flash"]}}}1%{{opacity:1;fill:{self.t["flash"]}}}4%{{opacity:1;fill:var(--c)}}82%{{opacity:1}}84%,100%{{opacity:0}}}}'
               f'@keyframes t{{from{{opacity:0}}}}@media(prefers-reduced-motion:reduce){{.q,.t{{animation:none}}}}')
        css += "".join(f".l{i}{{--c:{v};fill:var(--c)}}" for i, v in enumerate(self.t["ramp"]))
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {self.h}" width="{W}" height="{self.h}" role="img" '
                f'aria-label="{escape(self.title, quote=True)}"><title>{escape(self.title)}</title><style>{css}</style>{"".join(self.out)}</svg>')


# portrait.json harfleri: h saç, j/d/k ceket, s ten, n boyun, w beyaz, g gözlük, e göz ve kravat, a yaka şeridi, m ağız
FACE = {
    "dark": dict(h="#5e4336", d="#50524c", j="#6c6e68", k="#878a82", s="#f0c4a0", n="#c99a78", w="#f4f1ea", g="#4d4a70", e="#1d1624", a="#f5b63f", m="#b0504f"),
    "light": dict(h="#3a271f", d="#4a4b45", j="#62645d", k="#7c7f76", s="#efc19c", n="#cb9b78", w="#e6e3da", g="#3d3a55", e="#1d1624", a="#f0ad2e", m="#a34848"),
}


def hero(theme):
    c, rng = Card(theme, 262, " ".join(P["name_rows"]).title() + ". " + P["tagline"]), random.Random(3)
    g = json.loads((root / "portrait.json").read_text())
    step = 9.8
    for y, row in enumerate(g):
        for x, k in enumerate(row):
            if k != ".":
                delay = .1 + (len(g) - y) * .04 + rng.random() * .5
                c.out.append(f'<rect x="{20 + x * step:g}" y="{8 + y * step:g}" width="8.6" height="8.6" rx="1.5" '
                             f'class="q" style="--c:{FACE[theme][k]};fill:var(--c);animation-delay:{delay:.2f}s"/>')
    s, y0 = 12.5, 10
    for r, word in enumerate(P["name_rows"]):
        cols = len(word) * 6 - 1
        for y in range(7):
            for x in range(cols):
                ch, cx = divmod(x, 6)
                on = cx < 5 and FONT[word[ch]].split()[y][cx] == "1"
                X, Y = 290 + x * s, y0 + y * s + r * 99
                if on:
                    c.sq(X, Y, 11, 4 if y < 2 else 3, .5 + r * .5 + x * .04 + rng.random() * .25)
    c.text(290, 226, P["tagline"], 18, bold=True, delay=1.2)
    c.text(290, 251, P["place"], 15, "mute", delay=1.5)
    return c.svg()


def about(theme):
    rows = P["about"]
    c = Card(theme, 40 + len(rows) * 32, "About: " + "; ".join(r[0] for r in rows))
    c.head("about", "git log --graph")
    c.out.append(f'<path d="M7 52V{52 + (len(rows) - 1) * 32}" stroke="{c.t["ramp"][3]}" stroke-width="2"/>')
    for i, (msg, when) in enumerate(rows):
        y = 52 + i * 32
        c.sq(1, y - 6, 12, 4 if i == 0 else 3, .2 + i * .25)
        c.text(30, y + 5, hashlib.sha1(msg.encode()).hexdigest()[:7], 15, "mute", delay=.3 + i * .25)
        x = 108
        if i == 0:
            c.text(x, y + 5, "(HEAD)", 15, "hot", True, delay=.35)
            x += 66
        c.text(x, y + 5, msg, 15, delay=.4 + i * .25)
        c.text(W, y + 5, when, 14, "mute", anchor="end", delay=.5 + i * .25)
    return c.svg()


def stack(theme):
    items = P["stack"]
    per, cw = 8, W / 8
    c = Card(theme, 44 + -(-len(items) // per) * 78, "Stack: " + ", ".join(i[1] for i in items))
    c.head("stack", f"ls ~/stack | wc -l  {len(items)}")
    for i, (icon, label, color) in enumerate(items):
        cx, y = (i % per) * cw + cw / 2, 44 + (i // per) * 78
        d = ICONS[icon]
        if theme == "light" and color == "#F7DF1E":
            color = "#B59B00"
        if theme == "dark" and color == "#663399":
            color = "#A074D6"
        c.out.append(f'<path class="t" style="animation-delay:{.2 + i * .12:.2f}s" transform="translate({cx - 17:g} {y}) scale(1.42)" fill="{color}" d="{d}"/>')
        c.text(cx, y + 56, label, 13, "mute", anchor="middle", delay=.3 + i * .12)
    return c.svg()


def streaks(days):
    best = run = 0
    for _, n in days:
        run = run + 1 if n else 0
        best = max(best, run)
    return best


def stats(theme):
    counts = [n for _, n in D["days"]]
    vals = [("contributions", sum(counts)), ("commits", D["commits"]), ("active days", sum(1 for n in counts if n)),
            ("best day", max(counts)), ("best streak", streaks(D["days"]))]
    langs = sorted(D["languages"].items(), key=lambda kv: -kv[1])
    total = sum(v for _, v in langs) or 1
    if len(langs) > 4:
        langs = langs[:3] + [("Other", sum(v for _, v in langs[3:]))]
    c = Card(theme, 222, "Last 12 months: " + ", ".join(f"{v} {k}" for k, v in vals))
    c.head("stats", "last 12 months")
    top = max(v for _, v in vals) or 1
    for i, (k, v) in enumerate(vals):
        x, n = 8 + i * 94, max(1, round(v / top * 10)) if v else 0
        for r in range(n):
            for q in range(4):
                c.sq(x + 16 + q * 13, 180 - r * 13, 11, min(4, 2 + r // 3), .2 + i * .2 + r * .06 + q * .02)
        c.text(x + 41, 172 - (n - 1) * 13, str(v), 16, bold=True, anchor="middle", delay=.6 + i * .2)
        c.text(x + 41, 212, k, 12, "mute", anchor="middle", delay=.4 + i * .2)
    x0 = 506
    c.head("languages", x=x0)
    cells, levels = [], [4, 3, 2, 1]
    for i, (_, v) in enumerate(langs):
        cells += [levels[i]] * round(v / total * 100)
    cells = (cells + [levels[max(0, len(langs) - 1)]] * 100)[:100] if langs else [0] * 100
    for i, lv in enumerate(cells):
        c.sq(x0 + i // 10 * 13, 54 + i % 10 * 13, 11, lv, .3 + i * .012)
    for i, (k, v) in enumerate(langs):
        c.sq(x0 + 146, 58 + i * 34, 11, levels[i])
        c.text(x0 + 164, 68 + i * 34, k, 14, delay=.6 + i * .15)
        c.text(W, 68 + i * 34, f"{v / total:.0%}", 14, "mute", anchor="end", delay=.7 + i * .15)
    return c.svg()


def streak(theme):
    days = D["days"]
    first = dt.date.fromisoformat(days[0][0])
    off, total, top = (first.weekday() + 1) % 7, sum(n for _, n in days), max(n for _, n in days) or 1
    c = Card(theme, 164, f"Contribution calendar: {total} contributions in the last 12 months")
    c.head("streak", f"{total} squares lit in the last 12 months")
    last = None
    for i, (day, n) in enumerate(days):
        col, row = divmod(i + off, 7)
        x, y = 36 + col * 14.4, 56 + row * 14.4
        d = dt.date.fromisoformat(day)
        if d.month != last and row == 0 and col < 52:
            if last is not None or d.day <= 14:
                c.text(x, 46, d.strftime("%b"), 12, "mute", delay=.1)
            last = d.month
        c.sq(x, y, 12.4, 0)
        if n:
            c.sq(x, y, 12.4, 1 + min(3, int(n / top * 3.99)), .3 + col * .035)
    for row, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        c.text(0, 66 + row * 14.4, name, 12, "mute", delay=.1)
    return c.svg()


def project(theme, p):
    t = THEMES[theme]
    c = Card(theme, 132, f'{p["title"]}: {" ".join(p["text"])}')
    c.out.append(f'<rect x=".5" y=".5" width="{W - 1}" height="131" rx="8" fill="none" stroke="{t["line"]}"/>')
    c.text(20, 33, p["title"], 18, "hot", True)
    c.text(20 + len(p["title"]) * 11 + 14, 33, p["repo"], 14, "mute")
    for i, line in enumerate(p["text"]):
        c.text(20, 60 + i * 21, line, 15, delay=.4 + i * .15)
    x = 20
    for i, tag in enumerate(p["tags"]):
        c.sq(x, 104, 11, 4 - i % 3)
        c.text(x + 18, 114, tag, 13, "mute", delay=.7)
        x += 18 + len(tag) * 8 + 24
    rng = random.Random(p["repo"])
    for y in range(8):
        for q in range(8):
            if rng.random() < (q + 2) / 10:
                c.sq(W - 124 + q * 13, 15 + y * 13, 11, rng.randint(1, 4), .3 + rng.random() * 1.6)
    return c.svg()


def link(theme, label):
    c = Card(theme, 28, label)
    c.sq(0, 8, 11, 4)
    c.text(20, 19, label, 15, bold=True)
    w = 20 + len(label) * 9 + 14
    return c.svg().replace(f'viewBox="0 0 {W} 28" width="{W}"', f'viewBox="0 0 {w} 28" width="{w}"')


def picture(name, alt, width='width="100%"'):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
            f'<img src="assets/{name}-light.svg" {width} alt="{escape(alt, quote=True)}"></picture>')


def main():
    cards = {"hero": hero, "about": about, "stack": stack, "stats": stats, "streak": streak}
    parts = []
    (root / "assets").mkdir(exist_ok=True)

    def save(name, fn):
        for th in THEMES:
            s = fn(th)
            (root / "assets" / f"{name}-{th}.svg").write_text(s, encoding="utf-8", newline="\n")
        return re.search(r"<title>(.*?)</title>", s)[1].replace("&amp;", "&")

    for name, fn in cards.items():
        parts.append(picture(name, save(name, fn)))
    for i, p in enumerate(P["projects"]):
        alt = save(f"project-{i + 1}", lambda th: project(th, p))
        parts.append(f'<a href="https://github.com/{P["login"]}/{p["repo"]}">{picture(f"project-{i + 1}", alt)}</a>')
    row = []
    for i, (label, url) in enumerate(P["links"]):
        save(f"link-{i + 1}", lambda th: link(th, label))
        row.append(f'<a href="{escape(url, quote=True)}">{picture(f"link-{i + 1}", label, "")}</a>')
    if row:
        parts.append("\n".join(row))
    if P.get("bottom_space"):  # README ile GitHub'ın kendi bölümleri arasındaki boş satırlar
        parts.append("<br>" * P["bottom_space"])
    (root / "README.md").write_text("\n\n".join(f"<p>{p}</p>" for p in parts) + "\n", encoding="utf-8", newline="\n")


main()
