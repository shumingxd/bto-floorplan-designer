# BTO Floor Plan Designer

A Python program that lets you build, label, save and reload HDB BTO-style
floor plans using nothing but the standard library's **Turtle** graphics
module — no `tkinter`, `matplotlib`, classes, or image files. Every wall,
door, window, staircase and dimension line is generated geometrically by its
own function, so plans scale cleanly to any size.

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
- **Auto-fit zoom** — any plan, at any size, fills the window without
  stretching or scrolling.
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
rounded bedroom corners — a feature the brief explicitly says isn't required,
added here as a bonus.

![Help overlay](screenshots/help-overlay.png)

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

See [`plan1.txt`](plan1.txt) and [`plan2.txt`](plan2.txt) for full examples,
and [`Report.pdf`](Report.pdf) for the complete feature reference, data file
syntax and design notes (student ID redacted).

## Project constraints (as set by the brief)

- Turtle only for graphics — no `tkinter`, `matplotlib`, `plotly`, `pygame`.
- No `class`, `lambda`, or `eval()`.
- No `numpy` or `json`.
- Orthogonal features only were required; curved walls were added as a
  bonus, beyond what the brief asked for.

## Strengths and limitations

**Strengths:** one function per feature, a two-step click-then-type input
flow, automatic window fitting at any size, a hand-editable data format, and
input validation that never lets the program crash.

**Limitations:** walls run only horizontally or vertically (curves and
straight edge lines are the exception); features are placed by typed values
rather than drag-and-drop; a feature can't be moved once placed (delete and
re-add instead); undo is single-level.

---

*Archived coursework from MA1008 (NTU), submitted as a graded individual
assignment. Shared here as a personal portfolio reference — please don't
submit this as your own work for the same or a similar assignment.*
