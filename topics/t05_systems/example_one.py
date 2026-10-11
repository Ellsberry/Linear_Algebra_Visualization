"""Example 1 -- The three outcomes."""
import streamlit as st

from engine import widgets as w
from engine import plotting as plot

from . import _classify, _render_outcome, _E1_PRESETS


def _example_one():
    preset = st.radio("Preset", list(_E1_PRESETS), horizontal=True, key="t05e1_preset")
    st.markdown(
        "These three presets look almost identical — watch how one changed number flips "
        "the outcome between one solution, none, and infinitely many."
    )
    if st.session_state.get("t05e1_last") != preset:
        A_p, b_p = _E1_PRESETS[preset]
        w.set_matrix_state("t05e1_A", A_p)
        w.set_matrix_state("t05e1_b", b_p.reshape(-1, 1))
        st.session_state["t05e1_last"] = preset

    # The inputs read left-to-right as the equation A · x = b.
    # The spacers push ·, x, and = down past the "A =" label to mid-matrix height.
    spacer = '<div style="height:2.4em"></div>'
    a_col, dot_col, x_col, eq_col, b_col, _ = st.columns([0.34, 0.04, 0.16, 0.04, 0.24, 0.18])
    with a_col:
        A = w.editable_matrix("t05e1_A", 2, label="A", compact=True)
    with dot_col:
        st.markdown(spacer, unsafe_allow_html=True)
        st.latex(r"\cdot")
    with x_col:
        st.markdown(spacer, unsafe_allow_html=True)
        st.latex(r"\begin{bmatrix} x_1 \\ x_2 \end{bmatrix}")
    with eq_col:
        st.markdown(spacer, unsafe_allow_html=True)
        st.latex(r"=")
    with b_col:
        b = w.editable_matrix("t05e1_b", rows=2, cols=1, label="b", compact=True).reshape(-1)

    kind, x, det_val = _classify(A, b)

    row_col, col_col = st.columns(2, gap="large")
    with row_col:
        st.markdown("**Row picture** — where do the lines cross?")
        fig_r = plot.new_figure_2d(rng=5, x_title="x₁", y_title="x₂", height=380)
        plot.add_line_2d(fig_r, A[0, 0], A[0, 1], b[0], "royalblue", "row 1", rng=5)
        plot.add_line_2d(fig_r, A[1, 0], A[1, 1], b[1], "crimson",   "row 2", rng=5)
        if kind == "unique":
            plot.add_point_2d(fig_r, x, "seagreen",
                              f"solution ({x[0]:.2g}, {x[1]:.2g})", size=14)
        st.plotly_chart(fig_r, width="stretch")

    with col_col:
        st.markdown("**Column picture** — what mix of columns reaches b?")
        fig_c = plot.new_figure_2d(rng=5, x_title="", y_title="", height=380)
        c1, c2 = A[:, 0], A[:, 1]
        plot.add_vector_2d(fig_c, [0, 0], c1, "royalblue", "col 1")
        plot.add_vector_2d(fig_c, [0, 0], c2, "crimson",   "col 2")
        plot.add_point_2d(fig_c, b, "#e6e6e6", "target b", size=12, symbol="diamond")
        if kind == "unique":
            mid = x[0] * c1
            plot.add_vector_2d(fig_c, [0, 0], mid, "rgba(0,128,0,0.5)",
                               "x₁·col1", dash="dash")
            plot.add_vector_2d(fig_c, mid, b, "seagreen",
                               "x₂·col2 → b", dash="dash")
        st.plotly_chart(fig_c, width="stretch")

    _render_outcome(kind, x, det_val)

    st.markdown(
        "> Same system, two views. The row picture asks \"where do the lines cross?\"; the "
        "column picture asks \"what mix of these two arrows reaches the target?\" They "
        "always agree — one crossing point matches one mix; parallel lines match a target "
        "you can't reach; one repeated line matches a target with many mixes."
    )
    st.markdown(
        "*Want three unknowns? Example 5 · 3D: three planes shows these same three "
        "outcomes in 3D.*"
    )

    st.markdown(f"**det(A)** = `{det_val:.3g}`")
    if kind == "unique":
        st.latex(r"x = A^{-1}b = " + w.bmatrix(x.reshape(-1, 1)))
    elif kind == "none":
        st.markdown("rank(A) < rank([A | b]) → **no solution** (inconsistent).")
    else:
        st.markdown("rank(A) = rank([A | b]) < n → **free variable** → infinitely many solutions.")
