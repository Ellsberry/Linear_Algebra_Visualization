"""Screen 4 -- Row space and the big counting rule."""
import plotly.graph_objects as go
import streamlit as st

from engine import plotting as plot

from .space_workbench import space_workbench, space_load

_INTRO = """
Each row of a matrix is one equation -- one rule the answer must obey. The **row
space** is the collection of every rule you can build by mixing the rows. If one
row is secretly a copy or a combination of the others, mixing it in adds nothing
new -- the row space does not get any bigger.

The number of genuinely different rules -- the rows that actually pin something
down -- is called the **rank**. You have already met it: it is the pivot count on
the workbench banner ("Pivot count = number of genuinely independent equations").
"""

_FORCES_INTRO = """
**You already met this matrix.** On the Null space screen, these three rows were
three force-balance experiments. Look at the rows themselves now: (4,4,4), (7,7,7),
(9,9,9) are all multiples of **(1,1,1)**. Mixing them can only ever give another
multiple of (1,1,1), so the **row space is a single line** — the line along
(1,1,1). Three rows, but only **one** is genuinely different: the **rank is 1**.
"""

_ORTHO_TEXT = """
**The row space is perpendicular to the null space.** Here is the one-line reason.
A vector x is in the null space exactly when A·x = 0 — and each entry of A·x is one
row dotted with x. So A·x = 0 says **every row of A is perpendicular to x**. Every
row ⟂ every null vector, so the whole **row space ⟂ null space**. For this matrix:
the row space is the line (1,1,1), and the null space was the plane F₁+F₂+F₃=0 —
and (1,1,1) is exactly the direction perpendicular to that plane (its normal).
"""

_FORCES_CAPTION = (
    "The purple line (the row space) pokes straight through the blue plane (the null "
    "space) at a right angle. Row space ⟂ null space — the same matrix, its two "
    "input-side spaces, perpendicular. Both are infinite; we draw finite pieces."
)

_COUNT_TEXT = """
**The counting rule (first half).** Every column (unknown) is either pinned down by
a genuinely different rule or left free — never both, never neither. So:
**(rank) + (number of free variables) = (number of columns).** Rank is what the
**row space** counts; the free variables are what the **null space** counts. You
now have both.
"""

_COUNT_EXAMPLE = """
For the forces matrix A = [[4,4,4],[7,7,7],[9,9,9]]: the row space is 1-dimensional,
so **rank = 1**; the null space was the plane, so **2 free variables (nullity = 2)**;
and there are **3 columns**. 1 + 2 = 3. ✓
"""

_COUNT_POINTER = (
    "That is the input-side count. There is a matching output-side count (rows = rank "
    "+ left-null-space dimension) — you'll meet the left null space next, and the full "
    "four-space accounting, with worked examples, comes on the *all four spaces* screen."
)

_COUNT_SCENARIO_LEAD = (
    "**Put it to work.** Suppose an experiment hands you **20 equations**. You reduce "
    "them and find only **6 are genuinely different** (rank 6) — the other 14 were "
    "redundant. What that tells you depends on how many unknowns you were solving for. "
    "The counting rule — (rank) + (free variables) = (unknowns) — gives the answer:"
)

_CASE_4 = (
    "**4 unknowns — can't happen.** The rank can never exceed the number of unknowns, so "
    "you can't have 6 independent equations in only 4 unknowns. If your reduction says "
    "6, recount: there are really more than 4 unknowns, or two 'independent' equations "
    "aren't. (At most rank 4 → 4 + 0 = 4, a unique answer.)"
)

_CASE_6 = (
    "**6 unknowns — exactly enough.** rank 6 = 6 unknowns → **6 + 0 = 6**: one unique "
    "answer. The 14 redundant equations are a bonus — pure consistency checks on your "
    "data (if a 'redundant' one doesn't reduce to 0 = 0, that gap is measurement error)."
)

_CASE_9 = (
    "**9 unknowns — not enough.** rank 6, so **6 + 3 = 9**: **3 free variables**, a whole "
    "3-D family of answers. Your experiment leaves 3 directions undetermined; you need 3 "
    "more genuinely independent measurements to pin it down (repeats won't help)."
)

_COUNT_SCENARIO_CLOSE = (
    "The rule of thumb: compare the rank to the number of unknowns. Rank **above** the "
    "unknowns is impossible; rank **equal** means one answer; rank **below** means a "
    "family, with (unknowns − rank) free directions."
)

_CLOSING = """
Rank counts the real rules. Free variables count the freedom. Together they
always account for every unknown. The last screen puts all four spaces on one
matrix at once.

You've now seen one orthogonal pair — **row space ⟂ null space**, both living in
the input space. The next screens add the fourth space (the left null space) and
its partner relation, then put all four, and both orthogonal pairs, on one matrix.
"""


