import cairocffi as cairo, math, sys, subprocess, random

W, H, FPS = 1080, 1920, 30
DUR = 25.6
FONT = "Poppins"

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(t): t = clamp(t); return 1 - (1 - t) ** 3
def back(t):
    t = clamp(t); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2
def win(t, a, b, fi=0.35, fo=0.35):
    if t < a or t > b: return 0.0
    return min(clamp((t - a) / fi), clamp((b - t) / fo))

random.seed(3)
PARTICLES = [(random.uniform(0, W), random.uniform(0, H), random.uniform(2, 6), random.uniform(15, 45), random.uniform(0, 6.28)) for _ in range(70)]

# ---------- drawing helpers ----------
def background(cr, t):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.03, 0.12, 0.22)
    g.add_color_stop_rgb(1, 0.01, 0.03, 0.08)
    cr.set_source(g); cr.paint()
    # light rays
    for i in range(4):
        x = 150 + i * 260 + 40 * math.sin(t * 0.3 + i)
        cr.move_to(x - 60, 0); cr.line_to(x + 60, 0); cr.line_to(x + 260, H * 0.7); cr.line_to(x + 40, H * 0.7); cr.close_path()
        rg = cairo.LinearGradient(0, 0, 0, H * 0.7)
        rg.add_color_stop_rgba(0, 0.6, 0.85, 1, 0.07); rg.add_color_stop_rgba(1, 0.6, 0.85, 1, 0)
        cr.set_source(rg); cr.fill()
    for (x, y, r, sp, ph) in PARTICLES:
        yy = (y - t * sp) % H
        xx = x + 10 * math.sin(t * 0.8 + ph)
        cr.arc(xx, yy, r, 0, 6.283); cr.set_source_rgba(0.7, 0.9, 1, 0.18); cr.fill()

def heart_path(cr, cx, cy, s):
    cr.new_path()
    for i in range(61):
        a = i / 60 * 2 * math.pi
        x = 16 * math.sin(a) ** 3
        y = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        px, py = cx + x * s / 16, cy + y * s / 16
        cr.line_to(px, py) if i else cr.move_to(px, py)
    cr.close_path()

def heart(cr, cx, cy, s, col, alpha=1.0, glow=0.0):
    if s <= 0 or alpha <= 0: return
    if glow > 0:
        rg = cairo.RadialGradient(cx, cy, 0, cx, cy, s * 2.2)
        rg.add_color_stop_rgba(0, col[0], col[1], col[2], 0.55 * glow * alpha)
        rg.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
        cr.set_source(rg); cr.arc(cx, cy, s * 2.2, 0, 6.283); cr.fill()
    heart_path(cr, cx, cy, s)
    cr.set_source_rgba(col[0], col[1], col[2], alpha); cr.fill_preserve()
    cr.set_source_rgba(1, 1, 1, 0.5 * alpha); cr.set_line_width(4); cr.stroke()

def beat(t, rate, phase=0.0):
    p = ((t * rate + phase) % 1.0)
    return math.exp(-((p - 0.0) / 0.06) ** 2) + 0.6 * math.exp(-((p - 0.2) / 0.06) ** 2) + math.exp(-((p - 1.0) / 0.06) ** 2)

