"""Example 2 -- Business (break-even)."""
import streamlit as st

from engine import widgets as w
from engine import plotting as plot


def _example_two():
    st.markdown(
        "**Break-even.** Every business has two kinds of cost: a fixed cost that stays "
        "the same no matter how much you sell (rent, equipment, insurance) and a variable "
        "cost that adds up with each unit you make (materials, packaging). Money coming "
        "in — revenue — is the price times the number of units sold. At first the "
        "business is behind, because the fixed cost is already spent. Break-even is the "
        "number of units where revenue finally catches up to total cost: sell fewer and "
        "you lose money, sell more and you profit. \"How many do I have to sell to stop "
        "losing money?\" is the first question almost every business asks.\n\n"
        "Revenue and cost are two lines. They cross where profit = 0 "
        "— that crossing point is the solution of a linear system."
    )
    price    = w.scalar_slider("t05e2_price", "Selling price per unit ($)", 0.0, 20.0,  8.0, 0.5)
    fixed    = w.scalar_slider("t05e2_fixed", "Fixed cost ($)",             0.0, 100.0, 40.0, 1.0)
    var_cost = w.scalar_slider("t05e2_var",   "Variable cost per unit ($)", 0.0, 20.0,  4.0, 0.5)

    rng_x = 20
    y_max = max(price * rng_x, fixed + var_cost * rng_x) * 1.15 + 10

    left, right = st.columns([0.5, 0.5], gap="large")

    with right:
        fig = plot.new_figure_2d(rng=rng_x, x_title="quantity sold", y_title="dollars",
                                 equal=False)
        fig.update_xaxes(range=[0, rng_x])
        fig.update_yaxes(range=[0, y_max])
        # Revenue: y = price·q  →  −price·x + y = 0
        plot.add_line_2d(fig, -price, 1, 0,     "royalblue", f"Revenue = {price:.2g}·q",                    rng=rng_x)
        # Cost:    y = fixed + var·q  →  −var·x + y = fixed
        plot.add_line_2d(fig, -var_cost, 1, fixed, "crimson", f"Cost = {fixed:.2g} + {var_cost:.2g}·q",     rng=rng_x)

        if price > var_cost:
            q_star = fixed / (price - var_cost)
            y_star = price * q_star
            if 0 <= q_star <= rng_x * 1.5:
                plot.add_point_2d(fig, [q_star, y_star], "seagreen",
                                  f"break-even  q = {q_star:.1f}", size=14)
            st.plotly_chart(fig, width="stretch")
            st.success(f"Break-even at **q = {q_star:.1f} units** "
                       f"(revenue = cost = ${y_star:.2f}).")
        else:
            st.plotly_chart(fig, width="stretch")
            st.warning("No break-even — each unit loses money (price ≤ variable cost): "
                       "the lines are parallel-ish and never cross.")

    with left:
        st.markdown(f"Revenue line: $y = {price:.2g}\\,q$")
        st.markdown(f"Cost line: $y = {fixed:.2g} + {var_cost:.2g}\\,q$")
        st.markdown(
            "Here the two unknowns are q = the quantity sold (number of units) and "
            "y = dollars (the revenue, or the cost, at that quantity). Revenue and cost "
            "are both equations in these same two unknowns — that's what makes them "
            "one system."
        )
        st.markdown(
            "As a system Ax = b. Move each q-term to the left so every equation reads "
            "scale-and-add = a number:"
        )
        st.latex(
            r"\begin{aligned} "
            rf"-{price:.2g}\cdot q + y &= 0 \\ "
            rf"-{var_cost:.2g}\cdot q + y &= {fixed:.2g} "
            r"\end{aligned}"
        )
        st.latex(
            rf"A = \begin{{bmatrix}} -{price:.2g} & 1 \\ -{var_cost:.2g} & 1 \end{{bmatrix}}"
            r",\quad x = \begin{bmatrix} q \\ y \end{bmatrix}"
            rf",\quad b = \begin{{bmatrix}} 0 \\ {fixed:.2g} \end{{bmatrix}}"
        )
        if price > var_cost:
            st.latex(
                r"q = \frac{\text{fixed}}{\text{price} - \text{var}} = "
                rf"\frac{{{fixed:.2g}}}{{{price:.2g} - {var_cost:.2g}}} "
                rf"= {fixed / (price - var_cost):.2f}"
            )
            q_sol = fixed / (price - var_cost)
            st.latex(
                rf"x = \begin{{bmatrix}} q \\ y \end{{bmatrix}} = "
                rf"\begin{{bmatrix}} {q_sol:.2f} \\ {price * q_sol:.2f} \end{{bmatrix}}"
            )

    st.markdown(
        "> Every break-even calculation, and every \"supply meets demand\" price, is the "
        "solution of a linear system — the point where two lines cross. If price never "
        "beats the per-unit cost, the lines never meet: no solution."
    )
