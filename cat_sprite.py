from PIL import Image
import os

SCALE = 10
W, H = 44, 44
BODY_W = 26
LEG_W = 26
BODY_OX = 9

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


def place(canvas, block, ox, oy):
    for y, r in enumerate(block):
        for x, ch in enumerate(r):
            if ch != '.':
                px, py = ox + x, oy + y
                if 0 <= px < W and 0 <= py < H:
                    canvas[py][px] = ch


def blank():
    return [['.'] * W for _ in range(H)]


def dot(s, n):
    return '.' * n + s


# ---------------- cuerpo: cabeza + torso (filas 0..27) ----------------
HEAD = [
    row(dot('KK', 4) + '..........' + 'KK', BODY_W),
    row(dot('KbbK', 3) + '........' + 'KbbK', BODY_W),
    row(dot('KBBK', 3) + '........' + 'KBBK', BODY_W),
    row(dot('KBBBBK', 2) + '......' + 'KBBBBK', BODY_W),
    row(dot('KKBBBBKKKKKKKKBBBBKK', 2), BODY_W),
    row(dot('K' + 'B' * 20 + 'K', 1), BODY_W),
    row(dot('KBbb' + 'B' * 12 + 'bbbB' + 'K', 1), BODY_W),
    row(dot('K' + 'B' * 20 + 'K', 1), BODY_W),
    row(dot('KBBB' + 'K' * 17 + 'K', 1), BODY_W),
    row(dot('KBBBK' + 'W' * 15 + 'K', 1), BODY_W),
    row(dot('KBBBK' + 'WWWW' + 'KKKKK' + 'WWWWWW' + 'K', 1), BODY_W),
    row(dot('KBBBK' + 'WWW' + 'K' + 'EEEEE' + 'K' + 'WWWWW' + 'K', 1), BODY_W),
    row(dot('KBBBK' + 'WWW' + 'K' + 'EECEE' + 'K' + 'WWWWW' + 'K', 1), BODY_W),
    row(dot('KBBBK' + 'WWWW' + 'KKKKK' + 'WW' + 'P' + 'WWW' + 'K', 1), BODY_W),
    row(dot('KBBBK' + 'W' * 10 + 'PP' + 'WWW' + 'K', 1), BODY_W),
    row(dot('KgBBK' + 'W' * 10 + 'KK' + 'WWW' + 'K', 1), BODY_W),
    row(dot('KKKKK' + 'W' * 10 + 'KKKK', 2), BODY_W),
]

TORSO = [
    row(dot('K' * 19, 2), BODY_W),
    row(dot('KBBK' + 'K' * 13 + 'KBBK' + 'K', 1), BODY_W),
    row(dot('KBBBKKbbbbbbbbbbKKBBBK', 1), BODY_W),
    row(dot('KBBBBKbbbbYYYYbbbbKBBBK', 1), BODY_W),
    row(dot('KBBBBKbbbbYYYYbbbbKBBBK', 1), BODY_W),
    row(dot('KBBgKKbbbbbbbbbbKKBBgK', 1), BODY_W),
    row(dot('Kgggg' + 'K' * 12 + 'ggggK', 1), BODY_W),
    row(dot('KgggggggggggggggggK', 2), BODY_W),
    row(dot('KgggKKKKKKKKKgggK', 3), BODY_W),
    row(dot('KggK.......KggK', 3), BODY_W),
]

BODY = HEAD + TORSO

# ---------------- cañón (se superpone a la derecha) ----------------
CANNON = [
    row(dot('K' * 12, 4), 16),
    row(dot('KCCGGGGGGGGGGK', 2), 16),
    row(dot('KGGGGGGGGGGggK', 2), 16),
    row(dot('KBBKGGGGGGGGGgK', 1), 16),
    row(dot('KGGGGGGGGGGggK', 2), 16),
    row(dot('KGGGGGGGGGGGGK', 2), 16),
    row(dot('K' * 12, 4), 16),
]

