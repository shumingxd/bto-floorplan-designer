import turtle as T
import math

# ---------------------------------------------------------------
# SETUP
# ---------------------------------------------------------------
WIN_W = 1000                       # window width in pixels (plan square on the left + button strip on the right)
WIN_H = 700                        # window height in pixels

def setup_window():
    T.setup(WIN_W, WIN_H)
    T.setworldcoordinates(0, 0, 10000, 7000)
    T.tracer(0)
    T.hideturtle()

# ---------------------------------------------------------------
# BASIC TOOLS  (every one takes a colour, default black)
# ---------------------------------------------------------------
def line(x1, y1, x2, y2, colour="black"):
    # Draw a thin straight line from (x1, y1) to (x2, y2).
    T.pu()
    T.color(colour)
    T.goto(x1, y1)
    T.pd()
    T.goto(x2, y2)
    T.pu()

def outline_rect(x, y, w, h, colour="black"):
    # Draw the outline of a rectangle. (x, y) = bottom-left corner.
    line(x,     y,     x + w, y,     colour)     # bottom
    line(x + w, y,     x + w, y + h, colour)     # right
    line(x + w, y + h, x,     y + h, colour)     # top
    line(x,     y + h, x,     y,     colour)     # left

def filled_rect(x, y, w, h, colour="black"):
    # Draw a filled rectangle with a thin outline. (x, y) = bottom-left corner.
    T.pu()
    T.goto(x, y)
    T.pd()
    T.color(colour)
    T.begin_fill()
    T.goto(x + w, y)
    T.goto(x + w, y + h)
    T.goto(x, y + h)
    T.goto(x, y)
    T.end_fill()
    T.pu()

def arc(cx, cy, r, start, extent, colour="black", steps=30):
    # Part of a circle made of short straight lines.
    # start = starting angle (degrees), extent = degrees to sweep (+ anticlockwise, - clockwise)
    T.pu()
    T.color(colour)
    for i in range(steps + 1):
        a = (start + extent * i / steps) * math.pi / 180    # degrees -> radians
        T.goto(cx + r * math.cos(a), cy + r * math.sin(a))
        T.pd()                                             # pen down after the first point
    T.pu()

def point_on_circle(cx, cy, r, angle): #find coordinates on a circle
    a = angle * math.pi/ 180 # degree to rads
    return cx + r *math.cos(a), cy + r * math.sin(a) #x and y coordinates

def dashed_line(x1, y1, x2, y2, colour="black", dash=80):
    # Draw a dotted/dashed line: short pieces with gaps, each 'dash' mm long.
    length = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)  # length of the line (Pythagoras: across² + up²)
    pieces = max(1, int(length / dash))             # how many pieces fit (at least 1, so short lines still draw)
    for i in range(0, pieces, 2):                   # i = 0, 2, 4 ... → every second piece is drawn, the rest are gaps
        t1 = i / pieces                             # where this piece STARTS, as a fraction of the line (0 = start, 1 = end)
        t2 = min(i + 1, pieces) / pieces            # where this piece ENDS, as a fraction (min = never past the end)
        line(x1 + (x2 - x1) * t1, y1 + (y2 - y1) * t1,   # start point: go fraction t1 of the way from (x1, y1) to (x2, y2)
             x1 + (x2 - x1) * t2, y1 + (y2 - y1) * t2,   # end point: go fraction t2 of the way
             colour)                                # draw this one short piece

def dashed_arc(cx, cy, r, start, extent, colour="black", steps=18):
    # Draw a dotted arc: like arc(), but the pen is only down on every second step.
    T.color(colour)                                 # set the colour once
    for i in range(steps):                          # i = 0, 1, 2 ... 17 → the arc is cut into 18 equal pieces
        a1 = (start + extent * i / steps) * math.pi / 180        # angle where piece i STARTS (degrees → radians)
        a2 = (start + extent * (i + 1) / steps) * math.pi / 180  # angle where piece i ENDS (one piece further round)
        if i % 2 == 0:                              # % 2 = remainder after dividing by 2: 0 for even i → draw it
            line(cx + r * math.cos(a1), cy + r * math.sin(a1),   # start point on the circle: centre + r in direction a1
                 cx + r * math.cos(a2), cy + r * math.sin(a2),   # end point on the circle: centre + r in direction a2
                 colour)                            # draw this short piece; odd pieces are skipped = gaps

def write_text(x, y, text, size=8, align="center", colour="black", style="normal"): # Write text at (x, y). align = "left", "center" or "right". style = "normal" or "bold".
    T.pu()
    T.goto(x, y)
    T.color(colour)
    T.write(text, align=align, font=("Arial", size, style))

# ---------------------------------------------------------------
# FEATURES - one function per feature type
# ---------------------------------------------------------------

def structural_wall(x, y, w, h, colour="black"):
    filled_rect(x, y, w, h, colour)

def nonstructural_wall(x, y, w, h, colour="black"):
    outline_rect(x, y, w, h, colour)

def gable_wall(x, y, w, h, colour="black"): # Gable-end wall: a thin rectangle inside the wall's rectangle.
    outline_rect(x, y, w, h, colour)               # the wall itself
    END = 200                                      # inner rectangle stops 200 mm from each end
    if h > w:                                      # vertical wall
        iw = w / 5                                 # inner rectangle is 1/5 of the thickness
        outline_rect(x + (w - iw) / 2, y + END, iw, h - 2 * END, colour)
    else:                                          # horizontal wall
        ih = h / 5
        outline_rect(x + END, y + (h - ih) / 2, w - 2 * END, ih, colour)

def swing_door(hx, hy, width, angle, swing, colour="black"): # Swing door: a quarter-circle arc + the door leaf in its open position.
    # (hx, hy) = hinge point, width = door width
    # angle = direction the CLOSED door points from the hinge, (0 = right, 90 = up, 180 = left, 270 = down)
    # swing = 1 opens anticlockwise, -1 opens clockwise
    open_angle = angle + 90 * swing
    arc(hx, hy, width, angle, 90 * swing, colour)              # the swing path
    a = open_angle * math.pi / 180
    line(hx, hy, hx + width * math.cos(a), hy + width * math.sin(a), colour)   # the leaf


