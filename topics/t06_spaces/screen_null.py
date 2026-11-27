"""Screen 3 -- Null space: every input the matrix squashes to zero."""
import numpy as np
import plotly.graph_objects as go
import streamlit as st

from engine import plotting as plot
from engine import widgets as w

from .space_workbench import space_workbench, space_load

_INTRO = """
Some inputs x get sent by the matrix to the zero vector: A·x = (0, 0, ..., 0).
Collect ALL the inputs that get squashed to zero. That collection is the **null
space** ("null" means zero). The input x = 0 is always in it -- the matrix always
sends zero to zero. The interesting question is whether anything ELSE is in it.

Why care? The null space is exactly the FREEDOM in your answers. If A·x = b has
one solution, then adding anything from the null space to that solution gives
another solution -- because the null-space part contributes zero. One particular
answer plus the null space = every answer.
"""

_SYSTEM_LATEX = r"""
\begin{aligned}
1 \cdot x_1 + 2 \cdot x_2 &= 0 \\
2 \cdot x_1 + 4 \cdot x_2 &= 0
\end{aligned}
"""

_SYSTEM_TEXT = """
The second rule is just twice the first -- one real rule. It says x1 = −2·x2. So
pick anything for x2 and the rule hands you x1. Every choice gives an input the
matrix squashes to zero: (−2, 1), (−4, 2), (2, −1)... all of them on one line.
That line -- the line along (−2, 1) -- is this matrix's null space.
"""

_CHECK_LATEX = r"""
\begin{aligned}
A \cdot (-2, 1) &= \begin{bmatrix} 1 & 2 \\ 2 & 4 \end{bmatrix}
\begin{bmatrix} -2 \\ 1 \end{bmatrix} \\
&= \begin{bmatrix} 1(-2) + 2(1) \\ 2(-2) + 4(1) \end{bmatrix}
= \begin{bmatrix} 0 \\ 0 \end{bmatrix}
\end{aligned}
"""

_PLANE_INTRO = """
**A physics example: keeping a block still.** Here is a block with three forces
pushing on it along one line — call them **F₁, F₂, and F₃** (one force from each rope).
Each one is a single number: how hard that force pushes, and which way (one direction
counts as positive, the opposite direction as negative).

**How do we keep the block from moving?** The three forces have to **balance** — cancel
each other out — so that together they add up to nothing: **F₁ + F₂ + F₃ = 0**. If the
total is not zero, the leftover force pushes the block and it starts to move.

We can pin down exactly what "balance" requires by running the experiment three times
and writing down one equation each time:
"""

_PLANE_SYSTEM_LATEX = (
    r"\begin{aligned}"
    r"4F_1 + 4F_2 + 4F_3 &= 0 \\"
    r"7F_1 + 7F_2 + 7F_3 &= 0 \\"
    r"9F_1 + 9F_2 + 9F_3 &= 0"
    r"\end{aligned}"
)

_PLANE_WHY_EQUAL = (
    "**Why are the three numbers inside each experiment the same?** The forces all push "
    "along one line, so an instrument cannot tell them apart — it just feels their "
    "**total**, F₁ + F₂ + F₃, scaled by how sensitive it is. The first instrument's "
    "sensitivity is 4, the second's is 7, the third's is 9. So each experiment is really "
    "that same total times its own number:"
)

_PLANE_FACTORED_LATEX = (
    r"\begin{aligned}"
    r"4\,(F_1 + F_2 + F_3) &= 0 \\"
    r"7\,(F_1 + F_2 + F_3) &= 0 \\"
    r"9\,(F_1 + F_2 + F_3) &= 0"
    r"\end{aligned}"
)

_PLANE_WHY_EQUAL2 = (
    "Multiply each one out and you get the rows (4, 4, 4), (7, 7, 7), (9, 9, 9): the "
    "three coefficients in a row are equal because the instrument weighs all three "
    "forces the same — when the first is 4, so are the other two. And since 4, 7, and 9 "
    "are not zero, every one of these equations says the exact same thing, "
    "F₁ + F₂ + F₃ = 0. Reduce the matrix below and watch that happen."
)

