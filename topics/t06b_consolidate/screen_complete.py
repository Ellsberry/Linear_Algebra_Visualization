"""Screen 3 -- The complete solution (particular + null)."""
import numpy as np
import plotly.graph_objects as go
import streamlit as st

from engine import plotting as plot
from engine import widgets as w

_BLUE = "#4dabf7"     # null space
_YELLOW = "#ffd43b"   # particular / pivots
_GREEN = "#37b24d"    # column space
_PURPLE = "#9775fa"   # row space
_ORANGE = "#f76707"   # left null space

# Example 1 -- small case (spec): RREF[A|b] = [[1,2,0,2],[0,0,1,2]],
# x_p = (2, 0, 2), null direction v = (-2, 1, 0). rank 2, left-null = {0}.
_A = np.array([[1.0, 2.0, 2.0], [2.0, 4.0, 5.0]])
_B = np.array([6.0, 14.0])

# Example 2 -- 5x5, rank 3, many answers (verified).
# particular x_p = (1,1,1,0,0); null basis (-2,1,-1,1,0),(-1,-3,2,0,1);
# left-null dim 2; row/col space dim 3.
_A2 = np.array([
    [1.0, 0.0, 0.0, 2.0, 1.0],
    [0.0, 1.0, 0.0, -1.0, 3.0],
    [0.0, 0.0, 1.0, 1.0, -2.0],
    [1.0, 1.0, 0.0, 1.0, 4.0],
    [1.0, 1.0, 1.0, 2.0, 2.0],
])
_B2 = np.array([1.0, 1.0, 1.0, 2.0, 3.0])

_INTRO = """
When a system has **infinitely many** solutions, we don't list them one by one —
we write them with a formula called the **complete solution**. It has two parts
added together: one **particular solution** — any single point that satisfies
`Ax = b` — plus the **entire null space** of A, the directions you can move
without changing the result. In symbols:

**x = x_particular + (null-space part)**

You already met the null-space part in Vector Spaces: those are the inputs A
sends to zero. Adding any of them to a working solution gives another working
solution, because A turns that added piece into zero and leaves `b` unchanged.
"""

_WHY_BOTH = """
The particular solution pins you to the right "height" — it makes `Ax` equal `b`.
The null-space part lets you slide along every direction that doesn't change the
answer. One solution plus all the ways to move without consequence equals every
solution there is. When the null space is just the zero vector (nothing gets
crushed), the null part disappears and the particular solution is the *only*
solution — that's the one-answer case.
"""


def _rref(M, tol=1e-10):
    """Reduced row echelon form by Gauss-Jordan; returns (R, pivot_columns)."""
    R = M.astype(float).copy()
    rows, cols = R.shape
    pivots = []
    r = 0
    for c in range(cols):
        if r == rows:
            break
        p = r + int(np.argmax(np.abs(R[r:, c])))
        if abs(R[p, c]) < tol:
            continue
        R[[r, p]] = R[[p, r]]
        R[r] = R[r] / R[r, c]
        for i in range(rows):
            if i != r:
                R[i] = R[i] - R[i, c] * R[r]
        pivots.append(c)
        r += 1
    R[np.abs(R) < tol] = 0.0
    return R, pivots


def _solve_parts(A, b):
    """Particular solution (free vars = 0) and one null direction per free var."""
    n = A.shape[1]
    R, pivots = _rref(np.column_stack([A, b]))
    pivots = [c for c in pivots if c < n]
    free = [c for c in range(n) if c not in pivots]
    x_p = np.zeros(n)
    for row, pc in enumerate(pivots):
        x_p[pc] = R[row, n]
    nulls = []
    for f in free:
        v = np.zeros(n)
        v[f] = 1.0
        for row, pc in enumerate(pivots):
            v[pc] = -R[row, f]
        nulls.append(v)
    return R, pivots, free, x_p, nulls


def _g(v) -> str:
    return f"{float(v) + 0.0:g}"


def _col(v) -> str:
    """Plain column vector in LaTeX, compact number format."""
    return r"\begin{bmatrix}" + r" \\ ".join(_g(x) for x in v) + r"\end{bmatrix}"


def _ccol(v, color) -> str:
    """Colored column vector (per entry), compact number format."""
    return (r"\begin{bmatrix}"
            + r" \\ ".join(rf"\color{{{color}}}{{{_g(x)}}}" for x in v)
            + r"\end{bmatrix}")


