from PIL import Image
import os

SCALE = 10
W, H = 44, 40
BODY_W = 24
LEG_W = 24
BODY_OX = 8

PALETTE = {
    '.': (0, 0, 0, 0),
    'K': (16, 16, 32, 255),
    'B': (40, 96, 216, 255),
    'b': (104, 168, 248, 255),
    'C': (200, 232, 255, 255),
    'G': (168, 176, 192, 255),
    'g': (88, 96, 112, 255),
    'W': (240, 244, 255, 255),
    'w': (190, 198, 218, 255),
    'E': (80, 220, 120, 255),
    'Y': (248, 216, 56, 255),
    'P': (248, 144, 176, 255),
}


def row(s, w):
    assert len(s) <= w, f'row too long ({len(s)} > {w}): {s!r}'
    return s + '.' * (w - len(s))


def rrow(s, w):
    assert len(s) <= w, f'row too long ({len(s)} > {w}): {s!r}'
    return '.' * (w - len(s)) + s


def dot(s, n):
    return '.' * n + s


def place(canvas, block, ox, oy):
    for y, r in enumerate(block):
        for x, ch in enumerate(r):
            if ch != '.':
                px, py = ox + x, oy + y
                if 0 <= px < W and 0 <= py < H:
                    canvas[py][px] = ch


def blank():
    return [['.'] * W for _ in range(H)]


# ---------------- cabeza (filas 0..16) ----------------
HEAD = [
    row(dot('KK', 4) + '......' + 'KK', BODY_W),
    row(dot('KbbK', 3) + '....' + 'KbbK', BODY_W),
    row(dot('KBBK', 3) + '....' + 'KBBK', BODY_W),
    row(dot('KBBBBK', 2) + '..' + 'KBBBBK', BODY_W),
    row(dot('KBBBBK', 2) + '..' + 'KBBBBK', BODY_W),
    row(dot('K' + 'B' * 16 + 'K', 1), BODY_W),
    row(dot('K' + 'BbbBBBBBBBBBbbB' + 'K', 1), BODY_W),
    row(dot('K' + 'B' * 16 + 'K', 1), BODY_W),
    row(dot('KBBBB' + 'K' * 14 + 'K', 1), BODY_W),
    row(dot('KBBBB' + 'K' + 'W' * 12 + 'K', 1), BODY_W),
    row(dot('KBBBB' + 'K' + 'WWW' + 'KKKKK' + 'WWWW' + 'K', 1), BODY_W),
    row(dot('KBBBB' + 'K' + 'WWW' + 'KCEEK' + 'WWWW' + 'K', 1), BODY_W),
    row(dot('KBBBB' + 'K' + 'WWW' + 'KEEEK' + 'WW' + 'PPW' + 'K', 1), BODY_W),
    row(dot('KBBBB' + 'K' + 'WWW' + 'KEEEK' + 'WWWW' + 'WK', 1), BODY_W),
    row(dot('KBBBB' + 'K' + 'WWW' + 'KKKKK' + 'WW' + 'KK' + 'WK', 1), BODY_W),
    row(dot('KgBBB' + 'K' + 'W' * 12 + 'K', 1), BODY_W),
    row(dot('KKgKK' + 'W' * 9 + 'KKKK', 2), BODY_W),
]

# ---------------- torso (filas 17..25) ----------------
TORSO = [
    row(dot('K' * 14, 5), BODY_W),
    row(dot('KBBBBK' + 'K' * 7 + 'KBBBBK', 2), BODY_W),
    row(dot('KBBBBBK' + 'KbbbbbbK' + 'KBBBBK', 1), BODY_W),
    row(dot('KBBBBKbbYYYYbbKBBBBK', 2), BODY_W),
    row(dot('KBBBBKbbYYYYbbKBBBBK', 2), BODY_W),
    row(dot('KBBBKbbbbbbbbKBBBK', 3), BODY_W),
    row(dot('KggggggggggggggK', 4), BODY_W),
    row(dot('KgggKKKKKKKgggK', 4), BODY_W),
    row(dot('KggK.......KggK', 4), BODY_W),
]

BODY = HEAD + TORSO

# ---------------- canon compacto ----------------
CANNON = [
    row(dot('K' * 9, 3), 12),
    row(dot('KGGGGGGGGK', 2), 12),
    row('KBBKGGGGGggK', 12),
    row('KBBKGGGGGggK', 12),
    row(dot('KGGGGGGGGK', 2), 12),
    row(dot('K' * 9, 3), 12),
]

# ---------------- cola (banda continua de 3px sobre una espina) ----------------
SPINE_T0 = [(10, 19), (9, 20), (8, 20), (7, 21), (6, 22), (5, 22), (4, 23), (3, 24), (3, 25), (3, 26)]
SPINE_T1 = [(10, 19), (9, 20), (8, 21), (7, 21), (6, 22), (5, 23), (4, 24), (3, 25), (3, 26), (3, 27)]
SPINE_T2 = [(10, 19), (9, 19), (8, 20), (7, 20), (6, 21), (5, 21), (4, 22), (3, 22), (3, 23), (4, 24)]
SPINES = [SPINE_T0, SPINE_T1, SPINE_T2]
RING = 5


def stamp_tail(canvas, spine, oy):
    for x, y in spine:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                px, py = x + dx, y + dy + oy
                if 0 <= px < W and 0 <= py < H:
                    canvas[py][px] = 'K'
    for i, (x, y) in enumerate(spine):
        for dy in (-1, 0, 1):
            px, py = x, y + dy + oy
            if 0 <= px < W and 0 <= py < H:
                canvas[py][px] = 'G' if i == RING else 'B'

