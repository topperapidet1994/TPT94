# catalog_200.py
from dataclasses import dataclass
from typing import List

@dataclass(frozen=True)
class WorksheetSpec:
    code: str
    grade: str          # Pre-K, K, G1, G2, G3
    category: str
    title: str
    mode: str           # clock, bar_graph, pictograph, tally, geometry, ten_frame,
                        # base10, math_grid, tracing, logic_grid, fraction, maze,
                        # coins, ruler, symmetry, pattern, word_search, chart
    theme: str          # cat, dino, space, ocean, farm, forest, candy

GRADES = ["Pre-K", "K", "G1", "G2", "G3"]
THEMES = ["cat", "dino", "space", "ocean", "farm", "forest", "candy"]

BASE_TEMPLATES = {
    "Pre-K": [
        ("Tracing", "Capital Letter Tracing", "tracing"),
        ("Tracing", "Lowercase Letter Tracing", "tracing"),
        ("Tracing", "Pre-Writing Curves & Waves", "tracing"),
        ("Tracing", "Zig-Zag & Castle Path Tracing", "tracing"),
        ("Number Sense", "Count & Color Objects (1-5)", "ten_frame"),
        ("Number Sense", "Count & Circle (1-10)", "ten_frame"),
        ("Geometry", "Match Basic Shapes", "geometry"),
        ("Geometry", "Shape Hunt & Color", "geometry"),
        ("Patterns", "AB Pattern Cut & Paste", "pattern"),
        ("Visual", "Big vs. Small Comparison", "geometry"),
        ("Visual", "Same or Different Objects", "geometry"),
        ("Visual", "Simple Line Maze", "maze"),
        ("Art", "Directed Drawing: Cute Cat", "geometry"),
        ("Art", "Symmetry Mirror Half", "symmetry"),
        ("Phonics", "Beginning Sound Picture Match", "tracing"),
        ("SEL", "Feelings & Emotions Chart", "chart"),
        ("Seasons", "Weather Graph Tally", "tally"),
        ("Math", "Dot-to-Dot 1-10", "maze"),
        ("Sorting", "Color Sorting Mat", "chart"),
        ("Fine Motor", "Scissor Skills Path", "tracing"),
    ],
    "K": [
        ("Phonics", "CVC Short A Word Family", "tracing"),
        ("Phonics", "CVC Short E/I/O/U Sort", "chart"),
        ("Sight Words", "Dolch Sight Word Rainbow Trace", "tracing"),
        ("Number Sense", "Ten Frame Addition to 10", "ten_frame"),
        ("Number Sense", "Missing Numbers 1-20", "math_grid"),
        ("Number Sense", "Before, Between & After (1-20)", "math_grid"),
        ("Operations", "Picture Addition (Sums to 10)", "ten_frame"),
        ("Operations", "Take Away Subtraction (Within 10)", "ten_frame"),
        ("Geometry", "2D Shapes Attributes Table", "geometry"),
        ("Geometry", "3D Solid Shapes Match", "geometry"),
        ("Data", "Picture Graph: Favorite Pets", "pictograph"),
        ("Data", "Tally Marks Counting (1-20)", "tally"),
        ("Patterns", "ABB & ABC Pattern Builders", "pattern"),
        ("Measurement", "Longer vs. Shorter Ruler", "ruler"),
        ("Measurement", "Heavier vs. Lighter Balance", "chart"),
        ("Logic", "2x2 Picture Logic Grid", "logic_grid"),
        ("Logic", "Number Maze 1-20", "maze"),
        ("Math", "Decomposing Numbers Bonds", "math_grid"),
        ("Writing", "Sentence Tracing & Draw", "tracing"),
        ("Seasons", "Classroom Birthday Bar Graph", "bar_graph"),
    ],
    "G1": [
        ("Phonics", "Digraphs SH/CH/TH/WH Sort", "chart"),
        ("Phonics", "Beginning Blends Word Hunt", "word_search"),
        ("Phonics", "Magic E (CVCE) Read & Match", "tracing"),
        ("Operations", "Fact Families (Within 20)", "math_grid"),
        ("Operations", "Make 10 Strategy Frames", "ten_frame"),
        ("Operations", "Missing Addends to 20", "math_grid"),
        ("Place Value", "Base-10 Tens & Ones", "base10"),
        ("Place Value", "Expanded Form 2-Digit", "math_grid"),
        ("Time", "Telling Time: Hour & Half Hour", "clock"),
        ("Money", "Pennies, Nickels & Dimes", "coins"),
        ("Geometry", "Halves & Quarters Shapes", "fraction"),
        ("Geometry", "Composite Shapes Builder", "geometry"),
        ("Data", "Bar Graph: Fruit Survey", "bar_graph"),
        ("Data", "Tally & Compare Data", "tally"),
        ("Measurement", "Measure in Inches (Ruler)", "ruler"),
        ("Logic", "3x3 Mini Logic Grid", "logic_grid"),
        ("Word Study", "Synonyms & Antonyms Grid", "chart"),
        ("Grammar", "Nouns, Verbs & Adjectives", "chart"),
        ("Math", "10 More, 10 Less Grid", "math_grid"),
        ("Puzzles", "Skip Counting Maze by 2s/5s/10s", "maze"),
    ],
    "G2": [
        ("Operations", "2-Digit Addition No Regrouping", "math_grid"),
        ("Operations", "2-Digit Subtraction Regrouping", "math_grid"),
        ("Operations", "3-Digit Expanded Form", "base10"),
        ("Place Value", "Hundreds, Tens & Ones Blocks", "base10"),
        ("Place Value", "Compare 3-Digit (<, =, >)", "math_grid"),
        ("Time", "Telling Time to 5 Minutes", "clock"),
        ("Time", "Elapsed Time Clocks", "clock"),
        ("Money", "Count Coins & Bills Combo", "coins"),
        ("Fractions", "Equal Parts & Unit Fractions", "fraction"),
        ("Geometry", "Polygons: Sides & Vertices", "geometry"),
        ("Geometry", "Symmetry Lines on Shapes", "symmetry"),
        ("Data", "Scaled Bar Graph (Scale of 2)", "bar_graph"),
        ("Data", "Pictograph with Key=2", "pictograph"),
        ("Measurement", "Ruler Measurement to 1/2 Inch", "ruler"),
        ("Arrays", "Repeated Addition Arrays", "base10"),
        ("Logic", "3x3 Deductive Logic Grid", "logic_grid"),
        ("Vocabulary", "Compound Words Grid", "word_search"),
        ("Grammar", "Irregular Plural Nouns", "chart"),
        ("Math", "Mental Math 100s Chart", "math_grid"),
        ("Puzzles", "Skip Counting by 5s Maze", "maze"),
    ],
    "G3": [
        ("Operations", "Multiplication Facts (0-12)", "math_grid"),
        ("Operations", "Division Fact Families", "math_grid"),
        ("Operations", "Missing Factors & Quotients", "math_grid"),
        ("Fractions", "Fraction Models on Number Line", "fraction"),
        ("Fractions", "Equivalent Fractions Visuals", "fraction"),
        ("Fractions", "Comparing Fractions (<, >, =)", "fraction"),
        ("Time", "Telling Time to Nearest Minute", "clock"),
        ("Time", "Elapsed Time Word Clocks", "clock"),
        ("Geometry", "Area of Rectangles (Grid)", "base10"),
        ("Geometry", "Perimeter Polygons Challenge", "geometry"),
        ("Geometry", "Quadrilaterals Classification", "geometry"),
        ("Data", "Scaled Bar Graph (Scale of 5/10)", "bar_graph"),
        ("Data", "Pictograph Multi-Step", "pictograph"),
        ("Data", "Tally Frequency Table", "tally"),
        ("Measurement", "Quarter-Inch Ruler Lab", "ruler"),
        ("Logic", "4x4 Logic Grid Puzzle", "logic_grid"),
        ("Word Study", "Prefixes & Suffixes Matrix", "chart"),
        ("Word Study", "Academic Word Search", "word_search"),
        ("Math", "Rounding to Nearest 10 & 100", "math_grid"),
        ("Puzzles", "Factor Path Maze", "maze"),
    ],
}

