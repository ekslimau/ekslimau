"""Membuat gambar, papan, dan README profil. Jalankan: python buat.py"""
import math
import shutil
from functools import cache
from pathlib import Path

ROOT = Path(__file__).parent
IMG, MAIN = ROOT / "img", ROOT / "main"
LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]
WEAK = 5  # kotak pembuka yang dijawab bot dengan langkah kalah
SEATS = ["kiri atas", "tengah atas", "kanan atas", "kiri tengah", "tengah", "kanan tengah", "kiri bawah", "tengah bawah", "kanan bawah"]


def winner(b):
    return next((b[i] for i, j, k in LINES if b[i] != "_" and b[i] == b[j] == b[k]), None)


def put(b, i, who):
    return b[:i] + who + b[i + 1:]


@cache
def score(b, turn):
    """Nilai untuk bot: 1 menang, 0 seri, -1 kalah."""
    if w := winner(b):
        return 1 if w == "x" else -1
    if "_" not in b:
        return 0
    nxt = [score(put(b, i, turn), "l" if turn == "x" else "x") for i in range(9) if b[i] == "_"]
    return max(nxt) if turn == "x" else min(nxt)


def reply(b):
    free = [i for i in range(9) if b[i] == "_"]
    if b == put("_" * 9, WEAK, "l"):
        return next(i for i in free if score(put(b, i, "x"), "l") == -1)
    best = score(b, "x")
    now = [i for i in free if winner(put(b, i, "x"))]
    return now[0] if now else next(i for i in (4, 0, 2, 6, 8, 1, 3, 5, 7) if i in free and score(put(b, i, "x"), "l") == best)


def after(b, i):
    b = put(b, i, "l")
    return b if winner(b) or "_" not in b else put(b, reply(b), "x")


def over(b):
    return winner(b) or ("seri" if "_" not in b else None)


def board(b, folder, img):
    win = next((set(t) for t in LINES if b[t[0]] != "_" and b[t[0]] == b[t[1]] == b[t[2]]), set())
    rows = []
    for r in range(3):
        cells = []
        for i in range(r * 3, r * 3 + 3):
            name = {"_": "mati", "l": "limau", "x": "silang"}[b[i]] + ("-menang" if i in win else "")
            if b[i] == "_" and not over(b):
                cells.append(f'<a href="{folder}{after(b, i)}.md"><img src="{img}/kosong.svg" width="76" height="76" alt="Taruh limau di {SEATS[i]}"></a>')
            else:
                what = {"_": "Kosong", "l": "Limau", "x": "Silang"}[b[i]]
                cells.append(f'<picture><img src="{img}/{name}.svg" width="76" height="76" alt="{what} di {SEATS[i]}"></picture>')
        rows.append("".join(cells))
    return '<p align="center">\n' + "<br>\n".join(rows) + "\n</p>\n"


def slice_(r, spin=""):
    """Irisan limau berpusat di 0,0."""
    seg = []
    for k in range(8):
        a, b = math.radians(k * 45 + 4), math.radians(k * 45 + 41)
        q, m = r * .74, (a + b) / 2
        p = lambda t, d: f"{math.cos(t) * d:.1f} {math.sin(t) * d:.1f}"
        seg.append(f"M{p(m, r * .1)}L{p(a, q)}A{q:.1f} {q:.1f} 0 0 1 {p(b, q)}Z")
    return (f'<g{spin}><circle r="{r}" fill="#2f8f3a"/><circle r="{r * .87:.1f}" fill="#f6ffd6"/>'
            f'<path d="{"".join(seg)}" fill="#a5d72b" stroke="#a5d72b" stroke-width="{r * .05:.1f}" stroke-linejoin="round"/></g>')


def tile(body, fill="#e4f5b0", line="#2f8f3a", css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="92" height="92" viewBox="0 0 92 92">{css}'
            f'<rect x="4" y="4" width="84" height="84" rx="18" fill="{fill}" stroke="{line}" stroke-width="3"/>{body}</svg>\n')