def _aug_latex(R, pivots, free, n) -> str:
    """[R | b] with pivot columns yellow and free columns blue (per entry)."""
    rows = []
    for row in R:
        cells = []
        for j, val in enumerate(row):
            if j in pivots:
                cells.append(rf"\color{{{_YELLOW}}}{{{_g(val)}}}")
            elif j in free:
                cells.append(rf"\color{{{_BLUE}}}{{{_g(val)}}}")
            else:
                cells.append(_g(val))
        rows.append(" & ".join(cells))
    spec = "c" * n + "|c"
    return r"\left[\begin{array}{" + spec + "}" + r" \\ ".join(rows) + r"\end{array}\right]"


# ---------------------------------------------------------------------------
# Interactive row-reduction workbench (student drives it).
# Column-correct for rectangular / free-variable systems, unlike the square
# back-substitution workbench in Topic 5.5.
# ---------------------------------------------------------------------------

def _parse_factor(s, default=0.0):
    """Accept decimals ('0.5', '-2') and simple fractions ('1/2')."""
    s = str(s).strip()
    if not s:
        return default
    try:
        if "/" in s:
            num, den = s.split("/", 1)
            return float(num.strip()) / float(den.strip())
        return float(s)
    except (ValueError, ZeroDivisionError):
        return default


def _rr_load(key, A, b):
    aug = [[float(v) for v in A[i]] + [float(b[i])] for i in range(len(A))]
    st.session_state[f"{key}_M"] = aug
    st.session_state[f"{key}_orig"] = [row[:] for row in aug]
    st.session_state[f"{key}_log"] = []
    st.session_state[f"{key}_hist"] = []


def _rr_push(key):
    st.session_state.setdefault(f"{key}_hist", []).append(
        [row[:] for row in st.session_state[f"{key}_M"]]
    )


def _rr_commit(key, M, desc):
    st.session_state[f"{key}_M"] = M
    st.session_state.setdefault(f"{key}_log", []).append(desc)


def _rr_pivots(M, n, tol=1e-9):
    """(row, col) of the leading nonzero of each nonzero coefficient row."""
    pivs = []
    for r in range(len(M)):
        lead = next((c for c in range(n) if abs(M[r][c]) > tol), None)
        if lead is not None:
            pivs.append((r, lead))
    return pivs


def _rr_consistent(M, n, tol=1e-9):
    for row in M:
        if all(abs(row[c]) < tol for c in range(n)) and abs(row[n]) > tol:
            return False
    return True


def _rr_one_step(M, n, tol=1e-9):
    """One Gauss-Jordan op toward RREF. Returns (new_M, desc) or (None, None).

    Scans by COLUMN (not diagonal), so it reduces rectangular systems and
    clears entries above off-diagonal pivots correctly.
    """
    M = [row[:] for row in M]
    rows = len(M)
    pr = 0
    for col in range(n):
        if pr >= rows:
            break
        sel = next((r for r in range(pr, rows) if abs(M[r][col]) > tol), None)
        if sel is None:
            continue
        if sel != pr:
            M[pr], M[sel] = M[sel], M[pr]
            return M, f"R{pr + 1} ↔ R{sel + 1}"
        piv = M[pr][col]
        if abs(piv - 1.0) > tol:
            M[pr] = [v / piv for v in M[pr]]
            return M, f"R{pr + 1} → {1 / piv:.4g}·R{pr + 1}"
        for r in range(rows):
            if r != pr and abs(M[r][col]) > tol:
                f = M[r][col]
                M[r] = [a - f * bb for a, bb in zip(M[r], M[pr])]
                sign = "−" if f >= 0 else "+"
                return M, f"R{r + 1} → R{r + 1} {sign} {abs(f):.4g}·R{pr + 1}"
        pr += 1
    return None, None


def _rr_is_reduced(M, n):
    return _rr_one_step(M, n)[0] is None


# --- button callbacks (on_click so edits land before the rerun) ------------

