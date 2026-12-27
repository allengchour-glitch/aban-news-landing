"""Verkleinert die Aufnahmen von bilder-bauen.cjs zu WebP: python3 bilder-packen.py <ordner mit PNG>
Endgegner-Level zeigen das Bild aus ihrem Film."""
import os, sys
from PIL import Image

quelle, ziel = sys.argv[1], os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/neon-jump")
CHEF = {"1-5": "film_1", "2-5": "film_4", "3-5": "film_7", "4-5": "film_10", "5-5": "film_13", "6-5": "film_15"}


def pack(von, nach, breite, guete):
    p = os.path.join(quelle, von + ".png")
    if not os.path.exists(p):
        print("fehlt", von)
        return 0
    b = Image.open(p).convert("RGB")
    b = b.resize((breite, round(b.height * breite / b.width)), Image.LANCZOS)
    z = os.path.join(ziel, nach + ".webp")
    os.makedirs(os.path.dirname(z), exist_ok=True)
    b.save(z, quality=guete, method=6)
    return os.path.getsize(z)


summe = 0
for w in range(1, 7):
    for n in range(1, 8):
        i = f"{w}-{n}"
        summe += pack(CHEF.get(i, i), "level/" + i, 480, 74)
for i in range(17):
    summe += pack(f"film_{i}", f"film/{i}", 480, 74)
for i in ("tag", "jagd", "bau", "album", "kino", "erfolge", "hier", "netz"):
    summe += pack("film_16" if i == "kino" else "extra_" + i, "extra/" + i, 720, 74)
for i in range(8):
    summe += pack(f"zug_{i}", f"zug/{i}", 480, 74)
print(round(summe / 1024), "KB")