def dotted_door(hx, hy, width, angle, swing, colour="black"): # same as swing_door, but dotted.
    # Swing door not provided: the same as swing_door, but dotted.
    dashed_arc(hx, hy, width, angle, 90 * swing, colour)         # dotted swing path
    ex, ey = point_on_circle(hx, hy, width, angle + 90 * swing)  # end of the open door
    dashed_line(hx, hy, ex, ey, colour)                          # dotted door leaf

def folding_door(x1, y1, x2, y2, colour="black"): # Folding door: two lines meeting at the tip of a V.
    # (x1, y1) and (x2, y2) = the two ends of the opening.
    # Swap the two ends to make the V point the other way.
    mx = (x1 + x2) / 2                          # middle of the opening
    my = (y1 + y2) / 2
    if y1 == y2:                                # opening runs across
        tx, ty = mx, my + 0.45 * (x2 - x1)      # tip: up from the middle (down if the ends are swapped)
    else:                                       # opening runs up/down
        tx, ty = mx + 0.45 * (y2 - y1), my      # tip: right from the middle (left if the ends are swapped)
    line(x1, y1, tx, ty, colour)                # first panel
    line(tx, ty, x2, y2, colour)                # second panel

def sliding_window(x, y, w, h, colour="black"): # Sliding window: 3 thin parallel lines along the window, closed at the ends,
    if w > h:                                   # horizontal window
        for i in range(3):                      # along width
            line(x, y + i * h / 2, x + w, y + i * h / 2, colour)
        for i in range(4):                      # 4 short lines: 2 ends + 2 dividers
            line(x + i * w / 3, y, x + i * w / 3, y + h, colour)
    else:                                       # vertical window
        for i in range(3):
            line(x + i * w / 2, y, x + i * w / 2, y + h, colour)
        for i in range(4):
            line(x, y + i * h / 3, x + w, y + i * h / 3, colour)

def casement_window(hx, hy, width, angle, swing, colour="black"):   # Casement window: drawn the same as a swing door.
    swing_door(hx, hy, width, angle, swing, colour)

def tophung_window(x, y, w, h, colour="black"): # Top-hung window: a thin rectangle with a dotted line in the middle.
    outline_rect(x, y, w, h, colour)
    if w > h:                                   # horizontal window
        dashed_line(x, y + h / 2, x + w, y + h / 2, colour)
    else:                                       # vertical window
        dashed_line(x + w / 2, y, x + w / 2, y + h, colour)

def louvred_window(x, y, w, h, colour="black"): # Louvred window: a thin rectangle with evenly spaced lines (the slats).
    outline_rect(x, y, w, h, colour)
    n = max(2, round(w / 150))                  # about one slat every 150 mm
    for i in range(1, n):                       # lines between the slats (the outline has the ends)
        line(x + i * w / n, y, x + i * w / n, y + h, colour)

def staircase(x, y, w, h, steps, up, colour="black"): # Staircase: a rectangle with a line for every step, an arrow showing the way up, and e.g. "12R UP".
    # up = 1: the arrow points right / up.  up = -1: the arrow points left / down.
    outline_rect(x, y, w, h, colour)                         # the outline
    steps = int(steps)                                       # whole number, because range() needs one
    for i in range(1, steps):                                # one line between each pair of steps
        if w >= h:                                           # wide stair → lines go up/down
            line(x + i * w / steps, y, x + i * w / steps, y + h, colour)
        else:                                                # tall stair → lines go across
            line(x, y + i * h / steps, x + w, y + i * h / steps, colour)
    if w >= h:
        x1, y1, x2, y2 = x, y + h / 2, x + w, y + h / 2      # arrow along the middle, left → right
    else:
        x1, y1, x2, y2 = x + w / 2, y, x + w / 2, y + h      # arrow along the middle, bottom → top
    if up == -1:
        x1, y1, x2, y2 = x2, y2, x1, y1                      # swap the ends → the arrow flips
        text = "R DOWN"
    else:
        text = "R UP"

    arrow(x1, y1, x2, y2, colour)
    write_text(x + w / 2, y + h + 50, str(steps) + text, 8, "center", colour)   # label above the stair


def curved_wall(cx, cy, r, t, start, extent, colour="black"): #cx, cy = the centre, r = inner radius, t = thickness, start = first angle, extent = how far it sweeps
    arc(cx, cy, r, start, extent, colour) #inner arc
    arc(cx, cy, r + t, start, extent, colour) #outer arc
    x1, y1 = point_on_circle(cx, cy, r, start) # inner x,y coordinates
    x2, y2 = point_on_circle(cx, cy, r + t, start) #outer x,y coordinates
    line(x1, y1, x2, y2, colour) #connect inner and outline
    x1, y1 = point_on_circle(cx, cy, r, start + extent) # inner x,y coordinates
    x2, y2 = point_on_circle(cx, cy, r + t, start + extent) #outer x,y coordinates
    line(x1, y1, x2, y2, colour) #close the finish end

def curved_structural_wall(cx, cy, r, t, start, extent, colour="black"): # Filled curved wall: inner arc forwards, outer arc backwards, then fill the shape.
    x, y = point_on_circle(cx, cy, r, start)     # the wall's first point
    T.pu()
    T.goto(x, y)                                 # go there BEFORE the fill starts, so the old position isn't included
    T.color(colour)
    T.begin_fill()                               # start recording the outline
    arc(cx, cy, r, start, extent, colour)        # inner arc: start to finish
    arc(cx, cy, r + t, start + extent, -extent, colour)   # outer arc: finish to start
    T.end_fill()                                 # close the gap back to the first point and fill