def _rr_apply_cb(key, n):
    M = [row[:] for row in st.session_state[f"{key}_M"]]
    nc = n + 1
    op = st.session_state.get(f"{key}_op", "Add multiple of a row")
    _rr_push(key)
    if op == "Add multiple of a row":
        i = int(st.session_state.get(f"{key}_add_i", "Row 1").split()[1]) - 1
        j = int(st.session_state.get(f"{key}_add_j", "Row 2").split()[1]) - 1
        k = _parse_factor(st.session_state.get(f"{key}_add_k", "-2"), -2.0)
        for c in range(nc):
            M[i][c] += k * M[j][c]
        sign = "+" if k >= 0 else "−"
        desc = f"R{i + 1} → R{i + 1} {sign} {abs(k):.4g}·R{j + 1}"
    elif op == "Swap two rows":
        i = int(st.session_state.get(f"{key}_swap_i", "Row 1").split()[1]) - 1
        j = int(st.session_state.get(f"{key}_swap_j", "Row 2").split()[1]) - 1
        M[i], M[j] = M[j], M[i]
        desc = f"R{i + 1} ↔ R{j + 1}"
    else:  # Scale a row
        i = int(st.session_state.get(f"{key}_scale_i", "Row 1").split()[1]) - 1
        k = _parse_factor(st.session_state.get(f"{key}_scale_k", "1/2"), 0.5)
        for c in range(nc):
            M[i][c] *= k
        desc = f"R{i + 1} → {k:.4g}·R{i + 1}"
    _rr_commit(key, M, desc)


def _rr_step_cb(key, n):
    new_M, desc = _rr_one_step(st.session_state[f"{key}_M"], n)
    if new_M is not None:
        _rr_push(key)
        _rr_commit(key, new_M, desc)


def _rr_run_cb(key, n):
    cur = [row[:] for row in st.session_state[f"{key}_M"]]
    descs = []
    for _ in range(200):
        new_M, desc = _rr_one_step(cur, n)
        if new_M is None:
            break
        cur = new_M
        descs.append(desc)
    if descs:
        _rr_push(key)
        st.session_state[f"{key}_M"] = cur
        st.session_state.setdefault(f"{key}_log", []).extend(descs)


def _rr_undo_cb(key):
    hist = st.session_state.get(f"{key}_hist", [])
    if hist:
        st.session_state[f"{key}_M"] = hist.pop()
        st.session_state[f"{key}_hist"] = hist
        log = st.session_state.get(f"{key}_log", [])
        if log:
            log.pop()


def _rr_reset_cb(key):
    orig = st.session_state.get(f"{key}_orig")
    if orig is not None:
        st.session_state[f"{key}_M"] = [row[:] for row in orig]
    st.session_state[f"{key}_log"] = []
    st.session_state[f"{key}_hist"] = []


def _reduce_panel(key, n):
    """Render the interactive reducer (controls left, live matrix right)."""
    M = st.session_state[f"{key}_M"]
    rows = len(M)
    row_opts = [f"Row {i + 1}" for i in range(rows)]

    left, right = st.columns([1, 1.25], gap="large")

    with right:
        reduced = _rr_is_reduced(M, n)
        color = _YELLOW if reduced else _BLUE
        hl = {(r, c): color for r, c in _rr_pivots(M, n)}
        st.latex(w.aug_array_latex(M, n, highlights=hl))
        if not _rr_consistent(M, n):
            st.error("A row now reads 0 = (nonzero). Use Undo or Reset.")
        elif reduced:
            st.success("Fully reduced — reduced row echelon form reached.")
        log = st.session_state.get(f"{key}_log", [])
        if log:
            st.caption(f"Last: {log[-1]}")
            if len(log) > 1:
                with st.expander(f"All operations ({len(log)})"):
                    for entry in log:
                        st.text(entry)

    with left:
        st.markdown("**Row operations**")
        op = st.radio(
            "Operation",
            ["Add multiple of a row", "Swap two rows", "Scale a row"],
            key=f"{key}_op", horizontal=True,
        )
        if op == "Add multiple of a row":
            c1, c2, c3 = st.columns(3)
            with c1:
                st.text_input("k (e.g. -2 or 1/2)", value="-2", key=f"{key}_add_k")
            with c2:
                st.radio("Source j", row_opts, index=min(1, rows - 1),
                         key=f"{key}_add_j", horizontal=True)
            with c3:
                st.radio("Target i", row_opts, key=f"{key}_add_i",
                         horizontal=True)
        elif op == "Swap two rows":
            c1, c2 = st.columns(2)
            with c1:
                st.radio("Row i", row_opts, key=f"{key}_swap_i",
                         horizontal=True)
            with c2:
                st.radio("Row j", row_opts, index=min(1, rows - 1),
                         key=f"{key}_swap_j", horizontal=True)
        else:
            c1, c2 = st.columns(2)
            with c1:
                st.radio("Row i", row_opts, key=f"{key}_scale_i",
                         horizontal=True)
            with c2:
                st.text_input("Factor k (e.g. 1/2)", value="1/2",
                              key=f"{key}_scale_k")

        ba, bu, br_ = st.columns(3)
        with ba:
            st.button("Apply", key=f"{key}_apply",
                      on_click=_rr_apply_cb, args=(key, n))
        with bu:
            st.button("Undo", key=f"{key}_undo", on_click=_rr_undo_cb,
                      args=(key,),
                      disabled=not bool(st.session_state.get(f"{key}_hist")))
        with br_:
            st.button("Reset", key=f"{key}_reset", on_click=_rr_reset_cb,
                      args=(key,))

        st.markdown("---")
        g1, g2 = st.columns(2)
        with g1:
            st.button("Do one step", key=f"{key}_step",
                      on_click=_rr_step_cb, args=(key, n))
        with g2:
            st.button("Run to reduced form", key=f"{key}_run",
                      on_click=_rr_run_cb, args=(key, n))


