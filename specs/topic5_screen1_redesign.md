# Build Spec — Topic 5 (Linear Systems): block 0 rewrite + Example 1 redesign

> **For the builder (Claude Code):** edits to `topics/t05_systems/__init__.py`
> (shared block 0 + the how-to box + the Example-1 preset style) and
> `topics/t05_systems/example_one.py` (the first screen). Follow `CLAUDE.md`.
> Reuse the engine (`engine/widgets.py`, `engine/plotting.py`). Student-facing
> text below is final copy — implement it verbatim, don't reword. Straight ASCII
> quotes in code. No `use_container_width` (use `width="stretch"`).

## Scope (what changes, what doesn't)

- **Block 0** (the shared intro shown on every Topic 5 screen): rewritten to teach
  what a linear equation is, and to fix the stray `Ax = r` → `Ax = b`.
- **How-to box**: the `st.expander("How to use this screen")` + its `HOWTO`
  string are **deleted**.
- **Example 1** (`example_one.py`, the first screen): preset dropdown → horizontal
  radio; inputs re-laid as a horizontal `A · x = b` equation with compact
  matrices; a "what to look for" line added; the redundant lower `A =…, b =…`
  LaTeX block removed; a one-line pointer to Example 5 for the 3D version.
- **No change** to Examples 2–5 in this spec. (3D "three outcomes" already lives
  in Example 5 · 3D: three planes — we point to it, we do not duplicate it.)

---

## Block 0 — new shared OVERVIEW (verbatim, final — user-authored)

Replace the current `OVERVIEW` string in `__init__.py` with this. It still renders
once at the top of `render()` via `st.markdown(OVERVIEW)`. Lead with a bold
heading line **WHAT MAKES AN EQUATION LINEAR?**

