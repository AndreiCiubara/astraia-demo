"""Render the animated README figure, docs/assets/hero-{light,dark}.svg, from the wizard schema.

    python scripts/render_hero.py

Every row, pill, curve and number comes from the code: fields and their ESRS mapping from
`astraia.disclosures`, the key metrics from `astraia.report` run on the demo company. Change
the schema and the figure follows. Animation is CSS keyframes plus SMIL <animateMotion>,
both of which GitHub plays inside <img>; reduced-motion users see the final frame.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from astraia.cli import DEMO
from astraia.disclosures import STEPS, Disclosure, Field, Pillar, Step, disclosures
from astraia.report import format_number, ghg_metrics

W = 1040
OUT = Path(__file__).resolve().parents[1] / "docs" / "assets"


@dataclass(frozen=True)
class Theme:
    surface: str
    border: str
    ink: str
    ink2: str
    hairline: str
    skeleton: str
    pillars: dict[Pillar, str]


THEMES = {
    "light": Theme(
        surface="#ffffff",
        border="#d1d9e0",
        ink="#1f2328",
        ink2="#59636e",
        hairline="#d1d9e0",
        skeleton="#e6eaef",
        pillars={
            Pillar.GENERAL: "#8c959f",
            Pillar.ENVIRONMENT: "#00b894",
            Pillar.SOCIAL: "#f47230",
            Pillar.GOVERNANCE: "#6a4ce2",
        },
    ),
    "dark": Theme(
        surface="#0d1117",
        border="#3d444d",
        ink="#f0f6fc",
        ink2="#9198a1",
        hairline="#3d444d",
        skeleton="#262c36",
        pillars={
            Pillar.GENERAL: "#8b949e",
            Pillar.ENVIRONMENT: "#00a888",
            Pillar.SOCIAL: "#e76624",
            Pillar.GOVERNANCE: "#9887ef",
        },
    ),
}

SECTION_OF = {
    Pillar.GENERAL: "general",
    Pillar.ENVIRONMENT: "environment",
    Pillar.SOCIAL: "social",
    Pillar.GOVERNANCE: "governance",
}


def f1(v: float) -> str:
    return f"{v:.1f}".rstrip("0").rstrip(".")


def s(t: float) -> str:
    return f"{t:.2f}s"


def esc(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# --- Layout ------------------------------------------------------------------------------------

TOP = 76
STEP_H = 24
ROW_H = 17.5
X0 = 28
ANCHOR_X = 268

step_rows: list[tuple[Step, float]] = []
field_rows: list[tuple[Field, float]] = []
y = TOP
for step in STEPS:
    step_rows.append((step, y))
    y += STEP_H
    for f in step.fields:
        field_rows.append((f, y))
        y += ROW_H
    y += 4
H = int(y + 40)
field_y = {f.key: fy for f, fy in field_rows}

# Middle column: disclosure pills grouped by standard.
DRS = disclosures()
PILL_X, PILL_W, PILL_H = 470, 78, 20
groups: list[tuple[str, list[Disclosure]]] = []
for d in DRS:
    if not groups or groups[-1][0] != d.standard:
        groups.append((d.standard, []))
    groups[-1][1].append(d)
middle_height = sum(18 + len(ds) * (PILL_H + 6) for _, ds in groups)
pill_y: dict[str, float] = {}
group_label_y: list[tuple[str, float]] = []
cursor = TOP + (y - TOP - middle_height) / 2 - 8
for standard, ds in groups:
    group_label_y.append((standard, cursor + 10))
    cursor += 18
    for d in ds:
        pill_y[d.code] = cursor + PILL_H / 2
        cursor += PILL_H + 6

# Right column: the generated report.
DOC_X, DOC_W = 744, 268
DOC_Y = 40
SECTIONS = [
    ("letter", "Lettera del CEO", 2),
    ("general", "1 · Informazioni generali · ESRS 2", 4),
    ("environment", "2 · Ambiente · E1, E5", 4),
    ("social", "3 · Sociale · S1, S2, S3", 4),
    ("governance", "4 · Governance · G1", 2),
]
section_y: dict[str, float] = {}
sy = DOC_Y + 128
for key, _title, lines in SECTIONS:
    section_y[key] = sy
    sy += 26 + lines * 11 + 10
INDEX_Y = sy + 8

# --- Timeline ----------------------------------------------------------------------------------

STEP_START = 0.5
STEP_GAP = 1.35
FIELD_GAP = 0.09
step_time = {step.number: STEP_START + STEP_GAP * i for i, step in enumerate(STEPS)}
field_time: dict[str, float] = {}
for step in STEPS:
    for i, f in enumerate(step.fields):
        field_time[f.key] = step_time[step.number] + 0.25 + FIELD_GAP * i
DONE = step_time[STEPS[-1].number] + 1.6

first_hit: dict[str, float] = {}
for step in STEPS:
    for f in step.fields:
        if f.disclosure:
            t = field_time[f.key] + 0.55
            first_hit[f.disclosure.code] = min(first_hit.get(f.disclosure.code, 99.0), t)
section_time: dict[str, float] = {}
for code, t in first_hit.items():
    d = next(d for d in DRS if d.code == code)
    key = SECTION_OF[d.pillar]
    section_time[key] = min(section_time.get(key, 99.0), t + 0.5)
section_time["letter"] = field_time["lettera_ceo"] + 0.9


def demo_metrics() -> tuple[str, str, str]:
    from astraia.validation import clean

    data = {}
    for step in STEPS:
        result = clean(step, DEMO[step.data_key])
        data[step.data_key] = {k: v for k, v in result.values.items() if k != "company_name"}
    m = ghg_metrics(data)
    return format_number(m.total), format_number(m.intensity_per_meur), format_number(m.per_employee)


TOTAL, INTENSITY, PER_EMPLOYEE = demo_metrics()

# --- Paths -------------------------------------------------------------------------------------


def curve(x1: float, y1: float, x2: float, y2: float) -> str:
    mx = (x1 + x2) / 2
    return f"C{f1(mx)} {f1(y1)} {f1(mx)} {f1(y2)} {f1(x2)} {f1(y2)}"


def field_path(f: Field) -> str:
    fy = field_y[f.key]
    if f.disclosure is None:
        target = DOC_Y + 52 if f.key == "company_name" else section_y["letter"] + 4
        return f"M{ANCHOR_X} {f1(fy)} {curve(ANCHOR_X, fy, DOC_X, target)}"
    py = pill_y[f.disclosure.code]
    return f"M{ANCHOR_X} {f1(fy)} {curve(ANCHOR_X, fy, PILL_X, py)}"


def flow_path(f: Field) -> str:
    """Field → pill → report section, as one path for the travelling dots."""
    if f.disclosure is None:
        return field_path(f)
    py = pill_y[f.disclosure.code]
    sy_ = section_y[SECTION_OF[f.disclosure.pillar]] + 4
    return f"{field_path(f)} L{PILL_X + PILL_W} {f1(py)} {curve(PILL_X + PILL_W, py, DOC_X, sy_)}"


# --- SVG ---------------------------------------------------------------------------------------


def render(theme: Theme) -> str:
    out: list[str] = []
    color = theme.pillars
    n_fields = sum(len(st.fields) for st in STEPS)
    out.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
        f'aria-labelledby="title desc">'
        f'<title id="title">Astraia: {n_fields} answers flow into {len(DRS)} ESRS disclosure requirements and one report</title>'
        f'<desc id="desc">The five wizard steps fill in one after another. Each answer travels to the ESRS '
        f"disclosure requirement it supports, then into its section of the generated report, which ends with "
        f"key GHG metrics and an ESRS content index.</desc>"
    )
    out.append(f"""<style>