def _solution_line_fig(x_p, v):
    """3D plot of the complete solution: the line x_p + t*v, plus the parallel
    null-space line through the origin for contrast."""
    fig = plot.new_figure_3d(rng=6, titles=("x₁", "x₂", "x₃"))
    d = np.asarray(v, float)
    d = d / np.linalg.norm(d)
    s = np.linspace(-4.0, 4.0, 2)
    sol = x_p[:, None] + d[:, None] * s[None, :]
    # the complete solution set (solid)
    fig.add_trace(go.Scatter3d(
        x=sol[0], y=sol[1], z=sol[2], mode="lines",
        line=dict(color=_BLUE, width=6),
        name="all solutions (vary x₂)"))
    # one other sample solution, to show the line really is all of them
    other = x_p + v
    fig.add_trace(go.Scatter3d(
        x=[other[0]], y=[other[1]], z=[other[2]], mode="markers",
        marker=dict(color=_GREEN, size=5, line=dict(color="#e6e6e6", width=1)),
        name="another solution"))
    # the particular solution x_p
    fig.add_trace(go.Scatter3d(
        x=[x_p[0]], y=[x_p[1]], z=[x_p[2]], mode="markers",
        marker=dict(color=_YELLOW, size=6, line=dict(color="#e6e6e6", width=1)),
        name="particular x_p"))
    return fig


_SUBS = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def _xname(i):
    return "x" + str(i + 1).translate(_SUBS)


def _eq_row(coeffs, rhs) -> str:
    """One equation as LaTeX, hiding zero terms and unit coefficients."""
    terms = []
    for j, c in enumerate(coeffs):
        c = float(c)
        if abs(c) < 1e-9:
            continue
        mag = abs(c)
        coeff = "" if abs(mag - 1) < 1e-9 else _g(mag)
        term = coeff + f"x_{{{j + 1}}}"
        if not terms:
            terms.append(("-" if c < 0 else "") + term)
        else:
            terms.append((" - " if c < 0 else " + ") + term)
    if not terms:
        terms = ["0"]
    return "".join(terms) + rf" &= {_g(rhs)}"


def _system_latex(A, b) -> str:
    return (r"\begin{aligned}"
            + r" \\ ".join(_eq_row(A[i], b[i]) for i in range(A.shape[0]))
            + r"\end{aligned}")


def _ref_panel(key, A, b):
    """Show the system again + the student's live reduced matrix, so the
    equations and the RREF stay in sight while solving."""
    n = A.shape[1]
    st.markdown("**The system again:**")
    st.latex(_system_latex(A, b))
    M = st.session_state.get(f"{key}_M")
    if M is not None:
        st.markdown("**Your reduced matrix:**")
        hl = {(r, c): (_YELLOW if _rr_is_reduced(M, n) else _BLUE)
              for r, c in _rr_pivots(M, n)}
        st.latex(w.aug_array_latex(M, n, highlights=hl))


