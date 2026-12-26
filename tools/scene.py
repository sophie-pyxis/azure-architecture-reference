"""Draw the opening scene: four islands, one architecture on each, joined by bridges of light.

What it does: builds islands, sky and bridges as SVG text; one island goes dark and comes back.
Who calls it: tools/drawings.py for docs/img/hero.svg.
What it returns: strings of SVG without any words, so the scene needs no translation.

    sky() + bridge() + island("data" | "ml" | "web" | "bi") -> scene()
"""

# Lets annotations name types that are defined later.
from __future__ import annotations

# A fixed seed places the stars, so each run draws the same sky.
from random import Random

# A place in the scene, from the upper left corner.
type Spot = tuple[float, float]
# One colour per architecture, the same in the scene and in the figures.
GLOW = {"data": "#6ee7b7", "ml": "#c4b5fd", "web": "#8fd3ff", "bi": "#fcd34d"}
# The island goes dark, waits, and comes back; the other three stay lit.
STYLE = (
    # The three classes rest when the reader stops the motion.
    "<style>.dark{animation:dark 14s ease-in-out infinite}.late{animation:late 14s ease-in-out infinite}"
    # Dark from one third to two thirds of the cycle.
    "@keyframes dark{0%,28%,72%,100%{opacity:1}36%,62%{opacity:.1}}"
    # What stands on it returns a little later, because its needs come first.
    "@keyframes late{0%,26%,84%,100%{opacity:1}32%,76%{opacity:.05}}"
    # Two ways to ask for a still picture.
    ".still .dark,.still .late{animation:none}@media (prefers-reduced-motion:reduce){.dark,.late{animation:none}}</style>"
)


# Small shapes repeat often, so they get short helpers.
def _block(x: float, y: float, w: float, h: float, colour: str, solid: float = 1.0) -> str:
    """Return a rounded rectangle."""
    # Two pixels of rounding look soft at every size.
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="2" fill="{colour}" fill-opacity="{solid:g}"/>'


# Windows make a shape look like a building at night.
def _windows(x: float, y: float, columns: int, rows: int, colour: str) -> str:
    """Return lit windows; some of them twinkle."""
    # Row by row.
    return "".join(
        # Every third window twinkles, with its own delay.
        f'<rect class="{"twinkle" if (row + column) % 3 == 0 else ""}" style="animation-delay:{(row * 3 + column) * 0.7:.1f}s" '
        # Small and warm.
        f'x="{x + column * 9:g}" y="{y + row * 11:g}" width="5" height="6" rx="1" fill="{colour}"/>'
        # From top to bottom.
        for row in range(rows)
        # From left to right.
        for column in range(columns)
    )