def octopus(cr, cx, cy, t, body, swim=0.0, xray=0.0):
    # tentacles
    n = 8
    for i in range(n):
        base_a = math.pi * (0.12 + 0.76 * i / (n - 1))
        bx = cx + 150 * math.cos(base_a)
        by = cy + 120
        pts = []
        L = 470 * (1 - 0.25 * swim)
        for k in range(25):
            u = k / 24
            spread = math.cos(base_a) * (1 - 0.75 * swim)
            x = bx + spread * u * L * 0.9 + 45 * math.sin(t * 2.2 + i * 0.9 + u * 5) * u
            y = by + u * L * (0.55 + 0.45 * swim) + 30 * math.cos(t * 1.7 + i) * u * (1 - swim)
            pts.append((x, y, (1 - u) * 46 + 8))
        for k in range(len(pts) - 1):
            x0, y0, w0 = pts[k]; x1, y1, _ = pts[k + 1]
            cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_width(w0)
            cr.move_to(x0, y0); cr.line_to(x1, y1)
            cr.set_source_rgb(body[0] * 0.85, body[1] * 0.85, body[2] * 0.85); cr.stroke()
        # suckers
        for k in range(3, 22, 3):
            x, y, w = pts[k]
            cr.arc(x, y, w * 0.22, 0, 6.283); cr.set_source_rgba(1, 0.85, 0.8, 0.55); cr.fill()
    # mantle
    cr.save(); cr.translate(cx, cy - 40); cr.scale(1.0, 1.18)
    g = cairo.RadialGradient(-60, -120, 20, 0, 0, 260)
    g.add_color_stop_rgb(0, min(1, body[0] * 1.3), min(1, body[1] * 1.3), min(1, body[2] * 1.3))
    g.add_color_stop_rgb(1, body[0] * 0.8, body[1] * 0.8, body[2] * 0.8)
    cr.arc(0, 0, 230, 0, 6.283); cr.set_source(g); cr.fill(); cr.restore()
    # xray window
    if xray > 0:
        cr.save(); cr.translate(cx, cy - 40); cr.scale(1.0, 1.18)
        cr.arc(0, 0, 230, 0, 6.283); cr.set_source_rgba(0.02, 0.05, 0.12, 0.72 * xray); cr.fill()
        cr.restore()
    # eyes
    for sx in (-1, 1):
        ex, ey = cx + sx * 95, cy + 90
        blink = 1.0 if (t % 4.0) > 0.12 else 0.15
        cr.save(); cr.translate(ex, ey); cr.scale(1, blink)
        cr.arc(0, 0, 44, 0, 6.283); cr.set_source_rgb(1, 0.97, 0.9); cr.fill()
        cr.arc(sx * 6, 6, 22, 0, 6.283); cr.set_source_rgb(0.08, 0.06, 0.1); cr.fill()
        cr.arc(sx * 6 - 8, -4, 7, 0, 6.283); cr.set_source_rgb(1, 1, 1); cr.fill()
        cr.restore()

def text_center(cr, s, y, size, col=(1, 1, 1), alpha=1.0, weight=cairo.FONT_WEIGHT_BOLD, dy=0.0, scale=1.0, box=None):
    if alpha <= 0: return
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, weight)
    cr.set_font_size(size * scale)
    xb, yb, ew, eh, _, _ = cr.text_extents(s)
    x = W / 2 - ew / 2 - xb
    yy = y + dy
    if box:
        pad = 26
        rx, ry, rw, rh = x - pad, yy + yb - pad * 0.8, ew + 2 * pad, eh + pad * 1.6
        r = 22
        cr.new_path()
        cr.arc(rx + rw - r, ry + r, r, -1.5708, 0); cr.arc(rx + rw - r, ry + rh - r, r, 0, 1.5708)
        cr.arc(rx + r, ry + rh - r, r, 1.5708, 3.1416); cr.arc(rx + r, ry + r, r, 3.1416, 4.7124); cr.close_path()
        cr.set_source_rgba(box[0], box[1], box[2], alpha); cr.fill()
    # shadow
    cr.move_to(x + 5, yy + 6); cr.set_source_rgba(0, 0, 0, 0.45 * alpha); cr.show_text(s)
    cr.move_to(x, yy); cr.set_source_rgba(col[0], col[1], col[2], alpha); cr.show_text(s)

def line_in(t, start, end, txt, y, size, col=(1, 1, 1), box=None):
    a = win(t, start, end, 0.3, 0.3)
    k = ease((t - start) / 0.45)
    text_center(cr_g, txt, y, size, col, a, dy=(1 - k) * 40, box=box)