def _particular_solver(key, A, b):
    """Student computes a particular solution (free vars = 0). Returns (ok, x)."""
    n = A.shape[1]
    _, pivots, free, _, _ = _solve_parts(A, b)
    free_set = set(free)
    free_lbls = ", ".join(_xname(f) for f in free) if free else "none"

    info_col, ref_col = st.columns([0.55, 0.45], gap="large")
    with info_col:
        st.markdown(
            "A particular solution is just **one** point that satisfies A x = b. "
            "The recipe:\n\n"
            f"1. Set every **free variable** to 0 (here {free_lbls} = 0).\n"
            "2. Solve each pivot row for its pivot variable — in reduced "
            "form a pivot variable is simply the last number in its row.\n\n"
            "Enter your pivot values (free variables are fixed at 0):"
        )
    with ref_col:
        _ref_panel(key, A, b)

    cols = st.columns(n)
    x = np.zeros(n)
    for i in range(n):
        with cols[i]:
            st.markdown(f"**{_xname(i)}**")
            if i in free_set:
                st.markdown("= 0 (free)")
            else:
                x[i] = st.number_input(
                    _xname(i), value=0.0, step=1.0, format="%.4g",
                    key=f"{key}_ps_{i}", label_visibility="collapsed")

    Ax = A @ x
    if np.allclose(Ax, b):
        st.success(
            "✓ Checks out: A·x = b. "
            f"({', '.join(_g(v) for v in x)}) is a valid particular solution."
        )
        return True, x
    pivot_vals = [x[i] for i in range(n) if i not in free_set]
    if np.allclose(pivot_vals, 0):
        st.info(
            "Enter your pivot values above. Tip: with the free variables at 0, "
            "each pivot row of your reduced matrix reads the value off directly."
        )
        return False, x
    k = int(np.argmax(np.abs(Ax - b)))
    st.warning(
        f"Not yet — equation {k + 1} gives A·x = {_g(Ax[k])}, but it "
        f"should equal b = {_g(b[k])}. Re-check that pivot variable against its "
        "reduced row (free variables stay 0)."
    )
    return False, x


def _null_fillin(key, A, b):
    """Inline parametric fill-in (Example-1 style), generalized to any number of
    free variables. The student types the blue vector that multiplies each free
    variable. Returns (ok, entered_vectors)."""
    n = A.shape[1]
    _, pivots, free, x_p, _ = _solve_parts(A, b)

    st.caption(
        "Fill each blue vector so that A·v = 0 — the null direction that "
        "goes with each free variable (set that free variable to 1 and the "
        "other free variables to 0, then solve the pivots)."
    )

    specs = [0.05, 0.13]
    for _ in free:
        specs += [0.08, 0.16]
    cols = st.columns(specs, gap="small")
    ci = 0
    with cols[ci]:
        st.latex(r"x =")
    ci += 1
    with cols[ci]:
        st.latex(r"\underbrace{" + _col(x_p) + r"}_{\text{particular}}")
    ci += 1
    entered = []
    for idx, f in enumerate(free):
        with cols[ci]:
            st.latex(rf"+\; x_{{{f + 1}}}\!\cdot")
        ci += 1
        with cols[ci]:
            vec = np.zeros(n)
            for i in range(n):
                vec[i] = st.number_input(
                    f"{key}_nf_{idx}_{i}", value=0.0, step=1.0, format="%.4g",
                    key=f"{key}_nf_{idx}_{i}", label_visibility="collapsed")
            entered.append(vec)
        ci += 1

    ok = True
    for f, vec in zip(free, entered):
        Av = A @ vec
        if np.allclose(vec, 0):
            st.info(f"The vector multiplying {_xname(f)} is all zeros — enter "
                    "a nonzero null direction.")
            ok = False
        elif not np.allclose(Av, 0):
            st.warning(f"The vector multiplying {_xname(f)}: A·v = "
                       f"{_fmt_vec(Av)}, not (0, …). Keep adjusting.")
            ok = False
        else:
            st.success(f"✓ The vector multiplying {_xname(f)} is a null "
                       "direction (A·v = 0).")
    if ok and len(entered) > 1 and \
            np.linalg.matrix_rank(np.array(entered)) < len(entered):
        st.warning("Both blue vectors point along the same line — the second "
                   "must be an independent direction to span the whole plane.")
        ok = False
    return ok, entered


def _fmt_vec(v) -> str:
    return "(" + ", ".join(_g(x) for x in np.ravel(v)) + ")"


