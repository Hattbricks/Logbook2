"""Draw the PNG overlays for Airport Adventures Episode 001 (1080x1920, Shorts-safe)."""
import json
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
LOGO_SRC = "logo.png"
OUT = "ov"
F_BOLD = "fonts/Inter-ExtraBold.otf"
F_TITLE = "fonts/InterDisplay-BlackItalic.otf"
F_SEMI = "fonts/Inter-SemiBold.otf"

# Shorts safe zone: keep text left of the right-hand buttons (x < ~900) and
# between the top bar and the bottom caption area (y ~ 250..1450).
CX = 490          # horizontal centre for text, nudged left of the buttons
MAXW = 820        # max text width
SUB_Y = 1250      # subtitle block centre

GOLD = (255, 196, 40)
NAVY = (10, 22, 52)

import os
os.makedirs(OUT, exist_ok=True)


def round_logo(size):
    im = Image.open(LOGO_SRC).convert("RGBA")
    n = im.width
    r = int(n * 0.488)
    m = Image.new("L", (n * 4, n * 4), 0)
    ImageDraw.Draw(m).ellipse((2 * n - 4 * r, 2 * n - 4 * r, 2 * n + 4 * r, 2 * n + 4 * r), fill=255)
    m = m.resize((n, n), Image.LANCZOS)
    im.putalpha(m)
    return im.resize((size, size), Image.LANCZOS)