# Architecture 1: three layers of files that become cleaner, and a well of light under them.
def _data(glow: str) -> str:
    """Return three round stores of growing brightness."""
    # The drawing grows from left to right, from raw to ready.
    parts = []
    # Position, height and brightness of each store.
    for x, height, solid in ((-62, 34, 0.35), (-20, 50, 0.6), (22, 68, 0.95)):
        # The body of the store.
        parts.append(_block(x, -height, 36, height, "#10231d"))
        # Rings show how full it is.
        parts.extend(_block(x + 3, -height + 8 + 13 * ring, 30, 7, glow, solid) for ring in range(height // 14))
        # The round lid.
        parts.append(f'<ellipse cx="{x + 18}" cy="{-height}" rx="18" ry="6" fill="{glow}" fill-opacity="{solid}"/>')
    # Three stores in one text.
    return "".join(parts)


# Architecture 2: an observatory, because a model looks at what comes next.
def _ml(glow: str) -> str:
    """Return a dome with a telescope and a small constellation above it."""
    # The points of the constellation.
    stars = [(-46, -96), (-18, -118), (12, -100), (40, -122), (58, -92)]
    # Lines between neighbours.
    lines = "".join(f"L{x} {y}" for x, y in stars[1:])
    # All shapes from the back to the front.
    return "".join(
        # One text, without spaces between the shapes.
        [
            # The constellation is what the model finds.
            f'<path d="M{stars[0][0]} {stars[0][1]}{lines}" fill="none" stroke="{glow}" stroke-opacity=".55"/>',
            # Each star twinkles at its own time.
            *(f'<circle class="twinkle" style="animation-delay:{n * 0.6:.1f}s" cx="{x}" cy="{y}" r="4" fill="{glow}"/>' for n, (x, y) in enumerate(stars)),
            # The house of the telescope.
            _block(-34, -34, 68, 34, "#1c1630"),
            # The dome over the house.
            f'<path d="M-38 -34a38 34 0 0 1 76 0z" fill="#2b2148" stroke="{glow}" stroke-width="1.5"/>',
            # The open slit of the dome.
            f'<path d="M4 -66l16 5l-8 27h-14z" fill="{glow}" fill-opacity=".9"/>',
            # The telescope points to the constellation.
            '<path d="M8 -52l26 -26l8 8l-26 26z" fill="#efe9ff"/>',
            # Light in the house.
            _windows(-26, -24, 6, 2, glow),
        ]
    )


# Architecture 3: a harbour, where orders arrive and leave in small boats.
def _web(glow: str) -> str:
    """Return a lighthouse, a warehouse and three waiting crates."""
    # All shapes from the back to the front.
    return "".join(
        # One text, without spaces between the shapes.
        [
            # The beam sweeps softly.
            '<path class="twinkle" d="M-34 -92L-112 -122V-70z" fill="url(#beam)"/>',
            # The tower of the lighthouse.
            '<path d="M-46 0l5 -84h14l5 84z" fill="#dfeefa"/>',
            # Two bands on the tower.
            f'<path d="M-44 -24h20l-1 -14h-18zM-42 -56h16l-1 -14h-14z" fill="{glow}"/>',
            # The lamp room.
            _block(-43, -100, 18, 16, "#fff6d6"),
            # The roof of the lamp room.
            '<path d="M-46 -100l12 -12l12 12z" fill="#33506a"/>',
            # The warehouse behind the crates.
            _block(-10, -46, 62, 46, "#13283a"),
            # The roof of the warehouse.
            f'<path d="M-14 -46l35 -20l35 20z" fill="#1d3c56" stroke="{glow}" stroke-width="1.2"/>',
            # Light in the warehouse.
            _windows(-3, -38, 6, 2, "#ffe9a8"),
            # Crates wait in a line, as messages in a queue.
            *(_block(-6 + 20 * n, -13, 14, 13, glow, 0.9 - 0.2 * n) for n in range(3)),
        ]
    )


# Architecture 4: a small city whose towers are the bars of a chart.
def _bi(glow: str) -> str:
    """Return five towers of growing height."""
    # Nothing but towers.
    parts = []
    # Position and height of each tower.
    for x, height in ((-66, 34), (-38, 56), (-10, 46), (18, 78), (46, 100)):
        # The dark side.
        parts.append(_block(x, -height, 22, height, "#2a230d"))
        # The bright edge on top.
        parts.append(_block(x, -height, 22, 4, glow))
        # Lit windows, as many as fit.
        parts.append(_windows(x + 5, -height + 10, 2, (height - 12) // 11, glow))
    # The trend over the towers.
    parts.append(f'<path d="M-55 -52L-27 -74L1 -64L29 -96L57 -118" fill="none" stroke="{glow}" stroke-width="2.4" stroke-linecap="round"/>')
    # All towers and the line.
    return "".join(parts)


# The four drawings by name.
DRAW = {"data": _data, "ml": _ml, "web": _web, "bi": _bi}


# The rock is the same for all; the city on it is not.
def island(kind: str, x: float, y: float, scale: float = 1.0, *, dark: bool = False, delay: float = 0.0) -> str:
    """Return one floating island; `dark` makes its lights go out and return."""
    # The colour of this architecture.
    glow = GLOW[kind]
    # A light halo under the city, which goes out with the lights.
    halo = f'<ellipse cx="0" cy="-20" rx="120" ry="80" fill="url(#glow-{kind})"/>'
    # Rock with facets, so that it has weight.
    rock = (
        # The whole body, with a broken edge.
        '<path d="M-112 0L-98 18L-84 22L-72 46L-54 54L-46 78L-28 84L-10 118L4 92L22 88L34 64L54 58L68 34L88 26L112 0z" fill="#22303b"/>'
        # The side in shadow.
        '<path d="M26 4L14 40L22 62L-4 84L-10 118L4 92L22 88L34 64L54 58L68 34L88 26L112 0z" fill="#131c24"/>'
        # Two faces that catch the light.
        '<path d="M-112 0L-98 18L-84 22L-72 46L-58 20L-66 4zM-46 78L-28 84L-10 118L-20 60L-38 48z" fill="#354957"/>'
        # A crystal in the colour of the architecture grows out of the rock.
        f'<path class="twinkle" d="M-34 66l7 -17l7 17l-7 21zM-20 62l5 -11l5 11l-5 14z" fill="{glow}" fill-opacity=".75"/>'
        # The ground on top.
        '<ellipse cx="0" cy="0" rx="112" ry="17" fill="#23483c"/><ellipse cx="0" cy="-3" rx="104" ry="13" fill="#2f6350"/>'
        # Two small rocks follow the island.
        '<path d="M-92 62l12 -5l9 9l-8 12l-11 -4zM74 74l9 -4l8 7l-6 10l-9 -3z" fill="#2a3843"/>'
    )
    # Trees at both ends give the scale.
    trees = "".join(f'<path d="M{at} -2l8 -24l8 24z" fill="#3f8a6c"/>' for at in (-98, -86, 74, 86))
    # The class decides whether the lights go out.
    lights = "late" if dark else ""
    # Position, floating and content, from outside to inside.
    return (
        # The place in the scene.
        f'<g transform="translate({x:g} {y:g}) scale({scale:g})"><g class="float" style="animation-delay:{delay:g}s">'
        # The halo goes first, because the city stands in front of it.
        f'<g class="{"dark" if dark else ""}">{halo}</g>{rock}{trees}<g class="{lights}">{DRAW[kind](glow)}</g></g></g>'
    )


# A bridge is an arc with lights that travel on it.
def bridge(start: Spot, end: Spot, bend: Spot, *, dark: bool = False) -> str:
    """Return a curved bridge of light between two islands; `bend` moves its middle."""
    # The curve leaves the straight line in this direction.
    middle = ((start[0] + end[0]) / 2 + bend[0], (start[1] + end[1]) / 2 + bend[1])
    # A quadratic curve needs only this one control point.
    path = f"M{start[0]:g} {start[1]:g}Q{middle[0]:g} {middle[1]:g} {end[0]:g} {end[1]:g}"
    # Three lights with equal distances.
    lights = "".join(
        # Hidden together with all other dots when the motion stops.
        f'<circle class="dot" r="3.4" fill="#fff6d6"><animateMotion dur="6s" begin="{-2 * n}s" repeatCount="indefinite" path="{path}"/></circle>'
        # Three are enough to look alive.
        for n in range(3)
    )
    # A wide soft line under a thin bright one looks like light.
    return (
        # A bridge to the dark island goes out with it.
        f'<g class="{"dark" if dark else ""}"><path d="{path}" fill="none" stroke="#8fd3ff" stroke-opacity=".16" stroke-width="12"/>'
        # The bright line and its lights.
        f'<path d="{path}" fill="none" stroke="#dff3ff" stroke-width="1.8" stroke-dasharray="1 7" stroke-linecap="round"/>{lights}</g>'
    )


# The sky is wide and quiet, so that the islands stand out.
def sky(width: float, height: float, stars: int = 90) -> str:
    """Return colours, stars and a moon for a scene of this size."""
    # Always the same sky.
    random = Random(3)
    # One soft light per architecture.
    halos = "".join(
        # Strong in the middle, nothing at the edge.
        f'<radialGradient id="glow-{kind}"><stop offset="0" stop-color="{glow}" stop-opacity=".34"/><stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient>'
        # The colours of the table above.
        for kind, glow in GLOW.items()
    )
    # Small stars, some of which twinkle.
    points = "".join(
        # Only every fourth, or the sky would be restless.
        f'<circle class="{"twinkle" if n % 4 == 0 else ""}" style="animation-delay:{n % 7 * 0.6:.1f}s" cx="{random.random() * width:.0f}" '
        # Size and brightness differ a little.
        f'cy="{random.random() * height:.0f}" r="{0.6 + random.random() * 1.2:.1f}" fill="#dff3ff" fill-opacity="{0.35 + random.random() * 0.6:.2f}"/>'
        # As many as asked for.
        for n in range(stars)
    )
    # From the back to the front.
    return (
        # Night above, first light below.
        '<defs><linearGradient id="night" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070b14"/>'
        # The horizon is a little warmer.
        f'<stop offset=".6" stop-color="#0d1b2a"/><stop offset="1" stop-color="#16303a"/></linearGradient>{halos}'
        # The light of the harbour fades with the distance.
        '<linearGradient id="beam" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#fff6d6" stop-opacity=".75"/><stop offset="1" stop-color="#fff6d6" stop-opacity="0"/></linearGradient></defs>'
        # The sky itself, with the stars and the moon.
        f'<rect width="{width:g}" height="{height:g}" fill="url(#night)"/>{points}'
        # A thin moon in the free corner.
        f'<path d="M{width - 62:g} 34a22 22 0 1 0 20 34a18 18 0 0 1 -20 -34z" fill="#fff6d6" fill-opacity=".9"/>'
    )


# The picture at the top of the README and of the page.
def scene() -> str:
    """Return the whole scene, 760 wide and 470 high."""
    # From the back to the front.
    return "".join(
        # Joined without spaces, because this is one drawing.
        [
            # The animation of the dark island.
            STYLE,
            # Night, stars and moon.
            sky(760, 470),
            # From the data island to the observatory.
            bridge((240, 158), (472, 148), (0, -50)),
            # From the data island down to the harbour, which goes dark.
            bridge((42, 166), (114, 350), (-62, 30), dark=True),
            # From the observatory down to the city.
            bridge((660, 154), (660, 356), (76, 0)),
            # From the harbour to the city.
            bridge((312, 348), (454, 354), (0, -40), dark=True),
            # The data island, upper left.
            island("data", 140, 160, 0.92),
            # The observatory, upper right.
            island("ml", 566, 150, 0.86, delay=-1.6),
            # Lower left: this one goes dark and comes back.
            island("web", 214, 350, 0.9, dark=True, delay=-3.1),
            # The city, lower right.
            island("bi", 556, 358, 0.94, delay=-4.4),
        ]
    )