def _card(color, name, home, dim_txt, desc, basis_vecs):
    if len(basis_vecs):
        basis = ";&nbsp; ".join(_fmt_vec(x) for x in basis_vecs)
    else:
        basis = "only the zero vector"
    st.markdown(
        f"<div style='border-left:4px solid {color};padding:0.1rem 0 0.4rem 0.7rem;"
        "margin-bottom:0.6rem;'>"
        f"<span style='color:{color};font-weight:700;'>{name}</span> "
        f"<span style='color:#9aa;'>&mdash; lives in ℝ<sup>{home}</sup>, "
        f"{dim_txt}</span><br>{desc}<br>"
        f"<span style='color:{color};'>basis: {basis}</span></div>",
        unsafe_allow_html=True,
    )


def _subspaces_block(A):
    """Render the four fundamental subspaces of A, color-coded (Topic 6)."""
    m, n = A.shape
    R, pivots, free, _, nulls = _solve_parts(A, np.zeros(m))
    r = len(pivots)
    col_basis = [A[:, j] for j in pivots]
    row_basis = [R[i, :n] for i in range(r)]
    left_nulls = _solve_parts(A.T, np.zeros(n))[4]

    c1, c2 = st.columns(2)
    with c1:
        _card(_GREEN, "Column space", m, f"dim = r = {r}",
              "Every output <b>b</b> you can reach — all combinations of "
              "A’s columns.", col_basis)
        _card(_PURPLE, "Row space", n, f"dim = r = {r}",
              "All combinations of A’s rows. <b>Perpendicular to the null "
              "space.</b>", row_basis)
    with c2:
        _card(_BLUE, "Null space", n, f"dim = n − r = {n - r}",
              "Inputs A sends to <b>0</b> — slide along these and <b>b</b> "
              "doesn’t change.", nulls)
        _card(_ORANGE, "Left null space", m, f"dim = m − r = {m - r}",
              "Output directions no input can reach. <b>Perpendicular to the "
              "column space.</b>", left_nulls)

    st.markdown(
        f"**Counting.** Columns: $n = r + \\text{{nullity}}$, so "
        f"${n} = {r} + {n - r}$. &nbsp; Rows: $m = r + (\\text{{left-null dim}})$, "
        f"so ${m} = {r} + {m - r}$."
    )
    if r == m:
        st.caption("Here rank = number of rows, so the left null space is just "
                   "{0} and every output is reachable (column space fills ℝ"
                   f"<sup>{m}</sup>).", unsafe_allow_html=True)


def _example_two_55():
    st.divider()
    st.markdown(
        "**Example 2 — a bigger system (5 equations, 5 unknowns) with many "
        "answers.**"
    )
    A2, b2 = _A2, _B2
    n2 = A2.shape[1]
    st.markdown(
        "Five equations and five unknowns, but the rows are **not all "
        "independent** (rows 4 and 5 are built from the first three), so there "
        "is no single answer. Reduce $[A \\mid b]$ and **two** free variables "
        "appear."
    )

    rkey2 = "t06b_comp_wb2"
    if st.session_state.get(f"{rkey2}_M") is None:
        _rr_load(rkey2, A2, b2)
    _reduce_panel(rkey2, n2)

    st.markdown("**Step 1 — solve the particular solution.**")
    ok1 = _particular_solver(rkey2, A2, b2)[0]

    st.markdown("**Step 2 — the null-space part. Fill in the blue vectors:**")
    ok2, nvecs = _null_fillin(rkey2, A2, b2)

    if ok1 and ok2:
        R2, pivots2, free2, x_p2, _ = _solve_parts(A2, b2)
        st.markdown(
            "**The complete solution** — your particular point plus the "
            "null-space plane (two free variables → a 2-D plane of answers):"
        )
        eqc, refc = st.columns([0.55, 0.45], gap="large")
        with eqc:
            terms = r"\underbrace{" + _col(x_p2) + r"}_{\text{particular}}"
            for f, nv in zip(free2, nvecs):
                terms += rf" + x_{{{f + 1}}}" + _ccol(nv, _BLUE)
            st.latex("x = " + terms)
        with refc:
            st.markdown("**Reduced form [A | b]:**")
            st.latex(_aug_latex(R2, pivots2, free2, n2))

    st.markdown("**The four subspaces of this A.**")
    _subspaces_block(A2)


