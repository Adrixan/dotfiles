"""Computer science and infosec building blocks in the current style.

Data structures (manim-dsa): array, stack, graph, tree.  Code: code_block.
Networks: device, link, packet, send.  Security: padlock, key_icon, warn_badge, trust_boundary, bits.
"""
from manim_dsa import MArray, MArrayStyle, MGraph, MGraphStyle, MStack, MStackStyle, MTree, MTreeStyle

from engine.base import *  # noqa: F403


def _dsa_style(cls, color):
    s = cls.DEFAULT
    s = type(s)()  # fresh copy: the DEFAULT object is shared by every structure
    for part in vars(s).values():
        if isinstance(part, dict):
            if "font" in part:
                part["font"] = MONO
            if "color" in part:
                part["color"] = color if part is not getattr(s, "edge_line", None) else GREY
    if hasattr(s, "edge_tip"):
        s.edge_tip["color"] = GREY
    if hasattr(s, "value"):
        s.value["font_size"] = 40  # two-digit values fit a unit cell
    for k in ("value", "index", "node_label", "edge_weight"):
        if hasattr(s, k):
            getattr(s, k)["color"] = INK if k != "index" else MUTED
    return s


def array(values, color=None, indexes=True, direction=RIGHT):
    """Boxes with values (manim-dsa MArray); arr[i] is one cell.
    Animate changes through .animate: self.play(arr.animate.append(7)), arr.animate.swap(0, 3), arr.animate.pop()."""
    a = MArray(list(values), direction=direction, style=_dsa_style(MArrayStyle, color or GREEN))
    if indexes:
        a.add_indexes()
    return a


def stack(values, color=None):
    """Vertical stack (manim-dsa MStack): self.play(st.animate.append(4)), st.animate.pop()."""
    st = MStack(list(values), style=_dsa_style(MStackStyle, color or BLUE))
    st.container.set_color(GREY)  # manim-dsa draws the container in white, invisible on the school style
    return st


def graph(adjacency, positions=None, color=None, layout="kamada_kawai_layout"):
    """adjacency: {"A": ["B", "C"], ...} or weighted {"A": [("B", 4)]}; positions: {"A": [x, y, 0]}.
    Without positions the nodes are placed by a networkx layout (kamada_kawai, circular, shell, ...).
    g.set_nodes_highlight(c) / g.set_edges_highlight(c) mark a path; g.add_label(text) titles it."""
    g = MGraph(adjacency, nodes_position=positions or {}, style=_dsa_style(MGraphStyle, color or GREEN))
    if not positions:
        g.node_layout(layout)
    return g


def tree(adjacency, root=None, color=None):
    return MTree(adjacency, root=root, style=_dsa_style(MTreeStyle, color or GREEN))


def mark(g, nodes=(), edges=(), color=None, width=8):
    """Animations that highlight graph or tree nodes and edges, e.g. a shortest path:
    self.play(*mark(g, nodes=["A", "C", "B"], edges=[("A", "C"), ("C", "B")]))"""
    color = color or AMBER
    return ([g.nodes[n].animate.highlight(color, width) for n in nodes]
            # manim-dsa's own edge highlight misplaces itself on scaled graphs: recolour the line and tip instead
            + [g.edges[e].line.animate.set_color(color).set_stroke(width=width * 0.75) for e in edges])


def code_block(src, language="python", line_numbers=True, size=1.0):
    """Syntax-highlighted code on a panel in the style's code theme (JetBrains Mono)."""
    c = Code(code_string=src.strip("\n"), language=language, formatter_style=CODE_STYLE,
             add_line_numbers=line_numbers, background="rectangle",
             background_config={"fill_color": PANEL, "fill_opacity": 1.0, "stroke_width": 0,
                                "corner_radius": 0.15},
             paragraph_config={"font": MONO})
    return c.scale(size)


_KIND = {"client": "BLUE", "server": "GREEN", "router": "MINT", "db": "PURPLE", "cloud": "GREY",
         "attacker": "RED", "user": "BLUE", "service": "GREEN"}


def device(name, kind="server", width=None, sub=None):
    """Rounded box for hosts in network and data-flow diagrams. kind picks the colour."""
    color = globals()[_KIND.get(kind, "GREY")]
    title = label(name, 0.36, INK, weight=BOLD)
    parts = [title]
    if sub:
        parts.append(mono(sub, 0.26, MUTED))
    text = VGroup(*parts).arrange(DOWN, buff=0.12)
    box = RoundedRectangle(corner_radius=0.18, width=width or max(2.0, text.width + 0.6),
                           height=text.height + 0.55)
    box.set_fill(color, 0.16).set_stroke(color, 3)
    if kind == "attacker":
        box.set_stroke(color, 3).set_fill(color, 0.22)
    return VGroup(box, text.move_to(box))