> **WHAT MAKES AN EQUATION LINEAR?**
>
> The equation unknowns are only **scaled by numbers and added**. Examples of
> linear equations: x1 + x2 - 4x3 = 14,  a - 2b - 12c = 0. Every linear equation
> graphs as a straight **line** or flat **plane**. That scale-and-add pattern is
> called a **linear combination**.
>
> In linear equations the unknowns are **never multiplied together**, and the
> unknowns are **not raised to powers or put inside functions**. Examples of
> non-linear equations are: x² + y = 6 (x is not to the 1st power), xy = 6 (cannot
> multiply the unknowns together), sin(x) = y (unknown inside a function), 3/x = y
> (dividing by an unknown — that's x to the -1 power) — these will graph as
> **curves**, so the row/column-picture story breaks down.
>
> A **linear system** stacks several such equations into **Ax = b**, and matrix
> multiplication is built from those same two moves — each row of A·x scales the
> unknowns and adds them — so **one row of Ax = b is one linear equation**. The
> question is always: *what input x produces the output b?* The answer is exactly
> one solution, none, or infinitely many.
>
> You can see why two ways: the **row picture** (each equation is a line or plane;
> solutions are where they meet) and the **column picture** (which combination of
> A's columns builds b?).
>
> *(We can picture systems with up to 3 unknowns. For bigger ones — six, or six
> thousand — there's a systematic method that doesn't rely on a drawing. That's
> the next topic.)*

**Encoding note for the builder:** use ASCII hyphen-minus for the arithmetic
signs (`- 4x3`, `2b - 12c`, `-1 power`). The superscript `²` and em-dashes `—`
are fine (already used across the repo); the curly-quote check should still come
back 0 (no smart quotes/apostrophes — `that's`, `A's` use straight apostrophes).

## How-to box — delete

Remove the `HOWTO = """..."""` constant and the
`with st.expander("How to use this screen"): st.markdown(HOWTO)` block in
`render()`. Nothing replaces it.

---

## Example 1 (`example_one.py`) — redesign

### Preset selector → horizontal radio

Replace `st.selectbox("Preset", list(_E1_PRESETS), key="t05e1_preset")` with
`st.radio("Preset", list(_E1_PRESETS), horizontal=True, key="t05e1_preset")`.
Keep the existing preset-load logic (`t05e1_last` guard, `set_matrix_state`,
`set_vector_state`) unchanged.

### "What to look for" line (verbatim, directly under the radio)

> These three presets look almost identical — watch how one changed number flips
> the outcome between one solution, none, and infinitely many.

### Inputs re-laid as a horizontal A · x = b equation

Replace the stacked
`editable_matrix(... "Coefficients A")` + `vector_editor(... "Right side b")`
with a single horizontal row of tight columns, so it reads as the equation:

**A =** ⎡..⎤  **·**  ⎡x₁ x₂⎤ᵀ  **=**  **b =** ⎡..⎤

- Use `st.columns` with small width ratios so the pieces cluster on the left and
  the boxes stop dominating (e.g. `st.columns([0.34, 0.04, 0.16, 0.04, 0.24, 0.18])`
  — tune so A, the dot, x, the equals, and b sit on one line without wrapping).
- **A**: `w.editable_matrix("t05e1_A", 2, label="A", compact=True)` in the first
  column. (compact=True gives the narrow bracket + tight cells.)
- **·**: a centered middle-dot (`st.latex(r"\cdot")` or styled markdown) in a thin
  column.
- **x (middle, SYMBOLS not numbers)**: a static column vector of the unknown
  **symbols** rendered with `st.latex(r"\begin{bmatrix} x_1 \\ x_2 \end{bmatrix}")`.
  It is NOT an input and NOT the solved value — the solved x appears in the
  outcome meter below.
- **=**: a centered equals in a thin column (`st.latex(r"=")`).
- **b**: `w.editable_matrix("t05e1_b", rows=2, cols=1, label="b", compact=True)` as
  a compact editable column. NOTE: switch b from `vector_editor` to a compact
  column `editable_matrix` so it visually matches A and lines up as the RHS. The
  preset loader must still populate it — `set_matrix_state("t05e1_b", b_p.reshape(-1,1))`
  (b_p is a length-2 vector in `_E1_PRESETS`; reshape to a 2×1). Read it back as a
  2-vector for `_classify`: `b = w.editable_matrix("t05e1_b", rows=2, cols=1,
  label="b", compact=True).reshape(-1)`.

> **BUILDER:** verify the column-width ratios render on one line at the app's
> normal width (the matrices are ~2 cells wide each). Adjust ratios if A·x=b wraps.
> Keep vertical alignment reasonable — the ·, x, and = should sit mid-height
> against the 2-row matrices; a small top padding via a styled markdown span is
> fine if `st.latex` sits too high.

### Graphs — unchanged

The row-picture and column-picture `st.columns(2)` block stays exactly as it is
(reads A and b the same way). Only the input layout above it changed.

### Remove the redundant lower LaTeX

Delete the
`st.latex(r"A = " + w.bmatrix(A) + r"\;,\quad b = " + w.bmatrix(b.reshape(-1,1)))`
line near the bottom — the equation is now shown live by the input row at the top.
**Keep** the `det(A)` line and the `x = A⁻¹b` / rank explanation lines, and keep
the existing `_render_outcome(...)` call and the "Same system, two views" blockquote.

### Pointer to the 3D version (verbatim, one line, after the blockquote)

> *Want three unknowns? Example 5 · 3D: three planes shows these same three
> outcomes in 3D.*

---

## Acceptance checklist

- [ ] Block 0 renders the new linear-equation text on every Topic 5 screen; no
      stray `Ax = r` anywhere in `__init__.py`.
- [ ] The "How to use this screen" expander is gone.
- [ ] Example 1 preset is a horizontal radio; presets still load A and b.
- [ ] Example 1 inputs read left-to-right as `A · [x₁;x₂] = b` on one line, with A
      and b as compact matrices and x as static symbols; b is a compact 2×1.
- [ ] `_classify` still receives b as a length-2 vector (reshape handled).
- [ ] The "what to look for" line and the Example-5 pointer render verbatim.
- [ ] The redundant lower `A =…, b =…` LaTeX block is removed; det / solution /
      rank lines and the outcome meter remain.
- [ ] Row and column pictures unchanged and still correct for every preset.
