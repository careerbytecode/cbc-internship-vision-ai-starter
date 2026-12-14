"""Practice camera of the Vision AI internship (CareerByteCode). Plain Python 3, nothing to install, offline.
Every set (1-20) is the inspection camera of another business: small grey pictures (24 x 24 numbers, 0 = black,
255 = white) of products on a dark belt. Some products are fine, some have a defect: a dark spot, a crack, a chipped
edge, or they are too small. Light and noise differ per set, like real cameras.
A picture here is a list of rows, each row a list of numbers. Later you open the same pictures with Pillow or OpenCV:
save_pgm() writes a .pgm file any image viewer opens."""
import math, random

SHOPS = ["Anna Bakery", "Kumar Mobiles", "Green Leaf Cafe", "Sri Textiles", "Book Nook", "Fresh Mart", "Spark Electricals",
         "Glow Salon", "Fit Zone", "Paws Pet Store", "Toy Planet", "Sweet Spot", "Print Hub", "Cycle World", "Herbal Care",
         "Pizza Corner", "Shoe Box", "Craft Studio", "Tech Fix", "Flower Bay"]
CITIES = ["Chennai", "Madurai", "Bengaluru", "Coimbatore", "Pune", "Hyderabad", "Kochi", "Mumbai", "Delhi", "Jaipur",
          "Lucknow", "Kolkata", "Ahmedabad", "Mysuru", "Trichy", "Chandigarh", "Indore", "Goa", "Vizag", "Puducherry"]
PRODUCTS = ["cookie", "phone button", "tea coaster", "shirt button", "book sticker", "orange", "bulb cap", "cream jar lid",
            "weight plate", "pet bowl", "toy wheel", "candy", "ink cap", "bike bell", "herbal tablet", "pizza base",
            "shoe eyelet", "clay coin", "screw head", "flower pot"]
KINDS = ["ok", "spot", "crack", "chip", "small"]
KIND_TEXT = {"ok": "good product", "spot": "a dark spot on the product", "crack": "a thin dark crack across the product",
             "chip": "a piece of the edge is missing", "small": "the product is too small"}
W = 24


def shop(s):
    s = max(1, min(20, int(s))); r = random.Random(9100 + s)
    return {"set": s, "biz": SHOPS[s - 1], "city": CITIES[s - 1], "kind": "inspection camera", "product": PRODUCTS[s - 1],
            "light": r.choice([170, 185, 200, 215, 230]), "noise": r.choice([4, 6, 8])}


def image(s, kind, k, light=None, noise=None, defect=True):
    """Picture number k of one kind for set s. light = brightness of the lamp (default: the set's own)."""
    A = shop(s); r = random.Random(s * 100003 + KINDS.index(kind) * 1009 + k); L = A["light"] if light is None else light
    N = A["noise"] if noise is None else noise
    bg = L * 0.30; cx = 11.5 + r.uniform(-1.2, 1.2); cy = 11.5 + r.uniform(-1.2, 1.2); R = 5.0 if kind == "small" else 8.0
    img = [[bg for _ in range(W)] for _ in range(W)]
    for y in range(W):
        for x in range(W):
            if math.hypot(x - cx, y - cy) <= R:
                img[y][x] = L * 0.92
    if defect and kind == "spot":
        a = r.uniform(0, 2 * math.pi); d = r.uniform(1.5, 3.5); sx, sy = cx + d * math.cos(a), cy + d * math.sin(a)
        for y in range(W):
            for x in range(W):
                if math.hypot(x - sx, y - sy) <= 2.0:
                    img[y][x] = bg
    if defect and kind == "crack":
        a = r.choice([0, 45, 90, 135]) * math.pi / 180; dx, dy = math.cos(a), math.sin(a); ox, oy = r.uniform(-1, 1), r.uniform(-1, 1)
        for t in range(-4, 5):
            img[int(round(cy + oy + t * dy))][int(round(cx + ox + t * dx))] = bg
    if defect and kind == "chip":
        a0 = r.uniform(0, 2 * math.pi)
        for y in range(W):
            for x in range(W):
                d = math.hypot(x - cx, y - cy); a = math.atan2(y - cy, x - cx)
                if 3.5 < d <= R + 0.5 and abs((a - a0 + math.pi) % (2 * math.pi) - math.pi) < 0.75:
                    img[y][x] = bg
    return [[max(0, min(255, int(round(v + (r.gauss(0, N) if N else 0))))) for v in row] for row in img]


def truth_box(s, kind, k):
    """Where the defect really is: (x0, y0, x1, y1) of the pixels the defect made dark, or None."""
    if kind in ("ok", "small"):
        return None
    a = image(s, kind, k, noise=0); b = image(s, kind, k, noise=0, defect=False)
    pts = [(x, y) for y in range(W) for x in range(W) if b[y][x] > a[y][x] + 20]
    return (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)) if pts else None


def dataset(s, part="train", light=None):
    """(picture, kind) pairs. train = pictures 0-9 of every kind, test = 10-15, new = 16-23."""
    ks = {"train": range(0, 10), "test": range(10, 16), "new": range(16, 24)}[part]
    return [(image(s, kind, k, light), kind, k) for kind in KINDS for k in ks]


def to_text(img):
    """The picture as letters: dark ' ' . : - = + * # @ bright."""
    ramp = " .:-=+*#@"
    return "\n".join("".join(ramp[min(8, v * 9 // 256)] * 2 for v in row) for row in img)


def save_pgm(img, path):
    """Write the picture as a .pgm file (any image viewer opens it)."""
    with open(path, "w") as f:
        f.write(f"P2\n{W} {W}\n255\n" + "\n".join(" ".join(str(v) for v in row) for row in img) + "\n")
