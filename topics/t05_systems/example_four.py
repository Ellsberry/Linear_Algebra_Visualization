"""Example 4 -- Chemistry (balance a reaction)."""
import numpy as np
import plotly.graph_objects as go
import streamlit as st

from engine import widgets as w
from engine import plotting as plot


def _example_four():
    st.markdown(
        "**Balancing a chemical reaction.** In a reaction, atoms are only "
        "**rearranged — never created or destroyed** — so the number of each kind of "
        "atom must be the **same on both sides**. \"Balancing\" means finding the "
        "counts of each molecule that make every atom match: `a H₂ + b O₂ → c H₂O` — "
        "how many of each?\n\n"
        "Each kind of atom gives **one equation** (hydrogen must balance, oxygen must "
        "balance). Write \"atoms in = atoms out\" for each element, move everything to "
        "one side, and you have a linear system **Ax = b**. Set the sliders to hunt for "
        "counts that balance, or read the system on the left."
    )
    a_val = w.scalar_slider("t05e4_a", "a  (H₂ molecules)", 0, 8, 0, 1)
    b_val = w.scalar_slider("t05e4_b", "b  (O₂ molecules)", 0, 8, 0, 1)
    c_val = w.scalar_slider("t05e4_c", "c  (H₂O molecules)", 0, 8, 0, 1)

    a_val, b_val, c_val = int(a_val), int(b_val), int(c_val)
    h_l, h_r = 2 * a_val, 2 * c_val
    o_l, o_r = 2 * b_val, c_val
    h_ok   = (h_l == h_r)
    o_ok   = (o_l == o_r)
    both_ok = h_ok and o_ok and (a_val + b_val + c_val > 0)

    left, right = st.columns([0.5, 0.5], gap="large")

    with right:
        fig = go.Figure()
        fig.add_trace(go.Bar(
            name="left side",
            x=["H atoms", "O atoms"], y=[h_l, o_l],
            marker_color=["seagreen" if h_ok else "steelblue",
                          "seagreen" if o_ok else "steelblue"],
            text=[str(h_l), str(o_l)], textposition="outside",
        ))
        fig.add_trace(go.Bar(
            name="right side",
            x=["H atoms", "O atoms"], y=[h_r, o_r],
            marker_color=["seagreen" if h_ok else "tomato",
                          "seagreen" if o_ok else "tomato"],
            text=[str(h_r), str(o_r)], textposition="outside",
        ))
        fig.update_layout(
            barmode="group", height=320,
            margin=dict(l=10, r=10, t=40, b=10),
            title="Atom balance: left ← → right",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
            yaxis=dict(range=[0, max(h_l, h_r, o_l, o_r, 3) + 2]),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e6e6e6"),
        )
        st.plotly_chart(fig, width="stretch")

        if both_ok:
            st.success("✓ Balanced!")
        elif a_val + b_val + c_val == 0:
            st.info("Move the sliders to try a combination.")
        else:
            h_mark = "✓" if h_ok else "✗"
            o_mark = "✓" if o_ok else "✗"
            st.warning(f"Not balanced yet: {h_mark} H  ·  {o_mark} O")

    with left:
        st.markdown(
            "**Hydrogen (H).** Each H₂ holds 2 H, so `a` molecules give **2a** on the "
            "left; each H₂O holds 2 H, so `c` molecules give **2c** on the right. They "
            "must match:  **2a = 2c**  →  **2a - 2c = 0**."
        )
        st.markdown(
            "**Oxygen (O).** Each O₂ holds 2 O, so `b` molecules give **2b** on the "
            "left; each H₂O holds 1 O, so `c` molecules give **c** on the right. They "
            "must match:  **2b = c**  →  **2b - c = 0**."
        )
        st.markdown("**As a system Ax = b** (here b = 0 — everything moved to one side):")
        st.latex(
            r"A = \begin{bmatrix} 2 & 0 & -2 \\ 0 & 2 & -1 \end{bmatrix}"
            r",\quad x = \begin{bmatrix} a \\ b \\ c \end{bmatrix}"
            r",\quad b = \begin{bmatrix} 0 \\ 0 \end{bmatrix}"
        )
        st.markdown(
            "Two equations, three unknowns → a free variable → not one answer but a "
            "whole **ratio**. Set a = 2 → b = 1, c = 2, giving **a : b : c = 2 : 1 : 2**."
        )
        st.latex(r"2\,\text{H}_2 + \text{O}_2 \;\longrightarrow\; 2\,\text{H}_2\text{O}")

    st.markdown(
        "> Balancing any chemical reaction is solving a linear system — the coefficients "
        "that conserve every atom. Notice the answer is a *ratio*: 2 : 1 : 2 works, and "
        "so does 4 : 2 : 4. The system has infinitely many solutions, so chemists pick "
        "the smallest whole numbers. So 2 H₂ + O₂ → 2 H₂O."
    )
