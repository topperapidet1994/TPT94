# svg_generators.py
import math
import random
from typing import List, Tuple

__all__ = [
    "draw_clock_svg",
    "draw_bar_graph_svg",
    "draw_geometry_cards_svg",
    "draw_base10_svg",
    "draw_ruler_svg",
    "draw_ten_frame_svg",
    "draw_fraction_svg",
    "draw_coin_svg",
    "draw_maze_svg",
    "draw_theme_mascot_svg",
    "generate_word_search",
    "draw_tally_svg",
]


def draw_clock_svg(hour: int, minute: int, size: int = 130, label: str = "") -> str:
    cx = cy = size / 2
    r = size * 0.43
    ticks, nums = [], []
    for i in range(60):
        ang = math.radians(i * 6 - 90)
        r_in = r * (0.82 if i % 5 == 0 else 0.91)
        ticks.append(
            f'<line x1="{cx+r_in*math.cos(ang):.1f}" y1="{cy+r_in*math.sin(ang):.1f}" '
            f'x2="{cx+r*math.cos(ang):.1f}" y2="{cy+r*math.sin(ang):.1f}" '
            f'stroke="#1f2937" stroke-width="{2.4 if i % 5 == 0 else 1}"/>'
        )
    for h in range(1, 13):
        ang = math.radians(h * 30 - 90)
        nums.append(
            f'<text x="{cx+r*0.67*math.cos(ang):.1f}" y="{cy+r*0.67*math.sin(ang)+4:.1f}" '
            f'text-anchor="middle" font-size="{size*0.11:.0f}" font-weight="700">{h}</text>'
        )
    h_ang = math.radians(((hour % 12) + minute / 60.0) * 30 - 90)
    m_ang = math.radians(minute * 6 - 90)
    lbl = f'<div style="text-align:center;font-size:12px;font-weight:700;">{label}</div>' if label else ""
    return (
        f'<div style="display:inline-flex;flex-direction:column;align-items:center;margin:6px;">'
        f'<svg width="{size}" height="{size}" viewBox="0 0 {size} {size}">'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fffdf7" stroke="#1f2937" stroke-width="3"/>'
        f'{"".join(ticks)}{"".join(nums)}'
        f'<line x1="{cx}" y1="{cy}" x2="{cx+r*0.46*math.cos(h_ang):.1f}" y2="{cy+r*0.46*math.sin(h_ang):.1f}" '
        f'stroke="#0f172a" stroke-width="4.5" stroke-linecap="round"/>'
        f'<line x1="{cx}" y1="{cy}" x2="{cx+r*0.72*math.cos(m_ang):.1f}" y2="{cy+r*0.72*math.sin(m_ang):.1f}" '
        f'stroke="#2563eb" stroke-width="3" stroke-linecap="round"/>'
        f'<circle cx="{cx}" cy="{cy}" r="4.5" fill="#ef4444"/>'
        f"</svg>{lbl}</div>"
    )