_PLANE_AUG_LATEX = (
    r"[\,A \mid 0\,] = \left[\begin{array}{ccc|c}"
    r"4 & 4 & 4 & 0 \\ 7 & 7 & 7 & 0 \\ 9 & 9 & 9 & 0"
    r"\end{array}\right]"
)

_PLANE_AUG_TEXT = (
    "Written as a matrix this is the **augmented matrix [A | 0]** — the coefficients on "
    "the left, the zero right-hand side after the bar. You *could* carry that whole "
    "thing through elimination. But the right-hand column is all zeros, and a row "
    "operation on a column of zeros still gives zeros — it never changes and never tells "
    "you anything. So for a homogeneous system (A·x = 0) we drop the useless ' | 0' "
    "column and reduce just the coefficient matrix **A**. That is exactly what the "
    "workbench below does — the augmented matrix with its dead zero column left off."
)

_PLANE_REDUCED_TEXT = (
    "Rows 2 and 3 are just multiples of row 1, so they collapse to all-zeros — three "
    "experiments, but only **one** independent rule survives: **F₁ + F₂ + F₃ = 0**. One "
    "pivot (F₁), two free variables (F₂, F₃) → the null space is **2-dimensional: a "
    "plane**. A plane is the fingerprint of *redundant* experiments — extra equations "
    "that were secretly the same rule, leaving the forces free to roam a whole plane of "
    "balanced combinations."
)

_PLANE_LATEX = (
    r"\begin{bmatrix} F_1 \\ F_2 \\ F_3 \end{bmatrix} = "
    r"\underbrace{\begin{bmatrix} 0 \\ 0 \\ 0 \end{bmatrix}}_{\text{particular}}"
    r" + \underbrace{\color{#4dabf7}{"
    r"F_2\begin{bmatrix} -1 \\ 1 \\ 0 \end{bmatrix}"
    r" + F_3\begin{bmatrix} -1 \\ 0 \\ 1 \end{bmatrix}"
    r"}}_{\text{null space: balanced forces, } F_1+F_2+F_3=0}"
)

_PLANE_SOLVE_LEAD = (
    "**Write every balanced set as a formula.** The three experiments are finished — "
    "they boiled down to the single rule F₁ + F₂ + F₃ = 0. To list the force combinations "
    "that rule allows, pick **any** numbers you like for the two free forces F₂ and F₃ "
    "(your choice — these are *not* the 4, 7, 9 from the experiments); F₁ is then forced "
    "to cancel them, F₁ = −F₂ − F₃:"
)

_PLANE_COMPONENT_LATEX = (
    r"\begin{aligned}"
    r"F_1 &= -F_2 - F_3 \\"
    r"F_2 &= F_2 \ (\text{free}) \\"
    r"F_3 &= F_3 \ (\text{free})"
    r"\end{aligned}"
)

_PLANE_RESULTS_TEXT = (
    "**Some actual balanced sets** — three example choices of the free forces F₂ and F₃ "
    "(again, freely picked numbers, not the 4/7/9), each giving a force combination that "
    "keeps the block still:"
)

_PLANE_RESULTS_LATEX = (
    r"\begin{aligned}"
    r"(F_2, F_3) = (1, 0) &\;\Rightarrow\; (F_1, F_2, F_3) = (-1, 1, 0) \\"
    r"(F_2, F_3) = (0, 1) &\;\Rightarrow\; (F_1, F_2, F_3) = (-1, 0, 1) \\"
    r"(F_2, F_3) = (2, -1) &\;\Rightarrow\; (F_1, F_2, F_3) = (-1, 2, -1)"
    r"\end{aligned}"
)

_PLANE_RESULTS_NOTE = (
    "Each one adds up to zero — F₁ + F₂ + F₃ = 0 — so every one keeps the block still. The "
    "last set (−1, 2, −1) is the orange point sitting on the plane."
)

_PLANE_CHECK = (
    "Check: A·(−1, 1, 0) = (0, 0, 0) and A·(−1, 0, 1) = (0, 0, 0) — both are balanced "
    "force sets (net force zero), so the matrix sends them to zero."
)