# ---------------- cola ----------------
TAIL_ROWS = [
    '.......KKK',
    '....KBBBBK',
    '....KBBBBK',
    '...KBBBK.',
    '...KBBBK.',
    '..KBBBK..',
    '..KBGGK..',
    '.KBBBK...',
    '.KBBBK...',
    '.KBBBK...',
    '..KKK....',
]
TAIL = [row('.' * (10 - len(s)) + s, 10) for s in TAIL_ROWS]

# ---------------- poses de piernas (16 filas) ----------------
LEGS_SPREAD = [
    row(dot('KgggK......KgggK', 2), LEG_W),
    row(dot('KgggK......KgggK', 2), LEG_W),
    row(dot('KggK.......KggK', 2), LEG_W),
    row(dot('KggK........KggK', 1), LEG_W),
    row(dot('KggK........KggK', 1), LEG_W),
    row(dot('KggK.........KggK', 1), LEG_W),
    row(dot('KggK.........KggK', 1), LEG_W),
    row('KggK..........KggK', LEG_W),
    row('KggK..........KggK', LEG_W),
    row('KggK..........KggK', LEG_W),
    row('KBBK..........KBBK', LEG_W),
    row('KBBBK........KBBBBK', LEG_W),
    row('KBBBBK......KBBBBBK', LEG_W),
    row('KBBBBBK....KBBBBBBK', LEG_W),
    row('KKKKKKKK...KKKKKKKK', LEG_W),
    row('.' * LEG_W, LEG_W),
]

LEGS_SPREAD2 = [
    row(dot('KgggK.....KgggK', 2), LEG_W),
    row(dot('KgggK.....KgggK', 2), LEG_W),
    row(dot('KggK......KggK', 2), LEG_W),
    row(dot('KggK......KggK', 2), LEG_W),
    row(dot('KggK.......KggK', 1), LEG_W),
    row(dot('KggK.......KggK', 1), LEG_W),
    row(dot('KggK........KggK', 1), LEG_W),
    row(dot('KggK........KggK', 1), LEG_W),
    row(dot('KggK........KggK', 1), LEG_W),
    row(dot('KggK.......KggK', 1), LEG_W),
    row(dot('KBBK.......KBBK', 1), LEG_W),
    row(dot('KBBBK.....KBBBBK', 1), LEG_W),
    row(dot('KBBBBK...KBBBBBK', 1), LEG_W),
    row(dot('KBBBBBK.KBBBBBBK', 1), LEG_W),
    row(dot('KKKKKKKKKKKKKKK', 1), LEG_W),
    row('.' * LEG_W, LEG_W),
]

LEGS_UNDER = [
    row(dot('KgggKKKKKKgggK', 3), LEG_W),
    row(dot('KggK.....KggK', 4), LEG_W),
    row(dot('KggK.....KggK', 4), LEG_W),
    row(dot('KggK......KggK', 4), LEG_W),
    row(dot('KgK......KggK', 5), LEG_W),
    row(dot('KgK......KggK', 5), LEG_W),
    row(dot('KgK.......KgK', 5), LEG_W),
    row(dot('KgK.......KgK', 5), LEG_W),
    row(dot('KBBK.....KBBK', 5), LEG_W),
    row(dot('KBBK.....KBBBK', 5), LEG_W),
    row(dot('KBBBBKKBBBBBK', 4), LEG_W),
    row(dot('KBBBBBBBBBBBK', 4), LEG_W),
    row(dot('KKKKKKKKKKKK', 4), LEG_W),
    row('.' * LEG_W, LEG_W),
    row('.' * LEG_W, LEG_W),
    row('.' * LEG_W, LEG_W),
]

TAIL_ANCHORS = [(2, 18), (2, 19), (2, 20)]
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
    body_oy = bob
    place(c, BODY, BODY_OX, body_oy)
    place(c, TAIL, 2, 18 + body_oy)
    place(c, legs, BODY_OX, 27)
    place(c, CANNON, BODY_OX + 19, 18 + body_oy)
    for dx, dy in [(22, 13), (23, 13), (22, 15), (23, 15)]:
        px, py = BODY_OX + dx, body_oy + dy
        if 0 <= px < W and 0 <= py < H:
            c[py][px] = 'w'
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
