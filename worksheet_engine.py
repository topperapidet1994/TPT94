def _unique_items(gen_fn, count: int, rng: random.Random, max_tries: int = 200):
    items, seen = [], set()
    tries = 0
    while len(items) < count and tries < max_tries:
        key, val = gen_fn(rng)
        if key not in seen:
            seen.add(key)
            items.append(val)
        tries += 1
    return items


def _body_full(spec: WorksheetSpec, seed: int, bw: bool = False) -> Tuple[str, str]:
    rng = random.Random(seed)
    accent, _ = THEMES.get(spec.theme, ("#3b82f6", "#eff6ff"))
    if bw:
        accent = "#111827"

    if spec.mode == "geometry":
        return _geometry_full_html(seed, bw), "Triangle(3,3) • Square(4,4) • Pentagon(5,5) • Hexagon(6,6)"

    if spec.mode == "clock":
        def make_clock(r):
            h = r.randint(1, 12)
            m = 0 if spec.grade in ("Pre-K", "K") else (
                r.choice([0, 30]) if spec.grade == "G1" else (
                    r.choice([0, 15, 30, 45]) if spec.grade == "G2" else r.randint(0, 59)
                )
            )
            return (h, m), (h, m)

        picked = _unique_items(make_clock, 6, rng)
        clocks = [f'<div class="card-box">{draw_clock_svg(h, m, 195, "Time: ____ : ____")}</div>' for h, m in picked]
        ans = [f"#{i+1}:{h}:{m:02d}" for i, (h, m) in enumerate(picked)]
        return f'<div class="grid-3-full">{"".join(clocks)}</div>', " | ".join(ans)

    if spec.mode == "ten_frame":
        # 1-10 มี 10 ค่า เลือก 6 ค่าแบบไม่ซ้ำ 100%
        vals = rng.sample(range(1, 11), 6)
        boxes = "".join(
            f'<div class="card-box">{draw_ten_frame_svg(n, accent)}<div class="big-lbl">Count: ______</div></div>'
            for n in vals
        )
        return f'<div class="grid-2-full">{boxes}</div>', " | ".join(f"#{i+1}:{v}" for i, v in enumerate(vals))

    if spec.mode == "fraction":
        def make_frac(r):
            den = r.choice([2, 3, 4, 6, 8])
            num = r.randint(1, den - 1)
            return (num, den), (num, den)

        picked = _unique_items(make_frac, 6, rng)
        cards = [
            f'<div class="card-box">{draw_fraction_svg(num, den, "bar" if i%2==0 else "pie", accent)}<div class="big-lbl">___ / ___</div></div>'
            for i, (num, den) in enumerate(picked)
        ]
        ans = [f"#{i+1}:{num}/{den}" for i, (num, den) in enumerate(picked)]
        return f'<div class="grid-3-full">{"".join(cards)}</div>', " | ".join(ans)

    if spec.mode == "coins":
        vals = {"penny": 1, "nickel": 5, "dime": 10, "quarter": 25}
        def make_coins(r):
            p = tuple(sorted(r.choice(list(vals)) for _ in range(r.randint(3, 5))))
            total = sum(vals[k] for k in p)
            return total, (list(p), total)

        picked = _unique_items(make_coins, 4, rng)
        rows = [
            f'<div class="row-box"><div>{"".join(draw_coin_svg(k) for k in p)}</div><div class="big-lbl">Total: ______ ¢</div></div>'
            for p, _ in picked
        ]
        ans = [f"#{i+1}:{tot}¢" for i, (_, tot) in enumerate(picked)]
        return f'<div class="stack-full">{"".join(rows)}</div>', " | ".join(ans)

    if spec.mode == "maze":
        return (
            f'<div class="center-full">{draw_maze_svg(12, 13, seed)}'
            f'<div class="big-lbl" style="margin-top:14px;">Trace from START to GOAL!</div></div>',
            "Maze path varies",
        )

    if spec.mode == "word_search":
        pool = ["CAT", "PAWS", "TAIL", "PURR", "MEOW", "STAR", "BIRD", "TREE", "FISH", "FROG", "MOON", "SUN", "BOOK", "JUMP"]
        words = rng.sample(pool, 8)
        grid, placed = generate_word_search(words, 10, seed)
        tds = "".join("<tr>" + "".join(f"<td class='ws-cell'>{c}</td>" for c in r) + "</tr>" for r in grid)
        return (
            f'<div class="center-full"><table class="ws-table">{tds}</table>'
            f'<div class="big-lbl" style="margin-top:16px;">Word Bank: {"  •  ".join(placed)}</div></div>',
            ", ".join(placed),
        )

    if spec.mode in ("bar_graph", "pictograph", "tally"):
        labels = ["Cat", "Dog", "Bird", "Fish", "Frog"]
        vals = rng.sample(range(1, 10), len(labels))  # แท่งไม่เท่ากันเลย
        return (
            f'<div class="stack-full"><div class="card-box" style="flex:1.2;">{draw_bar_graph_svg(labels, vals, 10, accent)}</div>'
            f'<div class="card-box" style="flex:0.8;text-align:left;align-items:flex-start;font-size:21px;line-height:2.1;">'
            f'1. Most votes? _________________<br>2. Dog − Bird? _________________<br>3. Total? _________________</div></div>',
            f"{dict(zip(labels, vals))}",
        )

    if spec.mode == "base10":
        def make_b10(r):
            t, o = r.randint(1, 6), r.randint(0, 9)
            return t * 10 + o, (t, o)

        picked = _unique_items(make_b10, 4, rng)
        rows = [
            f'<div class="row-box">{draw_base10_svg(t, o)}<div class="big-lbl">___T + ___O = ______</div></div>'
            for t, o in picked
        ]
        ans = [f"#{i+1}:{t*10+o}" for i, (t, o) in enumerate(picked)]
        return f'<div class="stack-full">{"".join(rows)}</div>', " | ".join(ans)

    if spec.mode == "ruler":
        nums = sorted(rng.sample([1, 2, 2.5, 3, 3.5, 4, 4.5, 5], 2))
        return (
            f'<div class="stack-full"><div class="card-box">{draw_ruler_svg(6)}</div>'
            f'<div class="card-box" style="text-align:left;align-items:flex-start;font-size:21px;line-height:2.4;">'
            f'1. Draw a {nums[0]}-inch line: ___________________________<br>'
            f'2. Draw a {nums[1]}-inch line: ___________________________</div></div>',
            f"0-{nums[0]} in; 0-{nums[1]} in",
        )

    if spec.mode == "tracing":
        pool = ["CAT", "SUN", "MAP", "PIG", "HAT", "BUG", "DOG", "CUP", "PEN", "FOX", "HEN", "JAM", "NET", "ZIP"]
        words = rng.sample(pool, 8)
        lines = "".join(f'<div class="trace-line">{w} &nbsp;&nbsp; {w}</div>' for w in words)
        return f'<div class="stack-full">{lines}</div>', "Teacher check"

    # Math Grid (18 ข้อ ห้ามซ้ำในหน้าเดียวกันเด็ดขาด)
    def make_eq(r):
        a, b = r.randint(1, 20), r.randint(1, 20)
        return (a, b), (a, b)

    picked = _unique_items(make_eq, 18, rng, max_tries=500)
    probs = [f"<div class='q-box'><b>{i+1}.</b> {a} + {b} = ______</div>" for i, (a, b) in enumerate(picked)]
    ans = [f"{i+1}:{a+b}" for i, (a, b) in enumerate(picked)]
    return f'<div class="grid-3-full">{"".join(probs)}</div>', " | ".join(ans)