RED = (0.95, 0.25, 0.35)
GREY = (0.45, 0.48, 0.55)
BLUE = (0.25, 0.6, 1.0)
YEL = (1.0, 0.85, 0.2)

OB=[0,4,10,16,24,28.7,34.0]
NB=[0,2.8,6.0,9.6,14.6,19.0,25.6]
def warp(rt):
    for i in range(6):
        if rt < NB[i+1] or i==5:
            return OB[i]+(rt-NB[i])*(OB[i+1]-OB[i])/(NB[i+1]-NB[i])

def frame(cr, rt):
    global cr_g; cr_g = cr
    t = warp(rt)
    background(cr, rt)

    # octopus position: swims up during 16.5-23
    swim = clamp((t - 17.2) / 0.8) * (1 - clamp((t - 23.2) / 0.8))
    rise = math.sin(clamp((t - 17.2) / 6.0) * math.pi) * 140
    cx, cy = W / 2, 1120 - rise + 12 * math.sin(rt * 1.3)
    body = (0.88, 0.38, 0.42)
    if t > 28.8:
        m = clamp((t - 28.8) / 0.8)
        body = (0.88 - 0.6 * m, 0.38 + 0.12 * m, 0.42 + 0.5 * m)
    xray = clamp((t - 0.6) / 0.5) * (1 - clamp((t - 28.6) / 0.6))
    octopus(cr, cx, cy, rt, body, swim, xray)

    # hearts
    hy = cy - 60
    pos = [(cx - 120, hy + 30), (cx + 120, hy + 30), (cx, hy - 70)]
    for i, (hx, hyy) in enumerate(pos):
        appear = back((t - (1.0 + 0.3 * i)) / 0.5) * (1 - clamp((t - 28.6) / 0.6))
        if appear <= 0: continue
        gill = i < 2
        stopped = (i == 2 and 19.6 <= t < 23.6)
        if gill:
            hl = 1.0 if (t < 4 or 4 <= t < 10 or t >= 16) else 0.35
        else:
            hl = 1.0 if (t < 4 or t >= 10) else 0.35
        b = 0 if stopped else beat(rt, 1.1, 0.0 if gill else 0.08)
        col = GREY if stopped else RED
        size = (52 if i == 2 else 40) * appear * (1 + 0.16 * b)
        heart(cr, hx, hyy, size, col, alpha=hl, glow=(0 if stopped else hl * (0.5 + b)))
        if 4.4 <= t < 10 and gill:
            text_center_at(cr, "GILL", hx, hyy - 55, 34, YEL, win(t, 4.4, 10))
        if 10.4 <= t < 16 and i == 2:
            text_center_at(cr, "BODY", hx, hyy - 80, 34, YEL, win(t, 10.4, 16))

    # ECG strip during S4
    ecg_a = win(t, 17.0, 24.0, 0.4, 0.4)
    if ecg_a > 0:
        draw_ecg(cr, t, 1680, ecg_a, stopped_after=19.6)

    # ---- texts ----
    line_in(t, 0.15, 3.9, "Octopuses have", 400, 78)
    if 0.7 <= t < 3.9:
        a = win(t, 0.7, 3.9, 0.2, 0.3); s = back((t - 0.7) / 0.45)
        text_center(cr, "3 HEARTS", 560, 150, YEL, a, scale=max(0.01, s))
    line_in(t, 4.1, 9.9, "Two of them pump blood", 380, 66)
    line_in(t, 4.5, 9.9, "through the gills", 480, 66, YEL)
    line_in(t, 10.1, 15.9, "The third one pumps it", 380, 66)
    line_in(t, 10.5, 15.9, "to the rest of the body", 480, 66, YEL)
    line_in(t, 16.1, 23.9, "But when an octopus", 300, 66)
    line_in(t, 16.5, 23.9, "SWIMS...", 410, 96, YEL)
    if 19.6 <= t < 23.9:
        a = win(t, 19.6, 23.9, 0.15, 0.3); s = back((t - 19.6) / 0.35)
        text_center(cr, "that heart STOPS", 560, 84, (1, 1, 1), a, scale=max(0.01, s), box=(0.85, 0.15, 0.25))
    line_in(t, 24.1, 28.6, "So swimming wears it out.", 380, 62)
    line_in(t, 24.6, 28.6, "That's why it prefers", 490, 66, YEL)
    line_in(t, 24.9, 28.6, "to CRAWL.", 590, 84, YEL)
    line_in(t, 28.8, 34.5, "Bonus: its blood is", 360, 66)
    if 29.3 <= t:
        a = win(t, 29.3, 34.5, 0.2, 0.3); s = back((t - 29.3) / 0.45)
        text_center(cr, "BLUE", 520, 160, BLUE, a, scale=max(0.01, s))
    line_in(t, 30.3, 34.5, "(copper instead of iron)", 610, 44, (0.75, 0.85, 1))
    if t >= 28.8:
        for k in range(6):
            ph = (t * 0.6 + k / 6) % 1
            dx = W / 2 + (k - 2.5) * 150
            dy = 1450 + ph * 300
            drop(cr, dx, dy, 22, BLUE, clamp((t - 29.0) / 0.5) * (1 - ph))
    line_in(t, 31.6, 34.5, "Follow for a weird fact every day", 740, 46, (1, 1, 1), box=(0.12, 0.3, 0.55))

    # progress bar
    cr.rectangle(0, H - 10, W * rt / DUR, 10); cr.set_source_rgba(1, 0.85, 0.2, 0.9); cr.fill()