def wrap(text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if font.getlength(t) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def text_layer(draw_fn):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_fn(im)
    return im


def shadowed(im, draw_ops, blur=6, alpha=170):
    """draw_ops(draw, fill_override) draws text; we draw a blurred shadow first."""
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_ops(ImageDraw.Draw(sh), (0, 0, 0, alpha), 4)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    im.alpha_composite(sh)
    draw_ops(ImageDraw.Draw(im), None, 0)


def subtitle(name, speaker, text, color):
    fn = ImageFont.truetype(F_BOLD, 34)
    ft = ImageFont.truetype(F_BOLD, 58)
    lines = wrap(text, ft, MAXW)
    lh = 72
    block_h = 46 + lh * len(lines)
    y0 = SUB_Y - block_h // 2
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    def ops(d, ov, off):
        # speaker tag
        tag = speaker.upper()
        tw = fn.getlength(tag)
        d.text((CX - tw / 2 + off, y0 + off), tag, font=fn,
               fill=ov or color, stroke_width=4, stroke_fill=ov or (0, 0, 0))
        for i, ln in enumerate(lines):
            w = ft.getlength(ln)
            d.text((CX - w / 2 + off, y0 + 46 + i * lh + off), ln, font=ft,
                   fill=ov or (255, 255, 255), stroke_width=6 if not ov else 6,
                   stroke_fill=ov or (0, 0, 0))

    shadowed(im, ops)
    im.save(f"{OUT}/{name}.png")


def title_card():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    f1 = ImageFont.truetype(F_BOLD, 30)
    f2 = ImageFont.truetype(F_TITLE, 60)
    x0, y0, x1, y1 = 210, 180, 1040, 330
    band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    bd.rounded_rectangle((x0, y0, x1, y1), radius=28, fill=NAVY + (215,))
    bd.rounded_rectangle((x0, y0, x1, y1), radius=28, outline=GOLD + (255,), width=4)
    im.alpha_composite(band)
    d = ImageDraw.Draw(im)
    cx = (x0 + x1) / 2
    t1 = "EPISODE 020"
    d.text((cx - f1.getlength(t1) / 2, y0 + 18), t1, font=f1, fill=GOLD)
    t2 = "WHO HAS SIR SPEEDY?"
    d.text((cx - f2.getlength(t2) / 2, y0 + 58), t2, font=f2, fill=(255, 255, 255))
    im.save(f"{OUT}/title.png")


def tbc():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    f = ImageFont.truetype(F_TITLE, 84)
    t = "TO BE CONTINUED..."
    w = f.getlength(t)
    band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(band).rounded_rectangle((CX - w / 2 - 40, 1180, CX + w / 2 + 40, 1320), radius=30, fill=NAVY + (220,), outline=GOLD + (255,), width=4)
    im.alpha_composite(band)
    ImageDraw.Draw(im).text((CX - w / 2, 1200), t, font=f, fill=GOLD)
    im.save(f"{OUT}/tbc.png")


def logo_bug():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lg = round_logo(150)
    a = lg.split()[3].point(lambda v: int(v * 0.92))
    lg.putalpha(a)
    im.alpha_composite(lg, (36, 170))
    im.save(f"{OUT}/bug.png")


def end_card():
    im = Image.new("RGB", (W, H), NAVY)
    # vertical gradient navy -> deep blue with warm glow
    g = Image.new("RGB", (1, H))
    for y in range(H):
        k = y / H
        g.putpixel((0, y), (int(10 + 20 * (1 - abs(k - 0.42) * 2.2) if abs(k - 0.42) < 0.45 else 10),
                            int(22 + 18 * (1 - k)), int(52 + 40 * (1 - k))))
    im = g.resize((W, H)).convert("RGBA")
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((CX - 420, 330, CX + 420, 1170), fill=(255, 170, 60, 90))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
    lg = round_logo(700)
    im.alpha_composite(lg, (CX - 350, 380))
    d = ImageDraw.Draw(im)
    f1 = ImageFont.truetype(F_TITLE, 66)
    f2 = ImageFont.truetype(F_SEMI, 44)
    t1 = "Every Flight Has a Story."
    d.text((CX - f1.getlength(t1) / 2, 1140), t1, font=f1, fill=(255, 255, 255))
    t2 = "Follow for Episode 021"
    tw = f2.getlength(t2)
    d.rounded_rectangle((CX - tw / 2 - 40, 1250, CX + tw / 2 + 40, 1340), radius=45, fill=GOLD)
    d.text((CX - tw / 2, 1270), t2, font=f2, fill=NAVY)
    im.convert("RGB").save(f"{OUT}/endcard.png")



def timecard(text="MEANWHILE..."):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    f = ImageFont.truetype(F_TITLE, 64)
    w = f.getlength(text)
    band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(band).rounded_rectangle((CX - w / 2 - 36, 380, CX + w / 2 + 36, 490), radius=26, fill=NAVY + (215,), outline=GOLD + (255,), width=4)
    im.alpha_composite(band)
    ImageDraw.Draw(im).text((CX - w / 2, 395), text, font=f, fill=GOLD)
    im.save(f"{OUT}/timecard.png")

SARAH, CHARLIE, JACK, MIKE = (150, 200, 255), (255, 230, 60), (255, 150, 60), (140, 230, 160)
DAVE, TOWER = (255, 150, 210), (210, 210, 210)
ISABELLA = (255, 115, 115)
SUBS = {
    "p1_s1": (1, 0.90, 3.50, "Charlie", "I own... an airline?", CHARLIE),
    "p1_s2": (1, 3.90, 6.90, "Isabella (CEO)", "Every plane. Every pie.", ISABELLA),
    "p1_s3": (1, 7.40, 9.95, "Jack", "So... you're my boss now?", JACK),
    "p1_s4": (1, 10.10, 12.75, "Charlie", "Call me Mr Miller.", CHARLIE),
    "p1_s5": (1, 12.80, 13.95, "Jack", "Not a chance.", JACK),
    "p1_s6": (1, 14.00, 16.10, "Sarah", "Congratulations, boss.", SARAH),
    "p1_s7": (1, 16.15, 20.60, "Sarah", "Just sign here to make it official.", SARAH),
    "p1_s8": (1, 22.30, 25.00, "Isabella (CEO)", "Charlie, STOP!", ISABELLA),
    "p1_s9": (1, 25.05, 26.98, "Isabella (CEO)", "Don't sign anything else!", ISABELLA),
    "p2_s1": (2, 0.20, 3.50, "Charlie", "First order: free pies for everyone!", CHARLIE),
    "p2_s2": (2, 4.10, 6.20, "Jack", "Best boss ever.", JACK),
    "p2_s3": (2, 7.80, 11.10, "Captain Mike", "Charlie... who grounded every aircraft?", MIKE),
    "p2_s4": (2, 12.00, 14.80, "Charlie", "I thought that button was the kettle...", CHARLIE),
    "p2_s5": (2, 15.90, 18.80, "Isabella (CEO)", "I read the small print on the dessert menu.", ISABELLA),
    "p2_s6": (2, 19.20, 20.70, "Charlie", "There was small print?", CHARLIE),
    "p2_s7": (2, 20.80, 24.00, "Isabella (CEO)", "The airline belongs to whoever holds Sir Speedy.", ISABELLA),
    "p2_s8": (2, 24.10, 26.98, "Charlie", "Then where... is Sir Speedy?!", CHARLIE),
}

if __name__ == "__main__":
    for k, (_, _, _, sp, tx, col) in SUBS.items():
        subtitle(k, sp, tx, col)
    title_card()
    tbc()
    timecard()
    logo_bug()
    end_card()
    json.dump({k: v[:3] for k, v in SUBS.items()}, open(f"{OUT}/timing.json", "w"))
    print("ok")
