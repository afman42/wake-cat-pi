import os, math, zlib, struct, binascii
W = H = 1024
buf = bytearray(W * H * 3)
DK = (43, 32, 54)
def fill(c): buf[:] = bytes(c) * (W * H)
def rect(x0, y0, x1, y1, c):
    x0 = max(0, int(x0)); x1 = min(W, int(x1)); y0 = max(0, int(y0)); y1 = min(H, int(y1))
    if x1 <= x0: return
    row = bytes(c) * (x1 - x0)
    for y in range(y0, y1): buf[(y * W + x0) * 3:(y * W + x1) * 3] = row
def ellipse(cx, cy, rx, ry, c):
    x0 = max(0, int(cx - rx)); x1 = min(W, int(cx + rx) + 1)
    y0 = max(0, int(cy - ry)); y1 = min(H, int(cy + ry) + 1)
    cc = bytes(c)
    for y in range(y0, y1):
        dy = (y + 0.5 - cy) / ry
        if abs(dy) > 1: continue
        dx = rx * math.sqrt(1 - dy * dy)
        a = max(0, int(cx - dx)); b = min(W, int(cx + dx) + 1)
        if b > a: buf[(y * W + a) * 3:(y * W + b) * 3] = cc * (b - a)
def circle(cx, cy, r, c): ellipse(cx, cy, r, r, c)
def oc(cx, cy, r, c, t=7): circle(cx, cy, r + t, DK); circle(cx, cy, r, c)
def oe(cx, cy, rx, ry, c, t=7): ellipse(cx, cy, rx + t, ry + t, DK); ellipse(cx, cy, rx, ry, c)
def rrect(x0, y0, x1, y1, r, c):
    cc = bytes(c); r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
    for y in range(max(0, int(y0)), min(H, int(y1) + 1)):
        py = y + 0.5; ins = 0
        if py < y0 + r: ins = r - math.sqrt(max(0, r * r - (y0 + r - py) ** 2))
        elif py > y1 - r: ins = r - math.sqrt(max(0, r * r - (py - (y1 - r)) ** 2))
        a = max(0, int(x0 + ins)); b = min(W, int(x1 - ins) + 1)
        if b > a: buf[(y * W + a) * 3:(y * W + b) * 3] = cc * (b - a)
def line(x0, y0, x1, y1, c, t):
    dx = x1 - x0; dy = y1 - y0
    n = max(1, int(math.hypot(dx, dy)))
    for i in range(n + 1): circle(x0 + dx * i / n, y0 + dy * i / n, t / 2, c)
def poly(pts, c):
    ys = [p[1] for p in pts]; cc = bytes(c); n = len(pts)
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        yc = y + 0.5; xs = []
        for i in range(n):
            xa, ya = pts[i]; xb, yb = pts[(i + 1) % n]
            if (ya <= yc < yb) or (yb <= yc < ya): xs.append(xa + (yc - ya) * (xb - xa) / (yb - ya))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            a = max(0, int(xs[i])); b = min(W, int(xs[i + 1]) + 1)
            if b > a: buf[(y * W + a) * 3:(y * W + b) * 3] = cc * (b - a)
def arcat(cx, cy, rx, ry, a0, a1, c, t):
    n = max(8, int(abs(a1 - a0) / 180 * math.pi * max(rx, ry)))
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        circle(cx + rx * math.cos(a), cy + ry * math.sin(a), t / 2, c)
def arc(cx, cy, rx, ry, a0, a1, c, t):
    arcat(cx, cy, rx, ry, a0, a1, DK, t + 6); arcat(cx, cy, rx, ry, a0, a1, c, t)