def _edge(mob, toward):
    """Point where the ray from mob's centre toward a point leaves mob's bounding box."""
    c = mob.get_center()
    d = np.array(toward, float) - c
    hw, hh = mob.width / 2, mob.height / 2
    k = min(hw / abs(d[0]) if abs(d[0]) > 1e-9 else np.inf, hh / abs(d[1]) if abs(d[1]) > 1e-9 else np.inf)
    return c + d * min(k, 1.0)


def link(a, b, color=None, dashed=False, width=3):
    """Line between the box edges of two mobjects, aimed centre to centre."""
    ln = Line(_edge(a, b.get_center()), _edge(b, a.get_center()), stroke_width=width, color=color or GREY)
    return DashedVMobject(ln, num_dashes=max(6, int(ln.get_length() * 4))) if dashed else ln


def packet(text="", color=None, width=0.9):
    color = color or MINT
    box = RoundedRectangle(corner_radius=0.08, width=width, height=0.42).set_fill(color, 0.9).set_stroke(color, 0)
    if not text:
        return box
    t = mono(text, 0.22, BG, weight=BOLD)
    if t.width > width - 0.12:
        box.stretch_to_fit_width(t.width + 0.24)
    return VGroup(box, t.move_to(box))


def send(pkt, a, b, run_time=1.2, path_arc=0.0):
    """Move a packet from a to b (centres), along an arc if path_arc != 0. Fade it out on arrival."""
    pkt.move_to(a.get_center())
    return pkt.animate(run_time=run_time, path_arc=path_arc, rate_func=rate_functions.ease_in_out_sine).move_to(b.get_center())


def padlock(color=None, closed=True, size=1.0):
    color = color or GREEN
    body = RoundedRectangle(corner_radius=0.08, width=0.8, height=0.62).set_fill(color, 0.9).set_stroke(color, 0)
    shackle = Arc(radius=0.26, start_angle=0, angle=PI, stroke_width=9, color=color)
    shackle.next_to(body, UP, buff=-0.02)
    if not closed:
        shackle.shift(UP * 0.18 + RIGHT * 0.26)
    hole = Circle(radius=0.07).set_fill(BG, 1).set_stroke(width=0).move_to(body).shift(UP * 0.05)
    return VGroup(shackle, body, hole).scale(size)


def key_icon(color=None, size=1.0):
    color = color or YELLOW
    ring = Circle(radius=0.22, stroke_width=8, color=color)
    shaft = Line(ring.get_right(), ring.get_right() + RIGHT * 0.75, stroke_width=8, color=color)
    teeth = VGroup(*[Line(shaft.get_end() + LEFT * d, shaft.get_end() + LEFT * d + DOWN * 0.18,
                          stroke_width=8, color=color) for d in (0.0, 0.2)])
    return VGroup(ring, shaft, teeth).scale(size)


def warn_badge(text, size=0.34):
    """Amber advisory badge for risks, attacks and security warnings (the only use of AMBER)."""
    t = label(text, size, BG, weight=BOLD)
    bang = label("!", size * 1.1, BG, weight=BOLD)
    row = VGroup(bang, t).arrange(RIGHT, buff=0.18)
    box = RoundedRectangle(corner_radius=0.12, width=row.width + 0.45, height=row.height + 0.3)
    box.set_fill(AMBER, 1).set_stroke(AMBER, 0)
    return VGroup(box, row.move_to(box))


def trust_boundary(mobs, text="Vertrauensgrenze", buff=0.35):
    """Dashed amber frame around a group, as in a threat-model data-flow diagram."""
    frame = DashedVMobject(SurroundingRectangle(VGroup(*mobs), buff=buff, corner_radius=0.2,
                                                color=AMBER, stroke_width=3), num_dashes=60)
    tag = label(text, 0.26, AMBER).next_to(frame, UP, buff=0.08).align_to(frame, LEFT)
    return VGroup(frame, tag)


def bits(s, color=None, size=0.5):
    """Row of 0/1 cells, e.g. bits("01000001") for the letter A."""
    color = color or MINT
    cells = VGroup()
    for ch in s:
        sq = Square(size).set_stroke(color, 2).set_fill(color, 0.18 if ch == "1" else 0.0)
        cells.add(VGroup(sq, mono(ch, size * 0.55, INK).move_to(sq)))
    return cells.arrange(RIGHT, buff=0.06)
