# app.py
import io
import random
import time
import zipfile
from typing import Callable, Dict, List, Set, Tuple

import streamlit as st
import streamlit.components.v1 as components

from catalog_200 import CATALOG_200, GRADES, WorksheetSpec
import svg_generators as _svg

draw_clock_svg = getattr(
    _svg,
    "draw_clock_svg",
    lambda h, m, size=130, label="": f'<div style="font-size:28px;font-weight:700;">{h}:{m:02d}</div>',
)
draw_bar_graph_svg = getattr(
    _svg,
    "draw_bar_graph_svg",
    lambda labels, values, max_val=10, accent="#3b82f6": "<div>Bar Graph</div>",
)
draw_base10_svg = getattr(
    _svg,
    "draw_base10_svg",
    lambda tens, ones: f'<div style="font-size:24px;font-weight:700;">{tens}T + {ones}O</div>',
)
draw_ruler_svg = getattr(
    _svg,
    "draw_ruler_svg",
    lambda inches=6: f"<div>Ruler ({inches} in)</div>",
)
draw_ten_frame_svg = getattr(
    _svg,
    "draw_ten_frame_svg",
    lambda count, accent="#f59e0b": f'<div style="font-size:28px;font-weight:700;">{count}</div>',
)
draw_fraction_svg = getattr(
    _svg,
    "draw_fraction_svg",
    lambda num, den, style="pie", fill="#60a5fa": f'<div style="font-size:28px;font-weight:700;">{num}/{den}</div>',
)
draw_coin_svg = getattr(
    _svg,
    "draw_coin_svg",
    lambda kind: f'<span style="padding:6px 10px;border:2px solid #111;border-radius:999px;margin:2px;">{kind}</span>',
)
draw_maze_svg = getattr(
    _svg,
    "draw_maze_svg",
    lambda rows=9, cols=11, seed=1: "<div>Maze</div>",
)
draw_theme_mascot_svg = getattr(
    _svg,
    "draw_theme_mascot_svg",
    lambda theme, size=72: '<div style="font-size:40px;">🐾</div>',
)
generate_word_search = getattr(
    _svg,
    "generate_word_search",
    lambda words, size=9, seed=1: ([["A"] * size for _ in range(size)], words),
)

BORDERS = {
    "Polka Dots": "radial-gradient(#cbd5e1 1.6px, transparent 1.6px) 0 0 / 16px 16px",
    "Classic Double": "none",
    "Washi Pastel": "repeating-linear-gradient(45deg, #fce7f3 0, #fce7f3 8px, #e0f2fe 8px, #e0f2fe 16px)",
    "Clean Frame": "none",
}
FONTS = {
    "Fredoka": "'Fredoka', 'Comic Sans MS', sans-serif",
    "Patrick Hand": "'Patrick Hand', cursive",
    "Comic Neue": "'Comic Neue', 'Comic Sans MS', sans-serif",
    "Lexend": "'Lexend', sans-serif",
}
THEMES = {
    "cat": ("#d97706", "#fffbeb"),
    "dino": ("#059669", "#ecfdf5"),
    "space": ("#4f46e5", "#eef2ff"),
    "ocean": ("#0284c7", "#f0f9ff"),
    "farm": ("#dc2626", "#fef2f2"),
    "forest": ("#16a34a", "#f0fdf4"),
    "candy": ("#db2777", "#fdf2f8"),
}


def _topic_family(spec: WorksheetSpec) -> str:
    t = f"{spec.title} {spec.category} {spec.mode}".lower()
    if any(k in t for k in ("time", "clock", "elapsed")):
        return "clock"
    if any(k in t for k in ("fraction", "half", "halves", "quarter", "equivalent")):
        return "fraction"
    if any(k in t for k in ("coin", "money", "penny", "nickel", "dime", "bill")):
        return "coins"
    if any(k in t for k in ("graph", "tally", "chart", "survey", "pictograph", "weather", "feeling")):
        return "graph"
    if any(k in t for k in ("shape", "geometry", "polygon", "quadrilateral", "perimeter", "area", "symmetry", "big vs", "same or")):
        return "geometry"
    if any(k in t for k in ("base-10", "tens", "hundreds", "place value", "expanded", "array")):
        return "base10"
    if any(k in t for k in ("ruler", "inch", "measure", "longer", "heavier")):
        return "ruler"
    if any(k in t for k in ("maze", "dot-to-dot", "path")):
        return "maze"
    if any(k in t for k in ("word hunt", "word search", "blend", "vocabulary")):
        return "word_search"
    if any(k in t for k in ("trac", "phonics", "sight word", "cvc", "digraph", "magic e", "writing", "scissor")):
        return "tracing"
    if any(k in t for k in ("logic", "pattern", "cut & paste", "sort")):
        return "logic"
    if any(k in t for k in ("ten frame", "count", "bond", "missing number", "before, between")):
        return "ten_frame"
    return "math"


