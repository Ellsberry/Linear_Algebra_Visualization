"""Screen 2 -- The transpose A^T (flip rows and columns)."""
import numpy as np
import streamlit as st

from engine import widgets as w

from .screen_inverse import _cbmatrix

_GREEN = "#37b24d"
_BLUE = "#4dabf7"
_RED = "#fa5252"
_PURPLE = "#9775fa"

_DEFAULT_A = np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]])

# Defaults for the interactive (AB)^T = B^T A^T check (Block 3b).
# Chosen so A^T B^T genuinely differs from B^T A^T -- order matters here.
_DEFAULT_P = np.array([[1.0, 2.0], [3.0, 4.0]])
_DEFAULT_Q = np.array([[0.0, 1.0], [5.0, 6.0]])

_INTRO = """
The **transpose** of a matrix, written **Aᵀ**, is the matrix you get by flipping
it across its diagonal — every **row** of A becomes a **column** of Aᵀ. If A is
2 rows by 3 columns, Aᵀ is 3 rows by 2 columns. The entry in row i, column j of
A lands in row j, column i of Aᵀ. That's the whole definition. Unlike the
inverse, the transpose **always exists and the matrix does not have to be
square.**
"""

_FLIP_CAPTION = "2×3 becomes 3×2. Row 1 of A — (1, 2, 3) — is now column 1 of Aᵀ."

# --- Block 3 -- The algebra of the transpose ------------------------------
_RULES_LEAD = """
The transpose follows a few simple rules. Most behave the way you'd expect —
with one surprise.
"""

_RULES_LATEX = r"""
\begin{aligned}
(A^{T})^{T} &= A &&\text{flip twice, you're back} \\[2pt]
(A+B)^{T} &= A^{T}+B^{T} &&\text{passes through addition} \\[2pt]
(cA)^{T} &= c\,A^{T} &&\text{passes through scaling} \\[2pt]
\textcolor{#fa5252}{(AB)^{T}} &= \textcolor{#fa5252}{B^{T}A^{T}}
   &&\textbf{the order reverses} \\[2pt]
(A^{n})^{T} &= (A^{T})^{n} &&\text{powers: transpose either way}
\end{aligned}
"""

_RULES_REVERSE = """
The fourth rule is the surprise: the transpose of a product is **BᵀAᵀ, not
AᵀBᵀ** — the order flips. The last rule says transpose and powers don't fight:
(A²)ᵀ = (Aᵀ)², so you can transpose before or after raising to a power and get
the same thing. A nice consequence — if A is symmetric, every power A², A³, …
stays symmetric too.
"""

_RULES_TIE = """
That reverse-order rule is exactly **why AᵀA is symmetric**: take its transpose
and the two pieces swap back into the same product.
"""

_RULES_TIE_LATEX = r"(A^{T}A)^{T} = A^{T}\,(A^{T})^{T} = A^{T}A"

_CHECK_LEAD = """
**See the order reverse for yourself.** Pick any numbers for A and B below.
We'll flip the product `AB` and compare it to **BᵀAᵀ** (reversed) and **AᵀBᵀ**
(same order). Only one of them matches.
"""

# --- Block 4 -- Symmetry, and why the transpose matters next --------------
_SYM_LEAD = "A symmetric matrix is one that equals its own transpose: A = Aᵀ."

_SYM_REST = """That can
only happen for a square matrix, and it means the matrix is a mirror image
across its diagonal — the entry in row i, column j equals the entry in row j,
column i."""

_BRIDGE = """
Here's why the transpose is the last tool we needed before projection. Take any
matrix A — any shape — and multiply it by its own transpose to form **AᵀA**.
That product is always **square** and always **symmetric**, no matter what shape
A started as. In the next topic, when a system `Ax = b` has no exact answer,
we'll multiply both sides by Aᵀ to turn it into a square, solvable system —
`AᵀA x̂ = Aᵀb` — and read the closest answer off of it. You don't need that
formula yet. Just remember: **Aᵀ is what makes a tall, unsolvable system square.**
"""