def build_catalog(target_count: int = 210) -> List[WorksheetSpec]:
    items: List[WorksheetSpec] = []
    idx = 1
    # รอบที่ 1: 100 รูปแบบหลัก (20 ต่อชั้น)
    for g in GRADES:
        for cat, title, mode in BASE_TEMPLATES[g]:
            theme = THEMES[idx % len(THEMES)]
            items.append(WorksheetSpec(
                code=f"TPT-{idx:03d}",
                grade=g,
                category=cat,
                title=title,
                mode=mode,
                theme=theme,
            ))
            idx += 1

    # รอบที่ 2: ขยายให้เกิน 200+ ด้วย Variation (Timed Drill, Word Problems, Challenge, Cut & Paste, Homework)
    variants = [
        ("Sprint Drill", "math_grid"),
        ("Word Problems", "chart"),
        ("Cut & Paste Edition", "logic_grid"),
        ("Partner Game", "maze"),
        ("Exit Ticket", "clock"),
        ("Homework Packet", "bar_graph"),
    ]
    v_i = 0
    while len(items) < target_count:
        base = items[v_i % 100]
        v_name, v_mode = variants[(v_i // 100) % len(variants)]
        # สลับโหมดให้เข้ากับธีมบางส่วนเพื่อให้ได้ภาพหลากหลาย
        mode = base.mode if (v_i % 3 != 0) else v_mode
        theme = THEMES[(idx + v_i) % len(THEMES)]
        items.append(WorksheetSpec(
            code=f"TPT-{idx:03d}",
            grade=base.grade,
            category=base.category,
            title=f"{base.title} — {v_name}",
            mode=mode,
            theme=theme,
        ))
        idx += 1
        v_i += 1
    return items

CATALOG_200 = build_catalog(210)
