"""zeichnet das App-Symbol (Staumauer mit drei Schuetzen). python3 app/symbol.py ziel.png  (braucht Pillow)"""
import sys
from PIL import Image, ImageDraw
N = 2048
B = Image.new('RGBA', (N, N), (0, 0, 0, 0))
m = Image.new('L', (N, N), 0)
ImageDraw.Draw(m).rounded_rectangle((200, 200, 1848, 1848), 370, fill=255)
G = Image.new('RGBA', (N, N))
d = ImageDraw.Draw(G)
for y in range(N):
    t = y/N
    d.line((0, y, N, y), fill=(int(16+26*t), int(44+48*t), int(50+50*t), 255))
d.polygon([(200, 900), (560, 560), (800, 800), (1150, 470), (1500, 820), (1700, 660), (1848, 800), (1848, 1300), (200, 1300)], fill=(30, 72, 78, 255))
d.polygon([(200, 850), (1848, 850), (1848, 1500), (200, 1500)], fill=(196, 192, 180, 255))
d.rectangle((200, 790, 1848, 870), fill=(226, 222, 210, 255))
for x in (480, 884, 1288):
    d.rectangle((x, 930, x+280, 1230), fill=(40, 48, 50, 255))
    d.rectangle((x+24, 930, x+256, 1120), fill=(237, 133, 56, 255))
    d.rectangle((x+24, 1010, x+256, 1026), fill=(180, 92, 34, 255))
    d.polygon([(x+24, 1230), (x+256, 1230), (x+300, 1500), (x-20, 1500)], fill=(214, 232, 232, 255))
d.rectangle((200, 1500, 1848, 1848), fill=(22, 84, 92, 255))
for x, y, w in ((420, 1580, 300), (980, 1620, 420), (620, 1700, 260), (1250, 1730, 240)):
    d.rounded_rectangle((x, y, x+w, y+16), 8, fill=(90, 160, 164, 255))
B.paste(G, (0, 0), m)
B.resize((1024, 1024), Image.LANCZOS).save(sys.argv[1])