# --- Block 5 -- Transpose and inverse slide past each other ---------------
_INV_LEAD = """
The transpose and the inverse **slide past each other** — do them in either
order and you land in the same place. (On the Inverse screen you already saw a
*product* reverse its order, `(AB)⁻¹ = B⁻¹A⁻¹`; the transpose reverses the same
way, `(AB)ᵀ = BᵀAᵀ`, which you just checked above. This rule is about a single
matrix, not a product.)
"""

_INV_LATEX = r"(A^{T})^{-1} = (A^{-1})^{T}"

_INV_NOTE = """
So it makes no difference whether you **transpose then invert** or **invert then
transpose** — the result is identical (sometimes written A⁻ᵀ for short). That
one fact sets up the next block: for a rotation, the transpose and the inverse
turn out to be the very same matrix.
"""

# --- Block 6 -- Orthogonal matrices: transpose IS the inverse -------------
_ORTHO_LEAD = """
For one important family of matrices — **rotations and reflections**, called
**orthogonal** matrices — you never have to compute an inverse at all: the
transpose already *is* the inverse.
"""

_ORTHO_KEY_LATEX = r"Q^{T}Q = I \quad\Longrightarrow\quad Q^{-1} = Q^{T}"

_ORTHO_WHY = """
**Why it works:** the columns of Q are perpendicular unit vectors. So QᵀQ is
just the table of every column dotted with every other column — a **1** where a
column meets itself (unit length), a **0** everywhere else (perpendicular) —
which is precisely the identity matrix.
"""

_ORTHO_EXAMPLE = """
**Example — a 2-D rotation by angle θ.** Here is the general rotation matrix. To
turn it into real numbers you **pick an angle and drop in its cosine and
sine.** Let's do two, so you can see Qᵀ undo Q each time:
"""

_ORTHO_GENERAL_LATEX = (
    r"Q = \begin{bmatrix} \cos\theta & -\sin\theta \\ "
    r"\sin\theta & \cos\theta \end{bmatrix}"
)

_ORTHO_90_LEAD = """
**Set θ = 90°.** Then cos 90° = 0 and sin 90° = 1, so the formula becomes:
"""

_ORTHO_90_LATEX = (
    r"Q = \begin{bmatrix} 0 & -1 \\ 1 & 0 \end{bmatrix}, \quad "
    r"Q^{T} = \begin{bmatrix} 0 & 1 \\ -1 & 0 \end{bmatrix}, \quad "
    r"Q^{T}Q = \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix} = I"
)

_ORTHO_45_LEAD = """
**Set θ = 45°.** Then cos 45° = sin 45° ≈ 0.71, so every entry has the same
size:
"""

_ORTHO_45_LATEX = (
    r"Q = \begin{bmatrix} 0.71 & -0.71 \\ 0.71 & 0.71 \end{bmatrix}, \quad "
    r"Q^{T} = \begin{bmatrix} 0.71 & 0.71 \\ -0.71 & 0.71 \end{bmatrix}, \quad "
    r"Q^{T}Q = \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix} = I"
)

_ORTHO_45_NOTE = """
Each **1** on the diagonal is 0.71² + 0.71² ≈ 1, and each **0** off the diagonal
is 0.71×(−0.71) + 0.71×0.71 = 0 — the columns are perpendicular unit vectors,
just as the rule promised.
"""

_ORTHO_CLOSE = """
The transpose undid the rotation with no inverse to compute — just a flip. That
shortcut is a big reason orthogonal matrices show up everywhere in graphics,
physics, and the projection work ahead.
"""