_PLANE_GRAPH_CAPTION = (
    "This 3-D graph is not the block — each axis is one force's value (F₁, F₂, F₃), and "
    "every point is one setting of the three forces. The blue plane is every balanced "
    "setting (F₁ + F₂ + F₃ = 0): a 2-D sheet of force combinations that keep the block "
    "still, and the three **orange dots** are the balanced sets worked out at left, all "
    "sitting on it. The plane is **infinite** — it has no edges and goes on forever; we "
    "only draw a finite patch of it. Step off the plane and the forces no longer cancel, "
    "so the block moves."
)

_PLANE_COUNTING = (
    "Three experiments, one independent rule → rank 1; two free directions → nullity 2. "
    "1 (rank) + 2 (nullity) = 3 forces. That split is the counting rule the next screen "
    "makes official."
)

_ROCKET_REFRAME = """
**Why the rocket is here — and what it is *not* showing.** The rocket is not showing vertices landing on zero. It's showing the *consequence* of the null space: a whole 2D shape getting crushed into a 1D line. The null space (−2, 1) is a direction in the input plane that the matrix crushes to nothing. The rocket has some **width** in that direction, and when the matrix acts, that width collapses — every pair of rocket points that differ by a step along (−2, 1) gets stacked onto the *same* output point. With its width in the null direction gone, the 2D rocket can only be a 1D segment, and that segment lies on the column-space line (1, 2).

So the rocket shows the null space **by its effect** — the dimension it erases. What it does *not* show is the null space *directly*: the actual inputs that vanish to the origin. None of the rocket's vertices happen to sit on the (−2, 1) line, so none land on the origin — they each land somewhere along the (1, 2) line. (Nudge the rocket so a vertex sat on the null line, and that vertex would land exactly on the origin.) **To watch the vanishing itself, use the panel below.**
"""

_IO_HEADER = "**See the null space directly: move an input, watch the output.**"
# Nine candidate inputs for A = [[1, 2], [2, 4]]: three on the null line, six off.
_NULL_PTS = [(-2, 1), (2, -1), (-4, 2), (1, 1), (-1, 2), (2, 0), (-1, -1), (1, -2), (3, -2)]
# two pairs of inputs that share an output: each maps to its partner here
_NULL_TWIN = {(1, 1): (-1, 2), (-1, 2): (1, 1), (-1, -1): (1, -2), (1, -2): (-1, -1)}
_IO_CLICK = "**Click any input point on the left graph.**"
_IO_ON_NULL = "This input sits on the null line → the matrix sends it to the origin (0, 0)."
_IO_OFF_NULL = "Off the null line → it lands at b on the column line."
_IO_TWINS = ("Its twin (the other point that lands on the same b) differs from it by a "
             "step along the null line — the matrix can't tell them apart.")

_CLOSING = """
Column space: what the matrix can reach. Null space: what it squashes to zero.
One more space to name, and then a counting rule connects all three.
"""


