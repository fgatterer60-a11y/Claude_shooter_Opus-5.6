"""zeichnet das App-Symbol (Fadenkreuz vor Bergen und Abendsonne). python3 app/symbol.py ziel.png  (braucht Pillow)"""
import sys
from PIL import Image, ImageDraw
N = 2048
B = Image.new('RGBA', (N, N), (0, 0, 0, 0))
m = Image.new('L', (N, N), 0)
ImageDraw.Draw(m).rounded_rectangle((200, 200, 1848, 1848), 370, fill=255)
G = Image.new('RGBA', (N, N))
d = ImageDraw.Draw(G)
for y in range(N):
    t = min(1, max(0, (y-200)/1150))
    d.line((0, y, N, y), fill=(int(14+206*t**1.7), int(44+62*t**1.4), int(54-14*t), 255))
d.ellipse((724, 724, 1324, 1324), fill=(255, 196, 92, 255))
d.polygon([(200, 1330), (470, 1060), (640, 1210), (900, 980), (1180, 1260), (1450, 1020), (1848, 1340), (1848, 1848), (200, 1848)], fill=(120, 52, 34, 255))
d.polygon([(200, 1500), (560, 1330), (900, 1470), (1300, 1300), (1848, 1520), (1848, 1848), (200, 1848)], fill=(24, 40, 44, 255))
W, c = (244, 240, 228, 255), 1024
d.ellipse((c-520, c-520, c+520, c+520), outline=W, width=64)
for a, b in ((-700, -330), (330, 700)):
    d.rounded_rectangle((c+a, c-32, c+b, c+32), 32, fill=W)
    d.rounded_rectangle((c-32, c+a, c+32, c+b), 32, fill=W)
d.ellipse((c-62, c-62, c+62, c+62), fill=(232, 66, 30, 255))
B.paste(G, (0, 0), m)
B.resize((1024, 1024), Image.LANCZOS).save(sys.argv[1])
