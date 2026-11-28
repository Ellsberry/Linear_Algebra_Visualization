# Build Spec — Topic 6, Screen 4: Row Space (rework)

> **For the builder (Claude Code):** rework `topics/t06_spaces/screen_row.py`.
> Follow `CLAUDE.md`. Reuse the engine (`engine/plotting.py` — `new_figure_3d`,
> `add_plane_3d`; `engine/widgets.py`) and `space_workbench.py`. Student-facing
> text below is final copy unless it says "reuse". Per-entry color inside any
> bmatrix. No `use_container_width` → `width="stretch"`. Captions that are
> explanatory read-off prose use `st.markdown` (white), NOT `st.caption` (dim).

`TITLE` unchanged: selector label stays `"4 · Row space and the counting rule"`.

## Scope / what changes

This reorders the screen around a **definition first**, inserts a **NEW forces
example** (Block 2) that makes the row space visible and shows **row space ⟂ null
space**, keeps the existing 4×4 interactive workbench as the **general method**,
and **shrinks the counting rule to its first half only** (rank + nullity = n) with
a single example. The heavy multi-matrix counting cards are **removed from this
screen** and move to Screen 6 later (do NOT edit `screen_together.py` in this spec).

New block order: **1 Definition → 2 Forces example + orthogonality → 3 Reduce-it-
yourself (4×4) → 4 Counting rule (first half) → 5 Closing.**

## Reuse / move / remove map

- **REUSE as-is:** `_INTRO` (becomes Block 1); the current Block-0 4×4
  `space_workbench` + color-coded reduced-form read-off + the two white-markdown
  captions we just fixed + the "any rule = r₁[...] + r₂[...]" row-space LaTeX
  (becomes Block 3); `_CLOSING` (Block 5, with one added sentence).
- **REMOVE from this screen** (they move to Screen 6 in a later step): the
  `_LOGISTICS_TWO_PLANS_TEXT` block and its two rule-cards; `_RULE_TEXT`'s
  three-card example set — specifically the Smoothie and Circuit `_rule_card`s and
  the Logistics two-plans cards, plus the "Smoothie general solution" LaTeX. Delete
  the now-unused constants (`_LOGISTICS_TWO_PLANS_TEXT`, `_ONE_PLAN_*`,
  `_MANY_PLANS_*`, `_SMOOTHIE_*`, `_CIRCUIT_*`) and the `_rule_card` helper if
  nothing else uses it. Keep a short written statement of the counting rule (see
  Block 4).
- **NEW:** Block 2 (forces example + row⟂null + 3-D perpendicular picture); Block 4's
  single forces example.

---

## Block 1 — Definition (reuse `_INTRO`)

Render `_INTRO` unchanged as the opening block (row = one rule; row space = every
rule you can mix = span of the rows; redundant rows add nothing; rank = number of
genuinely different rows = pivot count). Lead the screen with it.

## Block 2 — See the row space: the forces matrix, and why it's ⟂ the null space (NEW)

Same matrix the student met on the Null screen: **A = [[4,4,4],[7,7,7],[9,9,9]]**.

Left column (text + math):
- Intro (verbatim): "**You already met this matrix.** On the Null space screen,
  these three rows were three force-balance experiments. Look at the rows
  themselves now: (4,4,4), (7,7,7), (9,9,9) are all multiples of **(1,1,1)**. Mixing
  them can only ever give another multiple of (1,1,1), so the **row space is a
  single line** — the line along (1,1,1). Three rows, but only **one** is genuinely
  different: the **rank is 1**."
- Show `A = [matrix]` and, below it, the row-space line in parametric form:
  `row space = r·(1, 1, 1)` with the (1,1,1) part purple (`#9775fa`).
- Orthogonality (verbatim, its own bolded paragraph): "**The row space is
  perpendicular to the null space.** Here is the one-line reason. A vector x is in
  the null space exactly when A·x = 0 — and each entry of A·x is one row dotted with
  x. So A·x = 0 says **every row of A is perpendicular to x**. Every row ⟂ every
  null vector, so the whole **row space ⟂ null space**. For this matrix: the row
  space is the line (1,1,1), and the null space was the plane F₁+F₂+F₃=0 — and
  (1,1,1) is exactly the direction perpendicular to that plane (its normal)."

Right column (3-D graph, `new_figure_3d(rng=4, titles=("F₁","F₂","F₃"))`):
- The null plane `plot.add_plane_3d(fig, 1, 1, 1, 0, "#4dabf7", "null space: the plane F₁+F₂+F₃=0")`
  (faint blue — same plane as the Null screen).