def images():
    style = lambda s: f"<style>@media (prefers-reduced-motion:no-preference){{{s}}}</style>"
    cross = '<path d="M29 29 63 63M63 29 29 63" stroke="#d5332b" stroke-width="13" stroke-linecap="round"/>'
    pop = style("@keyframes p{0%{transform:scale(.4)}70%{transform:scale(1.12)}}.p{transform-origin:46px 46px;animation:p .45s ease-out}")
    glow = style("@keyframes g{50%{transform:scale(1.12) rotate(8deg)}}.g{transform-origin:46px 46px;animation:g 1.1s ease-in-out infinite}")
    lime = f'<g transform="translate(46 46)">{slice_(29)}</g>'
    pulse = style("@keyframes d{50%{transform:scale(1.35)}}.d{transform-origin:46px 46px;animation:d 2.4s ease-in-out infinite}")
    out = {
        "kosong": tile('<path class="d" d="M46 36v20M36 46h20" stroke="#2f8f3a" stroke-width="5" stroke-linecap="round"/>', css=pulse),
        "mati": tile(""),
        "limau": tile(f'<g class="p">{lime}</g>', "#fffef2", css=pop),
        "silang": tile(f'<g class="p">{cross}</g>', "#fffef2", css=pop),
        "limau-menang": tile(f'<g class="g">{lime}</g>', "#ffd84a", css=glow),
        "silang-menang": tile(f'<g class="g">{cross}</g>', "#ffd2c9", "#d5332b", glow),
    }

    drops = "".join(f'<path class="t t{i}" d="M{x} {y}c-9 13-13 19-13 26a13 13 0 0 0 26 0c0-7-4-13-13-26z" fill="#2f8f3a"/>'
                    for i, (x, y) in enumerate([(560, 40), (640, 196), (500, 236)]))
    small = "".join(f'<g transform="translate({x} {y})"><g class="b b{i}">{slice_(r)}</g></g>' for i, (x, y, r) in enumerate([(92, 262, 30), (190, 272, 22), (282, 258, 34), (392, 274, 20)]))
    css = style("@keyframes s{to{transform:rotate(360deg)}}.s{animation:s 40s linear infinite}"
                "@keyframes b{50%{transform:translateY(-26px) rotate(120deg)}to{transform:rotate(240deg)}}.b{animation:b 1.8s cubic-bezier(.45,0,.55,1) infinite}"
                ".b1{animation-delay:-.5s}.b2{animation-delay:-1s}.b3{animation-delay:-1.4s}"
                "@keyframes t{0%{transform:translateY(-30px);opacity:0}25%,70%{opacity:1}to{transform:translateY(60px);opacity:0}}.t{animation:t 3s ease-in infinite}.t1{animation-delay:-1s}.t2{animation-delay:-2s}")
    out["nama"] = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="320" viewBox="0 0 1000 320">{css}'
        '<clipPath id="c"><rect width="1000" height="320" rx="28"/></clipPath><g clip-path="url(#c)"><rect width="1000" height="320" fill="#d3ee5a"/>'
        '<path d="M0 238q125-34 250 0t250 0 250 0 250 0v82H0z" fill="#b4dc35"/>'
        f'<g transform="translate(838 150)">{slice_(218, chr(32) + "class=" + chr(34) + "s" + chr(34))}</g>{drops}{small}'
        '<text x="48" y="172" font-family="ui-rounded,\'Arial Rounded MT Bold\',\'Segoe UI\',Roboto,Arial,sans-serif" font-size="128" font-weight="900" textLength="530" lengthAdjust="spacingAndGlyphs" fill="#12382a">ekslimau</text>'
        "</g></svg>\n")

    tools = ["TypeScript", "Rust", "C", "Python", "React", "Next.js"]
    parts = []
    for k, t in enumerate(tools):
        a, b, m = (math.radians(k * 60 + d - 90) for d in (3, 57, 30))
        p = lambda ang, d: f"{math.cos(ang) * d:.1f} {math.sin(ang) * d:.1f}"
        x, y = math.cos(m) * 130, math.sin(m) * 130
        parts.append(f'<path d="M{p(m, 16)}L{p(a, 178)}A178 178 0 0 1 {p(b, 178)}Z" fill="{"#a5d72b" if k % 2 else "#c3e64d"}" stroke-linejoin="round"/>'
                     f'<text x="{x:.0f}" y="{y + 7:.0f}" text-anchor="middle" font-family="Segoe UI,Roboto,Arial,sans-serif" font-size="19" font-weight="700" fill="#12382a">{t}</text>')
    out["isi"] = ('<svg xmlns="http://www.w3.org/2000/svg" width="440" height="440" viewBox="-220 -220 440 440">'
                  f'<circle r="214" fill="#2f8f3a"/><circle r="192" fill="#f6ffd6"/>{"".join(parts)}</svg>\n')
    for name, svg in out.items():
        (IMG / f"{name}.svg").write_text(svg, encoding="utf-8", newline="\n")


