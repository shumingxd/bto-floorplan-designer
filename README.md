# BTO Floor Plan Designer

A Python program that lets you build, label, save and reload HDB BTO-style
floor plans using nothing but the standard library's **Turtle** graphics
module — no `tkinter`, `matplotlib`, classes, or image files. Every wall,
door, window, staircase and dimension line is generated geometrically by its
own function, so plans scale cleanly to any size or window.

Built for **MA1008 Introduction to Computational Thinking** (NTU) — graded **A+**.

![2-room flat](screenshots/2room-flat.png)

## What it does

- A full mouse-and-popup editor lives *inside* the Turtle window itself: a
  button panel on the right, click-to-place drawing, and `textinput()`
  dialogs for entering each feature's size and position in millimetres.
- **24 feature types**: structural/non-structural/gable walls, 6 door and
  window variants, staircases, floor-level steps, laundry racks, curved
  walls (for rounded corners and balconies), filled rooms with automatic
  area calculation, dimension lines, labels, and more.
- **Auto-fit zoom** — any plan, at any window size, fills the drawing area
  without stretching or scrolling.
- A live **legend** (only the room types actually used), a **scale bar**,
  and a running **total floor area**.
- Plans are stored as plain-text `.txt` files (one feature per line) that
  are easy to hand-edit, with `#` comments and `_` for spaces.
- Bad input never crashes the program — the message line explains the
  problem and asks again.

## Running it

Requires Python 3 (Turtle is part of the standard library — no installs needed).

```bash
python bto_floorplan.py
```

Then:
- **Open** → type `plan1` or `plan2` to load one of the two sample plans.
- Pick a feature on the right, click the plan where it goes, then type its
  size/angle values into the popup.
- **Undo**, **Delete** (click the feature), **Save**, **New**, **Grid**, and
  **Help** are all on the panel too.

## Sample plans

| 2-room flat (`plan1.txt`) | 5-room improved flat (`plan2.txt`) |
|---|---|
| ![2-room flat](screenshots/2room-flat.png) | ![5-room flat](screenshots/5room-flat.png) |

The 5-room plan uses curved walls (`CWALL`/`CSWALL`) for the balcony arc and
rounded bedroom corners — a feature the brief explicitly says isn't required.

![Help overlay](screenshots/help-overlay.png)

## Why it's built this way

A few of the choices here aren't the first thing most people would reach
for on this brief, so it's worth saying why:

- **The whole interface lives inside the Turtle canvas** — button panel,
  legend, scale bar, popup inputs — instead of a separate console menu.
  The module's grading rubric gives marks specifically for a user-friendly
  interface, so the interaction model was built to go after that directly
  rather than default to a text-menu loop.
- **Values are entered in two steps** — click the plan to fix the position,
  then type the rest (width, height, angle, swing...) into a `textinput()`
  popup — rather than something fully mouse-driven like drag-to-size or
  drag-to-move. A fully-dragged interface would have meant a lot more
  interaction-handling code for marks that, past a point, stop adding much
  to the score — so the click-then-type split was the deliberate stopping
  point between "clearly better than typing raw coordinates" and "not worth
  the extra build time."
- **Curved walls (`CWALL`/`CSWALL`) aren't modelled on a specific real BTO
  unit** — they were added as an extra feature beyond the brief's orthogonal
  requirement, used in `plan2.txt` for the balcony arc and the two rounded
  bedroom corners.
- **Undo removes one item at a time, and there's no "move" tool** — moving
  a feature means deleting it and placing it again. This is how the
  interaction model turned out rather than a feature that was actively
  decided against; it's listed under Limitations below.

## How it works

**Three coordinate systems, one list of lists.** A plan is just a Python
list of items like `["SWALL", 0, 0, 200, 3200]` — the exact same structure
is used in memory, written to a `.txt` file, and read back. On screen,
world coordinates are in millimetres (`T.setworldcoordinates`, reset by
`fit_window()` on every redraw), while the button panel and legend are laid
out in **screen pixels measured from the window's top-left corner**
(`px()` / `to_pixels()`), so they stay a fixed on-screen size no matter how
far a plan is zoomed.

**One function per feature, dispatched by code.** `draw_feature()` is an
`if`/`elif` chain keyed on the item's code string (`"SWALL"`, `"SDOOR"`,
`"ROOM"`, ...), each calling a small dedicated function (`structural_wall`,
`swing_door`, `room`, ...) built from the shared primitives `line()`,
`outline_rect()`, `filled_rect()` and `arc()`. `draw_plan()` draws in three
passes — all `ROOM` fills first, then everything else on top of them, then
the `TITLE` last — so walls and doors are never hidden under a room's
floor colour.

**One validator, two callers.** `values_make_sense()` plus `bad_item()`
check that an item's values are sensible *and* that it can actually be
drawn (wrapped in a bare `try/except`, so any runtime error during a
test-draw is caught too). The same pair of functions validates a line from
an opened `.txt` file and a value typed into a popup — so loading a file
and drawing interactively can never disagree about what counts as valid.

**Auto-fit zoom** — the part that took the most work to get right. Every
feature type reports its own key points through `feature_points()`
(rectangles: two corners; doors/windows: hinge plus the two arc ends via
`point_on_circle()`; curved walls: 19 sampled points along both the inner
and outer radius; `DIM` and `LABEL` pad out extra space so numbers and
label text don't get clipped). `plan_bounds()` folds all of that into one
bounding box, and `fit_window()`:

1. takes `k` (millimetres per pixel) as the *tighter* of the width-fit and
   height-fit ratios, so the plan never gets stretched out of proportion;
2. adds a 15% margin on top of that;
3. centres the plan's bounding box in the space left of the legend column;
4. calls `T.setworldcoordinates()` with the result.

The same `feature_points()` data is reused to hit-test a click for
**Delete** (`inside_item()`), so the "what did you click on" logic and the
"how big is this plan" logic are the same code.

## Data file format

One feature per line: a code, then its values in millimetres.

```
SWALL 0 0 200 3200        # structural wall: x y width height
NWALL 0 3000 3200 200     # non-structural wall: x y width height
SWIN  3000 800 200 1500   # sliding window: x y width height
SDOOR 1000 200 900 0 1    # swing door: hinge x y, width, angle, swing (1/-1)
ROOM  200 200 2800 2800 BEDROOM #DDEBF7   # x y width height name colour
DIM   0 -500 3200 -500    # dimension: from (x1,y1) across to (x2,y2)
```

Rules: `#` starts a comment, blank lines are skipped, `_` stands in for a
space in any text field (`TITLE 2-ROOM_FLAT`), `ROOM` ends with a hex
colour and a name of `-` means "another piece of an already-named room"
(used for L-shaped rooms), `STEP` gets `DROP` appended automatically, and
`.txt` is added to a filename if you leave it off. See
[`plan1.txt`](plan1.txt) and [`plan2.txt`](plan2.txt) for full examples.

## Strengths and limitations

**Strengths:** one function per feature, a two-step click-then-type input
flow aimed at the interface marks, automatic window fitting at any size, a
hand-editable data format, and input validation shared between loading and
drawing so the program can't be crashed by bad input.

**Limitations:** walls run only horizontally or vertically (curved walls
and straight edge lines are the exceptions); a feature can't be moved once
placed — deleting and re-adding is the only way; undo removes one item at
a time with no redo; one plan open at a time.

---

*Archived coursework from MA1008 (NTU), submitted as a graded individual
assignment. Shared here as a personal portfolio reference — please don't
submit this as your own work for the same or a similar assignment.*