def _page_style_plan(total_pages: int) -> List[int]:
    base, rem = divmod(total_pages, 3)
    counts = [base + (1 if i < rem else 0) for i in range(3)]
    plan: List[int] = []
    for style_idx, cnt in enumerate(counts):
        plan.extend([style_idx] * cnt)
    return plan


def _scale_svg(svg_html: str, scale: float) -> str:
    pct = max(60, min(145, int(scale * 100)))
    return (
        f'<div class="svg-wrap" style="transform:scale({pct/100:.2f});transform-origin:center center;">'
        f"{svg_html}</div>"
    )


def _render_style_page(
    family: str,
    style_idx: int,
    spec: WorksheetSpec,
    rng: random.Random,
    used: Set[str],
    accent: str,
    img_scale: float,
) -> Tuple[str, str, str]:
    max_n = 10 if spec.grade in ("Pre-K", "K") else (20 if spec.grade == "G1" else 99)

    def unique_gen(sig_prefix: str, fn: Callable[[], Tuple[str, object]], count: int):
        got = []
        tries = 0
        while len(got) < count and tries < 800:
            sig, payload = fn()
            full_sig = f"{sig_prefix}:{sig}"
            if full_sig not in used:
                used.add(full_sig)
                got.append(payload)
            tries += 1
        if len(got) < count:
            prefix_tag = f"{sig_prefix}:"
            used.difference_update({k for k in used if k.startswith(prefix_tag)})
            while len(got) < count:
                _, payload = fn()
                got.append(payload)
        return got

    if family == "clock":
        if style_idx == 0:
            def gen_r():
                h, m = rng.randint(1, 12), rng.choice([0, 15, 30, 45])
                return f"{h}:{m:02d}", (h, m, f"{h}:{m:02d}")
            items = unique_gen("clk_read", gen_r, 6)
            cards = "".join(
                f'<div class="tpt-tile"><div class="num">{i+1}.</div>{_scale_svg(draw_clock_svg(h, m, 150, ""), img_scale)}'
                f'<div class="ans-box">____ : ____</div></div>'
                for i, (h, m, _) in enumerate(items)
            )
            return "Part A: Read Analog Clocks", f'<div class="grid-3">{cards}</div>', ", ".join(f"{i+1}:{s}" for i, (_, _, s) in enumerate(items))
        if style_idx == 1:
            def gen_d():
                h, m = rng.randint(1, 12), rng.choice([0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55])
                return f"{h}:{m:02d}", (h, m, f"{h}:{m:02d}")
            items = unique_gen("clk_draw", gen_d, 6)
            cards = "".join(
                f'<div class="tpt-tile"><div class="target-pill">Draw {s}</div>{_scale_svg(draw_clock_svg(12, 0, 145, ""), img_scale)}'
                f'<div class="hint">Hour=short • Min=long</div></div>'
                for h, m, s in items
            )
            return "Part B: Draw Clock Hands", f'<div class="grid-3">{cards}</div>', ", ".join(s for _, _, s in items)
        def gen_e():
            h, m, add = rng.randint(1, 12), rng.choice([0, 15, 30, 45]), rng.choice([15, 30, 45])
            return f"{h}:{m:02d}+{add}", (h, m, add)
        items = unique_gen("clk_elap", gen_e, 8)
        rows = "".join(
            f'<div class="line-row"><b>{i+1}.</b> Start <b>{h}:{m:02d}</b> + <b>{add} min</b> = <span class="blank">____ : ____</span></div>'
            for i, (h, m, add) in enumerate(items)
        )
        return "Part C: Elapsed Time Challenge", f'<div class="stack-lines">{rows}</div>', ", ".join(
            f"{i+1}:{(h + (m + add)//60 - 1)%12 + 1}:{(m + add)%60:02d}" for i, (h, m, add) in enumerate(items)
        )

    if family == "fraction":
        if style_idx == 0:
            def gen_p():
                d = rng.choice([2, 3, 4, 6, 8])
                n = rng.randint(1, d - 1)
                return f"{n}/{d}", (n, d)
            items = unique_gen("frac_pie", gen_p, 6)
            cards = "".join(
                f'<div class="tpt-tile"><div class="num">{i+1}.</div>{_scale_svg(draw_fraction_svg(n, d, "pie", accent), img_scale)}'
                f'<div class="ans-box">___ / ___</div></div>'
                for i, (n, d) in enumerate(items)
            )
            return "Part A: Circle Fractions", f'<div class="grid-3">{cards}</div>', ", ".join(f"{i+1}:{n}/{d}" for i, (n, d) in enumerate(items))
        if style_idx == 1:
            def gen_b():
                d = rng.choice([2, 4, 5, 6, 8, 10])
                n = rng.randint(1, d - 1)
                return f"{n}/{d}", (n, d)
            items = unique_gen("frac_bar", gen_b, 6)
            cards = "".join(
                f'<div class="tpt-tile"><div class="num">{i+1}.</div>{_scale_svg(draw_fraction_svg(n, d, "bar", accent), img_scale)}'
                f'<div class="ans-box">___ / ___</div></div>'
                for i, (n, d) in enumerate(items)
            )
            return "Part B: Bar Model Fractions", f'<div class="grid-3">{cards}</div>', ", ".join(f"{i+1}:{n}/{d}" for i, (n, d) in enumerate(items))
        def gen_c():
            a = rng.randint(1, 5)
            b = rng.randint(a + 1, 8)
            c = rng.randint(1, 5)
            d = rng.randint(c + 1, 8)
            return f"{a}/{b}:{c}/{d}", (a, b, c, d)
        pairs = unique_gen("frac_cmp", gen_c, 8)
        rows = "".join(
            f'<div class="line-row"><b>{i+1}.</b> <span class="frac">{a}/{b}</span> <span class="cmp-box">&lt;  &gt;  =</span> <span class="frac">{c}/{d}</span></div>'
            for i, (a, b, c, d) in enumerate(pairs)
        )
        return "Part C: Compare Fractions", f'<div class="stack-lines">{rows}</div>', ", ".join(
            f"{i+1}:{'=' if a*d==b*c else ('>' if a*d>b*c else '<')}" for i, (a, b, c, d) in enumerate(pairs)
        )

    if family == "coins":
        vals = {"penny": 1, "nickel": 5, "dime": 10, "quarter": 25}
        if style_idx == 0:
            def gen_cc():
                p = tuple(sorted(rng.choice(list(vals)) for _ in range(rng.randint(3, 5))))
                return ",".join(p), (list(p), sum(vals[x] for x in p))
            rows_data = unique_gen("coin_cnt", gen_cc, 5)
            html = "".join(
                f'<div class="coin-row"><b>{i+1}.</b><div class="coins">{"".join(_scale_svg(draw_coin_svg(k), img_scale) for k in p)}</div>'
                f'<div class="ans-box">____ ¢</div></div>'
                for i, (p, _) in enumerate(rows_data)
            )
            return "Part A: Count the Coins", f'<div class="stack-lines">{html}</div>', ", ".join(f"{i+1}:{t}¢" for i, (_, t) in enumerate(rows_data))
        if style_idx == 1:
            pool = [12, 18, 24, 31, 37, 42, 53, 64, 75, 86, 92, 15, 28, 36, 49, 61, 73, 84, 95]
            targets = unique_gen("coin_mk", lambda: (str(t := rng.choice(pool)), t), 6)
            cards = "".join(
                f'<div class="tpt-tile"><div class="target-pill">Make {t}¢</div>'
                f'<div class="hint">Q:___ &nbsp; D:___ &nbsp; N:___ &nbsp; P:___</div></div>'
                for t in targets
            )
            return "Part B: Build Exact Change", f'<div class="grid-2">{cards}</div>', ", ".join(f"{t}¢" for t in targets)
        def gen_mc():
            a, b = rng.randint(5, 95), rng.randint(5, 95)
            return f"{a}:{b}", (a, b)
        pairs = unique_gen("coin_cmp", gen_mc, 8)
        rows = "".join(
            f'<div class="line-row"><b>{i+1}.</b> {a}¢ <span class="cmp-box">&lt;  &gt;  =</span> {b}¢ &nbsp;|&nbsp; Diff: <span class="blank">___¢</span></div>'
            for i, (a, b) in enumerate(pairs)
        )
        return "Part C: Money Comparison & Change", f'<div class="stack-lines">{rows}</div>', ", ".join(f"{i+1}:{abs(a-b)}¢" for i, (a, b) in enumerate(pairs))

    if family == "graph":
        labels = ["Cat", "Dog", "Bird", "Fish", "Frog"]
        vals = rng.sample(range(1, 10), len(labels))
        if style_idx == 0:
            html = (
                f'<div class="card-full">{_scale_svg(draw_bar_graph_svg(labels, vals, 10, accent), img_scale)}'
                f'<div class="qa-box">1. Most popular: ____________ &nbsp;&nbsp; 2. Least popular: ____________<br>'
                f'3. Total votes: ____________ &nbsp;&nbsp; 4. Dog − Fish: ____________</div></div>'
            )
            return "Part A: Bar Graph Analysis", html, f"{dict(zip(labels, vals))}"
        if style_idx == 1:
            rows = "".join(
                f'<div class="line-row"><b>{lbl}</b> = <b>{v}</b> &nbsp;→&nbsp; Draw Tally: <span class="blank" style="width:240px;"></span></div>'
                for lbl, v in zip(labels, vals)
            )
            return "Part B: Tally Marks Studio", f'<div class="stack-lines">{rows}</div>', f"{dict(zip(labels, vals))}"
        html = (
            f'<div class="card-full"><div class="qa-box" style="font-size:1.15em;line-height:2.4;">'
            f'Survey Data: {", ".join(f"{l}={v}" for l, v in zip(labels, vals))}<br>'
            f'• Rank 1st to 3rd: 1.________  2.________  3.________<br>'
            f'• Create a new title for this chart: ________________________<br>'
            f'• True or False: Dog &gt; Cat + Bird?  [ T / F ]</div></div>'
        )
        return "Part C: Data Reasoning", html, f"Max={max(vals)}, Min={min(vals)}"

    if family == "base10":
        if style_idx == 0:
            def gen_bc():
                t, o = rng.randint(1, 6), rng.randint(1, 9)
                return f"{t}:{o}", (t, o)
            items = unique_gen("b10_cnt", gen_bc, 5)
            rows = "".join(
                f'<div class="coin-row"><b>{i+1}.</b><div class="coins">{_scale_svg(draw_base10_svg(t, o), img_scale)}</div>'
                f'<div class="ans-box">___ Tens ___ Ones = ____</div></div>'
                for i, (t, o) in enumerate(items)
            )
            return "Part A: Base-10 Blocks", f'<div class="stack-lines">{rows}</div>', ", ".join(f"{i+1}:{t*10+o}" for i, (t, o) in enumerate(items))
        if style_idx == 1:
            nums = unique_gen("b10_exp", lambda: (str(n := rng.randint(12, 99)), n), 8)
            rows = "".join(
                f'<div class="line-row"><b>{i+1}.</b> <b>{n}</b> = <span class="blank">___</span> + <span class="blank">___</span> &nbsp;|&nbsp; +10: <span class="blank">___</span></div>'
                for i, n in enumerate(nums)
            )
            return "Part B: Expanded Form & +10", f'<div class="stack-lines">{rows}</div>', ", ".join(f"{n}" for n in nums)
        def gen_bp():
            a, b = rng.randint(10, 99), rng.randint(10, 99)
            return f"{a}:{b}", (a, b)
        pairs = unique_gen("b10_cmp", gen_bp, 8)
        rows = "".join(
            f'<div class="line-row"><b>{i+1}.</b> <b>{a}</b> <span class="cmp-box">&lt;  &gt;  =</span> <b>{b}</b> &nbsp;|&nbsp; Round to 10: <span class="blank">___</span>, <span class="blank">___</span></div>'
            for i, (a, b) in enumerate(pairs)
        )
        return "Part C: Place Value Comparison", f'<div class="stack-lines">{rows}</div>', ", ".join(f"{a}vs{b}" for a, b in pairs)

    if family == "maze":
        if style_idx == 0:
            return "Part A: Classic Maze", f'<div class="center-box">{_scale_svg(draw_maze_svg(12, 13, rng.randint(1, 999999)), img_scale)}</div>', "Start→Goal"
        if style_idx == 1:
            return "Part B: Wide Challenge Maze", f'<div class="center-box">{_scale_svg(draw_maze_svg(14, 15, rng.randint(1, 999999)), img_scale)}</div>', "Start→Goal"
        seq = [rng.randint(1, 5) + k * rng.choice([2, 5, 10]) for k in range(10)]
        return "Part C: Number Trail Maze", f'<div class="card-full"><div class="qa-box">Follow rule to GOAL:<br>{" → ".join(str(x) for x in seq[:5])} → ___ → ___ → GOAL</div></div>', str(seq)

    if family == "word_search":
        pool = ["CAT", "PAWS", "TAIL", "STAR", "MOON", "FROG", "BIRD", "TREE", "BOOK", "JUMP", "FISH", "SUN", "LION", "BEAR"]
        words = rng.sample(pool, 7)
        grid, placed = generate_word_search(words, 10, rng.randint(1, 999999))
        tds = "".join("<tr>" + "".join(f"<td class='ws-cell'>{c}</td>" for c in r) + "</tr>" for r in grid)
        if style_idx == 0:
            return "Part A: Word Search Grid", f'<div class="center-box"><table class="ws-table">{tds}</table><div class="bank">Find: {"  •  ".join(placed)}</div></div>', ", ".join(placed)
        if style_idx == 1:
            rows = "".join(f'<div class="line-row"><b>{i+1}.</b> {w} &nbsp;→&nbsp; Sentence: <span class="blank" style="width:320px;"></span></div>' for i, w in enumerate(placed[:6]))
            return "Part B: Word Sentences", f'<div class="stack-lines">{rows}</div>', ", ".join(placed[:6])
        rows = "".join(f'<div class="line-row"><b>{i+1}.</b> {w} &nbsp;|&nbsp; Syllables: <span class="blank" style="width:60px;"></span> &nbsp;|&nbsp; Rhyme: <span class="blank" style="width:160px;"></span></div>' for i, w in enumerate(placed[:6]))
        return "Part C: Phonics & Rhymes", f'<div class="stack-lines">{rows}</div>', ", ".join(placed[:6])

    if family == "tracing":
        pool = ["CAT", "SUN", "MAP", "PIG", "HAT", "BUG", "DOG", "CUP", "FOX", "NET", "PEN", "JAM", "BED", "TOP"]
        words = rng.sample(pool, 6)
        if style_idx == 0:
            lines = "".join(f'<div class="trace-row">{w} &nbsp;&nbsp; {w} &nbsp;&nbsp; {w}</div>' for w in words)
            return "Part A: Dotted Tracing", f'<div class="stack-lines">{lines}</div>', ", ".join(words)
        if style_idx == 1:
            lines = "".join(f'<div class="line-row"><b>{i+1}.</b> <span class="trace-inline">{w}</span> &nbsp;|&nbsp; Copy: <span class="blank" style="width:220px;"></span></div>' for i, w in enumerate(words))
            return "Part B: Trace & Copy", f'<div class="stack-lines">{lines}</div>', ", ".join(words)
        lines = "".join(f'<div class="line-row"><b>{i+1}.</b> Beginning sound of <b>{w}</b> = <span class="blank" style="width:60px;"></span> &nbsp;|&nbsp; Draw: <span class="blank" style="width:160px;"></span></div>' for i, w in enumerate(words))
        return "Part C: Sound & Illustrate", f'<div class="stack-lines">{lines}</div>', ", ".join(w[0] for w in words)

    def gen_ab():
        a, b = rng.randint(1, max_n), rng.randint(1, max_n)
        return f"{a}+{b}", (a, b)

    if style_idx == 0:
        eqs = [x for x in unique_gen("m_dir", gen_ab, 12) if isinstance(x, tuple) and len(x) == 2]
        tiles = "".join(f'<div class="eq-tile"><b>{i+1}.</b> {a} + {b} = <span class="blank">____</span></div>' for i, (a, b) in enumerate(eqs))
        return "Part A: Direct Addition", f'<div class="grid-2">{tiles}</div>', ", ".join(f"{i+1}:{a+b}" for i, (a, b) in enumerate(eqs))
    if style_idx == 1:
        eqs = [x for x in unique_gen("m_mis", gen_ab, 10) if isinstance(x, tuple) and len(x) == 2]
        tiles = "".join(f'<div class="eq-tile"><b>{i+1}.</b> <span class="blank">___</span> + {b} = {a+b}</div>' for i, (a, b) in enumerate(eqs))
        return "Part B: Missing Addends", f'<div class="grid-2">{tiles}</div>', ", ".join(f"{i+1}:{a}" for i, (a, _) in enumerate(eqs))

    def gen_abcd():
        a, b, c, d = rng.randint(1, max_n), rng.randint(1, max_n), rng.randint(1, max_n), rng.randint(1, max_n)
        return f"{a}+{b}:{c}+{d}", (a, b, c, d)

    eqs = [x for x in unique_gen("m_cmp", gen_abcd, 8) if isinstance(x, tuple) and len(x) == 4]
    rows = "".join(
        f'<div class="line-row"><b>{i+1}.</b> {a}+{b} <span class="cmp-box">&lt;  &gt;  =</span> {c}+{d} &nbsp;|&nbsp; Sum Diff: <span class="blank">___</span></div>'
        for i, (a, b, c, d) in enumerate(eqs)
    )
    return "Part C: Compare & Sprint", f'<div class="stack-lines">{rows}</div>', ", ".join(f"{i+1}:{abs((a+b)-(c+d))}" for i, (a, b, c, d) in enumerate(eqs))