def render_single_sheet_html(
    spec: WorksheetSpec,
    page_num: int = 1,
    total_pages: int = 10,
    border_style: str = "Classic Double",
    font_name: str = "Fredoka",
    is_key: bool = False,
    bw: bool = False,
    key_chunks: List[str] = None,
    run_seed: int = 0,
) -> str:
    mascot = "" if bw else draw_theme_mascot_svg(spec.theme, 66)
    if is_key:
        chunks = key_chunks or []
        header_html = '<div class="header"><div><span class="badge">ANSWER KEY</span><h1>' + spec.title + f'</h1><div class="sub">{spec.code} • {spec.grade}</div></div></div>'
        body_html = '<div class="stack-full">' + "".join(f'<div class="card-box" style="text-align:left;align-items:flex-start;font-size:16px;">{c}</div>' for c in chunks) + "</div>"
        footer_txt = f"Happy Paws Learning • Answer Key • {spec.code}"
    else:
        body, _ = _body_full(spec, (run_seed * 10007 + page_num * 31) & 0xFFFFFFFF, bw=bw)
        header_html = (
            f'<div class="header"><div style="display:flex;align-items:center;gap:12px;">{mascot}'
            f'<div><span class="badge">{spec.grade} • {spec.code}</span><h1>{spec.title}</h1>'
            f'<div class="sub">Name: ______________________ &nbsp; Date: ______________</div></div></div>'
            f'<div class="score">Score: ___ / ___</div></div>'
        )
        body_html = body
        footer_txt = f'Happy Paws Learning • US Letter (8.5" × 11") • Page {page_num} of {total_pages}'

    return f"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Comic+Neue:wght@700&family=Fredoka:wght@500;700&family=Lexend:wght@500;700&family=Patrick+Hand&display=swap" rel="stylesheet">