def png():
    raw = bytearray(); st = W * 3
    for y in range(H): raw.append(0); raw += buf[y * st:(y + 1) * st]
    def ch(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', binascii.crc32(t + d) & 0xffffffff)
    return (b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
            + ch(b'IDAT', zlib.compress(bytes(raw), 9)) + ch(b'IEND', b''))
# ---- background ----
CREAM = (252, 236, 205); TEAL = (64, 145, 160); TEAL_D = (42, 100, 116)
ORANGE = (246, 146, 48); ORANGE_D = (214, 108, 30); BELLY = (255, 206, 124)
PURPLE = (146, 92, 210); PURPLE_L = (178, 132, 236)
RED = (226, 60, 68); RED_D = (150, 32, 44); WHITE = (255, 250, 240)
SKY = (112, 190, 238); YEL = (255, 214, 64); PINK = (255, 132, 158)
BLUE = (150, 220, 250)
fill(CREAM)
rect(0, 690, W, H, TEAL)
rect(0, 690, W, 704, TEAL_D)
# round window
oc(830, 152, 104, WHITE)
circle(830, 152, 94, SKY)
for i in range(8):
    a = i * math.pi / 4 + 0.2
    line(860 + 30 * math.cos(a), 128 + 30 * math.sin(a), 860 + 47 * math.cos(a), 128 + 47 * math.sin(a), YEL, 8)
oc(860, 128, 26, YEL, 4)
line(830, 62, 830, 242, WHITE, 10)
line(740, 152, 920, 152, WHITE, 10)
# purple cushion
ellipse(665, 748, 337, 157, DK)
ellipse(665, 748, 330, 150, PURPLE)
ellipse(612, 684, 200, 64, PURPLE_L)
# ---- end chunk 2 ----
# ---- cat ----
# striped tail wrapped round cushion front
for i in range(141):
    a = math.radians(38 + i * (104 / 140))
    x = 665 + 300 * math.cos(a); y = 748 + 118 * math.sin(a)
    circle(x, y, 23, DK)
for i in range(141):
    a = math.radians(38 + i * (104 / 140))
    x = 665 + 300 * math.cos(a); y = 748 + 118 * math.sin(a)
    circle(x, y, 16, ORANGE_D if (i // 14) % 2 else ORANGE)
# fat body on its back
oe(640, 612, 285, 205, ORANGE)
ellipse(648, 652, 186, 136, BELLY)
for a0, a1 in ((150, 172), (178, 200), (206, 228)):
    arcat(640, 612, 262, 172, a0, a1, ORANGE_D, 16)
# relaxed hind paws in the air
for (px, py) in ((428, 500), (502, 432)):
    oe(px, py, 40, 60, ORANGE)
    ellipse(px, py + 14, 18, 22, PINK)
    for k in (-1, 0, 1): circle(px + k * 18, py - 26, 7, PINK)
# big blissful head
oe(832, 458, 152, 136, ORANGE)
ellipse(836, 522, 66, 44, BELLY)
# left ear
L = [(712, 392), (748, 278), (820, 350)]
for i in range(3): line(*L[i], *L[(i + 1) % 3], DK, 16)
poly(L, ORANGE)
poly([(742, 370), (760, 312), (796, 352)], PINK)
# closed happy left eye (arched)
arcat(788, 452, 29, 20, 200, 340, DK, 13)
# pink nose + content smile
ellipse(838, 512, 20, 15, DK); ellipse(838, 512, 15, 10, PINK)
arcat(838, 534, 26, 16, 20, 160, DK, 6)
# drooping whiskers
for (xa, ya, xb, yb) in ((748, 524, 666, 548), (748, 540, 660, 574), (752, 556, 672, 598),
                          (922, 528, 1002, 552), (922, 544, 1006, 578), (918, 560, 998, 602)):
    line(xa, ya, xb, yb, DK, 4)
# floppy ear draped over right eye like a sleep mask
F = [(876, 336), (950, 356), (948, 420), (902, 488), (860, 458), (878, 396)]
for i in range(len(F)): line(*F[i], *F[(i + 1) % len(F)], DK, 16)
poly(F, ORANGE)
poly([(898, 385), (930, 400), (905, 452), (884, 430)], PINK)
# drool bubble at mouth corner
circle(874, 568, 18, DK); circle(874, 568, 13, BLUE); circle(869, 563, 4, WHITE)
# sleep bubbles drifting up from nose
for (bx, by, br) in ((868, 384, 14), (904, 320, 20), (940, 254, 27)):
    circle(bx, by, br + 5, DK); circle(bx, by, br, BLUE)
    circle(bx - br // 3, by - br // 3, max(3, br // 4), WHITE)
# ---- end chunk 3 ----
# ---- frantic alarm clock (left) ----
CX, CY = 215, 626
# skid marks on floor
for (xa, ya, xb, yb) in ((16, 878, 72, 870), (40, 894, 92, 886), (356, 872, 414, 878), (348, 888, 400, 895)):
    line(xa, ya, xb, yb, TEAL_D, 7)
# shaking echo outlines
arcat(CX + 12, CY + 2, 131, 131, -50, 40, DK, 6)
arcat(CX - 10, CY - 2, 131, 131, 140, 220, DK, 6)
# legs braced & skidding
for (xa, ya, xb, yb, fx, fy) in ((176, 742, 96, 826, 80, 836), (262, 742, 342, 826, 358, 836)):
    line(xa, ya, xb, yb, DK, 22); line(xa, ya, xb, yb, RED, 12)
    oe(fx, fy, 34, 15, RED); line(fx - 14, fy + 2, fx + 12, fy + 2, DK, 4)
# left arm banging cymbal with drumstick
line(112, 604, 62, 598, DK, 20); line(112, 604, 62, 598, RED, 11)
line(62, 598, 50, 552, DK, 18); line(62, 598, 50, 552, RED, 10)
arcat(46, 470, 48, 22, 195, 345, DK, 5); arcat(58, 474, 52, 26, 20, 80, DK, 5)
line(50, 552, 56, 492, DK, 9)
oe(46, 470, 40, 11, YEL, 5)
oe(50, 552, 12, 12, RED, 4)
# cymbal crash arcs
arcat(46, 448, 34, 16, 200, 340, YEL, 5); arcat(74, 446, 28, 14, 260, 360, YEL, 5)
# right arm yanking cushion edge
line(326, 646, 366, 674, DK, 20); line(326, 646, 366, 674, RED, 11)
line(366, 674, 352, 700, DK, 18); line(366, 674, 352, 700, RED, 10)
oe(350, 698, 13, 13, RED, 4)
# gold twin bells
for bx in (132, 298):
    oc(bx, 468, 42, YEL)
    arcat(bx, 468, 26, 26, 200, 250, WHITE, 5)
arcat(132, 468, 66, 66, 140, 240, DK, 11); arcat(132, 468, 83, 83, 155, 225, DK, 8)
arcat(132, 468, 97, 97, 163, 217, DK, 6)
arcat(298, 468, 66, 66, -60, 40, DK, 11); arcat(298, 468, 83, 83, -45, 25, DK, 8)
arcat(298, 468, 97, 97, -37, 17, DK, 6)
# blurred hammer between bells
circle(215, 426, 22, DK); circle(215, 426, 17, (120, 112, 140)); circle(208, 419, 5, WHITE)
arcat(215, 426, 34, 24, 190, 350, DK, 4)
# red round body
oc(CX, CY, 125, RED)
# snooze button on top between bells
oc(215, 491, 36, YEL, 6)
# clock face with tick marks only
oc(CX, CY, 92, WHITE)
for i in range(12):
    a = math.radians(i * 30 - 90)
    r0 = 70 if i == 0 else 76
    line(CX + r0 * math.cos(a), CY + r0 * math.sin(a), CX + 84 * math.cos(a), CY + 84 * math.sin(a), DK, 6 if i == 0 else 4)
# hands at noon (both straight up)
line(CX, CY, CX, CY - 56, DK, 13); line(CX, CY, CX, CY - 78, DK, 8)
circle(CX, CY, 10, DK); circle(CX, CY, 4, RED)
# bulging crossed eyes + strain brows
for ex, px in ((182, 195), (248, 235)):
    circle(ex, 590, 27, DK); circle(ex, 590, 22, WHITE)
    circle(px, 596, 10, DK); circle(px - 3, 592, 3, WHITE)
line(150, 552, 194, 568, DK, 9); line(280, 552, 236, 568, DK, 9)
# huge shouting mouth
ellipse(CX, 672, 58, 43, DK); ellipse(CX, 672, 51, 36, (92, 24, 40))
rrect(CX - 24, 640, CX + 24, 655, 4, WHITE)
ellipse(CX, 694, 30, 14, PINK)
# vein bulge on body
for (xa, ya, xb, yb) in ((300, 560, 314, 574), (314, 574, 300, 588), (314, 574, 326, 558)):
    line(xa, ya, xb, yb, RED_D, 5)
# flying sweat drops
for (dx, dy, r) in ((64, 520, 9), (48, 592, 11), (356, 556, 9)):
    ellipse(dx, dy - r * 2, r * 0.6, r * 1.1, DK); circle(dx, dy, r + 4, DK); circle(dx, dy, r, BLUE)
    circle(dx - r // 3, dy - r // 3, 3, WHITE)
# ---- end chunk 4 ----
# ---- the gag: long lazy paw pinning the snooze button ----
for (xa, ya, xb, yb) in ((470, 600, 392, 566), (392, 566, 318, 522), (318, 522, 274, 486)):
    line(xa, ya, xb, yb, DK, 58)
for (xa, ya, xb, yb) in ((470, 600, 392, 566), (392, 566, 318, 522), (318, 522, 274, 486)):
    line(xa, ya, xb, yb, ORANGE, 42)
oe(244, 464, 52, 40, ORANGE)
ellipse(244, 476, 25, 16, PINK)
for (tx, ty) in ((218, 444), (244, 433), (270, 444)): circle(tx, ty, 9, PINK)
# ---- failed props on the floor ----
# deflated air horn
ellipse(96, 962, 74, 9, TEAL_D)
HN = [(36, 952), (26, 922), (118, 912), (150, 900), (170, 903), (172, 928), (150, 936), (118, 950)]
for i in range(len(HN)): line(*HN[i], *HN[(i + 1) % len(HN)], DK, 14)
poly(HN, (150, 168, 190))
for (xa, ya, xb, yb) in ((60, 932, 74, 946), (92, 924, 104, 940), (128, 918, 138, 934)):
    line(xa, ya, xb, yb, (104, 120, 146), 5)
rrect(158, 904, 184, 928, 6, DK)
# spilled coffee cup + puddle
ellipse(286, 966, 60, 10, (122, 72, 42))
ellipse(276, 964, 34, 5, (156, 96, 58))
C = [(238, 906), (318, 898), (326, 934), (246, 950)]
for i in range(len(C)): line(*C[i], *C[(i + 1) % len(C)], DK, 14)
poly(C, WHITE)
circle(332, 912, 19, DK); circle(332, 912, 11, TEAL)
ellipse(240, 928, 11, 22, DK); ellipse(240, 928, 7, 17, (92, 52, 34))
# ---- output ----
def main():
    data = png()
    out = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out, exist_ok=True)
    p = os.path.join(out, 'entry.png')
    with open(p, 'wb') as f: f.write(data)
    os.chmod(p, 0o644)
    print(len(data))
if __name__ == '__main__': main()