def _build_css(spec: WorksheetSpec, style: Dict, bw: bool) -> str:
    accent, soft = THEMES.get(spec.theme, ("#2563eb", "#eff6ff"))
    if bw:
        accent, soft, bg_pat, filt = "#111827", "#ffffff", "none", "filter:grayscale(100%) contrast(1.2);"
    else:
        bg_pat, filt = BORDERS.get(style["border"], "none"), ""

    bw_bw = int(style["border_width"])
    rad = int(style["border_radius"])
    f_size = float(style["font_size"])
    pad = int(style["padding"])
    font_css = FONTS[style["font"]]

    return f"""
      @page {{ size: letter portrait; margin: 0.2in; }}
      * {{ box-sizing: border-box; }}
      html, body {{ margin: 0; padding: 0; background: #cbd5e1; font-family: {font_css}; color: #0f172a; {filt} }}
      .sheet {{ width: 8.5in; height: 11in; margin: 0 auto 14px; background: #fff; padding: 0.2in; page-break-after: always; }}
      .frame {{ width: 100%; height: 100%; border: {bw_bw}px solid {accent}; border-radius: {rad}px; padding: {pad}px; background: {bg_pat}; display: flex; flex-direction: column; gap: 10px; }}
      .hdr {{ display: flex; justify-content: space-between; align-items: center; padding: 10px 14px; border-radius: 12px; border: 2px solid {accent}; background: {soft}; }}
      .badge {{ background: {accent}; color: #fff; font-size: 11px; padding: 2px 9px; border-radius: 999px; font-weight: 700; }}
      h1 {{ margin: 2px 0; font-size: {max(18, f_size + 5):.1f}px; }}
      .sub {{ font-size: {max(11, f_size - 3):.1f}px; color: #334155; }}
      .style-tag {{ font-size: 12px; font-weight: 700; color: {accent}; background: #fff; border: 1.5px solid {accent}; padding: 4px 10px; border-radius: 8px; }}
      .score {{ border: 2px dashed #334155; padding: 6px 12px; border-radius: 10px; background: #fff; font-weight: 700; font-size: 13px; }}
      .body-wrap {{ flex: 1; display: flex; flex-direction: column; font-size: {f_size:.1f}px; }}
      .grid-3 {{ flex: 1; display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }}
      .grid-2 {{ flex: 1; display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }}
      .tpt-tile {{ background: #fff; border: 2px solid #cbd5e1; border-radius: 12px; padding: 10px; display: flex; flex-direction: column; align-items: center; justify-content: space-between; }}
      .num {{ align-self: flex-start; font-weight: 700; font-size: 14px; color: #475569; }}
      .target-pill {{ background: #0f172a; color: #fff; padding: 3px 10px; border-radius: 999px; font-size: 13px; font-weight: 700; }}
      .ans-box {{ border: 2px solid #0f172a; border-radius: 8px; padding: 4px 12px; font-weight: 700; background: #f8fafc; }}
      .hint {{ font-size: 12px; color: #475569; }}
      .stack-lines {{ flex: 1; display: flex; flex-direction: column; justify-content: space-between; gap: 8px; }}
      .line-row {{ flex: 1; background: #fff; border: 1.5px solid #cbd5e1; border-radius: 10px; padding: 0 14px; display: flex; align-items: center; gap: 10px; }}
      .coin-row {{ flex: 1; background: #fff; border: 1.5px solid #cbd5e1; border-radius: 10px; padding: 6px 14px; display: flex; align-items: center; justify-content: space-between; gap: 8px; }}
      .coins {{ display: flex; align-items: center; flex-wrap: wrap; gap: 4px; }}
      .eq-tile {{ background: #fff; border: 1.5px solid #cbd5e1; border-radius: 10px; padding: 0 14px; display: flex; align-items: center; gap: 8px; }}
      .blank {{ display: inline-block; min-width: 84px; border-bottom: 2.5px solid #0f172a; height: 22px; }}
      .cmp-box {{ border: 1.5px dashed #475569; padding: 2px 8px; border-radius: 6px; font-size: 13px; background: #f8fafc; }}
      .frac {{ font-weight: 700; }}
      .card-full, .center-box {{ flex: 1; background: #fff; border: 2px solid #cbd5e1; border-radius: 12px; padding: 12px; display: flex; flex-direction: column; align-items: center; justify-content: space-around; }}
      .qa-box {{ width: 100%; background: #f8fafc; border: 1.5px solid #cbd5e1; border-radius: 10px; padding: 12px; line-height: 1.9; }}
      .trace-row {{ flex: 1; background: #fff; border-bottom: 3px dashed #64748b; font-size: 40px; letter-spacing: 14px; color: #64748b; font-family: 'Patrick Hand', cursive; display: flex; align-items: center; padding-left: 12px; }}
      .trace-inline {{ font-size: 28px; letter-spacing: 6px; color: #64748b; font-family: 'Patrick Hand', cursive; }}
      .ws-table {{ border-collapse: collapse; background: #fff; }}
      .ws-cell {{ border: 2px solid #0f172a; width: 38px; height: 38px; text-align: center; font-weight: 700; font-size: 18px; }}
      .bank {{ margin-top: 8px; font-weight: 700; font-size: 15px; }}
      .ftr {{ font-size: 12px; color: #334155; text-align: center; background: #fff; border-radius: 8px; padding: 4px; border: 1px solid #cbd5e1; }}
      .print-bar {{ position: sticky; top: 0; z-index: 99; background: #0f172a; color: #fff; padding: 10px 16px; display: flex; justify-content: space-between; align-items: center; }}
      .print-btn {{ background: #22c55e; color: #052e16; border: none; padding: 8px 16px; border-radius: 8px; font-weight: 700; cursor: pointer; font-size: 14px; }}
      @media print {{ .print-bar {{ display: none; }} body {{ background: #fff; }} .sheet {{ margin: 0; }} }}
    """


