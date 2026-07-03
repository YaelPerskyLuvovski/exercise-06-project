import json, math, subprocess, sys, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
FPS = 30
random.seed(7)

ROOT = Path(__file__).resolve().parents[1]
SPEC = json.loads((ROOT / "docs" / "scenes.json").read_text())
FONT_PATH = str(ROOT / "assets" / "NotoSansHebrew.ttf")

def font(size, weight=700):
    f = ImageFont.truetype(FONT_PATH, size)
    try:
        f.set_variation_by_axes([weight, 100])
    except Exception:
        pass
    return f

FONT_BIG = font(74, 700)
FONT_MED = font(46, 600)

def lerp(a, b, t):
    return a + (b - a) * t

def clamp(t, lo=0.0, hi=1.0):
    return max(lo, min(hi, t))

def ease_out_cubic(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3

def ease_in_out(t):
    t = clamp(t)
    return 0.5 - 0.5 * math.cos(math.pi * t)

def lerp_color(c1, c2, t):
    return tuple(int(lerp(c1[i], c2[i], t)) for i in range(3))

def draw_gradient(draw, c_top, c_bottom):
    for y in range(H):
        t = y / H
        draw.line([(0, y), (W, y)], fill=lerp_color(c_top, c_bottom, t))

def rounded_rect(draw, box, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

def draw_text_center(img, draw, text, cy, f, fill, alpha=255):
    if alpha < 255:
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.text((W / 2, cy), text, font=f, fill=(*fill, alpha), anchor="mm")
        img.alpha_composite(layer)
    else:
        draw.text((W / 2, cy), text, font=f, fill=fill, anchor="mm")

def text_alpha(t, t_in, t_out, fade=0.6):
    if t < t_in or t > t_out + fade:
        return 0
    if t < t_in + fade:
        return int(255 * ease_in_out((t - t_in) / fade))
    if t > t_out:
        return int(255 * (1 - ease_in_out((t - t_out) / fade)))
    return 255

# ---------- Avatar ----------
def draw_avatar(img, draw, cx, cy, scale, mood, shake=0.0, t=0.0):
    ox = math.sin(t * 40) * shake
    oy = math.cos(t * 37) * shake * 0.6
    cx += ox
    cy += oy
    r = 70 * scale
    body_fill = (60, 70, 110)
    draw.rounded_rectangle([cx - r * 0.55, cy + r * 0.2, cx + r * 0.55, cy + r * 1.9],
                            radius=r * 0.4, fill=body_fill)
    if mood in ("stress",):
        for side in (-1, 1):
            ax = cx + side * r * 0.7
            ay = cy + r * (0.9 + 0.3 * math.sin(t * 25 + side))
            draw.line([(cx + side * r * 0.5, cy + r * 0.5), (ax, ay)], fill=body_fill, width=int(14 * scale))
    else:
        for side in (-1, 1):
            ax = cx + side * r * 0.9
            ay = cy + r * 1.0
            draw.line([(cx + side * r * 0.5, cy + r * 0.55), (ax, ay)], fill=body_fill, width=int(14 * scale))
    draw.ellipse([cx - r, cy - r, cx + r, cy], fill=(250, 214, 165))
    eye_y = cy - r * 0.5
    for side in (-1, 1):
        ex = cx + side * r * 0.32
        draw.ellipse([ex - 6 * scale, eye_y - 6 * scale, ex + 6 * scale, eye_y + 6 * scale], fill=(40, 40, 50))
    if mood == "stress":
        draw.arc([cx - r * 0.35, cy - r * 0.25, cx + r * 0.35, cy + r * 0.15], 200, 340, fill=(120, 40, 40), width=6)
    elif mood == "neutral":
        draw.line([(cx - r * 0.3, cy - r * 0.05), (cx + r * 0.3, cy - r * 0.05)], fill=(120, 80, 60), width=5)
    else:
        draw.arc([cx - r * 0.35, cy - r * 0.2, cx + r * 0.35, cy + r * 0.35], 20, 160, fill=(120, 80, 60), width=6)

# ---------- Scene 1: Problem ----------
def scene1(t, spec):
    dur = spec["end"] - spec["start"]
    p = clamp(t / dur)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    draw = ImageDraw.Draw(img)
    top = lerp_color((255, 214, 200), (255, 150, 130), p)
    bottom = lerp_color((255, 170, 150), (235, 90, 90), p)
    draw_gradient(draw, top, bottom)

    grid_x0, grid_y0, grid_x1, grid_y1 = 140, 260, 900, 900
    rows, cols = 5, 4
    for r in range(rows + 1):
        y = lerp(grid_y0, grid_y1, r / rows)
        draw.line([(grid_x0, y), (grid_x1, y)], fill=(255, 255, 255, 90), width=2)
    for c in range(cols + 1):
        x = lerp(grid_x0, grid_x1, c / cols)
        draw.line([(x, grid_y0), (x, grid_y1)], fill=(255, 255, 255, 90), width=2)

    n_blocks = int(lerp(2, 16, ease_out_cubic(p)))
    rnd = random.Random(42)
    for i in range(n_blocks):
        r = rnd.randint(0, rows - 1)
        c = rnd.randint(0, cols - 1)
        jitter = rnd.uniform(-18, 18)
        x0 = lerp(grid_x0, grid_x1, c / cols) + jitter
        x1 = lerp(grid_x0, grid_x1, (c + 1) / cols) + jitter + rnd.uniform(0, 40)
        y0 = lerp(grid_y0, grid_y1, r / rows) + rnd.uniform(-10, 10)
        y1 = lerp(grid_y0, grid_y1, (r + 1) / rows) + rnd.uniform(-10, 10)
        rounded_rect(draw, [x0, y0, x1, y1], 10, fill=(210, 50, 50, 190))

    cx, cy, cr = 1550, 300, 130
    draw.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=(255, 255, 255, 235), outline=(120, 40, 40), width=6)
    spin_speed = lerp(2.0, 9.0, ease_out_cubic(p))
    ang = t * spin_speed * 2 * math.pi
    hx = cx + math.cos(ang) * cr * 0.7
    hy = cy + math.sin(ang) * cr * 0.7
    draw.line([(cx, cy), (hx, hy)], fill=(180, 30, 30), width=8)
    hx2 = cx + math.cos(ang * 0.3) * cr * 0.4
    hy2 = cy + math.sin(ang * 0.3) * cr * 0.4
    draw.line([(cx, cy), (hx2, hy2)], fill=(180, 30, 30), width=6)

    n_notes = int(lerp(0, 22, ease_out_cubic(p)))
    rnd2 = random.Random(99)
    palette = [(255, 235, 130), (255, 180, 140), (255, 210, 210)]
    for i in range(n_notes):
        nx = rnd2.uniform(1150, 1850)
        ny = rnd2.uniform(450, 1000)
        rot_jit = rnd2.uniform(-25, 25)
        size = rnd2.uniform(46, 78)
        note = Image.new("RGBA", (int(size), int(size)), (0, 0, 0, 0))
        nd = ImageDraw.Draw(note)
        nd.rectangle([0, 0, size, size], fill=rnd2.choice(palette))
        note = note.rotate(rot_jit, expand=True)
        img.alpha_composite(note, (int(nx), int(ny)))

    n_bub = int(lerp(0, 10, ease_out_cubic(p)))
    for i in range(n_bub):
        bx = 1650 + (i % 5) * 55
        by = 620 + (i // 5) * 55
        draw.ellipse([bx - 16, by - 16, bx + 16, by + 16], fill=(200, 20, 20, 230))
        draw.text((bx, by), "!", font=font(20, 800), fill=(255, 255, 255), anchor="mm")

    shake = lerp(2, 16, ease_out_cubic(p))
    draw_avatar(img, draw, 520, 950, 1.6, "stress", shake=shake, t=t)

    alpha = text_alpha(t, spec["text_in"] - spec["start"], spec["text_out"] - spec["start"])
    if alpha > 0:
        box = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bd = ImageDraw.Draw(box)
        bd.rounded_rectangle([300, 970, 1620, 1060], radius=20, fill=(20, 10, 10, min(160, alpha)))
        img.alpha_composite(box)
        draw2 = ImageDraw.Draw(img)
        draw_text_center(img, draw2, spec["on_screen_text"], 1015, FONT_BIG, (255, 245, 240), alpha)
    return img.convert("RGB")

# ---------- Scene 2: Discovery ----------
def scene2(t, spec):
    dur = spec["end"] - spec["start"]
    p = clamp(t / dur)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    draw = ImageDraw.Draw(img)
    cross = ease_in_out(clamp(p / 0.35))
    top = lerp_color((255, 150, 130), (190, 210, 255), cross)
    bottom = lerp_color((235, 90, 90), (110, 150, 235), cross)
    draw_gradient(draw, top, bottom)

    px0, py0, px1, py1 = W / 2 - 220, 190, W / 2 + 220, 980
    rounded_rect(draw, [px0, py0, px1, py1], 60, fill=(20, 24, 34, 255))
    rounded_rect(draw, [px0 + 14, py0 + 60, px1 - 14, py1 - 40], 30, fill=(248, 249, 252, 255))

    app_p = clamp((p - 0.05) / 0.25)
    if app_p > 0:
        icon_scale = ease_out_cubic(app_p)
        icx, icy = W / 2, py0 + 220
        ir = 70 * icon_scale
        if ir > 2:
            rounded_rect(draw, [icx - ir, icy - ir, icx + ir, icy + ir], ir * 0.35, fill=(80, 120, 230))
            if icon_scale > 0.6:
                draw.line([(icx - ir * 0.4, icy), (icx - ir * 0.1, icy + ir * 0.35)], fill="white", width=int(8 * icon_scale))
                draw.line([(icx - ir * 0.1, icy + ir * 0.35), (icx + ir * 0.45, icy - ir * 0.35)], fill="white", width=int(8 * icon_scale))

    tap_p = clamp((p - 0.28) / 0.1)
    if 0 < tap_p < 1:
        ring_r = lerp(10, 90, tap_p)
        alpha = int(255 * (1 - tap_p))
        ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        rd = ImageDraw.Draw(ring)
        rd.ellipse([W / 2 - ring_r, py0 + 220 - ring_r, W / 2 + ring_r, py0 + 220 + ring_r],
                   outline=(255, 255, 255, alpha), width=6)
        img.alpha_composite(ring)

    list_p = ease_out_cubic(clamp((p - 0.35) / 0.4))
    tasks = ["פגישה 09:00", "עבודה מרוכזת", "הפסקה", "הרצאה", "לימוד ערב"]
    n_show = int(list_p * len(tasks))
    ty0 = py0 + 340
    for i in range(n_show):
        slide = ease_out_cubic(clamp((list_p * len(tasks) - i)))
        yy = ty0 + i * 90
        xoff = lerp(300, 0, clamp(slide))
        rounded_rect(draw, [px0 + 40 + xoff, yy, px1 - 40 + xoff, yy + 64], 16,
                     fill=(230, 236, 250))
        draw.ellipse([px0 + 58 + xoff, yy + 20, px0 + 82 + xoff, yy + 44], outline=(90, 130, 230), width=4)
        draw.text((px0 + 100 + xoff, yy + 32), tasks[i], font=font(28, 600), fill=(40, 50, 70), anchor="lm")

    grid_x0, grid_y0, grid_x1, grid_y1 = 1200, 260, 1850, 880
    rows, cols = 5, 3
    for r in range(rows + 1):
        y = lerp(grid_y0, grid_y1, r / rows)
        draw.line([(grid_x0, y), (grid_x1, y)], fill=(255, 255, 255, 110), width=2)
    for c in range(cols + 1):
        x = lerp(grid_x0, grid_x1, c / cols)
        draw.line([(x, grid_y0), (x, grid_y1)], fill=(255, 255, 255, 110), width=2)

    organize_p = ease_out_cubic(clamp((p - 0.3) / 0.6))
    good_colors = [(90, 170, 140), (90, 130, 230), (240, 180, 90)]
    rnd = random.Random(7)
    slots = [(r, c) for r in range(rows) for c in range(cols)]
    rnd.shuffle(slots)
    n_snap = int(organize_p * len(slots))
    for i in range(n_snap):
        r, c = slots[i]
        x0 = lerp(grid_x0, grid_x1, c / cols) + 6
        x1 = lerp(grid_x0, grid_x1, (c + 1) / cols) - 6
        y0 = lerp(grid_y0, grid_y1, r / rows) + 6
        y1 = lerp(grid_y0, grid_y1, (r + 1) / rows) - 6
        rounded_rect(draw, [x0, y0, x1, y1], 10, fill=(*good_colors[i % 3], 220))

    shake = lerp(14, 1, ease_out_cubic(p))
    mood = "stress" if p < 0.5 else "neutral"
    draw_avatar(img, draw, 1550, 990, 1.3, mood, shake=shake, t=t)

    alpha = text_alpha(t, spec["text_in"] - spec["start"], spec["text_out"] - spec["start"])
    if alpha > 0:
        box = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bd = ImageDraw.Draw(box)
        bd.rounded_rectangle([260, 60, 1660, 150], radius=20, fill=(15, 20, 40, min(150, alpha)))
        img.alpha_composite(box)
        draw2 = ImageDraw.Draw(img)
        draw_text_center(img, draw2, spec["on_screen_text"], 105, FONT_MED, (240, 245, 255), alpha)
    return img.convert("RGB")

# ---------- Scene 3: Resolution ----------
def scene3(t, spec):
    dur = spec["end"] - spec["start"]
    p = clamp(t / dur)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    draw = ImageDraw.Draw(img)
    top = lerp_color((110, 150, 235), (140, 190, 245), math.sin(p * math.pi) * 0.3 + p * 0.3)
    bottom = lerp_color((255, 210, 130), (255, 225, 170), p)
    draw_gradient(draw, top, bottom)

    rnd = random.Random(3)
    n_conf = int(lerp(0, 60, p))
    for i in range(n_conf):
        cx = rnd.uniform(0, W)
        speed = rnd.uniform(30, 90)
        cy = (rnd.uniform(0, H) + t * speed) % H
        size = rnd.uniform(4, 10)
        col = rnd.choice([(255, 255, 255), (255, 220, 150), (150, 200, 255)])
        draw.ellipse([cx - size, cy - size, cx + size, cy + size], fill=(*col, 200))

    grid_x0, grid_y0, grid_x1, grid_y1 = W / 2 - 520, 230, W / 2 + 520, 900
    rows, cols = 5, 4
    good_colors = [(90, 170, 140), (90, 130, 230), (240, 180, 90), (200, 120, 200)]
    for r in range(rows):
        for c in range(cols):
            x0 = lerp(grid_x0, grid_x1, c / cols) + 8
            x1 = lerp(grid_x0, grid_x1, (c + 1) / cols) - 8
            y0 = lerp(grid_y0, grid_y1, r / rows) + 8
            y1 = lerp(grid_y0, grid_y1, (r + 1) / rows) - 8
            col = good_colors[(r + c) % 4]
            rounded_rect(draw, [x0, y0, x1, y1], 12, fill=(*col, 235))

    beat = 2.0
    n_checks = int(t / beat) + 1
    rnd2 = random.Random(11)
    cells = [(r, c) for r in range(rows) for c in range(cols)]
    rnd2.shuffle(cells)
    for i in range(min(n_checks, len(cells))):
        r, c = cells[i]
        cx = lerp(grid_x0, grid_x1, (c + 0.5) / cols)
        cy = lerp(grid_y0, grid_y1, (r + 0.5) / rows)
        local_t = clamp((t - i * beat) / 0.4)
        pop = 1.0
        if local_t < 1:
            pop = 1.4 - 0.4 * ease_out_cubic(local_t) if local_t < 0.5 else lerp(1.2, 1.0, ease_out_cubic((local_t - 0.5) * 2))
        rr = 26 * pop
        draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(255, 255, 255, 250))
        draw.line([(cx - 12, cy), (cx - 3, cy + 10), (cx + 14, cy - 12)], fill=(90, 170, 140), width=6)

    draw_avatar(img, draw, 1650, 950, 1.5, "happy", shake=0, t=t)
    ax = 1650 + math.sin(t * 3) * 0
    ay_off = -abs(math.sin(t * 3)) * 14
    draw.line([(1650 - 30, 950 + 60 + ay_off), (1650 - 90, 900 + ay_off)], fill=(60, 70, 110), width=int(14 * 1.5))
    draw.line([(1650 + 30, 950 + 60 + ay_off), (1650 + 90, 900 + ay_off)], fill=(60, 70, 110), width=int(14 * 1.5))

    alpha = text_alpha(t, spec["text_in"] - spec["start"], spec["text_out"] - spec["start"])
    if alpha > 0:
        box = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bd = ImageDraw.Draw(box)
        bd.rounded_rectangle([240, 940, 1000, 1030], radius=20, fill=(20, 30, 20, min(150, alpha)))
        img.alpha_composite(box)
        draw2 = ImageDraw.Draw(img)
        draw_text_center(img, draw2, spec["on_screen_text"], 985, FONT_MED, (250, 255, 245), alpha)

    tag_alpha = text_alpha(t, spec["tagline_in"] - spec["start"], dur - spec["start"], fade=0.8)
    if tag_alpha > 0:
        draw2 = ImageDraw.Draw(img)
        draw_text_center(img, draw2, spec["closing_tagline"], H - 90, FONT_BIG, (30, 40, 30), tag_alpha)

    end_fade = clamp((t - (dur - 1.0)) / 1.0)
    if end_fade > 0:
        overlay = Image.new("RGBA", (W, H), (30, 50, 90, int(255 * end_fade)))
        img.alpha_composite(overlay)

    return img.convert("RGB")

SCENE_FNS = {1: scene1, 2: scene2, 3: scene3}

def render():
    out_path = ROOT / "render" / "video_silent.mp4"
    out_path.parent.mkdir(exist_ok=True, parents=True)
    total_frames = SPEC["total_duration_seconds"] * FPS

    cmd = [
        "ffmpeg", "-y", "-f", "rawvideo", "-pixel_format", "rgb24",
        "-video_size", f"{W}x{H}", "-framerate", str(FPS), "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "veryfast",
        str(out_path),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    scenes = SPEC["scenes"]
    for frame_idx in range(total_frames):
        t_global = frame_idx / FPS
        scene = next(s for s in scenes if s["start"] <= t_global < s["end"] or (frame_idx == total_frames - 1 and s["id"] == scenes[-1]["id"]))
        t_local = t_global - scene["start"]
        img = SCENE_FNS[scene["id"]](t_local, scene)
        proc.stdin.write(img.tobytes())
        if frame_idx % 150 == 0:
            print(f"frame {frame_idx}/{total_frames} (scene {scene['id']}, t={t_global:.1f}s)", file=sys.stderr)
    proc.stdin.close()
    proc.wait()
    print("done ->", out_path)

if __name__ == "__main__":
    render()