- The **row-space line** along (1,1,1), purple: a `go.Scatter3d` line from
  (-3,-3,-3) to (3,3,3), `line=dict(color="#9775fa", width=7)`, name
  "row space: the line (1,1,1)", with a small text label "(1,1,1)" near one end.
- Caption (`st.markdown`, white, verbatim): "The purple line (the row space) pokes
  straight through the blue plane (the null space) at a right angle. Row space ⟂
  null space — the same matrix, its two input-side spaces, perpendicular. Both are
  infinite; we draw finite pieces."
- **No workbench here** — the student already reduced this matrix on the Null
  screen. This block is read-off + picture only.

## Block 3 — Compute it in general: reduce it yourself (reuse current Block 0)

Keep the existing interactive exactly as it is today, just moved to this position:
the "**Reduce it yourself: find the row space.**" prompt, the 4×4
`space_workbench("t06_row_wb", 4, ...)` seeded with
`[[1,2,1,1],[1,3,2,4],[2,5,3,5],[0,1,1,3]]`, the color-coded reduced-form LaTeX
(nonzero rows purple, zero rows gray), the two white-markdown read-off captions
(the "Purple = … / rows from the REDUCED" one and the "Two nonzero rows … rank 2"
one), and the "any rule = r₁[1 0 −1 −5] + r₂[0 1 1 3]" row-space LaTeX. Add a short
lead sentence tying it to Block 2: "The forces matrix had rank 1 — one line. Most
matrices have more. Here is the general move on a bigger one: reduce, and the
nonzero rows that survive are the row space."

## Block 4 — The counting rule, first half (shrunk; single forces example)

Replace the old counting-rule block (and its Logistics/Smoothie/Circuit cards) with
a tight statement plus ONE example.

Statement (verbatim): "**The counting rule (first half).** Every column (unknown)
is either pinned down by a genuinely different rule or left free — never both,
never neither. So: **(rank) + (number of free variables) = (number of columns).**
Rank is what the **row space** counts; the free variables are what the **null
space** counts. You now have both."

Single example — the forces matrix (verbatim): "For the forces matrix A =
[[4,4,4],[7,7,7],[9,9,9]]: the row space is 1-dimensional, so **rank = 1**; the null
space was the plane, so **2 free variables (nullity = 2)**; and there are **3
columns**. 1 + 2 = 3. ✓"

Pointer (verbatim, one line): "That is the input-side count. There is a matching
output-side count (rows = rank + left-null-space dimension) — you'll meet the left
null space next, and the full four-space accounting, with worked examples, comes on
the *all four spaces* screen."

> **BUILDER:** the Logistics / Smoothie / Circuit worked cards are intentionally
> NOT here anymore — they are being moved to Screen 6 (`screen_together.py`) in a
> separate task. Just delete them from this screen; do not reproduce them.

## Block 5 — Closing (reuse `_CLOSING`, add one sentence)

Keep `_CLOSING`, and append one sentence: "You've now seen one orthogonal pair —
**row space ⟂ null space**, both living in the input space. The next screens add the
fourth space (the left null space) and its partner relation, then put all four, and
both orthogonal pairs, on one matrix."

---

## Verified math (do not change)

- A = [[4,4,4],[7,7,7],[9,9,9]] reduces to [[1,1,1],[0,0,0],[0,0,0]]; surviving row
  (1,1,1); **rank 1**; row space = line span{(1,1,1)}.
- Null space = plane F₁+F₂+F₃=0, **dim 2**; basis (−1,1,0),(−1,0,1).
- rank + nullity = 1 + 2 = 3 = columns. ✓
- Row space (1,1,1) is the normal to the null plane ⇒ row space ⟂ null space. ✓

## Acceptance checklist

- [ ] Block order is Definition → Forces/orthogonality → 4×4 workbench → counting
      (first half) → closing.
- [ ] Block 2 renders A, the purple row-space line form, the row⟂null paragraph, and
      a 3-D graph showing the blue null plane with the purple (1,1,1) line
      perpendicular through it; all explanatory captions are white markdown.
- [ ] Block 3 is the existing 4×4 `space_workbench` + read-off, unchanged, just
      repositioned, with the new lead sentence.
- [ ] Block 4 states the first-half counting rule with ONLY the forces example
      (1 + 2 = 3) and the one-line pointer; no Logistics/Smoothie/Circuit cards.
- [ ] The removed constants and the `_rule_card` helper (if unused) are deleted; the
      file has no leftover references.
- [ ] `_INTRO` and `_CLOSING` reused; `_CLOSING` has the added orthogonal-pair line.