def draw_bar_graph_svg(labels: List[str], values: List[int], max_val: int = 10, accent: str = "#3b82f6") -> str:
    w, h, pad_l, pad_b, pad_t = 520, 210, 48, 36, 18
    pw, ph = w - pad_l - 20, h - pad_b - pad_t
    step = pw / max(len(labels), 1)
    bars, grid = [], []
    for i, (lbl, val) in enumerate(zip(labels, values)):
        bh = (val / max(max_val, 1)) * ph
        x, y, bw = pad_l + i * step + step * 0.2, pad_t + ph - bh, step * 0.6
        bars.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="4" '
            f'fill="{accent}" fill-opacity="0.25" stroke="#1f2937" stroke-width="2"/>'
        )
        bars.append(f'<text x="{x+bw/2:.1f}" y="{h-12}" text-anchor="middle" font-size="12" font-weight="700">{lbl}</text>')
    for g in range(0, max_val + 1, max(1, max_val // 5)):
        gy = pad_t + ph - (g / max(max_val, 1)) * ph
        grid.append(f'<line x1="{pad_l}" y1="{gy:.1f}" x2="{w-15}" y2="{gy:.1f}" stroke="#cbd5e1" stroke-dasharray="4,3"/>')
        grid.append(f'<text x="{pad_l-8}" y="{gy+4:.1f}" text-anchor="end" font-size="11">{g}</text>')
    return (
        f'<svg width="100%" viewBox="0 0 {w} {h}" style="max-width:560px;background:#fff;border:2px solid #1f2937;border-radius:10px;">'
        f'{"".join(grid)}{"".join(bars)}'
        f'<line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{pad_t+ph}" stroke="#1f2937" stroke-width="2.5"/>'
        f'<line x1="{pad_l}" y1="{pad_t+ph}" x2="{w-15}" y2="{pad_t+ph}" stroke="#1f2937" stroke-width="2.5"/></svg>'
    )


def draw_geometry_cards_svg() -> str:
    shapes = [
        ("Triangle", '<polygon points="60,20 105,95 15,95" fill="#fde68a" stroke="#1f2937" stroke-width="2.5"/>'),
        ("Square", '<rect x="25" y="25" width="70" height="70" fill="#bfdbfe" stroke="#1f2937" stroke-width="2.5"/>'),
        ("Pentagon", '<polygon points="60,18 102,48 86,96 34,96 18,48" fill="#bbf7d0" stroke="#1f2937" stroke-width="2.5"/>'),
        ("Hexagon", '<polygon points="60,18 98,40 98,80 60,102 22,80 22,40" fill="#fbcfe8" stroke="#1f2937" stroke-width="2.5"/>'),
    ]
    return '<div style="display:grid;grid-template-columns:repeat(2,1fr);gap:12px;">' + "".join(
        f'<div style="border:2px dashed #64748b;border-radius:12px;padding:10px;text-align:center;background:#fff;">'
        f'<svg width="120" height="115" viewBox="0 0 120 115">{p}</svg>'
        f'<div style="font-weight:700;">{n}</div>'
        f'<div style="font-size:12px;color:#475569;">Sides: ____ Vertices: ____</div></div>'
        for n, p in shapes
    ) + "</div>"


def draw_base10_svg(tens: int, ones: int) -> str:
    rods = [f'<rect x="{10+i*18}" y="12" width="12" height="84" rx="2" fill="#60a5fa" stroke="#1e3a8a" stroke-width="1.5"/>' for i in range(max(0, tens))]
    ox = 10 + max(0, tens) * 18 + 14
    cubes = [f'<rect x="{ox+(i%2)*16}" y="{12+(i//2)*16}" width="13" height="13" rx="2" fill="#fbbf24" stroke="#92400e" stroke-width="1.5"/>' for i in range(max(0, ones))]
    w = max(140, ox + 45)
    return f'<svg width="{w}" height="108" viewBox="0 0 {w} 108">{"".join(rods)}{"".join(cubes)}</svg>'


def draw_ruler_svg(inches: int = 6) -> str:
    w = inches * 55 + 30
    marks = []
    for i in range(inches * 4 + 1):
        x, h = 15 + i * (55 / 4), (28 if i % 4 == 0 else (18 if i % 2 == 0 else 11))
        marks.append(f'<line x1="{x:.1f}" y1="0" x2="{x:.1f}" y2="{h}" stroke="#111827" stroke-width="{2 if i % 4 == 0 else 1}"/>')
        if i % 4 == 0:
            marks.append(f'<text x="{x:.1f}" y="44" text-anchor="middle" font-size="12" font-weight="700">{i//4}</text>')
    return f'<svg width="100%" viewBox="0 0 {w} 54" style="max-width:520px;background:#fef3c7;border:2px solid #92400e;border-radius:6px;">{"".join(marks)}</svg>'


def draw_ten_frame_svg(count: int, accent: str = "#f59e0b") -> str:
    count = max(0, min(10, count))
    cells = []
    for i in range(10):
        r, c = divmod(i, 5)
        x, y = c * 38 + 4, r * 38 + 4
        dot = f'<circle cx="{x+17}" cy="{y+17}" r="12" fill="{accent}" stroke="#1f2937" stroke-width="1.5"/>' if i < count else ""
        cells.append(f'<rect x="{x}" y="{y}" width="36" height="36" rx="6" fill="#fff" stroke="#1f2937" stroke-width="2"/>{dot}')
    return f'<svg width="198" height="84" viewBox="0 0 198 84">{"".join(cells)}</svg>'


def draw_fraction_svg(num: int, den: int, style: str = "pie", fill: str = "#60a5fa") -> str:
    den = max(1, den)
    num = max(0, min(den, num))
    if style == "bar":
        w, h = 180, 38
        sw = w / den
        parts = [
            f'<rect x="{i*sw:.1f}" y="2" width="{sw:.1f}" height="{h-4}" '
            f'fill="{fill if i < num else "#ffffff"}" stroke="#1f2937" stroke-width="2"/>'
            for i in range(den)
        ]
        return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">{"".join(parts)}</svg>'

    cx = cy = 54
    r = 44
    parts = []
    for i in range(den):
        a1 = math.radians(i * (360 / den) - 90)
        a2 = math.radians((i + 1) * (360 / den) - 90)
        x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
        x2, y2 = cx + r * math.cos(a2), cy + r * math.sin(a2)
        large = 1 if (360 / den) > 180 else 0
        bg = fill if i < num else "#ffffff"
        d = f"M {cx} {cy} L {x1:.1f} {y1:.1f} A {r} {r} 0 {large} 1 {x2:.1f} {y2:.1f} Z"
        parts.append(f'<path d="{d}" fill="{bg}" stroke="#1f2937" stroke-width="2.2"/>')
    return f'<svg width="108" height="108" viewBox="0 0 108 108">{"".join(parts)}</svg>'


def draw_coin_svg(kind: str) -> str:
    specs = {
        "penny": ("1¢", "#d97706", 54),
        "nickel": ("5¢", "#94a3b8", 60),
        "dime": ("10¢", "#cbd5e1", 48),
        "quarter": ("25¢", "#e2e8f0", 66),
    }
    label, color, sz = specs.get(kind, ("1¢", "#d97706", 54))
    c = sz / 2
    return (
        f'<svg width="{sz}" height="{sz}" viewBox="0 0 {sz} {sz}" style="margin:4px;">'
        f'<circle cx="{c}" cy="{c}" r="{c-3}" fill="{color}" stroke="#1f2937" stroke-width="2.5"/>'
        f'<circle cx="{c}" cy="{c}" r="{c-9}" fill="none" stroke="#334155" stroke-width="1.2" stroke-dasharray="3,2"/>'
        f'<text x="{c}" y="{c+5}" text-anchor="middle" font-size="{sz*0.28:.0f}" font-weight="800" fill="#0f172a">{label}</text>'
        f"</svg>"
    )


def draw_maze_svg(rows: int = 9, cols: int = 11, seed: int = 1) -> str:
    rng = random.Random(seed)
    visited = [[False] * cols for _ in range(rows)]
    walls = [[[True, True, True, True] for _ in range(cols)] for _ in range(rows)]

    def dfs(r: int, c: int) -> None:
        visited[r][c] = True
        dirs = [(0, -1, 0, 2), (1, 0, 1, 3), (0, 1, 2, 0), (-1, 0, 3, 1)]
        rng.shuffle(dirs)
        for dr, dc, w_cur, w_nxt in dirs:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and not visited[nr][nc]:
                walls[r][c][w_cur] = False
                walls[nr][nc][w_nxt] = False
                dfs(nr, nc)

    dfs(0, 0)
    cell, pad = 42, 16
    w, h = cols * cell + pad * 2, rows * cell + pad * 2
    lines = []
    for r in range(rows):
        for c in range(cols):
            x, y = pad + c * cell, pad + r * cell
            n, e, s, wt = walls[r][c]
            if n and not (r == 0 and c == 0):
                lines.append(f'<line x1="{x}" y1="{y}" x2="{x+cell}" y2="{y}" stroke="#0f172a" stroke-width="3"/>')
            if e:
                lines.append(f'<line x1="{x+cell}" y1="{y}" x2="{x+cell}" y2="{y+cell}" stroke="#0f172a" stroke-width="3"/>')
            if s and not (r == rows - 1 and c == cols - 1):
                lines.append(f'<line x1="{x}" y1="{y+cell}" x2="{x+cell}" y2="{y+cell}" stroke="#0f172a" stroke-width="3"/>')
            if wt:
                lines.append(f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y+cell}" stroke="#0f172a" stroke-width="3"/>')

    start_x, start_y = pad + cell / 2, pad + cell / 2
    end_x, end_y = pad + (cols - 0.5) * cell, pad + (rows - 0.5) * cell
    return (
        f'<svg width="100%" viewBox="0 0 {w} {h}" style="max-width:560px;background:#fff;border-radius:12px;">'
        f'<rect x="{pad}" y="{pad}" width="{cell}" height="{cell}" fill="#dcfce7"/>'
        f'<rect x="{pad+(cols-1)*cell}" y="{pad+(rows-1)*cell}" width="{cell}" height="{cell}" fill="#fee2e2"/>'
        f'{"".join(lines)}'
        f'<text x="{start_x}" y="{start_y+5}" text-anchor="middle" font-size="12" font-weight="800" fill="#166534">START</text>'
        f'<text x="{end_x}" y="{end_y+5}" text-anchor="middle" font-size="12" font-weight="800" fill="#991b1b">GOAL</text>'
        f"</svg>"
    )


def draw_theme_mascot_svg(theme: str, size: int = 72) -> str:
    palette = {
        "cat": ("#fbbf24", "#f59e0b", "🐱"),
        "dino": ("#34d399", "#059669", "🦕"),
        "space": ("#818cf8", "#4f46e5", "🚀"),
        "ocean": ("#38bdf8", "#0284c7", "🐙"),
        "farm": ("#f87171", "#dc2626", "🐮"),
        "forest": ("#4ade80", "#16a34a", "🦊"),
        "candy": ("#f472b6", "#db2777", "🧁"),
    }
    bg, stroke, emoji = palette.get(theme, ("#93c5fd", "#2563eb", "⭐"))
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 80 80">'
        f'<circle cx="40" cy="40" r="35" fill="{bg}" stroke="{stroke}" stroke-width="3"/>'
        f'<text x="40" y="53" text-anchor="middle" font-size="36">{emoji}</text></svg>'
    )


def draw_tally_svg(count: int, stroke: str = "#1f2937") -> str:
    count = max(0, count)
    groups, rem = divmod(count, 5)
    parts = []
    x = 8
    for _ in range(groups):
        for i in range(4):
            parts.append(f'<line x1="{x+i*8}" y1="8" x2="{x+i*8}" y2="34" stroke="{stroke}" stroke-width="3" stroke-linecap="round"/>')
        parts.append(f'<line x1="{x-4}" y1="30" x2="{x+28}" y2="12" stroke="#ef4444" stroke-width="3" stroke-linecap="round"/>')
        x += 44
    for i in range(rem):
        parts.append(f'<line x1="{x+i*8}" y1="8" x2="{x+i*8}" y2="34" stroke="{stroke}" stroke-width="3" stroke-linecap="round"/>')
        x += 8
    w = max(48, x + 12)
    return f'<svg width="{w}" height="42" viewBox="0 0 {w} 42">{"".join(parts)}</svg>'


def generate_word_search(words: List[str], size: int = 9, seed: int = 1) -> Tuple[List[List[str]], List[str]]:
    rng = random.Random(seed)
    grid = [[""] * size for _ in range(size)]
    placed = []
    for w in words:
        w = "".join(ch for ch in w.upper() if ch.isalpha())[:size]
        if not w:
            continue
        for _ in range(80):
            dr, dc = rng.choice([(0, 1), (1, 0), (1, 1)])
            r, c = rng.randint(0, size - 1), rng.randint(0, size - 1)
            if 0 <= r + dr * (len(w) - 1) < size and 0 <= c + dc * (len(w) - 1) < size:
                if all(grid[r + dr * i][c + dc * i] in ("", w[i]) for i in range(len(w))):
                    for i in range(len(w)):
                        grid[r + dr * i][c + dc * i] = w[i]
                    placed.append(w)
                    break
    for r in range(size):
        for c in range(size):
            if not grid[r][c]:
                grid[r][c] = rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    return grid, placed