def generate_packet_bundle(spec: WorksheetSpec, pages: int, style: Dict, bw: bool, run_seed: int):
    pages = max(10, min(100, int(pages)))
    family = _topic_family(spec)
    accent = "#111827" if bw else THEMES.get(spec.theme, ("#2563eb", "#eff6ff"))[0]
    plan = _page_style_plan(pages)
    rng = random.Random(run_seed)
    used: Set[str] = set()

    sheets_html: List[str] = []
    key_entries: List[str] = []
    css = _build_css(spec, style, bw)
    mascot = "" if bw else draw_theme_mascot_svg(spec.theme, 58)

    for idx, style_idx in enumerate(plan, start=1):
        title_part, body_html, ans_txt = _render_style_page(family, style_idx, spec, rng, used, accent, style["img_scale"])
        key_entries.append(f"<b>P{idx} ({title_part}):</b> {ans_txt}")
        hdr = (
            f'<div class="hdr"><div style="display:flex;align-items:center;gap:12px;">{mascot}'
            f'<div><span class="badge">{spec.grade} • {spec.code}</span><h1>{spec.title}</h1>'
            f'<div class="sub">Name: ______________________ &nbsp; Date: ______________</div></div></div>'
            f'<div style="display:flex;flex-direction:column;align-items:flex-end;gap:4px;">'
            f'<span class="style-tag">{title_part}</span><div class="score">Score: ___ / ___</div></div></div>'
        )
        ftr = f'Happy Paws Learning • US Letter • Page {idx} of {pages}'
        sheet = f'<section class="sheet"><div class="frame">{hdr}<div class="body-wrap">{body_html}</div><div class="ftr">{ftr}</div></div></section>'
        sheets_html.append(sheet)

    for k_i in range(0, len(key_entries), 12):
        chunk = key_entries[k_i : k_i + 12]
        hdr = f'<div class="hdr"><div><span class="badge">ANSWER KEY</span><h1>{spec.title}</h1><div class="sub">{spec.code} • {spec.grade}</div></div></div>'
        body = '<div class="stack-lines" style="font-size:14px;">' + "".join(
            f'<div class="line-row" style="padding:6px 10px;">{line}</div>' for line in chunk
        ) + "</div>"
        sheets_html.append(f'<section class="sheet"><div class="frame">{hdr}<div class="body-wrap">{body}</div><div class="ftr">Answer Key • {spec.code}</div></div></section>')

    def wrap_doc(auto_print: bool) -> str:
        bar = (
            '<div class="print-bar">'
            f'<span>{spec.code} • {pages}p (Block Styles) • {"B&W" if bw else "Color"} • Seed #{run_seed}</span>'
            '<button class="print-btn" onclick="window.print()">🖨️ Save / Download PDF</button>'
            "</div>"
        )
        script = "<script>window.addEventListener('load',()=>setTimeout(()=>window.print(),350));</script>" if auto_print else ""
        return (
            f'<!doctype html><html><head><meta charset="utf-8">'
            f'<link href="https://fonts.googleapis.com/css2?family=Comic+Neue:wght@700&family=Fredoka:wght@500;700&family=Lexend:wght@500;700&family=Patrick+Hand&display=swap" rel="stylesheet">'
            f"<style>{css}</style></head><body>{bar}" + "".join(sheets_html) + f"{script}</body></html>"
        )

    return sheets_html, wrap_doc(False), wrap_doc(True), css