# ---------------- poses de piernas (14 filas) ----------------
LEGS_SPREAD = [
    row(dot('KgggK' + '.....' + 'KgggK', 4), LEG_W),
    row(dot('KggK' + '......' + 'KggK', 4), LEG_W),
    row(dot('KggK' + '.......' + 'KggK', 4), LEG_W),
    row(dot('KggK' + '........' + 'KggK', 3), LEG_W),
    row(dot('KggK' + '.........' + 'KggK', 3), LEG_W),
    row(dot('KggK' + '..........' + 'KggK', 2), LEG_W),
    row(dot('KggK' + '..........' + 'KggK', 2), LEG_W),
    row('KBBK' + '...........' + 'KBBK', LEG_W),
    row('KBBBK' + '.........' + 'KBBBBK', LEG_W),
    row('KBBBBK' + '.......' + 'KBBBBBK', LEG_W),
    row('KBBBBBBK' + '.....' + 'KBBBBBBK', LEG_W),
    row('KKKKKKKKK' + '.....' + 'KKKKKKKKK', LEG_W),
    row('.' * LEG_W, LEG_W),
    row('.' * LEG_W, LEG_W),
]

LEGS_SPREAD2 = [
    row(dot('KgggK' + '....' + 'KgggK', 4), LEG_W),
    row(dot('KggK' + '.....' + 'KggK', 4), LEG_W),
    row(dot('KggK' + '......' + 'KggK', 4), LEG_W),
    row(dot('KggK' + '......' + 'KggK', 4), LEG_W),
    row(dot('KggK' + '.......' + 'KggK', 4), LEG_W),
    row(dot('KggK' + '.......' + 'KggK', 4), LEG_W),
    row(dot('KggK' + '........' + 'KggK', 4), LEG_W),
    row(dot('KBBK' + '........' + 'KBBK', 4), LEG_W),
    row(dot('KBBBK' + '......' + 'KBBBBK', 4), LEG_W),
    row(dot('KBBBBK' + '....' + 'KBBBBBK', 4), LEG_W),
    row(dot('KBBBBBBK' + '..' + 'KBBBBBBK', 4), LEG_W),
    row(dot('KKKKKKKKK' + '..' + 'KKKKKKKKK', 4), LEG_W),
    row('.' * LEG_W, LEG_W),
    row('.' * LEG_W, LEG_W),
]

LEGS_UNDER = [
    row(dot('KgggKKKKKgggK', 5), LEG_W),
    row(dot('KggK.....KggK', 6), LEG_W),
    row(dot('KggK.....KggK', 6), LEG_W),
    row(dot('KggK......KggK', 6), LEG_W),
    row(dot('KgK.......KgK', 7), LEG_W),
    row(dot('KgK.......KgK', 7), LEG_W),
    row(dot('KBBK.....KBBK', 7), LEG_W),
    row(dot('KBBK.....KBBBK', 7), LEG_W),
    row(dot('KBBBBKKBBBBBK', 6), LEG_W),
    row(dot('KBBBBBBBBBBK', 6), LEG_W),
    row(dot('KKKKKKKKKKKK', 6), LEG_W),
    row('.' * LEG_W, LEG_W),
    row('.' * LEG_W, LEG_W),
    row('.' * LEG_W, LEG_W),
]

FRAMES = [
    (LEGS_SPREAD, 0, 0),
    (LEGS_UNDER, 1, 1),
    (LEGS_SPREAD2, 0, 2),
    (LEGS_UNDER, 1, 1),
    (LEGS_SPREAD, 0, 0),
    (LEGS_UNDER, 1, 2),
]


def build_frame(i):
    legs, bob, tail_i = FRAMES[i]
    c = blank()
    oy = bob
    place(c, BODY, BODY_OX, oy)
    stamp_tail(c, SPINES[tail_i], oy)
    place(c, legs, BODY_OX, 26 + bob)
    place(c, CANNON, BODY_OX + 16, 18 + oy)
    for dx, dy in [(21, 11), (22, 11), (21, 13), (22, 13)]:
        px, py = BODY_OX + dx, oy + dy
        if 0 <= px < W and 0 <= py < H:
            c[py][px] = 'g'
    return c


def render(canvas, scale=SCALE):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for y in range(H):
        for x in range(W):
            img.putpixel((x, y), PALETTE[canvas[y][x]])
    return img.resize((W * scale, H * scale), Image.NEAREST)


def on_light(img):
    bg = Image.new('RGBA', img.size, (235, 238, 245, 255))
    bg.alpha_composite(img)
    return bg.convert('RGB')


def main():
    out = 'sprites'
    os.makedirs(out, exist_ok=True)
    frames, shown = [], []
    for i in range(6):
        img = render(build_frame(i))
        img.save(f'{out}/cat_walk_{i}.png')
        frames.append(img)
        shown.append(on_light(img))
    fw, fh = W * SCALE, H * SCALE
    sheet = Image.new('RGB', (fw * 6 + SCALE * 5, fh), (235, 238, 245))
    for i, f in enumerate(shown):
        sheet.paste(f, (i * (fw + SCALE), 0))
    sheet.save(f'{out}/cat_walk_spritesheet.png')
    shown[0].save(f'{out}/cat_walk_preview.gif', save_all=True,
                  append_images=shown[1:], duration=120, loop=0)
    print('ok:', sorted(os.listdir(out)))


if __name__ == '__main__':
    main()