def render_complete():
    # --- Block 1 -- The idea in words ----------------------------------------
    st.markdown(_INTRO)

    st.divider()

    # --- Block 2 -- Example 1 (student fills the null part) ------------------
    st.markdown("**Example 1 — a small system (2 equations, 3 unknowns).**")
    A, b = _A, _B
    m, n = A.shape
    # x_p / nulls are the verified particular + null parts used in Step 2.
    _, _, _, x_p, nulls = _solve_parts(A, b)

    # Problem statement: more unknowns than equations.
    st.markdown(
        "Here is a system with **more unknowns (3) than equations (2)**, so it "
        "has infinitely many solutions. Reduce the augmented matrix "
        "$[A \\mid b]$ yourself with the row operations, just as in Lesson 5."
    )
    st.latex(_system_latex(A, b))

    rkey = "t06b_comp_wb"
    if st.session_state.get(f"{rkey}_M") is None:
        _rr_load(rkey, A, b)
    _reduce_panel(rkey, n)

    # --- Step 1: the student solves the particular solution ----------------
    st.markdown("**Step 1 — solve the particular solution.**")
    _particular_solver(rkey, A, b)

    st.markdown("**Step 2 — the null-space part. Fill in the blue vector:**")
    # Constrain to the left part so the pieces cluster instead of spanning the page.
    outer = st.columns([0.62, 0.38])
    with outer[0]:
        # tight inner columns for the equation pieces (small ratios, no big gaps)
        p = st.columns([0.16, 0.26, 0.24, 0.34], gap="small")
        with p[0]:
            st.latex(r"x =")
        with p[1]:
            st.latex(r"\underbrace{" + _col(x_p) + r"}_{\text{particular}}")
        with p[2]:
            st.latex(r"+\, x_2\!\cdot")
        with p[3]:
            v0 = st.number_input("top", value=0.0, step=1.0,
                                 key="t06b_comp_v0", label_visibility="collapsed")
            v1 = st.number_input("middle", value=0.0, step=1.0,
                                 key="t06b_comp_v1", label_visibility="collapsed")
            v2 = st.number_input("bottom", value=0.0, step=1.0,
                                 key="t06b_comp_v2", label_visibility="collapsed")
    st.caption("Type the three numbers of the null-space direction (the blue vector).")

    # live check (no button -- updates as they type)
    v = np.array([v0, v1, v2], float)
    Av = A @ v
    if np.allclose(v, 0):
        st.info("All zero -- the zero vector is always in the null space, but find a "
                "NONZERO direction.")
    elif np.allclose(Av, 0):
        st.success(f"Correct! A sends ({_g(v0)}, {_g(v1)}, {_g(v2)}) to (0, 0).")
        eqcol, refcol = st.columns([0.55, 0.45], gap="large")
        with eqcol:
            st.latex(
                r"x = \underbrace{" + _col(x_p) + r"}_{\text{particular}}"
                r" + \underbrace{x_2" + _ccol(v, _BLUE) + r"}_{\text{null space}}"
            )
            st.markdown(
                "One free variable, so the null space is a 1-dimensional line. "
                "Any nonzero multiple of "
                f"({', '.join(_g(x) for x in nulls[0])}) is a valid direction."
            )
        with refcol:
            Rc, pc, fc, _, _ = _solve_parts(A, b)
            st.markdown("**Reduced form [A | b]:**")
            st.latex(_aug_latex(Rc, pc, fc, n))
        gc1, gc2 = st.columns([0.6, 0.4], gap="large")
        with gc1:
            st.plotly_chart(_solution_line_fig(x_p, v), width="stretch")
        with gc2:
            st.markdown(
                "The **blue line** is every solution. The **yellow dot** is the "
                "particular solution x_p; the **green dot** is another solution "
                "further along the line."
            )
    else:
        st.error(f"Not yet: A sends ({_g(v0)}, {_g(v1)}, {_g(v2)}) to "
                 f"({_g(Av[0])}, {_g(Av[1])}), not (0, 0).")

    st.markdown("**The four subspaces of this A.**")
    _subspaces_block(A)

    # --- Block 3 -- Example 2: a 5x5 with many answers ----------------------
    _example_two_55()

    st.divider()

    # --- Block 4 -- Why both parts -------------------------------------------
    st.markdown(_WHY_BOTH)