svg{{font-family:system-ui,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif}}
.mono{{font-family:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,monospace}}
.fx{{transform-box:fill-box;transform-origin:center}}
.lx{{transform-box:fill-box;transform-origin:left center}}
.on{{animation:on .45s ease both}}
.pop{{animation:pop .45s cubic-bezier(.2,.9,.3,1.3) both}}
.draw{{stroke-dasharray:1 1;animation:draw .6s ease-out both}}
.grow{{animation:grow .7s cubic-bezier(.2,.8,.2,1) both}}
.pill rect{{animation:lit .5s ease both}}
.bar{{animation:grow .5s ease both}}
@keyframes on{{from{{opacity:.22}}}}
@keyframes pop{{from{{opacity:0;transform:scale(0)}}}}
@keyframes draw{{from{{stroke-dashoffset:1}}}}
@keyframes grow{{from{{transform:scaleX(0)}}}}
@keyframes lit{{from{{fill-opacity:0;stroke:{theme.hairline}}}}}
@keyframes fade{{from{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.flow{{display:none}}}}
</style>""")
    out.append(
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="12" fill="{theme.surface}" stroke="{theme.border}"/>'
    )

    # Column headers.
    out.append(
        f'<g class="mono" font-size="12" fill="{theme.ink2}">'
        f'<text x="{X0}" y="36">wizard · {len(STEPS)} steps · {n_fields} fields</text>'
        f'<text x="{PILL_X}" y="36">ESRS disclosure requirements</text>'
        f'<text x="{DOC_X}" y="30">report.html · report.json</text></g>'
    )
    # Wizard progress bar: five segments, one per step.
    seg_w = (ANCHOR_X - X0 - 4 * 4) / len(STEPS)
    for i, step in enumerate(STEPS):
        x = X0 + i * (seg_w + 4)
        out.append(
            f'<rect x="{f1(x)}" y="46" width="{f1(seg_w)}" height="4" rx="2" fill="{theme.skeleton}"/>'
            f'<rect class="bar lx" x="{f1(x)}" y="46" width="{f1(seg_w)}" height="4" rx="2" fill="{theme.ink}" '
            f'style="animation-delay:{s(step_time[step.number] + STEP_GAP - 0.3)}"/>'
        )

    # Curves, drawn under everything else.
    out.append('<g fill="none" stroke-linecap="round">')
    for step in STEPS:
        for f in step.fields:
            t = field_time[f.key] + 0.1
            if f.disclosure is None:
                out.append(
                    f'<path d="{field_path(f)}" stroke="{theme.ink2}" stroke-opacity=".6" stroke-width="1.1" '
                    f'stroke-dasharray="3 3" style="animation:fade .8s ease {s(t)} both"/>'
                )
                continue
            c = color[f.disclosure.pillar]
            out.append(
                f'<path class="draw" d="{field_path(f)}" pathLength="1" stroke="{c}" stroke-opacity=".5" '
                f'stroke-width="1.3" style="animation-delay:{s(t)}"/>'
            )
    for d in DRS:
        py = pill_y[d.code]
        key = SECTION_OF[d.pillar]
        out.append(
            f'<path class="draw" d="M{PILL_X + PILL_W} {f1(py)} {curve(PILL_X + PILL_W, py, DOC_X, section_y[key] + 4)}" '
            f'pathLength="1" stroke="{color[d.pillar]}" stroke-opacity=".45" stroke-width="1.3" '
            f'style="animation-delay:{s(first_hit[d.code] + 0.15)}"/>'
        )
    out.append("</g>")

    # Left column: steps and fields.
    for step, ry in step_rows:
        out.append(
            f'<g class="on" style="animation-delay:{s(step_time[step.number])}">'
            f'<text x="{X0}" y="{f1(ry + 4)}" font-size="13" font-weight="600" fill="{theme.ink}">'
            f'<tspan class="mono" fill="{theme.ink2}">{step.number}</tspan>  {esc(step.title)}</text></g>'
        )
    for f, fy in field_rows:
        dot = theme.ink2 if f.disclosure is None else color[f.disclosure.pillar]
        t = field_time[f.key]
        out.append(
            f'<circle cx="{X0 + 6}" cy="{f1(fy - 4)}" r="3.6" fill="none" stroke="{theme.hairline}" stroke-width="1.2"/>'
            f'<circle class="pop fx" cx="{X0 + 6}" cy="{f1(fy - 4)}" r="3.6" fill="{dot}" style="animation-delay:{s(t)}"/>'
            f'<text class="on" x="{X0 + 18}" y="{f1(fy)}" font-size="12.5" fill="{theme.ink}" '
            f'style="animation-delay:{s(t)}">{esc(f.name)}</text>'
            f'<circle class="pop fx" cx="{ANCHOR_X}" cy="{f1(fy - 4)}" r="2.2" fill="{dot}" style="animation-delay:{s(t + 0.05)}"/>'
        )

    # Middle column: standards and disclosure pills.
    for standard, gy in group_label_y:
        out.append(
            f'<text class="mono" x="{PILL_X - 10}" y="{f1(gy)}" font-size="11" fill="{theme.ink2}" '
            f'text-anchor="end">{esc(standard)}</text>'
            f'<line x1="{PILL_X - 4}" y1="{f1(gy - 4)}" x2="{PILL_X + PILL_W}" y2="{f1(gy - 4)}" stroke="{theme.hairline}"/>'
        )
    for d in DRS:
        py = pill_y[d.code]
        c = color[d.pillar]
        t = first_hit[d.code]
        out.append(
            f'<g class="pill"><rect x="{PILL_X}" y="{f1(py - PILL_H / 2)}" width="{PILL_W}" height="{PILL_H}" rx="10" '
            f'fill="{c}" fill-opacity=".16" stroke="{c}" stroke-width="1.2" style="animation-delay:{s(t)}"/>'
            f'<text class="mono on" x="{PILL_X + PILL_W / 2}" y="{f1(py + 4)}" font-size="12" font-weight="600" '
            f'fill="{theme.ink}" text-anchor="middle" style="animation-delay:{s(t)}">{d.code}</text></g>'
        )

    # Legend under the pills.
    ly = max(pill_y.values()) + 46
    items = [
        (Pillar.GENERAL, "ESRS 2 general"),
        (Pillar.ENVIRONMENT, "environment"),
        (Pillar.SOCIAL, "social"),
        (Pillar.GOVERNANCE, "governance"),
    ]
    out.append(f'<g font-size="12" fill="{theme.ink2}">')
    for i, (p, label) in enumerate(items):
        lx = PILL_X - 40 + (i % 2) * 120
        yy = ly + (i // 2) * 20
        out.append(
            f'<circle cx="{lx}" cy="{f1(yy - 4)}" r="4" fill="{color[p]}"/><text x="{lx + 10}" y="{f1(yy)}">{label}</text>'
        )
    out.append(
        f'<line x1="{PILL_X - 44}" y1="{f1(ly + 36)}" x2="{PILL_X - 34}" y2="{f1(ly + 36)}" stroke="{theme.ink2}" '
        f'stroke-dasharray="2 2"/><text x="{PILL_X - 30}" y="{f1(ly + 40)}">no ESRS datapoint</text></g>'
    )

    # Right column: the report document.
    out.append(
        f'<rect x="{DOC_X}" y="{DOC_Y}" width="{DOC_W}" height="{f1(INDEX_Y + 46 - DOC_Y)}" rx="8" fill="none" '
        f'stroke="{theme.border}"/>'
    )
    out.append(
        f'<text x="{DOC_X + 16}" y="{DOC_Y + 28}" font-size="13" font-weight="600" fill="{theme.ink}">'
        f"Report di Sostenibilità 2025</text>"
        f'<text class="on" x="{DOC_X + 16}" y="{DOC_Y + 48}" font-size="12" fill="{theme.ink2}" '
        f'style="animation-delay:{s(field_time["company_name"] + 0.9)}">{esc(DEMO["profile"]["company_name"])}</text>'
    )
    tiles = [(TOTAL, "tCO₂e (1+2)"), (INTENSITY, "tCO₂e / M€"), (PER_EMPLOYEE, "tCO₂e / FTE")]
    tw = (DOC_W - 32 - 2 * 8) / 3
    for i, (value, unit) in enumerate(tiles):
        tx = DOC_X + 16 + i * (tw + 8)
        out.append(
            f'<g class="pop" style="animation-delay:{s(DONE + 0.15 * i)};transform-origin:{f1(tx + tw / 2)}px {DOC_Y + 84}px">'
            f'<rect x="{f1(tx)}" y="{DOC_Y + 62}" width="{f1(tw)}" height="44" rx="6" fill="{theme.skeleton}" fill-opacity=".6"/>'
            f'<text x="{f1(tx + 8)}" y="{DOC_Y + 82}" font-size="15" font-weight="700" fill="{theme.ink}">{value}</text>'
            f'<text x="{f1(tx + 8)}" y="{DOC_Y + 98}" font-size="9.5" fill="{theme.ink2}">{unit}</text></g>'
        )
    for key, title, lines in SECTIONS:
        sy_ = section_y[key]
        t = section_time[key]
        bar = theme.ink2 if key == "letter" else color[Pillar(key)]
        out.append(
            f'<rect x="{DOC_X}" y="{f1(sy_ - 6)}" width="3" height="{14 + lines * 11}" fill="{bar}"/>'
            f'<text class="on" x="{DOC_X + 16}" y="{f1(sy_ + 8)}" font-size="11.5" font-weight="600" fill="{theme.ink}" '
            f'style="animation-delay:{s(t)}">{esc(title)}</text>'
        )
        for k in range(lines):
            lw = (DOC_W - 32) * (0.94 - 0.13 * ((k * 7 + len(key)) % 4))
            yy = sy_ + 16 + k * 11
            out.append(
                f'<rect x="{DOC_X + 16}" y="{f1(yy)}" width="{f1(DOC_W - 32)}" height="5" rx="2.5" fill="{theme.skeleton}" opacity=".5"/>'
                f'<rect class="grow lx" x="{DOC_X + 16}" y="{f1(yy)}" width="{f1(lw)}" height="5" rx="2.5" '
                f'fill="{theme.ink2}" fill-opacity=".55" style="animation-delay:{s(t + 0.12 * k)}"/>'
            )
    # ESRS content index: one cell per disclosure, lit as it receives data.
    out.append(
        f'<text x="{DOC_X + 16}" y="{f1(INDEX_Y + 6)}" font-size="11.5" font-weight="600" fill="{theme.ink}">'
        f"Indice ESRS</text>"
        f'<text class="mono on" x="{DOC_X + DOC_W - 16}" y="{f1(INDEX_Y + 6)}" font-size="11" fill="{theme.ink2}" '
        f'text-anchor="end" style="animation-delay:{s(DONE)}">{len(DRS)}/{len(DRS)}</text>'
    )
    cw = (DOC_W - 32 - (len(DRS) - 1) * 3) / len(DRS)
    for i, d in enumerate(DRS):
        cx = DOC_X + 16 + i * (cw + 3)
        out.append(
            f'<rect x="{f1(cx)}" y="{f1(INDEX_Y + 16)}" width="{f1(cw)}" height="12" rx="2" fill="{theme.skeleton}"/>'
            f'<rect class="pop" x="{f1(cx)}" y="{f1(INDEX_Y + 16)}" width="{f1(cw)}" height="12" rx="2" '
            f'fill="{color[d.pillar]}" style="animation-delay:{s(first_hit[d.code] + 0.3)};'
            f'transform-origin:{f1(cx + cw / 2)}px {f1(INDEX_Y + 22)}px"/>'
        )

    # Data in motion: dots travel field → requirement → section, forever.
    out.append('<g class="flow">')
    k = 0
    for step in STEPS:
        for f in step.fields:
            c = theme.ink2 if f.disclosure is None else color[f.disclosure.pillar]
            path = flow_path(f)
            for copy in range(2):
                begin = field_time[f.key] + 0.1 + copy * 2.4 + (k % 5) * 0.11
                dur = 4.8
                out.append(
                    f'<circle r="2.6" fill="{c}" opacity="0"><animateMotion path="{path}" dur="{s(dur)}" '
                    f'begin="{s(begin)}" repeatCount="indefinite" calcMode="linear" keyPoints="0;1;1" keyTimes="0;.55;1"/>'
                    f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.04;.5;.56;1" dur="{s(dur)}" '
                    f'begin="{s(begin)}" repeatCount="indefinite"/></circle>'
                )
            k += 1
    out.append("</g>")

    out.append(
        f'<text x="{DOC_X + DOC_W}" y="{H - 16}" font-size="11" fill="{theme.ink2}" text-anchor="end">'
        f"demo data: a fictional company</text>"
    )
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, theme in THEMES.items():
        svg = render(theme)
        (OUT / f"hero-{name}.svg").write_text(svg)
        print(f"docs/assets/hero-{name}.svg  {len(svg) / 1024:.0f} KiB")


if __name__ == "__main__":
    main()
