"""
utils.py
────────
Shared utility functions used across all IE2064 modules.
Contains: SVG graph generator, CSV saver, memory helper.

FIX: Axis labels (xlabel, ylabel) and chart title were not
     visible due to incorrect coordinates and insufficient
     padding. All three are now correctly positioned with
     enough margin around the plot area.
"""

import csv

try:
    import resource
    def mem_mb():
        """Return current process RSS in MB (Unix only)."""
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
except ImportError:
    def mem_mb():
        """Fallback for non-Unix systems."""
        return 0.0


def save_csv(filename, headers, rows):
    """Write a CSV file with a header row followed by data rows."""
    with open(filename, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(headers)
        for row in rows:
            w.writerow(row)
    print("  [SAVED] {}".format(filename))


def make_svg(filename, title, xlabel, ylabel, series, x_vals, y_range=None):
    """
    Generate and save a fully labelled line chart as an SVG file.

    Parameters
    ----------
    filename : str
    title    : str   – chart title printed above the plot
    xlabel   : str   – x-axis label printed below the axis
    ylabel   : str   – y-axis label printed rotated beside the axis
    series   : list of dict  – each dict: {label, values, color}
    x_vals   : list of numeric x-axis tick values
    y_range  : optional (y_min, y_max) tuple to fix y axis range
    """

    # ── Canvas & padding ──────────────────────────────────────
    W,  H  = 760, 480          # total SVG width × height

    # Generous padding so title, axis labels and legend all fit
    PL = 90    # left   – room for y-axis tick labels + ylabel
    PR = 210   # right  – room for legend
    PT = 55    # top    – room for title
    PB = 70    # bottom – room for x-axis tick labels + xlabel

    PW = W - PL - PR           # plot area width
    PH = H - PT - PB           # plot area height

    # ── Y-axis range ──────────────────────────────────────────
    all_v = [v for s in series for v in s["values"]]
    y_min = 0
    y_max = y_range[1] if y_range else (max(all_v) * 1.3 if all_v else 1)
    if y_max == 0:
        y_max = 1

    # ── X-axis range ──────────────────────────────────────────
    x_min, x_max = min(x_vals), max(x_vals)
    xs = x_max - x_min if x_max != x_min else 1

    # ── Coordinate helpers ────────────────────────────────────
    def px(v): return PL + (v - x_min) / xs * PW
    def py(v): return PT + PH - (v - y_min) / (y_max - y_min) * PH

    L = []
    a = L.append

    # ── Background ────────────────────────────────────────────
    a('<rect width="{}" height="{}" fill="#ffffff"/>'.format(W, H))

    # ── Horizontal grid lines + Y-axis tick labels ────────────
    for i in range(6):
        yv = y_min + i * (y_max - y_min) / 5
        yp = py(yv)
        # grid line
        a('<line x1="{}" y1="{:.1f}" x2="{}" y2="{:.1f}" '
          'stroke="#e8e8e8" stroke-width="1"/>'.format(PL, yp, PL + PW, yp))
        # tick label (right-aligned, just left of the y-axis)
        a('<text x="{}" y="{:.1f}" text-anchor="end" '
          'font-size="11" font-family="Arial,sans-serif" '
          'fill="#555">{:.3f}</text>'.format(PL - 8, yp + 4, yv))

    # ── Vertical tick marks + X-axis tick labels ──────────────
    for xv in x_vals:
        xp = px(xv)
        # tick mark
        a('<line x1="{:.1f}" y1="{}" x2="{:.1f}" y2="{}" '
          'stroke="#aaa" stroke-width="1"/>'.format(
              xp, PT + PH, xp, PT + PH + 6))
        # tick label (centred below the tick)
        a('<text x="{:.1f}" y="{}" text-anchor="middle" '
          'font-size="12" font-family="Arial,sans-serif" '
          'fill="#333">{}</text>'.format(xp, PT + PH + 22, xv))

    # ── Plot border / axes ────────────────────────────────────
    # y-axis (vertical line)
    a('<line x1="{}" y1="{}" x2="{}" y2="{}" '
      'stroke="#333" stroke-width="2"/>'.format(PL, PT, PL, PT + PH))
    # x-axis (horizontal line)
    a('<line x1="{}" y1="{}" x2="{}" y2="{}" '
      'stroke="#333" stroke-width="2"/>'.format(PL, PT + PH, PL + PW, PT + PH))

    # ── Series: lines + data-point dots ──────────────────────
    for s in series:
        pts = [(px(x_vals[i]), py(s["values"][i]))
               for i in range(len(x_vals))]
        d = ("M {:.1f} {:.1f} ".format(*pts[0]) +
             " ".join("L {:.1f} {:.1f}".format(*p) for p in pts[1:]))
        a('<path d="{}" fill="none" stroke="{}" '
          'stroke-width="2.5" stroke-linejoin="round"/>'.format(d, s["color"]))
        for xp, yp in pts:
            a('<circle cx="{:.1f}" cy="{:.1f}" r="5" '
              'fill="{}" stroke="#fff" stroke-width="1.5"/>'.format(
                  xp, yp, s["color"]))

    # ── Legend (right of plot area) ───────────────────────────
    lx = PL + PW + 16          # legend left edge
    for i, s in enumerate(series):
        ly = PT + 20 + i * 26
        # colour swatch
        a('<rect x="{}" y="{}" width="18" height="4" '
          'fill="{}"/>'.format(lx, ly + 4, s["color"]))
        a('<circle cx="{}" cy="{}" r="4" fill="{}" '
          'stroke="#fff" stroke-width="1.2"/>'.format(
              lx + 9, ly + 6, s["color"]))
        # label text (truncated to 24 chars so it fits)
        a('<text x="{}" y="{}" font-size="11" '
          'font-family="Arial,sans-serif" fill="#333">{}</text>'.format(
              lx + 24, ly + 10, s["label"][:24]))

    # ── Chart title ───────────────────────────────────────────
    # Centred over the plot area, 36 px above the top of the plot.
    title_x = PL + PW / 2
    title_y = PT - 16           # safely above the plot top edge
    a('<text x="{:.1f}" y="{}" text-anchor="middle" '
      'font-size="14" font-weight="bold" '
      'font-family="Arial,sans-serif" fill="#111">{}</text>'.format(
          title_x, title_y, title))

    # ── X-axis label ──────────────────────────────────────────
    # Centred under the x-axis tick labels, with enough room below.
    xlabel_x = PL + PW / 2
    xlabel_y = H - 12           # 12 px from the bottom of the canvas
    a('<text x="{:.1f}" y="{}" text-anchor="middle" '
      'font-size="13" font-family="Arial,sans-serif" '
      'fill="#333">{}</text>'.format(xlabel_x, xlabel_y, xlabel))

    # ── Y-axis label ──────────────────────────────────────────
    # Rotated -90° so it reads bottom-to-top beside the y-axis.
    # In SVG, rotate(-90) swaps x and y, so:
    #   x in rotated space  = -(vertical centre of plot area)
    #   y in rotated space  = distance from left edge of canvas
    ylabel_rot_x = -(PT + PH / 2)   # negative because of the rotation
    ylabel_rot_y = 18                # distance from left canvas edge
    a('<text transform="rotate(-90)" '
      'x="{:.1f}" y="{:.1f}" text-anchor="middle" '
      'font-size="13" font-family="Arial,sans-serif" '
      'fill="#333">{}</text>'.format(ylabel_rot_x, ylabel_rot_y, ylabel))

    # ── Assemble SVG ──────────────────────────────────────────
    svg  = ('<svg xmlns="http://www.w3.org/2000/svg" '
            'width="{}" height="{}">\n'.format(W, H))
    svg += "\n".join("  " + line for line in L)
    svg += "\n</svg>\n"

    with open(filename, "w") as f:
        f.write(svg)
    print("  [SAVED] {}".format(filename))