def pages():
    start = "_" * 9
    todo, seen = [after(start, i) for i in range(9)], set()
    while todo:
        b = todo.pop()
        if b in seen:
            continue
        seen.add(b)
        if not over(b):
            todo += [after(b, i) for i in range(9) if b[i] == "_"]
    for b in seen:
        title, text = {
            None: ("Giliranmu", "Kamu limau. Klik kotak kosong."),
            "l": ("Kamu menang!", "Kelemahan bot ketemu. Jangan bocorkan ke yang lain."),
            "x": ("Bot menang", "Tiga silang sebaris. Bot ini masih punya satu kelemahan."),
            "seri": ("Seri", "Papan penuh. Coba buka dari kotak lain."),
        }[over(b)]
        again = "Main lagi" if over(b) else "Mulai ulang"
        (MAIN / f"{b}.md").write_text(
            f'<h1 align="center">{title}</h1>\n\n<p align="center">{text}</p>\n\n{board(b, "", "../img")}\n'
            f'<p align="center"><a href="mulai.md"><b>{again}</b></a> · <a href="https://github.com/ekslimau">Kembali ke profil</a></p>\n', encoding="utf-8", newline="\n")
    (MAIN / "mulai.md").write_text(
        f'<h1 align="center">Kalahkan bot limau</h1>\n\n<p align="center">Kamu limau dan jalan duluan. Klik satu kotak.</p>\n\n{board(start, "", "../img")}\n'
        '<p align="center"><a href="https://github.com/ekslimau">Kembali ke profil</a></p>\n', encoding="utf-8", newline="\n")
    (ROOT / "README.md").write_text(
        '<h1><img src="img/nama.svg" width="1000" height="320" alt="ekslimau"></h1>\n\n'
        '<h2 align="center">Kalahkan bot limau</h2>\n\n'
        '<p align="center">Kamu limau dan jalan duluan. Klik satu kotak.<br>Bot ini hampir selalu benar, tapi punya <b>satu kelemahan</b>.</p>\n\n'
        f'{board(start, "main/", "img")}\n'
        '<details>\n<summary><b>Kasih petunjuk</b></summary>\n<br>\n\nPembuka di tengah dan di sudut dijawab bot dengan benar. Cari di tempat lain.\n\n</details>\n\n'
        '<details>\n<summary><b>Belah limaunya</b></summary>\n<br>\n\n'
        '<p align="center"><picture><img src="img/isi.svg" width="440" height="440" alt="Irisan limau berisi yang kupakai: TypeScript, Rust, C, Python, React, dan Next.js"></picture></p>\n\n</details>\n', encoding="utf-8", newline="\n")
    return seen


if __name__ == "__main__":
    shutil.rmtree(MAIN, ignore_errors=True)
    MAIN.mkdir()
    IMG.mkdir(exist_ok=True)
    images()
    seen = pages()

    def openings(i):
        """Hasil semua permainan yang dibuka di kotak i."""
        def walk(b):
            return [over(b)] if over(b) else [r for j in range(9) if b[j] == "_" for r in walk(after(b, j))]
        return walk(after("_" * 9, i))

    wins = [i for i in range(9) if "l" in openings(i)]
    assert wins == [WEAK], wins
    print(len(seen), "papan, menang hanya dari kotak", SEATS[WEAK], openings(WEAK).count("l"), "jalur")