def _reverse_order_check():
    """Interactive: student enters A, B; compare (AB)^T to B^T A^T and A^T B^T."""
    st.markdown(_CHECK_LEAD)

    c1, c2 = st.columns(2)
    with c1:
        A = w.editable_matrix("t06b_tr_P", dim=2, label="A")
    with c2:
        B = w.editable_matrix("t06b_tr_Q", dim=2, label="B")

    AB_T = (A @ B).T
    BtAt = B.T @ A.T
    AtBt = A.T @ B.T

    match_rev = bool(np.allclose(AB_T, BtAt))
    match_same = bool(np.allclose(AB_T, AtBt))

    r0, r1, r2 = st.columns(3)
    with r0:
        st.latex(r"(AB)^{T} = " + w.bmatrix(AB_T))
        st.caption("flip the product")
    with r1:
        st.latex(r"B^{T}A^{T} = " + _cbmatrix(BtAt, _GREEN))
        st.caption("reversed order — matches ✓" if match_rev
                   else "reversed order")
    with r2:
        st.latex(r"A^{T}B^{T} = " + _cbmatrix(AtBt, _RED))
        st.caption("same order — does NOT match ✗" if not match_same
                   else "same order — equal here only by luck")

    st.markdown(
        f"<span style='color:{_GREEN};font-weight:700;'>BᵀAᵀ equals (AB)ᵀ.</span> "
        "Reverse the order and the transpose of a product always lands exactly on "
        "the flipped product — try any numbers you like.",
        unsafe_allow_html=True,
    )


def render_transpose():
    # Load the spec defaults once; manual edits persist after that.
    if st.session_state.get("t06b_tr_last") is None:
        w.set_matrix_state("t06b_tr_A", _DEFAULT_A)
        w.set_matrix_state("t06b_tr_P", _DEFAULT_P)
        w.set_matrix_state("t06b_tr_Q", _DEFAULT_Q)
        st.session_state["t06b_tr_last"] = "loaded"

    # --- Block 1 -- What the transpose is ------------------------------------
    st.markdown(_INTRO)

    st.divider()

    # --- Block 2 -- Flip it yourself -----------------------------------------
    left, right = st.columns([0.5, 0.5])

    with left:
        A = w.editable_matrix("t06b_tr_A", rows=2, cols=3, label="A")
        m, n = A.shape
        st.markdown(f"A is m×n = **{m}×{n}**")

    with right:
        w.editable_matrix("t06b_tr_AT", editable=False, value=A.T,
                          rows=3, cols=2, label="$A^{T}$")
        st.markdown(f"Aᵀ is n×m = **{n}×{m}**")
        st.caption(_FLIP_CAPTION)

    st.divider()

    # --- Block 3 -- The algebra of the transpose -----------------------------
    st.markdown(_RULES_LEAD)
    st.latex(_RULES_LATEX)
    st.markdown(_RULES_REVERSE)
    st.markdown(_RULES_TIE)
    st.latex(_RULES_TIE_LATEX)

    _reverse_order_check()

    st.divider()

    # --- Block 4 -- Symmetry, and why the transpose matters next ------------
    st.markdown(
        f"<span style='color:{_GREEN};font-weight:700;'>{_SYM_LEAD}</span> "
        f"{_SYM_REST}",
        unsafe_allow_html=True,
    )
    st.markdown(_BRIDGE)

    # Live confirm: A^T A from the Block-2 matrix is square and symmetric.
    AtA = A.T @ A
    k = AtA.shape[0]
    symmetric = bool(np.allclose(AtA, AtA.T))
    st.latex(
        r"A^{T}A = " + w.bmatrix(A.T) + w.bmatrix(A)
        + " = " + _cbmatrix(AtA, _BLUE)
    )
    st.caption(
        f"AᵀA comes out {k}×{k} — square — and "
        + ("equals its own transpose — symmetric ✓"
           if symmetric else "is NOT symmetric (this should never happen)")
        + " — whatever shape A was."
    )

    st.divider()

    # --- Block 5 -- Transpose and inverse slide past each other ------------
    st.markdown(_INV_LEAD)
    st.latex(_INV_LATEX)
    st.markdown(_INV_NOTE)

    st.divider()

    # --- Block 6 -- Orthogonal matrices: transpose IS the inverse ----------
    st.markdown(_ORTHO_LEAD)
    st.latex(_ORTHO_KEY_LATEX)
    st.markdown(_ORTHO_WHY)
    st.markdown(_ORTHO_EXAMPLE)
    st.latex(_ORTHO_GENERAL_LATEX)
    st.markdown(_ORTHO_90_LEAD)
    st.latex(_ORTHO_90_LATEX)
    st.markdown(_ORTHO_45_LEAD)
    st.latex(_ORTHO_45_LATEX)
    st.markdown(_ORTHO_45_NOTE)
    st.markdown(_ORTHO_CLOSE)