def arrow(x1, y1, x2, y2, colour="black", head=150):   # Arrow from the tail (x1, y1) to the tip (x2, y2).
    line(x1, y1, x2, y2, colour)                       # the shaft
    if y1 == y2:                                       # flat arrow (left or right)
        back = head if x2 > x1 else -head              # which way is "back" from the tip
        line(x2, y2, x2 - back, y2 + head / 2, colour) # upper head line
        line(x2, y2, x2 - back, y2 - head / 2, colour) # lower head line
    else:                                              # upright arrow (up or down)
        back = head if y2 > y1 else -head
        line(x2, y2, x2 + head / 2, y2 - back, colour) # right head line
        line(x2, y2, x2 - head / 2, y2 - back, colour) # left head line

def floor_step(x1, y1, x2, y2, height, word, colour="black"):
    arrow(x1, y1, x2, y2, colour)                 # the tail (x1, y1) → the step's edge (x2, y2)
    text = str(height) + "\n" + word              # e.g. "100" + new line + "DROP"
    if y1 == y2:                                  # flat arrow (left or right)
        write_text(x1, y1 + 60, text, 7, "center", colour)       # just above the tail
    else:                                         # upright arrow (up or down)
        write_text(x1 + 60, y1, text, 7, "left", colour)         # just right of the tail

def laundry_rack(x, y, w, h, colour="black"):       # Laundry rack: 3 long parallel lines, with a thin post at each short end
    for i in range(1, 4):                           # the 3 long lines
        line(x, y + i * h / 3, x + w, y + i * h / 3, colour)
    POST = 45                                       # post thickness (mm)
    outline_rect(x - POST / 2, y, POST, h + 75, colour)        # left post
    outline_rect(x + w - POST / 2, y, POST, h + 75, colour)    # right post

def threshold(x, y, w, h, colour="black"): # Door threshold: the band across a doorway, where the floor steps down
    # (e.g. at the main entrance). (x, y, w, h) = the band's rectangle.
    outline_rect(x, y, w, h, colour)

def box(x, y, w, h, colour="black"): # Box: a plain rectangle for an unlabelled fixture (e.g. aircon unit spot).
    outline_rect(x, y, w, h, colour)

def railing(x, y, w, h, colour="black"): # a thin free-standing rectangle.
    outline_rect(x, y, w, h, colour)

def edge(x1, y1, x2, y2, colour="black"): # a single thin line - eg. (the outer edge of a ledge).
    line(x1, y1, x2, y2, colour)

def sliding_door(x, y, w, h, colour="black"): # Sliding door: the door panel, a thin rectangle beside the opening.
    outline_rect(x, y, w, h, colour)

def dimension(x1, y1, x2, y2, colour="black"):  # Dimension: a line from (x1, y1) to (x2, y2), straight across or straight up,
    # with a short lead line crossing each end and the length written in the middle.
    length = str(round(abs(x2 - x1) + abs(y2 - y1)))  # one of the two differences is 0
    line(x1, y1, x2, y2, colour)                    # the dimension line
    if y1 == y2:                                    # across
        line(x1, y1 - 150, x1, y1 + 150, colour)    # lead line at each end
        line(x2, y2 - 150, x2, y2 + 150, colour)
        write_text((x1 + x2) / 2, y1 + 40, length + " mm", 7, "center", colour)      # the value, just above
    else:                                           # up
        line(x1 - 150, y1, x1 + 150, y1, colour)
        line(x2 - 150, y2, x2 + 150, y2, colour)
        write_text(x1 - 40, (y1 + y2) / 2 - 60, length + " mm", 7, "right", colour)   # the value, on the left

def label(x, y, size, text, colour="black"):    # Label: any text at (x, y), e.g. "BALCONY"
    write_text(x, y, text, size, "center", colour)

def title(x, y, text, colour="black"):          # Title of the plan, in bold
    write_text(x, y, text, 14, "center", colour, "bold")


def room(x, y, w, h, name, colour="#EAF2F8"):
    # Room: a pale filled rectangle with the name and area (in m2) in the middle.
    # name "-" = an extra piece of an L-shaped room: filled, but no text.
    filled_rect(x, y, w, h, colour)                         # the floor colour
    if name != "-":                                         # "-" means: no text for this piece
        area = w * h / 1000000                              # mm x mm -> m2 (1 m2 = 1,000,000 mm2)
        write_text(x + w / 2, y + h / 2 - 150,              # middle of the room (nudged down a little)
                   name + "\n" + str(format(area, ".2f")) + " m²", 8, "center")   # ² is the small raised 2, so it shows "m squared"

# ---------------------------------------------------------------
# DRAWING ONE FEATURE FROM A PLAN ITEM AT A TIME
# ---------------------------------------------------------------
def draw_feature(item):
    code = item[0]                  # check which feature is it?
    value = item[1:]                # get its values (the * below passes them to the function one by one)
    if code == "SWALL":
        structural_wall(*value)
    elif code == "NWALL":
        nonstructural_wall(*value)
    elif code == "GWALL":
        gable_wall(*value)
    elif code == "SDOOR":
        swing_door(*value)
    elif code == "NDOOR":
        dotted_door(*value)
    elif code == "FDOOR":
        folding_door(*value)
    elif code == "SLDOOR":
        sliding_door(*value)
    elif code == "SWIN":
        sliding_window(*value)
    elif code == "CWIN":
        casement_window(*value)
    elif code == "THWIN":
        tophung_window(*value)
    elif code == "LWIN":
        louvred_window(*value)
    elif code == "STAIR":
        staircase(*value)
    elif code == "CWALL":
        curved_wall(*value)
    elif code == "CSWALL":
        curved_structural_wall(*value)
    elif code == "RACK":
        laundry_rack(*value)
    elif code == "STEP":
        floor_step(*value)
    elif code == "RAIL":
        railing(*value)
    elif code == "EDGE":
        edge(*value)
    elif code == "BOX":
        box(*value)
    elif code == "THRESH":
        threshold(*value)
    elif code == "ROOM":
        room(*value)
    elif code == "LABEL":
        label(*value)
    elif code == "ARROW":
        arrow(*value)
    elif code == "DIM":
        dimension(*value)
    elif code == "TITLE":
        pass                                # these are not drawn as features (draw_plan uses TITLE)
    else:
        raise ValueError                      # an unknown code (a typo in the data); bad_item catches this

