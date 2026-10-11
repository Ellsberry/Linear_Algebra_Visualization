"""Example 5 -- 3D: three planes."""
import plotly.graph_objects as go
import streamlit as st

from engine import widgets as w
from engine import plotting as plot

from . import _classify, _E5_PRESETS, _PLANE_COLORS


def _example_five():
    st.markdown(
        "**Three foods, three nutrients.** You have three foods and want to hit exact "
        "targets for three nutrients (say calcium, iron, protein). Each food delivers a "
        "known amount of each nutrient per unit. How many units of each food?\n\n"
        "Why is each one a plane? Take a single nutrient — its target is one equation "
        "like 2·x₁ + 1·x₂ + 1·x₃ = 5, where x₁, x₂, x₃ are the amounts of the three "
        "foods. That's one linear equation in three unknowns, and every combination of "
        "foods that hits that one target exactly forms a flat sheet — a plane — in the "
        "space whose three axes are \"amount of food 1, food 2, food 3.\" Three nutrients "
        "give three planes. The blend that satisfies all three at once is the single "
        "point where all three planes cross — the solution of Ax = b. Three planes can "
        "meet at a point (one solution), along a line (infinitely many), or share no "
        "common point (none)."
    )
    preset = st.radio("Preset", list(_E5_PRESETS), horizontal=True, key="t05e5_preset")
    if st.session_state.get("t05e5_last") != preset:
        A_p, b_p = _E5_PRESETS[preset]
        w.set_matrix_state("t05e5_A", A_p)
        w.set_matrix_state("t05e5_b", b_p.reshape(-1, 1))
        st.session_state["t05e5_last"] = preset

    # The inputs read left-to-right as the equation A · x = b (same layout as Example 1,
    # wider A column for 3x3). The spacers push ·, x, and = down to mid-matrix height;
    # the x column needs less because its own bracket is taller than · or =.
    sym_spacer = '<div style="height:4.2em"></div>'
    x_spacer = '<div style="height:2.8em"></div>'
    a_col, dot_col, x_col, eq_col, b_col, _ = st.columns([0.40, 0.04, 0.14, 0.04, 0.20, 0.18])
    with a_col:
        A = w.editable_matrix("t05e5_A", 3, label="A — nutrient content", compact=True)
    with dot_col:
        st.markdown(sym_spacer, unsafe_allow_html=True)
        st.latex(r"\cdot")
    with x_col:
        st.markdown(x_spacer, unsafe_allow_html=True)
        st.latex(r"\begin{bmatrix} x_1 \\ x_2 \\ x_3 \end{bmatrix}")
    with eq_col:
        st.markdown(sym_spacer, unsafe_allow_html=True)
        st.latex(r"=")
    with b_col:
        b = w.editable_matrix("t05e5_b", rows=3, cols=1, label="Targets", compact=True).reshape(-1)
    st.caption("A: row = nutrient, column = food. b: one target per nutrient.")

    kind, x, det_val = _classify(A, b)

    left, right = st.columns([0.5, 0.5], gap="large")

    with right:
        fig = plot.new_figure_3d(rng=6, titles=("food 1", "food 2", "food 3"))
        for i in range(3):
            plot.add_plane_3d(fig, A[i, 0], A[i, 1], A[i, 2], b[i],
                              _PLANE_COLORS[i], f"plane {i + 1}")
        if kind == "unique":
            fig.add_trace(go.Scatter3d(
                x=[x[0]], y=[x[1]], z=[x[2]], mode="markers",
                marker=dict(color="gold", size=10, line=dict(color="#e6e6e6", width=2)),
                name=f"solution ({x[0]:.2g}, {x[1]:.2g}, {x[2]:.2g})",
            ))
        st.caption("drag to rotate · scroll to zoom — the solution is where all three planes cross.")
        st.plotly_chart(fig, width="stretch")

        if kind == "unique":
            st.success(
                f"Plan: **{x[0]:.3g} unit{'s' if abs(x[0])!=1 else ''} food 1**, "
                f"**{x[1]:.3g} food 2**, **{x[2]:.3g} food 3**"
            )
        elif kind == "none":
            st.warning("No plan hits all three targets.")
        else:
            st.info("Many plans work (a redundant food).")

    with left:
        st.latex(r"\begin{aligned} "
                 + r" \\ ".join(
                     rf"{A[i,0]:.2g}\cdot x_1 + {A[i,1]:.2g}\cdot x_2 + {A[i,2]:.2g}\cdot x_3 &= {b[i]:.2g}"
                     for i in range(3))
                 + r" \end{aligned}")
        st.markdown(f"**det(A)** = `{det_val:.3g}`")
        if kind == "unique":
            st.latex(r"{\small x = " + w.bmatrix(x.reshape(-1, 1)) + r"}")
        elif kind == "none":
            st.markdown("rank(A) < rank([A | b]) → **no solution**.")
        else:
            st.markdown("rank(A) = rank([A | b]) < n → **infinitely many solutions** (free variable).")

    st.markdown(
        "> A dietician hitting exact nutrient targets from three foods is solving three "
        "equations in three unknowns — three planes in space. They meet at one point (one "
        "plan), along a line (many plans), or nowhere (impossible). You're solving for "
        "how much of each food to use."
    )

    st.info(
        "This is the biggest system we can still *picture* — three unknowns, three planes. "
        "Real problems have six, or six thousand, unknowns, and there's no drawing for "
        "that. The next topic introduces the systematic method — elimination to "
        "**triangular form** — that solves a system of any size, the same algorithm every "
        "engineering simulation runs internally."
    )
