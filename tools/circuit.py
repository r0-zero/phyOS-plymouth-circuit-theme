# Assets for the "circuit" theme: the phyOS logo on a chip, with light pulses
# running out along its traces.
NAME = "circuit"
MINT = hex_rgb("#3dffb4")
PALE = hex_rgb("#e6fff4")
CW, CH = 1600, 900  # trace canvas, centred on the chip
CHIP = 130          # half size of the chip

RIGHT = [
    [(130, -80), (200, -80), (300, -180), (560, -180)],
    [(130, -40), (260, -40), (320, -100), (700, -100)],
    [(130, 0), (480, 0), (540, 60), (760, 60)],
    [(130, 40), (230, 40), (330, 140), (620, 140)],
    [(130, 80), (180, 80), (300, 200), (450, 200)],
]
LEFT = [
    [(-130, -80), (-220, -80), (-320, -180), (-640, -180)],
    [(-130, -40), (-250, -40), (-310, -100), (-520, -100)],
    [(-130, 0), (-420, 0), (-480, -60), (-740, -60)],
    [(-130, 40), (-260, 40), (-360, 140), (-580, 140)],
    [(-130, 80), (-200, 80), (-320, 200), (-470, 200)],
]
TOP = [
    [(-60, -130), (-60, -200), (-160, -300), (-160, -380)],
    [(0, -130), (0, -400)],
    [(60, -130), (60, -230), (140, -310), (380, -310)],
]
BOTTOM = [
    [(-60, 130), (-60, 190), (-130, 260), (-400, 260)],
    [(0, 130), (0, 290)],
    [(60, 130), (60, 190), (130, 260), (400, 260)],
]
PATHS = RIGHT + LEFT + TOP + BOTTOM


def make(out, logo_path):
    w, h = 1920, 1080
    rgb = radial_gradient(w, h, w / 2, h * 0.45, (6, 26, 20), (1, 4, 3), 1000, 0.9)
    dither_save_rgb(rgb, os.path.join(out, "background.png"))

    c = canvas(CW, CH)
    d = ImageDraw.Draw(c)
    ox, oy = CW * SS // 2, CH * SS // 2

    def P(p):
        return (ox + p[0] * SS, oy + p[1] * SS)

    for path in PATHS:
        pts = [P(p) for p in path]
        d.line(pts, fill=MINT + (95,), width=3 * SS, joint="curve")
        x, y = pts[-1]
        r = 8 * SS
        d.ellipse((x - r, y - r, x + r, y + r), outline=MINT + (170,), width=3 * SS)
        d.ellipse((x - 3 * SS, y - 3 * SS, x + 3 * SS, y + 3 * SS), fill=MINT + (120,))
    # chip body with chamfered corners and pins
    k, ch = CHIP * SS, 22 * SS
    body = [(ox - k + ch, oy - k), (ox + k - ch, oy - k), (ox + k, oy - k + ch), (ox + k, oy + k - ch),
            (ox + k - ch, oy + k), (ox - k + ch, oy + k), (ox - k, oy + k - ch), (ox - k, oy - k + ch)]
    d.polygon(body, fill=(4, 18, 14, 235), outline=MINT + (210,), width=3 * SS)
    inner = [(ox + (x - ox) * 0.86, oy + (y - oy) * 0.86) for x, y in body]
    d.polygon(inner, outline=MINT + (60,), width=2 * SS)
    for path in PATHS:
        x, y = path[0]
        if abs(x) == CHIP:
            s = 1 if x > 0 else -1
            d.rectangle(sorted_box(P((x, y - 6)), P((x - s * 14, y + 6))), fill=MINT + (230,))
        else:
            s = 1 if y > 0 else -1
            d.rectangle(sorted_box(P((x - 6, y)), P((x + 6, y - s * 14))), fill=MINT + (230,))
    save(finish(glow(c, 4 * SS, 0.9), CW, CH), os.path.join(out, "traces.png"))

    sp = canvas(34, 34)
    d = ImageDraw.Draw(sp)
    m = 17 * SS
    d.ellipse((m - 4 * SS, m - 4 * SS, m + 4 * SS, m + 4 * SS), fill=PALE + (255,))
    sp = glow(glow(sp, 3 * SS, 1.5), 7 * SS, 1.3)
    arr = np.asarray(sp).astype(np.float32)
    # tint the halo mint while keeping the core white
    a = arr[..., 3:4] / 255
    core = np.clip((arr[..., 0:1] - 200) / 55, 0, 1)
    arr[..., :3] = np.array(MINT) * (1 - core) + np.array(PALE) * core
    save(finish(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), 34, 34),
         os.path.join(out, "spark.png"))

    pg = canvas(64, 64)
    d = ImageDraw.Draw(pg)
    m = 32 * SS
    d.ellipse((m - 9 * SS, m - 9 * SS, m + 9 * SS, m + 9 * SS), outline=PALE + (255,), width=3 * SS)
    pg = glow(pg, 9 * SS, 1.6)
    save(finish(pg, 64, 64), os.path.join(out, "pad-glow.png"))

    save(tint_logo(logo_path, 140, PALE, None, 0, 40), os.path.join(out, "logo.png"))
    save(tint_logo(logo_path, 140, MINT, MINT, 16, 40), os.path.join(out, "logo-glow.png"))
    bar_assets(out, MINT)
    password_assets(out, MINT, PALE, (3, 14, 10, 215))