# ---------------------------------------------------------------
# READ / SAVE A PLAN
# ---------------------------------------------------------------

def to_number(word):
    number = float(word)
    if abs(number) > 1000000:          # a million mm is far too big (this also catches "inf")
        raise ValueError
    if number == int(number):          # is it a whole number, like 100.0?
        return int(number)             # then give back 100, not 100.0
    return number                      # otherwise keep the decimals, like 2.5

def make_item(words):   # words = ["ROOM", "3900", "9450", "1600", "1550", "BATH_2"]
                        # gives  ["ROOM", 3900, 9450, 1600, 1550, "BATH 2"]
    item = [words[0]]                                  # start with the code
    for word in words[1:]:                             # then go through the other words
        try:
            item.append(to_number(word))               # if it's a number, add it as a number
        except ValueError:                             # if it isn't a number, it's text...
            item.append(word.replace("_", " "))        # ...so add it as text, with _ turned into a space
    return item

def read_plan(filename):
    # Read a plan file and return the plan: a list of items like ["SWALL", 0, 0, 200, 3000].
    # Returns None if the file can't be opened.
    if not filename.endswith(".txt"):
        filename = filename + ".txt"           # so the user can type just "plan1"
    try:
        file = open(filename, encoding="utf-8")
    except OSError:                            # not found, a folder, not allowed, a bad name...
        return None                            # None means "nothing"
    plan = []
    for text in file:                          # one line of the file at a time
        words = text.split()
        if len(words) == 0 or words[0][0] == "#":
            continue                           # skip blank lines and lines starting with #
        plan.append(make_item(words))
    file.close()                               # close the file when done
    return plan

def save_plan(plan, filename):
    # Write the plan to a text file, one item per line.
    if not filename.endswith(".txt"):
        filename = filename + ".txt"
    file = open(filename, "w", encoding="utf-8")
    for item in plan:
        words = []
        for part in item:
            words.append(str(part).replace(" ", "_"))     # text with spaces becomes text_with_underscores
        file.write(" ".join(words) + "\n")                # join the words with spaces, then start a new line
    file.close()
    print("Saved", len(plan), "items to", filename)

# ---------------------------------------------------------------
# FITTING THE PLAN TO THE WINDOW
# ---------------------------------------------------------------

def feature_points(item): #for this kind of item, return the coordinates for that item.
    code = item[0]
    value = item[1:]
    if code in ["SWALL", "NWALL", "GWALL", "RAIL", "SLDOOR", "SWIN", "THWIN", "LWIN",
                "STAIR", "BOX", "THRESH", "ROOM", "RACK"]:        # rectangles =  return x y w h
        return [value[0], value[1], value[0] + value[2], value[1] + value[3]]
    if code in ["EDGE", "STEP", "FDOOR", "ARROW"]:                         # x1 y1 x2 y2 =  the two ends
        return [value[0], value[1], value[2], value[3]]
    if code in ["SDOOR", "NDOOR", "CWIN"]:
        x1, y1 = point_on_circle(value[0], value[1], value[2], value[3])
        x2, y2 = point_on_circle(value[0], value[1], value[2], value[3] + 90 * value[4])
        return [value[0], value[1], x1, y1, x2, y2]               # hinge, closed end, open end
    if code in ["CWALL", "CSWALL"]:
        points = []
        for i in range(19):                                       # 19 points along the curve
            for r in [value[2], value[2] + value[3]]:             # inner edge, then outer edge
                x, y = point_on_circle(value[0], value[1], r, value[4] + value[5] * i / 18)
                points = points + [x, y]
        return points
    if code == "DIM" and value[1] == value[3]:                    # dimension across: room for the number above
        return [value[0], value[1] - 150, value[2], value[1] + 300]
    if code == "DIM":                                             # dimension up: room for the number on the left
        return [value[0] - 700, value[1], value[0] + 150, value[3]]
    if code == "LABEL":                                           # x y text
        return [value[0] - 600, value[1], value[0] + 600, value[1] + 300]
    return []                                                     # TITLE: no points

def plan_bounds(plan): # measures the plan, left: the smallest x anywhere in the plan, bottom: the smallest y, right: the largest x, top: the largest y
    xs = []
    ys = []
    for item in plan:
        points = feature_points(item)
        for i in range(0, len(points), 2):                        # x, y, x, y, ...
            xs.append(points[i])
            ys.append(points[i + 1])
    if len(xs) == 0:                                              # empty plan: use a default box
        return 0, 0, 10000, 10000
    return min(xs), min(ys), max(xs), max(ys)

# ---------------------------------------------------------------
# WINDOW LAYOUT
#   [ plan area ][ legend column ][ button panel ][ margin ]
# Sizes on the right are in pixels, so they stay the same size whatever the plan.
# ---------------------------------------------------------------
PANEL = 300                        # width of the dark button panel (pixels)
INFO = 230                         # width of the legend column, left of the panel (pixels)
MARGIN = 30                        # empty pixels at the very right (the scrollbar covers them)
RIGHT = PANEL + INFO + MARGIN      # pixels on the right that the plan must not use
BUTTON_H = 38                      # height of every button (pixels)