st.set_page_config(page_title="Happy Paws TpT Studio Pro", layout="wide")
st.title("🐾 Happy Paws TpT Studio Pro (Block Styles • Live Template Review)")

c1, c2, c3, c4 = st.columns([1.2, 2.6, 1.0, 1.0])
grades = c1.multiselect("Grades", GRADES, default=GRADES)
items = [s for s in CATALOG_200 if s.grade in grades] or CATALOG_200
spec = c2.selectbox("Worksheet", items, format_func=lambda s: f"{s.code} | {s.grade} | {s.title}")
pages = int(c3.number_input("Pages (10–100)", min_value=10, max_value=100, value=30, step=1))
bw = c4.selectbox("Color Mode", ["Color", "Black & White"]) == "Black & White"

if "last_code" not in st.session_state or st.session_state.last_code != spec.code:
    st.session_state.last_code = spec.code
    st.session_state.run_seed = int(time.time_ns() % 1_000_000_000)

with st.expander("🎨 Master Template Controls (แก้ไขแล้วใช้กับทุกหน้าในแพ็ก)", expanded=True):
    t1, t2, t3, t4, t5, t6 = st.columns(6)
    font = t1.selectbox("Font", list(FONTS))
    border = t2.selectbox("Border", list(BORDERS))
    border_width = t3.slider("Frame Width", 2, 12, 5)
    border_radius = t4.slider("Corner Radius", 0, 32, 18)
    font_size = t5.slider("Font Size (px)", 14, 28, 18)
    img_scale = t6.slider("SVG/Img Scale", 0.7, 1.35, 1.0, step=0.05)