def render_null():
    # Block 0 -- interactive: reduce it yourself, then read off the answer
    st.markdown("**Reduce it yourself: find the null space.**")
    st.markdown(
        "The null space is every input x with A x = 0. Because the right-hand side is "
        "all zeros, you only need to row-reduce A itself. Reduce A below to reduced "
        "form, note which columns have pivots (the pivot variables) and which don't "
        "(the free variables), then read the null space underneath."
    )
    _NULL_A = [[1, 2, 1, 1], [1, 3, 2, 4], [2, 5, 3, 5], [0, 1, 1, 3]]
    if st.session_state.get("t06_null_wb_last") is None:
        space_load("t06_null_wb", _NULL_A)
        st.session_state["t06_null_wb_last"] = "loaded"
    space_workbench("t06_null_wb", 4, matrix_label="A")

    st.markdown("**Now read the null space off your reduced form.**")
    # color-coded RREF: pivot cols 1,2 yellow; free cols 3,4 blue
    st.latex(
        r"\begin{bmatrix}"
        r"\color{#ffd43b}{1} & \color{#ffd43b}{0} & \color{#4dabf7}{-1} & \color{#4dabf7}{-5} \\"
        r"\color{#ffd43b}{0} & \color{#ffd43b}{1} & \color{#4dabf7}{1} & \color{#4dabf7}{3} \\"
        r"\color{#ffd43b}{0} & \color{#ffd43b}{0} & \color{#4dabf7}{0} & \color{#4dabf7}{0} \\"
        r"\color{#ffd43b}{0} & \color{#ffd43b}{0} & \color{#4dabf7}{0} & \color{#4dabf7}{0}"
        r"\end{bmatrix}"
    )
    st.caption(
        "Yellow = pivot columns (x1, x2, the pivot variables). Blue = free columns "
        "(x3, x4) -- these become the blue direction vectors in the null space below."
    )
    st.markdown(
        "Reading each pivot row and moving the free variables across gives "
        "x1 = x3 + 5 x4 and x2 = -x3 - 3 x4."
    )
    st.latex(
        r"\begin{aligned} x_1 &= x_3 + 5x_4 \\ x_2 &= -x_3 - 3x_4 \\"
        r" x_3 &= x_3\ (\text{free}) \\ x_4 &= x_4\ (\text{free}) \end{aligned}"
    )
    st.latex(
        r"x = \underbrace{\begin{bmatrix} 0 \\ 0 \\ 0 \\ 0 \end{bmatrix}}_{\text{particular}}"
        r" + \underbrace{\color{#4dabf7}{x_3\begin{bmatrix} 1 \\ -1 \\ 1 \\ 0 \end{bmatrix}"
        r" + x_4\begin{bmatrix} 5 \\ -3 \\ 0 \\ 1 \end{bmatrix}}}_{\text{null space}}"
    )
    st.caption(
        "Two free variables, so the null space is 2-dimensional. Because the system "
        "equals zero, the particular part is zero -- the entire answer is the null "
        "space (the blue part)."
    )
    st.markdown("---")
    st.markdown(
        "You just found the null space of a big 4x4 by reducing it. Now take the "
        "smallest interesting example -- a 2x2 -- where the null space is a line we can "
        "actually draw and watch. Reduce it yourself, then see what 'squashed to zero' "
        "looks like."
    )

    # Block 1 -- the idea (text only)
    st.markdown(_INTRO)

    # Block 2 -- new drawable example A = [[1, 2], [2, 4]]
    # The 2x2 workbench gets its own full-width row: space_workbench builds nested
    # columns internally, which can't go inside the left column below.
    st.markdown("**Reduce this 2x2 to find its null space.**")
    _NULL_A2 = [[1, 2], [2, 4]]
    if st.session_state.get("t06_null_wb2_last") is None:
        space_load("t06_null_wb2", _NULL_A2)
        st.session_state["t06_null_wb2_last"] = "loaded"
    space_workbench("t06_null_wb2", 2, matrix_label="A")
    st.markdown(
        "One step (R2 -> R2 - 2 R1) reduces it to [[1, 2], [0, 0]]: one pivot (x1), one "
        "free variable (x2). The surviving rule is x1 + 2 x2 = 0. Read a null-space "
        "vector off that rule and try it below."
    )

    # Block 2a -- fill in the blue (null-space) part of the parametric equation
    st.markdown("**Fill in the blue part of the parametric equation:**")
    # Constrain to the left ~half so the pieces cluster instead of spanning the page.
    outer = st.columns([0.62, 0.38])
    with outer[0]:
        # tight inner columns for the equation pieces (small ratios, no big gaps)
        p = st.columns([0.16, 0.26, 0.24, 0.34], gap="small")
        with p[0]:
            st.latex(r"x =")
        with p[1]:
            st.latex(r"\underbrace{\begin{bmatrix} 0 \\ 0 \end{bmatrix}}_{\text{particular}}")
        with p[2]:
            st.latex(r"+\, x_2\!\cdot")
        with p[3]:
            b1 = st.number_input("top", value=0.0, step=1.0,
                                 key="t06_null_fill_1", label_visibility="collapsed")
            b2 = st.number_input("bottom", value=0.0, step=1.0,
                                 key="t06_null_fill_2", label_visibility="collapsed")
    st.caption("Type the two numbers of the null-space direction (the blue vector).")

    # live check (no button -- updates as they type)
    A_ = np.array([[1, 2], [2, 4]], float)
    v_ = np.array([b1, b2], float)
    Av_ = A_ @ v_
    if np.allclose(v_, 0):
        st.info("Both zero -- the zero vector is always in the null space, but find a "
                "NONZERO direction.")
    elif np.allclose(Av_, 0):
        st.success(f"Correct! A squashes ({b1:g}, {b2:g}) to (0, 0).")
        # show the completed clean parametric equation
        st.latex(
            r"x = \underbrace{\begin{bmatrix} 0 \\ 0 \end{bmatrix}}_{\text{particular}}"
            r" + \underbrace{\color{#4dabf7}{x_2\begin{bmatrix} " + f"{b1:g}" + r" \\ "
            + f"{b2:g}" + r" \end{bmatrix}}}_{\text{null space}}"
        )
        st.caption("One free variable, so the null space is a 1-dimensional line. Any "
                   "nonzero multiple of (-2, 1) is a valid direction.")
    else:
        st.error(f"Not yet: A squashes ({b1:g}, {b2:g}) to ({Av_[0]:g}, {Av_[1]:g}), "
                 f"not (0, 0). The rule x1 + 2 x2 = 0 means x1 = -2 x2.")

    left, right = st.columns([0.5, 0.5], gap="large")
    with left:
        st.latex(_SYSTEM_LATEX)
        st.markdown(_SYSTEM_TEXT)
        st.latex(_CHECK_LATEX)
    with right:
        fig = plot.new_figure_2d(rng=8)
        plot.add_line_2d(fig, 1, 2, 0, "#4dabf7",
                         "null space -- everything squashed to zero")
        plot.add_point_2d(fig, (-2, 1), "#ffa94d", "(−2, 1)")
        plot.add_point_2d(fig, (-4, 2), "#ffa94d", "(−4, 2)")
        plot.add_point_2d(fig, (2, -1), "#ffa94d", "(2, −1)")
        plot.add_line_2d(fig, 2, -1, 0, "rgba(160,160,160,0.6)",
                         "column space (from the last screen)")
        st.plotly_chart(fig, width="stretch")

    # Block 2b -- watch the rocket get squashed (Before / After toggle)
    A2 = np.array([[1, 2], [2, 4]])
    st.markdown("**Watch the rocket get squashed.** This matrix flattens the whole "
                "plane onto the column-space line. The null-space direction (-2, 1) "
                "is the direction everything gets crushed along -- points that differ "
                "by it land on the same spot, which is how information is lost.")
    view = st.radio("View", ["Before", "After squashing"], horizontal=True,
                    key="t06_null_squash")
    # Scale 1.0 keeps the squashed nose (y = 7.92) inside the rng=8 view.
    R = plot._ROCKET * 1.0
    sq_left, sq_right = st.columns([0.5, 0.5], gap="large")
    with sq_right:
        fig_sq = plot.new_figure_2d(rng=8)
        if view == "Before":
            plot.shade_polygon(fig_sq, list(zip(R[0], R[1])),
                               "rgba(255,146,43,0.85)", "rocket",
                               line_color="#e8590c", line_width=2)
            plot.add_vector_2d(fig_sq, (0, 0), (-2, 1), "rgba(160,160,160,0.6)",
                               "null space (-2, 1): inputs along here vanish")
        else:
            R2 = A2 @ R
            plot.add_line_2d(fig_sq, 2, -1, 0, "rgba(160,160,160,0.6)",
                             "column space (1, 2): where all outputs land")
            plot.shade_polygon(fig_sq, list(zip(R2[0], R2[1])),
                               "rgba(255,146,43,0.85)", "squashed rocket = A·(rocket)",
                               line_color="#e8590c", line_width=3)
            # mark where each labeled vertex lands, with its (x, y) coordinates
            _out = [A2 @ R[:, idx] for _, idx in
                    [("nose", 0), ("right fin tip", 3), ("left fin tip", 8), ("base", 5)]]
            fig_sq.add_trace(go.Scatter(
                x=[o[0] for o in _out], y=[o[1] for o in _out],
                mode="markers+text",
                marker=dict(size=10, color="#ffd43b",
                            line=dict(color="#e8590c", width=1)),
                text=[f"({o[0]:g}, {o[1]:g})" for o in _out],
                textposition="top center", textfont=dict(color="#ffd43b"),
                name="where each vertex lands"))
        st.plotly_chart(fig_sq, width="stretch")
    with sq_left:
        st.markdown(_ROCKET_REFRAME)
        st.markdown("Why two different directions? The **null space (-2, 1)** is "
                    "which INPUTS vanish; the **column space (1, 2)** is where OUTPUTS "
                    "land. They point different ways because one lives in the input "
                    "space and the other in the output space -- that is the whole "
                    "point: a matrix can crush one set of directions (inputs) while "
                    "piling everything onto another (outputs).")
        for name, idx in [("nose", 0), ("right fin tip", 3),
                          ("left fin tip", 8), ("base", 5)]:
            v = R[:, idx]
            st.markdown(f"{name}:")
            st.latex(w.bmatrix(A2) + r"\cdot" + w.bmatrix(v.reshape(-1, 1))
                     + " = " + w.bmatrix((A2 @ v).reshape(-1, 1)))
        st.caption("Every vertex lands on the line (1, 2) -- the rocket is flattened "
                   "onto the column space.")
        if view == "After squashing":
            st.caption("The rocket is flattened onto the line (1, 2) -- a whole "
                       "dimension is gone. Everything along (-2, 1) was crushed to "
                       "nothing: that direction is the null space.")

    # Block 2c -- see the null space directly: move an input, watch the output
    _null_input_output()

    st.divider()
    # Block 3 -- physics plane example: reduce 3 redundant experiments -> a plane
    _null_plane_block()

    # Block 5 -- closing text
    st.markdown(_CLOSING)