def _forces_fig():
    """Null plane F1+F2+F3=0 (blue) with the row-space line along (1,1,1) (purple)."""
    fig = plot.new_figure_3d(rng=4, titles=("F₁", "F₂", "F₃"))
    plot.add_plane_3d(fig, 1, 1, 1, 0, "#4dabf7", "null space: the plane F₁+F₂+F₃=0")
    fig.add_trace(go.Scatter3d(
        x=[-3, 3], y=[-3, 3], z=[-3, 3], mode="lines+text",
        line=dict(color="#9775fa", width=7),
        text=["", "(1,1,1)"], textposition="top center",
        textfont=dict(color="#9775fa"),
        name="row space: the line (1,1,1)",
    ))
    return fig


def render_row():
    # Block 1 -- definition
    st.markdown(_INTRO)
    st.markdown("---")

    # Block 2 -- see the row space: the forces matrix, and row space ⟂ null space
    left, right = st.columns([1, 1])
    with left:
        st.markdown(_FORCES_INTRO)
        st.latex(r"A = \begin{bmatrix} 4 & 4 & 4 \\ 7 & 7 & 7 \\ 9 & 9 & 9 \end{bmatrix}")
        st.markdown("Reduce it and two rows vanish, leaving one:")
        st.latex(
            r"\begin{bmatrix}"
            r"\color{#9775fa}{1} & \color{#9775fa}{1} & \color{#9775fa}{1} \\"
            r"\color{gray}{0} & \color{gray}{0} & \color{gray}{0} \\"
            r"\color{gray}{0} & \color{gray}{0} & \color{gray}{0}"
            r"\end{bmatrix}"
        )
        st.markdown(
            "The one surviving (nonzero) row is (1, 1, 1), so the **row space** is the "
            "line along it:"
        )
        st.latex(r"\text{row space} = r \cdot \color{#9775fa}{(1,\ 1,\ 1)}")
        st.markdown(_ORTHO_TEXT)
    with right:
        st.plotly_chart(_forces_fig(), width="stretch")
        st.markdown(_FORCES_CAPTION)
    st.markdown("---")

    # Block 3 -- compute it in general: reduce it yourself
    st.markdown(
        "The forces matrix had rank 1 — one line. Most matrices have more. Here is the "
        "general move on a bigger one: reduce, and the nonzero rows that survive are "
        "the row space."
    )
    st.markdown("**Reduce it yourself: find the row space.**")
    st.markdown(
        "Row operations never change the row space -- mixing rows just rewrites the "
        "same rules -- so row-reduce A to reduced form. The nonzero rows that remain "
        "are the row space (its cleanest basis). Reduce A below, then read the answer "
        "underneath."
    )
    _ROW_A = [[1, 2, 1, 1], [1, 3, 2, 4], [2, 5, 3, 5], [0, 1, 1, 3]]
    if st.session_state.get("t06_row_wb_last") is None:
        space_load("t06_row_wb", _ROW_A)
        st.session_state["t06_row_wb_last"] = "loaded"
    space_workbench("t06_row_wb", 4, matrix_label="A")

    st.markdown("**Now read the row space off your reduced form.**")
    # reduced form: nonzero rows purple, zero rows gray
    st.latex(
        r"\begin{bmatrix}"
        r"\color{#9775fa}{1} & \color{#9775fa}{0} & \color{#9775fa}{-1} & \color{#9775fa}{-5} \\"
        r"\color{#9775fa}{0} & \color{#9775fa}{1} & \color{#9775fa}{1} & \color{#9775fa}{3} \\"
        r"\color{gray}{0} & \color{gray}{0} & \color{gray}{0} & \color{gray}{0} \\"
        r"\color{gray}{0} & \color{gray}{0} & \color{gray}{0} & \color{gray}{0}"
        r"\end{bmatrix}"
    )
    st.markdown(
        "Purple = the two nonzero rows (the genuinely different rules). Gray = the two "
        "zero rows, which were redundant and drop out. UNLIKE the column space (where "
        "you take columns from the ORIGINAL matrix), the row space is read straight "
        "from the REDUCED rows."
    )
    st.latex(
        r"\text{any rule} = \underbrace{\color{#9775fa}{"
        r"r_1\begin{bmatrix} 1 & 0 & -1 & -5 \end{bmatrix}"
        r" + r_2\begin{bmatrix} 0 & 1 & 1 & 3 \end{bmatrix}}}_{\text{row space}}"
    )
    st.markdown(
        "Two nonzero rows, so the row space is 2-dimensional -- its dimension is the "
        "rank, 2, the same rank as the column space. Those two rows are a basis for it."
    )
    st.markdown("---")

    # Block 4 -- the counting rule, first half (single forces example)
    st.markdown(_COUNT_TEXT)
    st.markdown(_COUNT_EXAMPLE)
    # applied: 20 equations -> rank 6, three unknown-counts
    st.markdown(_COUNT_SCENARIO_LEAD)
    cc1, cc2, cc3 = st.columns(3)
    with cc1.container(border=True):
        st.markdown(_CASE_4)
    with cc2.container(border=True):
        st.markdown(_CASE_6)
    with cc3.container(border=True):
        st.markdown(_CASE_9)
    st.markdown(_COUNT_SCENARIO_CLOSE)
    st.markdown(_COUNT_POINTER)
    st.markdown("---")

    # Block 5 -- closing
    st.markdown(_CLOSING)