<style>{_css(spec, border_style, font_name, bw)}</style></head><body>
  <section class="sheet"><div class="frame">{header_html}{body_html}<div class="footer">{footer_txt}</div></div></section>
</body></html>"""


def render_packet_html(
    spec: WorksheetSpec,
    pages: int = 10,
    border_style: str = "Classic Double",
    font_name: str = "Fredoka",
    include_key: bool = True,
    bw: bool = False,
    auto_print: bool = False,
    run_seed: int = 0,
) -> str:
    pages = max(10, min(100, int(pages)))
    sheets, all_keys = [], []
    for p in range(1, pages + 1):
        _, ans = _body_full(spec, (run_seed * 10007 + p * 31) & 0xFFFFFFFF, bw=bw)
        all_keys.append(f"<b>P{p}:</b> {ans}")
        sheets.append(
            render_single_sheet_html(spec, p, pages, border_style, font_name, False, bw=bw, run_seed=run_seed)
            .split("<body>", 1)[1].rsplit("</body>", 1)[0]
        )

    if include_key:
        per_key_page = 12
        for k_idx in range(0, len(all_keys), per_key_page):
            chunk = all_keys[k_idx:k_idx + per_key_page]
            key_sheet = render_single_sheet_html(spec, 1, pages, border_style, font_name, True, bw=bw, key_chunks=chunk, run_seed=run_seed)
            sheets.append(key_sheet.split("<body>", 1)[1].rsplit("</body>", 1)[0])

    print_script = "<script>window.addEventListener('load',()=>setTimeout(()=>window.print(),350));</script>" if auto_print else ""
    bar = (
        '<div class="print-bar">'
        f'<span>{spec.code} • {pages} Pages • {"B&W" if bw else "Color"} • Seed #{run_seed}</span>'
        '<button class="print-btn" onclick="window.print()">🖨️ Save / Download PDF</button>'
        '</div>'
    )
    return (
        f'<!doctype html><html><head><meta charset="utf-8">'
        f'<link href="https://fonts.googleapis.com/css2?family=Comic+Neue:wght@700&family=Fredoka:wght@500;700&family=Lexend:wght@500;700&family=Patrick+Hand&display=swap" rel="stylesheet">'
        f'<style>{_css(spec, border_style, font_name, bw)}</style></head><body>{bar}'
        + "".join(sheets)
        + f"{print_script}</body></html>"
    )