def sorted_box(a, b):
    return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))


def path_script():
    lines = []
    for i, path in enumerate(PATHS):
        cum = [0.0]
        for (x0, y0), (x1, y1) in zip(path, path[1:]):
            cum.append(cum[-1] + math.hypot(x1 - x0, y1 - y0))
        lines.append("trace[%d].n = %d; trace[%d].len = %.1f;" % (i, len(path), i, cum[-1]))
        for j, ((x, y), dd) in enumerate(zip(path, cum)):
            lines.append("trace[%d].x[%d] = %d; trace[%d].y[%d] = %d; trace[%d].d[%d] = %.1f;"
                         % (i, j, x, i, j, y, i, j, dd))
    lines.append("traces = %d;" % len(PATHS))
    return "\n".join(lines)


TITLE = "phyOS Circuit"
DESCRIPTION = "phyOS logo on a chip with light pulses running along its traces"

SCRIPT = r'''
# phyOS "circuit" Plymouth theme: the phyOS logo on a chip, with light pulses
# running out along its traces.

Window.SetBackgroundTopColor(0.004, 0.016, 0.012);
Window.SetBackgroundBottomColor(0.004, 0.016, 0.012);

W = Window.GetWidth();
H = Window.GetHeight();
X0 = Window.GetX();
Y0 = Window.GetY();
u = Math.Min(W / 1920, H / 1080);
cx = X0 + W / 2;
cy = Y0 + H * 0.45;

tc.red = 0.9; tc.green = 1.0; tc.blue = 0.96;
dim.red = 0.45; dim.green = 0.8; dim.blue = 0.66;

fun scaled(name) {
    local.img = Image(name);
    return img.Scale(img.GetWidth() * u, img.GetHeight() * u);
}

fun centered(img, z) {
    local.s = Sprite(img);
    s.SetPosition(cx - img.GetWidth() / 2, cy - img.GetHeight() / 2, z);
    return s;
}

bg_image = Image("background.png");
bg = Sprite(bg_image.Scale(W, H));
bg.SetPosition(X0, Y0, -100);

traces_sprite = centered(scaled("traces.png"), 0);
logo_glow = centered(scaled("logo-glow.png"), 20);
logo_sprite = centered(scaled("logo.png"), 21);

@PATHS@

TRAIL = 8;
SPACING = 6;
SPEED = 5.2;
GAP = 320;

spark_image = scaled("spark.png");
pad_image = scaled("pad-glow.png");
spark_half = spark_image.GetWidth() / 2;
pad_half = pad_image.GetWidth() / 2;
for (i = 0; i < traces; i++) {
    for (k = 0; k < TRAIL; k++) {
        trace[i].spark[k] = Sprite(spark_image);
        trace[i].spark[k].SetZ(10 - k);
        trace[i].spark[k].SetOpacity(0);
    }
    trace[i].pad = Sprite(pad_image);
    local.n = trace[i].n - 1;
    trace[i].pad.SetPosition(cx + trace[i].x[n] * u - pad_half, cy + trace[i].y[n] * u - pad_half, 9);
    trace[i].pad.SetOpacity(0);
    # spread the start times so pulses do not leave together
    trace[i].offset = Math.Int(Math.Random() * (trace[i].len + GAP));
}

# point at distance s along trace t, in screen coordinates
fun trace_point(t, s) {
    local.j = 1;
    while (j < trace[t].n - 1 && trace[t].d[j] < s)
        j++;
    local.d0 = trace[t].d[j - 1];
    local.f = (s - d0) / (trace[t].d[j] - d0);
    local.p.x = cx + (trace[t].x[j - 1] + (trace[t].x[j] - trace[t].x[j - 1]) * f) * u;
    local.p.y = cy + (trace[t].y[j - 1] + (trace[t].y[j] - trace[t].y[j - 1]) * f) * u;
    return p;
}

bar_y = cy + 360 * u;
track_image = scaled("track.png");
track = Sprite(track_image);
track.SetPosition(cx - track_image.GetWidth() / 2, bar_y, 30);
bar_image = scaled("bar.png");
bar = Sprite();
bar.SetZ(31);
bar_pad = 12 * u;
bar_inner = bar_image.GetWidth() - 2 * bar_pad;
progress_shown = -1;

fun set_progress(p) {
    if (p < 0.005)
        p = 0.005;
    if (Math.Abs(p - progress_shown) < 0.004)
        return;
    progress_shown = p;
    bar.SetImage(bar_image.Scale(bar_inner * p + 2 * bar_pad, bar_image.GetHeight()));
    bar.SetPosition(cx - bar_inner / 2 - bar_pad, bar_y - bar_image.GetHeight() / 2 + 1, 31);
}
set_progress(0);

if (Plymouth.GetMode() != "boot") {
    track.SetOpacity(0);
    bar.SetOpacity(0);
}

prompt_y = bar_y - 20 * u;
msg_y = bar_y + 112 * u;

fun theme_prompt_active(on) {
    if (on) {
        track.SetOpacity(0);
        bar.SetOpacity(0);
    } else if (Plymouth.GetMode() == "boot") {
        track.SetOpacity(1);
        bar.SetOpacity(1);
    }
}

fun progress_callback(duration, progress) {
    set_progress(progress);
}
Plymouth.SetBootProgressFunction(progress_callback);

frame = 0;
fun refresh() {
    frame++;
    logo_glow.SetOpacity(0.45 + 0.55 * (0.5 + 0.5 * Math.Sin(frame * 0.05)));
    for (i = 0; i < traces; i++) {
        local.L = trace[i].len;
        local.cycle = L + GAP;
        local.s = frame * SPEED + trace[i].offset;
        s = s - Math.Int(s / cycle) * cycle;
        for (k = 0; k < TRAIL; k++) {
            local.sk = s - k * SPACING;
            if (sk < 0 || sk > L) {
                trace[i].spark[k].SetOpacity(0);
            } else {
                local.p = trace_point(i, sk);
                trace[i].spark[k].SetPosition(p.x - spark_half, p.y - spark_half, 10 - k);
                trace[i].spark[k].SetOpacity((1 - k / TRAIL) * (1 - k / TRAIL));
            }
        }
        if (s > L)
            trace[i].pad.SetOpacity(Math.Max(0, 1 - (s - L) / 90));
        else
            trace[i].pad.SetOpacity(0);
    }
}
Plymouth.SetRefreshFunction(refresh);
'''.replace("@PATHS@", path_script())