def _null_input_output():
    """Two-panel demo: click an input x on the left graph, watch where A sends it."""
    st.markdown(_IO_HEADER)
    if "t06_null_sel" not in st.session_state:
        st.session_state["t06_null_sel"] = 3          # start on (1, 1)
    sel = st.session_state["t06_null_sel"]

    x = np.array(_NULL_PTS[sel], float)
    A = np.array([[1.0, 2.0], [2.0, 4.0]])
    b = A @ x
    on_null = np.isclose(x[0] + 2 * x[1], 0)   # on the line x + 2y = 0?

    # Live math -- selected numbers plugged in
    st.latex(w.bmatrix(A) + r"\cdot" + w.bmatrix(x.reshape(-1, 1))
             + " = " + w.bmatrix(b.reshape(-1, 1)))

    st.markdown(_IO_CLICK)
    in_col, out_col = st.columns([0.5, 0.5])
    with in_col:
        fig_in = plot.new_figure_2d(rng=8)
        plot.add_line_2d(fig_in, 1, 2, 0, "#4dabf7",
                         "null space (−2,1): inputs here vanish", rng=8)
        # all nine candidates in gray -- these are the clickable points
        fig_in.add_trace(go.Scatter(
            x=[p[0] for p in _NULL_PTS], y=[p[1] for p in _NULL_PTS],
            mode="markers", marker=dict(size=12, color="#495057"),
            customdata=list(range(len(_NULL_PTS))), name="candidate inputs"))
        # the selected input, orange, with its coordinates written on the graph
        fig_in.add_trace(go.Scatter(
            x=[x[0]], y=[x[1]], mode="markers+text",
            marker=dict(size=18, color="#ffa94d"),
            text=[f"({x[0]:g}, {x[1]:g})"], textposition="top center",
            textfont=dict(color="#ffa94d"), name="selected input x"))
        plot.add_point_2d(fig_in, (0, 0), "#868e96", "origin", size=8)
        event = st.plotly_chart(fig_in, on_select="rerun", selection_mode="points",
                                width="stretch", key="t06_null_click")
    with out_col:
        fig_out = plot.new_figure_2d(rng=8)
        plot.add_line_2d(fig_out, 2, -1, 0, "#37b24d",
                         "column space (1,2): all outputs", rng=8)
        plot.add_point_2d(fig_out, (0, 0), "#868e96", "origin", size=8)
        fig_out.add_trace(go.Scatter(
            x=[b[0]], y=[b[1]], mode="markers+text",
            marker=dict(size=16, color="#ffa94d"),
            text=[f"({b[0]:g}, {b[1]:g})"], textposition="top center",
            textfont=dict(color="#ffa94d"), name="output b = A·x"))
        st.plotly_chart(fig_out, width="stretch")

    # A click on the left graph: match it back to a candidate by coordinates.
    pts = (event.get("selection") or {}).get("points") if event else None
    if pts:
        cx, cy = pts[0]["x"], pts[0]["y"]
        new = next((i for i, (px, py) in enumerate(_NULL_PTS)
                    if np.isclose(px, cx) and np.isclose(py, cy)), None)
        if new is not None and new != sel:
            st.session_state["t06_null_sel"] = new
            st.rerun()

    st.markdown(_IO_ON_NULL if on_null else _IO_OFF_NULL)
    tw = _NULL_TWIN.get(tuple(_NULL_PTS[sel]))
    if tw is not None:
        tb = A @ np.array(tw, float)
        st.markdown(
            f"**Two different inputs, the same output.** This input "
            f"({x[0]:g}, {x[1]:g}) and the point ({tw[0]:g}, {tw[1]:g}) both land on the "
            f"*same* output ({tb[0]:g}, {tb[1]:g}) — click that other point and watch the "
            f"output marker on the right stay exactly where it is. The two inputs sit one "
            f"step apart along the null line (−2, 1), and the matrix sends everything that "
            f"differs by a null-line step to the same place — so once you only have the "
            f"output, you can't tell which input you started from. That lost information is "
            f"what makes this matrix singular."
        )


