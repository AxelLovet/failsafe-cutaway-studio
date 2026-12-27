"""Channel avatar and banner, built from our own rendered frames. python brand/make.py"""
import glob, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = "C:/Users/axel/MediaStudio/cache/elevator/final/"
def frame(shot, n):
    c = [d for d in glob.glob(f"{F}{shot}_*") if os.path.exists(f"{d}/{n:05d}.png")]; return Image.open(f"{max(c, key=os.path.getmtime)}/{n:05d}.png").convert("RGB")
def font(s): return ImageFont.truetype(f"{ROOT}/assets/fonts/ArchivoBlack-Regular.ttf", s)
# avatar: flat mark, readable at 48 px. Two vermilion wedges gripping a rail.
S = 1600; a = Image.new("RGB", (S, S), (9, 42, 50)); d = ImageDraw.Draw(a); V, st, tl = (240, 74, 28), (206, 214, 216), (20, 92, 100)
d.rectangle((735, 0, 865, S), fill=st); d.rectangle((735, 0, 765, S), fill=(150, 162, 166))
for m in (1, -1):
    P = lambda pts: [(800 + m * x, y) for x, y in pts]
    d.polygon(P([(330, 330), (560, 330), (560, 1270), (500, 1270)]), fill=tl); d.polygon(P([(85, 420), (300, 420), (450, 1180), (85, 1180)]), fill=V)
a.resize((800, 800), Image.LANCZOS).save(f"{ROOT}/brand/avatar.png")
# banner 2560x1440, essential content inside the central 1546x423 safe area
W, H = 2560, 1440; b = Image.new("RGB", (W, H), (8, 30, 37))
def place(im, cx, cy, scale, x0, x1):
    """Scale a frame, put its point (cx, cy) on the banner's middle line, fade both sides into the background."""
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS); l = Image.new("RGB", (W, H), (8, 30, 37)); l.paste(im, (round((x0 + x1) / 2 - cx * scale), round(H / 2 - cy * scale)))
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle((x0 + 60, -200, x1 - 60, H + 200), fill=255); b.paste(l, (0, 0), m.filter(ImageFilter.GaussianBlur(45)))
place(frame("hook", 60), 540, 1190, .78, 130, 930); place(frame("wedges", 45), 500, 960, .72, 1690, 2430)
d = ImageDraw.Draw(b); X = 1290
d.text((X, 625), "FAILSAFE", font=font(124), fill=(248, 242, 230), anchor="mm"); d.text((X, 745), "CUTAWAY", font=font(124), fill=(248, 242, 230), anchor="mm"); d.text((X, 850), "The hidden part that saves you", font=font(39), fill=(255, 194, 79), anchor="mm")
b.save(f"{ROOT}/brand/banner.jpg", quality=92)
p = Image.new("RGB", (1500, 620), (15, 15, 15)); c = Image.new("L", (800, 800), 0); ImageDraw.Draw(c).ellipse((0, 0, 799, 799), fill=255); av = Image.open(f"{ROOT}/brand/avatar.png")
for s, x in ((400, 40), (98, 90), (48, 210)): p.paste(av.resize((s, s), Image.LANCZOS), (x, 40 if s == 400 else 480), c.resize((s, s), Image.LANCZOS))
p.paste(b.resize((710, 399), Image.LANCZOS), (470, 30)); p.paste(b.crop((0, 508, W, 932)).resize((1000, 166), Image.LANCZOS), (470, 440 + 14)); p.save("C:/Users/axel/MediaStudio/cache/brand_preview.jpg", quality=92)