def fit_window(plan):
    # Zoom the window so the whole plan fits in the plan area (left of the legend column).
    left, bottom, right, top = plan_bounds(plan)
    top = top + 800                                               # room above the plan for the title
    cw = T.window_width() - 20                                    # the drawing area in pixels (turtle keeps 20 px spare)
    ch = T.window_height() - 20
    k = max((right - left) / (cw - RIGHT), (top - bottom) / ch) * 1.15   # mm per pixel: the tighter side decides, +15% border
    x0 = (left + right) / 2 - k * (cw - RIGHT) / 2                # left edge of the window, in mm
    y0 = (bottom + top) / 2 - k * ch / 2                          # bottom edge of the window, in mm
    T.setworldcoordinates(x0, y0, x0 + k * cw, y0 + k * ch)
    T.hideturtle()                                                # setworldcoordinates shows the turtle again
    return [x0, y0, k, cw, ch]                                    # "view": everything the panel needs

def draw_grid(view):
    # Light grey lines every 500 mm (0.5 m) over the plan and the legend column.
    x0, y0, k, cw, ch = view
    x_end = x0 + k * (cw - MARGIN - PANEL)                        # up to the dark panel (mm)
    y_end = y0 + k * ch                                           # top edge (mm)
    x = (int(x0) // 500) * 500                                  # the first grid line at or left of the edge
    while x <= x_end:
        line(x, y0, x, y_end, "#E6E6E6")                          # an up-down grid line
        x = x + 500
    y = (int(y0) // 500) * 500
    while y <= y_end:
        line(x0, y, x_end, y, "#E6E6E6")                          # an across grid line
        y = y + 500

def draw_plan(plan):
    # Clear the window, fit the plan to it, and draw every item. Returns the view.
    T.clear()
    view = fit_window(plan)
    if show_grid:
        draw_grid(view)                                # the grid goes first, so everything is on top of it
    for item in plan:                                  # pass 1: room colours first...
        if item[0] == "ROOM":
            draw_feature(item)
    for item in plan:                                  # pass 2: ...then everything else on top
        if item[0] != "ROOM":
            draw_feature(item)
    for item in plan:                                  # the title, centred above the plan
        if item[0] == "TITLE":
            left, bottom, right, top = plan_bounds(plan)
            title((left + right) / 2, top + 250, item[1])
    return view

# ---------------------------------------------------------------
# PIXEL HELPERS
# The panel and the legend are easier to place in pixels, measured from the
# window's TOP-LEFT corner. These turn pixels into mm (and back) using the view.
# ---------------------------------------------------------------
def px(view, x_px, y_px):
    # Pixels (from the top-left) -> mm.
    x0, y0, k, cw, ch = view
    return x0 + k * x_px, y0 + k * (ch - y_px)

def to_pixels(view, x, y):
    # mm -> pixels (from the top-left). Used to see which button was clicked.
    x0, y0, k, cw, ch = view
    return (x - x0) / k, ch - (y - y0) / k

def text_at(view, x_px, y_px, text, size=8, align="left", colour="black", style="normal"):
    # write_text, with the position in pixels. y_px is where the BOTTOM of the text goes.
    x, y = px(view, x_px, y_px)
    write_text(x, y, text, size, align, colour, style)

def rect_at(view, x_px, top_px, w_px, h_px, colour, filled=True):
    # A rectangle given in pixels: its left side, its top, its width and its height.
    k = view[2]
    x, y = px(view, x_px, top_px + h_px)               # bottom-left corner, in mm
    if filled:
        filled_rect(x, y, k * w_px, k * h_px, colour)
    else:
        outline_rect(x, y, k * w_px, k * h_px, colour)

# ---------------------------------------------------------------
# TABLES: the buttons, what each feature needs, and the room types
# ---------------------------------------------------------------
# Each row of buttons: [pixels from the top, [label, code], [label, code], ...]
# A negative number means "pixels from the bottom".
ACTION_ROWS = [
    [75,  ["Open", "open"], ["Save", "save"], ["New", "new"]],
    [120, ["Grid", "grid"], ["Undo", "undo"], ["Delete", "delete"]],
]
DRAW_ROWS = [                                          # page 1 of the draw buttons
    [190, ["Struct wall", "SWALL"], ["Wall", "NWALL"], ["Gable wall", "GWALL"]],
    [235, ["Door", "SDOOR"], ["Dot door", "NDOOR"], ["Fold door", "FDOOR"]],
    [280, ["Window", "SWIN"], ["Casement", "CWIN"], ["Top hung", "THWIN"]],
    [325, ["Dimension", "DIM"], ["Label", "LABEL"], ["More...", "more"]],
]
MORE_ROWS = [                                          # page 2: shown after More...
    [190, ["Slide door", "SLDOOR"], ["Louvred", "LWIN"], ["Stairs", "STAIR"]],
    [235, ["Curved wall", "CWALL"], ["Solid curve", "CSWALL"], ["Floor step", "STEP"]],
    [280, ["Room", "ROOM"], ["Railing", "RAIL"], ["Rack", "RACK"]],
    [325, ["Edge line", "EDGE"], ["Box", "BOX"], ["Arrow", "ARROW"]],
    [370, ["Threshold", "THRESH"], ["Title", "title"], ["Back", "back"]],
]
BOTTOM_ROWS = [
    [-55, ["Help", "help"], ["Quit", "quit"]],
]

# What the user clicks and types for each feature. Features not in this table use the
# usual: click the bottom-left corner, then type "width height".
DOOR_VALUES = "width angle swing\n(angle: 0 right, 90 up, 180 left, 270 down.  swing: 1 or -1)"
FEATURE_HELP = [
    ["SDOOR",  "hinge", DOOR_VALUES],
    ["NDOOR",  "hinge", DOOR_VALUES],
    ["CWIN",   "hinge", DOOR_VALUES],
    ["FDOOR",  "first end", "x2 y2   (the other end of the opening)"],
    ["EDGE",   "first end", "x2 y2   (the other end)"],
    ["DIM",    "first end", "x2 y2   (the other end: straight across or straight up)"],
    ["ARROW",  "tail", "x2 y2   (the tip)"],
    ["STEP",   "tail of the arrow", "x2 y2 height   (x2 y2 = arrow tip, e.g. 0 8325 100)"],
    ["STAIR",  "bottom-left corner", "width height steps up   (up: 1 or -1)"],
    ["CWALL",  "centre of the curve", "radius thickness start_angle sweep"],
    ["CSWALL", "centre of the curve", "radius thickness start_angle sweep"],
    ["ROOM",   "bottom-left corner", "width height name type\n(type: LIVING BEDROOM BATH KITCHEN LEDGE SHELTER STORE.  Use _ for spaces.)"],
    ["LABEL",  "text position", "size text   (e.g. 10 BALCONY.  Use _ for spaces.)"],
]

# Room types: the word typed, the text in the legend, and the floor colour.
ROOM_TYPES = [
    ["LIVING",  "LIVING / DINING",   "#FFF2CC"],
    ["BEDROOM", "BEDROOM",           "#DDEBF7"],
    ["BATH",    "BATH / WC",         "#D9F2EC"],
    ["KITCHEN", "KITCHEN",           "#FCE4D6"],
    ["LEDGE",   "AIR-CON LEDGE",     "#E8F0DF"],
    ["SHELTER", "HOUSEHOLD SHELTER", "#E2E2E2"],
    ["STORE",   "STORE",             "#EDE4F3"],
]

def find_help(code):
    # The FEATURE_HELP row for a code (or the usual one, if the code is not in the table).
    for row in FEATURE_HELP:
        if row[0] == code:
            return row
    return [code, "bottom-left corner", "width height"]

def room_colour(word):
    # The colour for a room type typed by the user (e.g. "bedroom"), or None if unknown.
    for room_type in ROOM_TYPES:
        if room_type[0] == word.upper():
            return room_type[2]
    return None

def item_text(item):
    # An item as one line of text, e.g. "SWALL 0 0 200 3000".
    words = []
    for part in item:
        words.append(str(part))
    return " ".join(words)

# ---------------------------------------------------------------
# PROGRAM STATE (changed by the buttons)
# ---------------------------------------------------------------
plan = []                          # the plan being worked on (empty to start)
view = [0, 0, 10, 1000, 700]       # x0, y0, mm per pixel, window size (set by every redraw)
page = "main"                      # which draw buttons are showing: "main" or "more"
tool = None                        # the button picked, waiting for a click on the plan ("delete" or a feature code)
tool_label = ""                    # its name on the button, e.g. "Struct wall"
show_grid = True                   # True = draw the 0.5 m grid (on when the program starts)
message = "Click Open to load a plan (e.g. plan1), or pick a feature to draw."

# ---------------------------------------------------------------
# THE BUTTON PANEL (dark, on the far right)
# ---------------------------------------------------------------
def make_buttons(view):
    # Where every button of the current page is, in pixels: [label, code, x, top, width].
    x0, y0, k, cw, ch = view
    if page == "more":
        rows = ACTION_ROWS + MORE_ROWS + BOTTOM_ROWS
    else:
        rows = ACTION_ROWS + DRAW_ROWS + BOTTOM_ROWS
    panel_left = cw - MARGIN - PANEL
    buttons = []
    for row in rows:
        top = row[0]
        if top < 0:                                    # negative: measured from the bottom
            top = ch + top
        n = len(row) - 1                               # how many buttons in this row
        width = (PANEL - 24 - (n - 1) * 8) / n         # share the panel width, 12 px at each side, 8 px gaps
        for i in range(n):
            label = row[i + 1][0]
            code = row[i + 1][1]
            buttons.append([label, code, panel_left + 12 + i * (width + 8), top, width])
    return buttons

def draw_panel(view):
    x0, y0, k, cw, ch = view
    left = cw - MARGIN - PANEL                         # the panel's left edge (pixels)
    rect_at(view, left, -30, PANEL + MARGIN + 60, ch + 60, "#2B3038")   # dark background, a bit bigger than the window
    text_at(view, left + 14, 38, "FLOOR PLAN", 13, "left", "white", "bold")
    text_at(view, left + 14, 68, "ACTIONS", 8, "left", "#9AA5B1")
    if page == "more":
        text_at(view, left + 14, 183, "DRAW (MORE)", 8, "left", "#9AA5B1")
    else:
        text_at(view, left + 14, 183, "DRAW", 8, "left", "#9AA5B1")
    for button in make_buttons(view):
        label, code, x, top, w = button
        colour = "#3A4350"                             # normal button
        if code == tool or (code == "grid" and show_grid):
            colour = "#4A6FA5"                         # blue = tool waiting / grid on
        if code == "quit":
            colour = "#7B2D2D"                         # dark red
        rect_at(view, x, top, w, BUTTON_H, colour)
        rect_at(view, x, top, w, BUTTON_H, "#566170", False)
        text_at(view, x + w / 2, top + 26, label, 9, "center", "white")

# ---------------------------------------------------------------
# THE LEGEND COLUMN (white, left of the panel)
# ---------------------------------------------------------------
def colour_used(colour):
    # Does any room in the plan have this colour? (Only those types go in the legend.)
    for item in plan:
        if item[0] == "ROOM" and len(item) > 6 and str(item[6]).upper() == colour:
            return True
    return False

def total_area():
    # All the rooms added together, in m2.
    total = 0
    for item in plan:
        if item[0] == "ROOM":
            total = total + item[3] * item[4] / 1000000      # width x height, mm2 -> m2
    return total

def draw_scale_bar(view, left, top):
    # Black and white blocks, 1 m (1000 mm) each. The bar starts and sits on whole
    # metres, so every block lines up with grid lines (the grid is every 0.5 m).
    # Returns where the bar ended up (pixels from the top), so the next thing goes below it.
    k = view[2]
    x, y = px(view, left, top + 10)                    # roughly where the bar goes, in mm
    x = (int(x) // 1000 + 1) * 1000                    # move right to the next whole metre (a grid line)
    y = (int(y) // 1000) * 1000                        # move down to a whole metre (a grid line)
    column_end = px(view, left + INFO - 24, 0)[0]      # the column's right edge, in mm
    blocks = int((column_end - x) / 1000) - 1          # whole metres that fit, leaving room for "m"
    if blocks < 1:
        blocks = 1
    if blocks > 5:
        blocks = 5
    for i in range(blocks):
        if i % 2 == 0:
            filled_rect(x + i * 1000, y, 1000, k * 10, "black")
        else:
            outline_rect(x + i * 1000, y, 1000, k * 10, "black")
        write_text(x + i * 1000, y - k * 16, str(i), 8, "center")
    write_text(x + blocks * 1000, y - k * 16, str(blocks) + " m", 8, "center")
    return to_pixels(view, x, y)[1]                    # the bar's bottom, in pixels from the top

def draw_info(view):
    # The legend column: legend, total area, scale bar.
    # It has no background of its own, so it sits on the grid like the plan does.
    x0, y0, k, cw, ch = view
    left = cw - MARGIN - PANEL - INFO                  # the column's left edge (pixels)
    x = left + 12                                      # where the contents start
    text_at(view, x, 40, "LEGEND", 10, "left", "black", "bold")
    y = 55                                             # the next free row (pixels from the top)
    for room_type in ROOM_TYPES:
        if colour_used(room_type[2]):
            rect_at(view, x, y, 24, 14, room_type[2])                   # colour swatch
            rect_at(view, x, y, 24, 14, "#888888", False)
            text_at(view, x + 34, y + 13, room_type[1])
            y = y + 22
    text_at(view, x, y + 14, "Total floor area: " + format(total_area(), ".2f") + " m²")
    draw_scale_bar(view, x, y + 50)

# ---------------------------------------------------------------
# REDRAW AND MESSAGES
# ---------------------------------------------------------------
def redraw():
    # Draw everything again: plan, legend column, panel and the message line.
    global view
    view = draw_plan(plan)
    draw_info(view)
    draw_panel(view)
    text_at(view, 16, view[4] - 12, message, 10, "left", "#2457A6")   # message, bottom-left of the plan
    T.update()

def say(text):
    # Show a message at the bottom of the plan area (and redraw so it appears).
    global message
    message = text
    redraw()

# ---------------------------------------------------------------
# ACTIONS
# ---------------------------------------------------------------
def values_make_sense(item):
    # Quick checks on the values of one item. True = fine, False = they do not make sense.
    code = item[0]
    v = item[1:]                                       # the values after the code
    if code in ["SWALL", "NWALL", "GWALL", "RAIL", "SLDOOR", "SWIN", "THWIN", "LWIN", "BOX", "THRESH", "RACK"]:
        return len(v) == 4 and v[2] > 0 and v[3] > 0   # x y width height: width and height above 0
    if code == "ROOM":
        return len(v) == 6 and v[2] > 0 and v[3] > 0   # x y width height name colour
    if code in ["SDOOR", "NDOOR", "CWIN"]:
        return len(v) == 5 and v[2] > 0 and abs(v[4]) == 1      # x y width angle swing (swing is 1 or -1)
    if code == "STAIR":
        return len(v) == 6 and v[2] > 0 and v[3] > 0 and v[4] >= 1 and v[4] == int(v[4]) and abs(v[5]) == 1
    if code in ["CWALL", "CSWALL"]:
        return len(v) == 6 and v[2] > 0 and v[3] > 0 and v[5] != 0     # cx cy radius thickness start sweep
    if code == "EDGE":
        return len(v) == 4
    if code in ["FDOOR", "DIM", "ARROW"]:              # x1 y1 x2 y2: straight across or straight up
        return len(v) == 4 and (v[0] == v[2] or v[1] == v[3])
    if code == "STEP":                                 # x1 y1 x2 y2 height word
        return len(v) == 6 and (v[0] == v[2] or v[1] == v[3]) and v[4] > 0
    if code == "LABEL":
        return len(v) == 4 and v[2] > 0                # x y size text
    if code == "TITLE":
        return len(v) >= 1
    return True

def bad_item(items):
    # Check each item: do its values make sense, and can it be drawn? Returns the first bad one, or None if all are fine.
    for item in items:
        try:
            if not values_make_sense(item):
                return item
            feature_points(item)
            draw_feature(item)
        except Exception:                              # wrong values can fail in many ways, so catch them all
            return item
    return None

def open_action():
    global plan, tool
    name = T.textinput("Open", "File name (e.g. plan1):")
    if name == None or name.strip() == "":             # Cancel or nothing typed
        return
    try:
        loaded = read_plan(name.strip())
    except ValueError:                                 # the file is not plain text
        loaded = None
    if loaded == None:
        say("Cannot find the file " + name + ".")
        return
    bad = bad_item(loaded)
    if bad != None:                                    # keep the plan that is already open
        say("Cannot open " + name + ". Wrong values in:  " + item_text(bad))
        return
    plan = loaded
    tool = None
    say("Opened " + name + ": " + str(len(plan)) + " items.")

def save_action():
    name = T.textinput("Save", "Save as (e.g. myflat):")
    if name == None or name.strip() == "":
        return
    try:
        if read_plan(name.strip()) != None:            # the file is already there
            answer = T.textinput("Save", name + " already exists.\nType y to replace it:")
            if answer != "y" and answer != "Y":
                say("Not saved.")
                return
        save_plan(plan, name.strip())
    except (OSError, ValueError):                      # a folder that does not exist, a bad name, ...
        say("Cannot save as " + name + ". Use a simple name such as myflat.")
        return
    say("Saved as " + name + ".")

def new_action():
    global plan, tool
    plan = []
    tool = None
    say("New empty plan. Pick a feature on the right to start drawing.")

def undo_action():
    if len(plan) == 0:
        say("Nothing to undo.")
        return
    removed = plan.pop()                               # take off the last item added
    say("Undo: removed " + item_text(removed))

def title_action():
    global plan
    text = T.textinput("Title", "Title of the plan:")
    if text == None or text.strip() == "":
        return
    new_plan = [["TITLE", text.strip()]]               # the new title first...
    for item in plan:
        if item[0] != "TITLE":                         # ...then everything except the old title
            new_plan.append(item)
    plan = new_plan
    say("Title set.")

HELP_TEXT = ("HOW TO USE\n"
             "Open / Save / New: load, save or start a plan.\n"
             "Draw: pick a feature, click the plan (it shows the point), then type x y and its sizes in mm.\n"
             "More...: the other features.   Back: the first page.\n"
             "Undo: remove the last item.   Delete: pick it, then click a feature.\n"
             "Grid: show or hide a 0.5 m grid.\n"
             "Click on the plan to close this help.")

def show_help():
    # Draw the help text in a box over the plan. The next click on the plan redraws without it.
    redraw()
    rect_at(view, 20, 20, 470, 190, "white")
    rect_at(view, 20, 20, 470, 190, "#2457A6", False)
    text_at(view, 34, 196, HELP_TEXT, 9)               # y is the bottom of the text
    T.update()

# ---------------------------------------------------------------
# ADDING AND DELETING FEATURES
# ---------------------------------------------------------------
def build_item(code, words):
    # Turn the typed words (x y and the rest) into a plan item, e.g. ["SWALL", 0, 0, 200, 3000].
    # Returns None if the words don't fit.
    item = make_item([code] + words)
    if code == "STEP" and len(item) == 6:              # STEP x y x2 y2 height: the word is always DROP
        item.append("DROP")
    if code == "ROOM":                                 # ROOM x y w h name type: swap the type for its colour
        if len(item) != 7 or room_colour(str(item[6])) == None:
            return None
        item[6] = room_colour(str(item[6]))
    return item

def add_item(item):
    # Add an item and redraw. Returns True if it was added, False if its values do not fit.
    if bad_item([item]) != None:                       # can it be drawn?
        redraw()                                       # wipe whatever the test drew
        return False
    plan.append(item)
    say("Added: " + item_text(item))
    return True

def place_feature(code, label, x, y):
    # A draw button was picked and the plan was clicked at (x, y): show that point, then ask for the values.
    # If the values are wrong, say so and ask again (Cancel stops).
    help_row = find_help(code)
    problem = ""
    while True:
        words = T.textinput(label, problem + "You clicked:  x = " + str(round(x)) + ",  y = " + str(round(y)) + "  (mm)\n" +
                            "Type:  x y  " + help_row[2] + "\n(x y = the " + help_row[1] + ")")
        if words == None or words.strip() == "":       # Cancel, or nothing typed
            say("Cancelled.")
            return
        item = build_item(code, words.split())
        if item != None and add_item(item):
            return
        problem = "THOSE VALUES DO NOT FIT " + label.upper() + ". Please try again.\n\n"

def inside_item(item, x, y):
    # Is (x, y) on this item? Uses its box from feature_points, plus 100 mm to make clicking easier.
    if feature_points(item) == []:
        return False
    left, bottom, right, top = plan_bounds([item])
    return left - 100 <= x <= right + 100 and bottom - 100 <= y <= top + 100

def delete_at(x, y):
    # Remove the feature under the click, after the user agrees.
    # The last match wins (it is drawn on top). A room only counts if nothing else is there,
    # because rooms lie under everything.
    found = None
    for item in plan:
        if inside_item(item, x, y) and (found == None or item[0] != "ROOM"):
            found = item
    if found == None:
        say("Nothing there to delete.")
        return
    answer = T.textinput("Delete", "Delete  " + item_text(found) + "  ?\nType y to delete it:")
    if answer == "y" or answer == "Y":
        plan.remove(found)
        say("Deleted: " + item_text(found))
    else:
        say("Nothing was deleted.")

# ---------------------------------------------------------------
# CLICKS
# ---------------------------------------------------------------
def button_pressed(label, code):
    # Run what a button does.
    global page, show_grid, tool, tool_label
    if code == "open":
        open_action()
    elif code == "save":
        save_action()
    elif code == "new":
        new_action()
    elif code == "grid":
        show_grid = not show_grid                      # switch on <-> off
        redraw()
    elif code == "undo":
        undo_action()
    elif code == "delete":
        tool = "delete"
        say("Delete: click on the feature to remove.")
    elif code == "more":
        page = "more"
        redraw()
    elif code == "back":
        page = "main"
        redraw()
    elif code == "title":
        title_action()
    elif code == "help":
        show_help()
    elif code == "quit":
        T.bye()
    else:                                              # a draw button: remember it, then wait for a click on the plan
        tool = code
        tool_label = label
        say(label + ": click on the plan near its " + find_help(code)[1] + ".")

def on_click(x, y):
    # Called by turtle every time the user clicks. (x, y) is where, in mm.
    x_px, y_px = to_pixels(view, x, y)
    for button in make_buttons(view):
        label, code, bx, top, w = button
        if bx <= x_px <= bx + w and top <= y_px <= top + BUTTON_H:   # inside this button?
            button_pressed(label, code)
            return
    global tool
    in_plan_area = x_px < view[3] - RIGHT              # left of the legend column?
    if in_plan_area and tool != None:
        picked = tool
        tool = None                                    # one feature per pick: press the button again for another
        if picked == "delete":
            delete_at(x, y)
        else:
            place_feature(picked, tool_label, x, y)
    else:
        redraw()                                       # anywhere else: redraw (also refits after a resize)

# ===============================================================
# MAIN PROGRAM
# ===============================================================
setup_window()
T.onscreenclick(on_click)          # tell turtle which function to call on a click
redraw()
T.done()                           # once, at the very end