def _force_block_fig():
    """Schematic: a block with three force arrows x, y, z acting along one line."""
    fig = plot.new_figure_2d(rng=5, equal=False)
    plot.shade_polygon(fig, [(-1.5, -1), (1.5, -1), (1.5, 1), (-1.5, 1)],
                       "rgba(173,181,189,0.45)", "block",
                       line_color="#adb5bd", line_width=2)
    plot.add_vector_2d(fig, (1.5, 0.5), (4.0, 0.5), "#ff6b6b", "F₁", width=4)
    plot.add_vector_2d(fig, (1.5, -0.1), (3.2, -0.1), "#4dabf7", "F₂", width=4)
    plot.add_vector_2d(fig, (-1.5, -0.6), (-3.5, -0.6), "#ffd43b", "F₃", width=4)
    return fig


def _null_plane_block():
    """Three redundant force experiments -> a 2-D plane null space, reduced live."""
    top_l, top_r = st.columns([0.55, 0.45], gap="large")
    with top_l:
        st.markdown(_PLANE_INTRO)
    with top_r:
        st.plotly_chart(_force_block_fig(), width="stretch")
        st.caption("Three forces F₁, F₂, F₃ push on the block along one line. To keep it "
                   "from moving, they must balance: F₁ + F₂ + F₃ = 0.")
    st.latex(_PLANE_SYSTEM_LATEX)
    st.markdown(_PLANE_WHY_EQUAL)
    st.latex(_PLANE_FACTORED_LATEX)
    st.markdown(_PLANE_WHY_EQUAL2)
    st.latex(_PLANE_AUG_LATEX)
    st.markdown(_PLANE_AUG_TEXT)
    st.markdown("**Reduce the three experiments yourself:**")
    # space_workbench builds nested columns internally, so it goes full-width here.
    if st.session_state.get("t06_null_wb3_last") is None:
        space_load("t06_null_wb3", [[4, 4, 4], [7, 7, 7], [9, 9, 9]])
        st.session_state["t06_null_wb3_last"] = "loaded"
    space_workbench("t06_null_wb3", 3, matrix_label="A")
    st.markdown(_PLANE_REDUCED_TEXT)
    left, right = st.columns([0.5, 0.5], gap="large")
    with left:
        st.markdown(_PLANE_SOLVE_LEAD)
        st.latex(_PLANE_LATEX)
        st.markdown(_PLANE_RESULTS_TEXT)
        # plug each choice of the free values into the parametric equation,
        # shown in the same column-vector format
        for f2, f3 in [(1, 0), (0, 1), (2, -1)]:
            f1 = -f2 - f3
            c3 = f"({f3})" if f3 < 0 else f"{f3}"
            st.latex(
                r"\begin{bmatrix} F_1 \\ F_2 \\ F_3 \end{bmatrix} = "
                + f"{f2}" + r"\begin{bmatrix} -1 \\ 1 \\ 0 \end{bmatrix} + "
                + c3 + r"\begin{bmatrix} -1 \\ 0 \\ 1 \end{bmatrix} = "
                + r"\begin{bmatrix} " + f"{f1}" + r" \\ " + f"{f2}"
                + r" \\ " + f"{f3}" + r" \end{bmatrix}"
            )
        st.markdown(_PLANE_RESULTS_NOTE)
        st.markdown("**Your turn — pick F₂ and F₃, and the equation finds F₁:**")
        sf2 = st.number_input("F₂ (you choose)", value=4.0, step=1.0,
                              key="t06_plane_f2")
        sf3 = st.number_input("F₃ (you choose)", value=4.0, step=1.0,
                              key="t06_plane_f3")
        sf1 = -sf2 - sf3
        c3s = f"({sf3:g})" if sf3 < 0 else f"{sf3:g}"
        st.latex(
            r"\begin{bmatrix} F_1 \\ F_2 \\ F_3 \end{bmatrix} = "
            + f"{sf2:g}" + r"\begin{bmatrix} -1 \\ 1 \\ 0 \end{bmatrix} + "
            + c3s + r"\begin{bmatrix} -1 \\ 0 \\ 1 \end{bmatrix} = "
            + r"\begin{bmatrix} " + f"{sf1:g}" + r" \\ " + f"{sf2:g}"
            + r" \\ " + f"{sf3:g}" + r" \end{bmatrix}"
        )
        _tot = sf1 + sf2 + sf3
        if abs(_tot) < 1e-9:
            _tot = 0.0
        st.success(
            f"With F₂ = {sf2:g} and F₃ = {sf3:g}, the equation forces F₁ = {sf1:g}. "
            f"The three then cancel: {sf1:g} + {sf2:g} + {sf3:g} = {_tot:g} — the block "
            f"stays still."
        )
        st.markdown(_PLANE_COUNTING)
    with right:
        fig = plot.new_figure_3d(rng=4, titles=("F₁", "F₂", "F₃"))
        plot.add_plane_3d(fig, 1, 1, 1, 0, "#4dabf7", "null space: F₁ + F₂ + F₃ = 0")
        # two basis directions in the plane (no text; the dots below carry labels)
        for end in [(-1, 1, 0), (-1, 0, 1)]:
            fig.add_trace(go.Scatter3d(
                x=[0, end[0]], y=[0, end[1]], z=[0, end[2]],
                mode="lines", line=dict(color="#1c7ed6", width=5),
                showlegend=False))
        # the three worked balanced sets, as dots sitting on the plane
        _res = [(-1, 1, 0), (-1, 0, 1), (-1, 2, -1)]
        fig.add_trace(go.Scatter3d(
            x=[p[0] for p in _res], y=[p[1] for p in _res], z=[p[2] for p in _res],
            mode="markers+text", marker=dict(size=6, color="#ffa94d"),
            text=[f"({p[0]}, {p[1]}, {p[2]})" for p in _res],
            textposition="top center", textfont=dict(color="#ffa94d"),
            name="balanced sets (on the plane)"))
        st.plotly_chart(fig, width="stretch")
        st.markdown(_PLANE_GRAPH_CAPTION)