style_cfg = {
    "font": font,
    "border": border,
    "border_width": border_width,
    "border_radius": border_radius,
    "font_size": font_size,
    "padding": 14,
    "img_scale": img_scale,
}

r1, r2, r3, r4 = st.columns([1.2, 1.4, 1.4, 1.4])
if r1.button("🎲 สุ่มชุดโจทย์ใหม่", use_container_width=True):
    st.session_state.run_seed = int(time.time_ns() % 1_000_000_000)
run_seed = st.session_state.run_seed

sheets_html, html_doc, pdf_doc, css_txt = generate_packet_bundle(spec, pages, style_cfg, bw, run_seed)
total_sheets = len(sheets_html)
preview_idx = r2.number_input("Review Page #", min_value=1, max_value=total_sheets, value=1, step=1) - 1

r3.download_button("📄 Download PDF (Auto-Print)", pdf_doc.encode("utf-8"), f"{spec.code}_{pages}p_{'BW' if bw else 'Color'}_PDF.html", "text/html", use_container_width=True)
r4.download_button("🌐 Download HTML", html_doc.encode("utf-8"), f"{spec.code}_{pages}p.html", "text/html", use_container_width=True)

if st.button("📦 Build ZIP (Filtered Catalog)"):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for s in items:
            _, h_doc, _, _ = generate_packet_bundle(s, pages, style_cfg, bw, run_seed)
            zf.writestr(f"{s.grade}/{s.code}_{pages}p.html", h_doc.encode("utf-8"))
    st.download_button("⬇️ Download ZIP", buf.getvalue(), f"tpt_{pages}p_master.zip")

plan = _page_style_plan(pages)
block_info = f"Block {plan[preview_idx] + 1}/3" if preview_idx < pages else "Answer Key"
st.caption(f"Reviewing Sheet {preview_idx + 1}/{total_sheets} • {block_info} • Seed #{run_seed}")

single_preview = (
    f'<!doctype html><html><head><meta charset="utf-8">'
    f'<link href="https://fonts.googleapis.com/css2?family=Comic+Neue:wght@700&family=Fredoka:wght@500;700&family=Lexend:wght@500;700&family=Patrick+Hand&display=swap" rel="stylesheet">'
    f"<style>{css_txt}</style></head><body>{sheets_html[preview_idx]}</body></html>"
)
components.html(single_preview, height=1120, scrolling=False)