def text_center_at(cr, s, x, y, size, col, alpha):
    if alpha <= 0: return
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(size)
    e = cr.text_extents(s)
    cr.move_to(x - e[2] / 2 - e[0], y); cr.set_source_rgba(col[0], col[1], col[2], alpha); cr.show_text(s)

def drop(cr, x, y, r, col, a):
    if a <= 0: return
    cr.new_path(); cr.move_to(x, y - r * 2.2)
    cr.curve_to(x + r * 0.2, y - r, x + r, y - r * 0.4, x + r, y + r * 0.2)
    cr.arc(x, y + r * 0.2, r, 0, math.pi)
    cr.curve_to(x - r, y - r * 0.4, x - r * 0.2, y - r, x, y - r * 2.2)
    cr.set_source_rgba(col[0], col[1], col[2], a); cr.fill()

def draw_ecg(cr, t, y, a, stopped_after):
    x0, x1 = 120, W - 120
    cr.rectangle(x0 - 30, y - 110, x1 - x0 + 60, 220); cr.set_source_rgba(0, 0, 0, 0.35 * a); cr.fill()
    span = 3.0
    cr.new_path()
    for px in range(x0, x1, 4):
        u = (px - x0) / (x1 - x0)
        tt = t - span * (1 - u)
        v = 0.0
        if tt < stopped_after:
            p = (tt * 1.1) % 1
            v = -math.exp(-((p - 0.5) / 0.025) ** 2) * 90 + 25 * math.exp(-((p - 0.56) / 0.03) ** 2)
        cr.line_to(px, y + v)
    st = t >= stopped_after
    c = (1, 0.3, 0.35) if st else (0.3, 1, 0.6)
    cr.set_source_rgba(c[0], c[1], c[2], a); cr.set_line_width(6); cr.stroke()
    text_center_at(cr, "BODY HEART", W / 2, y - 125, 30, c, a * 0.9)

def main(out, only=None):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(surf)
    if only is not None:
        for tt in only:
            frame(cr, tt); surf.write_to_png(f"{out}_{tt:05.1f}.png")
        return
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for f in range(int(DUR * FPS)):
        frame(cr, f / FPS)
        surf.flush()
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); p.wait()
    sys.exit(p.returncode)

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        main("/home/claude/short1/still", [1.5, 4.5, 8, 12.5, 17, 24])
    else:
        main(sys.argv[2])
