import os
import sys
import json
import time
import subprocess
import imageio_ffmpeg
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw, ImageOps
from models import *

os.chdir(Path(__file__).resolve().parent)
sc = json.loads(Path("cache/scenes.json").read_text())
preview = "render" not in sys.argv
W = 960 if preview and "bench" not in sys.argv else 1920
H = W * 9 // 16
fps = 24
gl.init(W, H)

env = environment()
large, small = ribosome()
adapter = transfer()
pol = enzyme("5FLM", "a288d6")
channel = pore()
globin, iron = myoglobin()
aas = [gold, color("ff7957"), color("88da64"), color("bc9bff")]


def step(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def drawgroup(group, *args):
    for o in group:
        o.draw(*args)


def atom(p, r, c, g=0):
    if r > 0.001:
        atoms.append([*p, r, *c, g])


def helix(t, origin, angle, radius, center=0, opening=0):
    R = gl.rot(0.12 * sin(0.26 * t), 0, angle)
    x = np.linspace(-13, 13, 781)
    h = x * 1.76 + 0.49 * t
    split = opening * np.exp(-(((x - center) / 1.67) ** 4))
    y = radius * (np.cos(h) * (1 - split) + 1.55 * split)
    z = radius * np.sin(h) * (1 - split)
    for side, col in [(1, blue), (-1, mint)]:
        p = origin + np.stack([x, y * side, z * side], 1) @ R.T
        gl.show(cloud(p, 0.143 * radius, col))
        gl.show(cloud(p[::10], 0.201 * radius, col, 0.06))
        for j in range(1, 9):
            a = (1 - j * 0.117) + split * j * 0.062
            q = origin + np.stack([x, y * side * a, z * side * a], 1)[::10] @ R.T
            gl.show(cloud(q, 0.087 * radius, [gold, red, white, color("bb8fec")][(j // 5 + side) % 4]))


def ribbon(x, y, z, r, col):
    gl.show(cloud(np.column_stack(np.broadcast_arrays(x, y, z)), r, col, 0.14))


def message(u, y=-1.15):
    x = np.linspace(-10, 10, 240)
    ribbon(x, y + 0.05 * np.cos(2 * x + u), 0.12 * np.sin(x + u), 0.088, gold)
    for i in range(5):
        for j in [-1, 0, 1]:
            x = (i - 2) * 2.3 + j * 0.59
            atom([x, y + 0.05 * cos(2 * x + u), 0], 0.24, gold, 0.22)


def peptide(n, x, y, t, spread=0.47):
    for i in range(n):
        d = i + 1 - n
        atom(
            [x + spread * d, y + 0.16 * sin(d * 1.5 + t * 0.8), 1.0 + 0.13 * cos(d + t)],
            spread * 0.59,
            aas[i],
            0.16,
        )


def frame(t):
    global atoms
    atoms = []
    k = next((i for i, c in enumerate(sc) if t < c["end"]), 8)
    c = sc[min(k, 7)]
    u = t - c["start"]
    v = u / (c["end"] - c["start"])
    line = sum(t >= l[0] for l in c["lines"][1:])

    def cue(i, a=0, b=1):
        x, y, _ = c["lines"][i]
        return step(((t - x) / (y - x) - a) / (b - a))

    gl.begin()
    dark = 0
    if k < 8:
        drift(t)
        drawgroup(
            env,
            (0.4 * sin(t * 0.25), 0.38 * cos(t * 0.28), 0),
            1,
            gl.rot(0.08 * sin(t * 0.18), 0.07 * cos(t * 0.25)),
        )
    if k == 0:
        dark = 0.88
        helix(u, [3.16, 0.05, 0.6], 1.04 + 0.09 * sin(0.23 * u), 1.43 + 0.17 * v)
        helix(-u, [-4, 0, -5], 1.2, 0.87)
    if k == 1:
        move = cue(1, 0, 3.9)
        x = -3.2 + 6.4 * move
        helix(u, [0, 0.17, 0], 0.025, 0.81, x, cue(0, 0.34, 0.95))
        pol.draw(
            (x, 0.31 + 4.9 * (1 - cue(1, 0, 0.52)), 0.42),
            0.023,
            gl.rot(0.49 + 0.17 * sin(u * 0.37), 0.19, 0.12),
        )
        q = np.arange(0, 9 * cue(2, -0.2, 1.36), 0.052)
        if len(q):
            points = np.column_stack(
                [
                    x - q,
                    0.08 - 1.45 * np.tanh(q) + 0.27 * np.sin(2 * q + u) * np.tanh(q),
                    1.4 + 0.24 * np.cos(q * 2 + u),
                ]
            )
            gl.show(cloud(points, 0.107, gold, 0.27))
            gl.show(cloud(points[::6], 0.167, gold, 0.13))
    if k == 2:
        export = cue(3, 0, 0.88)
        join = cue(2, 0.2, 0.84)
        cap = cue(1, 0, 0.47)
        tail = cue(1, 0.44, 0.89)
        channel.draw((10 - 9 * cue(3, -0.24, 0.25), 0, -0.7), 1, gl.rot(-0.2, 0.26, 0))
        for i in range(-60, 61):
            intron = abs(i) < 15
            if intron and join >= 0.98:
                continue
            x = i * 0.084 - 1.18 * join * np.sign(i) * (not intron) - 0.82 + 10.8 * export
            y = 0.17 + 0.22 * sin(x * 1.82 - u * 0.61) + join * intron * (2.74 + 1.1 * cos(i * 0.19))
            z = 0.32 * cos(i * 0.13 + u * 0.4)
            col = color("bf8dec") if intron else gold
            atom([x, y, z], (0.17 if i % 3 == 0 else 0.108) * (1 - join * intron), col, 0.21)
            if i == 60:
                atom([x + 0.18, y, z], 0.32 * cap, mint, 0.41)
            if i == -60:
                for j in range(round(tail * 11)):
                    atom([x - 0.13 * (j + 1), y + 0.11 * sin(j * 0.57), z], 0.114, white, 0.28)
    if k == 3:
        x = -6.5 + 1.9 * cue(0)
        message(u, -0.45)
        R = gl.rot(0.22 * sin(u * 0.3), 0.04, 0.05)
        small.draw((x, -1.48, -0.64), 0.017, R)
        adapter.draw((x, -0.06 + (0.34 * (1 - cue(2))), 0.63), 1.85, gl.rot(0.33 * sin(u * 0.51)))
        atom([x, 2.05 + 0.34 * (1 - cue(2)), 0.66], 0.3, gold, 0.24)
        large.draw((x, 1.19 + 6 * (1 - cue(3, 0, 0.44)), 0.14), 0.017, R)
    if k == 4:
        dock = cue(2, -0.16, 0.55)
        pos = np.array([1.86 - 1.86 * dock, -0.86 + 0.84 * (1 - dock), 0])
        adapter.draw(pos, 2.45, gl.rot(-0.48 + 0.9 * sin(0.23 * u)))
        atom(pos + [0, 2.74, 0], 0.376, aas[1], 0.16)
        x = np.arange(-9, 9, 0.07)
        ribbon(x, -1.61 + 0.035 * np.sin(3 * x + u), 0, 0.106, gold)
        for j in [-1, 0, 1]:
            atom([j * 0.73, -1.55, 0.12], 0.247, gold, 0.19)
            atom(pos + [j * 0.73, -0.16, 0.18], 0.226, mint, 0.16)
    if k in (5, 6):
        # Open view of the ribosome. Keep the reading frame fixed on screen.
        releasing = cue(2, 0.04, 0.93) if k == 6 else 0
        separate = cue(3, 0.01, 0.82) if k == 6 else 0
        bond = cue(1, 0.04, 0.63)
        advance = cue(2, 0, 0.76)
        val = cue(3, 0.015, 0.29)
        ser = cue(3, 0.37, 0.76)
        idx = 3 if k == 6 else advance + val + ser
        x = -4.6 + 2.3 * idx
        R = gl.rot(0.18 * sin(u * 0.28), 0.17, 0.05)
        small.draw((x + 1.15, -1.83 - 4 * separate, -2.5), 0.024, R)
        large.draw((x + 1.15, 1.62 + 5 * separate, -3), 0.024, R)
        message(u)
        if k == 5:
            for j, arrive, depart in [
                (0, 1, advance),
                (1, 1, cue(3, 0.26, 0.5)),
                (2, cue(2, 0.54, 0.99), cue(3, 0.7, 0.96)),
                (3, cue(3, 0.05, 0.39), 0),
            ]:
                px = -4.6 + 2.3 * j + 2.41 * (1 - arrive) - depart * 4
                py = -0.73 + 6 * (1 - arrive) + depart * 5
                adapter.draw((px, py, 0.55), 1.85, gl.rot(0.33 * sin(0.35 * u + j)))
                if j > 0 and [0, bond, val, ser][j] < 0.995:
                    atom([px, py + 2.14, 1], 0.28, aas[j], 0.13)
            count = 1 + (bond >= 0.995) + (val >= 0.995) + (ser >= 0.995)
            peptide(
                count,
                -4.6 + sum(min(1, r / 0.995) * 1.83 + 0.47 * (r >= 0.995) for r in (bond, val, ser)),
                1.41,
                u,
            )
        else:
            adapter.draw((2.3, -0.73 + 6 * separate, 0.55), 1.85, gl.rot(0.28 * sin(0.5 * u)))
            for j in range(44):
                a = 0.86 * j
                atom(
                    [
                        4.6 + 0.24 * cos(a),
                        -0.58 + j * 0.044 + 5 * (1 - cue(1, 0.21, 0.8) + separate),
                        0.66 + 0.19 * sin(a),
                    ],
                    0.218,
                    mint,
                )
            peptide(4, 2.3 - 5.05 * releasing, 1.41 + 0.56 * releasing, u, 0.47 + 0.31 * releasing)
    if k == 7:
        change = cue(1, -0.21, 0.24)
        dark = 0.7 * change
        if change < 1:
            peptide(4, 1.95 - 14 * change, 0.1, u, 1.21)
        R = gl.rot(0.93 * cos(0.23 * u), 0.16 * sin(0.5 * u), 0.24)
        pos = np.array([2.3 + 10 * (1 - change), 0.09, -0.2])
        globin.draw(pos, 1.15, R)
        o = pos + R @ (iron * 1.15) + [0, 0, 0.45] + np.array([4, 1, 1]) * (1 - cue(3, -0.25, 0.31))
        for i in [0, 1]:
            atom(o + R @ np.array([0.263 * i, 0.113 * i, 0.04]), 0.183, white, 0.32)
    gl.show(atoms)
    label(k, line)
    fade = (
        step(min(u, c["end"] - t) / 0.35) if k < 8 else step(min(t - c["end"], c["end"] + 4 - t) / 0.48)
    )
    return gl.end(0.25, 0.65, fade, dark)


last = None


def label(k, line):
    global last
    if last == (k, line):
        return
    last = k, line
    im = Image.new("RGBA", (1920, 1080))
    d = ImageDraw.Draw(im)

    def txt(x, y, s, size=46, col="#ffffff", bold=True, anchor="lm"):
        f = ImageFont.truetype("C:/Windows/Fonts/" + ("segoeuib" if bold else "segoeui") + ".ttf", size)
        d.text(
            (x + 2, y + 3),
            s,
            font=f,
            fill="#071827",
            anchor=anchor,
            stroke_width=3,
            stroke_fill="#071827",
        )
        d.text((x, y), s, font=f, fill=col, anchor=anchor)

    def tag(x, y, s, col="#ffffff", size=34):
        f = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", size)
        width = d.textlength(s, font=f) + 44
        d.rounded_rectangle((x - width / 2, y - 33, x + width / 2, y + 33), 14, "#071827ed")
        txt(x, y - 2, s, size, col, True, "mm")

    teal = "#83f6de"
    tan = "#ffd288"
    if k == 8:
        im.paste("#05233e", (0, 0, 1920, 1080))
        logo = Image.open("../app/assets/lsc-north-harris.png").convert("RGBA")
        logo.thumbnail((290, 220))
        d.rectangle(
            (960 - logo.width // 2 - 52, 108, 960 + logo.width // 2 + 52, 212 + logo.height), "white"
        )
        im.alpha_composite(logo, (960 - logo.width // 2, 160))
        pic = ImageOps.fit(
            Image.open("../app/assets/author-victor-garcia.png").convert("RGB"),
            (161, 161),
            centering=(0.5, 0.25),
        )
        mask = Image.new("L", pic.size)
        ImageDraw.Draw(mask).ellipse((0, 0, 160, 160), 255)
        d.ellipse((389, 527, 561, 699), "#C7EAFB")
        im.paste(pic, (395, 533), mask)
        txt(590, 498, "CREATED BY", 30, tan)
        txt(590, 574, "Dr. Victor Garcia Martinez, MSN-FNP, RN", 50)
        txt(590, 651, "Associate Professor", 41, teal, False)
        txt(590, 710, "Lone Star College-North Harris", 41, "white", False)
        txt(
            960,
            926,
            "Narration   /   Kokoro · af_heart       •       Molecular models   /   RCSB PDB",
            31,
            "#C7EAFB",
            False,
            "mm",
        )
    elif k == 0:
        d.rectangle((108, 329, 196, 336), teal)
        txt(108, 391, "CELLULAR METABOLISM", 34, teal)
        txt(102, 511, "Protein synthesis", 101)
        txt(108, 633, "From gene to protein", 49, tan, False)
        if line == 2:
            txt(109, 749, "DNA    →    RNA    →    Amino acid chain", 37)
    else:
        txt(84, 77, f"0{k + 1}   /   " + sc[k]["loc"].upper(), 30, teal)
        txt(80, 148, sc[k]["title"], 61)
        info = [
            [],
            [
                "DNA strands separate locally",
                "RNA polymerase reads one DNA strand",
                "RNA grows from 5′ to 3′",
                "DNA template   3′  TAC  5′      →      RNA   5′  AUG  3′",
            ],
            [
                "Pre-mRNA   •   the first copy",
                "5′ cap    +    poly(A) tail",
                "Splicing   •   intron removed, exons joined",
                "Mature mRNA exits through a nuclear pore",
            ],
            [
                "Small subunit   +   initiator tRNA",
                "Three mRNA bases form one codon",
                "AUG   •   start with methionine",
                "The large subunit joins   •   reading frame established",
            ],
            [
                "Read the second codon on the mRNA",
                "tRNA carries one amino acid",
                "The two triplets point in opposite directions",
                "AAC codes for asparagine",
            ],
            [
                "Ribosomal RNA catalyzes peptide bond formation",
                "Methionine joins asparagine",
                "The ribosome moves one codon toward the 3′ end",
                "Met    →    Asn    →    Val    →    Ser",
            ],
            [
                "What does UAA encode?",
                "A release factor recognizes UAA",
                "The four-amino-acid chain is released",
                "Both subunits can be reused",
            ],
            [
                "Teaching example   •   four amino acids",
                "Myoglobin   •   an oxygen-binding protein",
                "The fold creates a pocket for heme",
                "Oxygen binds to the iron in heme",
            ],
        ][k][line]
        tag(960, 861, info, tan, 38)
        if k == 1 and line >= 1:
            tag(1567, 118, "RNA polymerase II", teal)
        if k == 2:
            if line == 2:
                tag(1570, 108, "Intron   /   violet", teal)
            if line == 3:
                tag(377, 318, "Nucleus", teal)
                tag(1516, 318, "Cytoplasm", teal)
        if k in (3, 5, 6):
            y = 653 if k == 3 else 754
            for i, code in enumerate(["AUG", "AAC", "GUU", "AGC", "UAA"]):
                highlight = (
                    i == 0 if k == 3 else i == 4 if k == 6 else i in ([0, 1] if line < 2 else [2, 3])
                )
                tag(408 + i * 276, y, code, tan if highlight else "white", 43)
            txt(225, y, "5′", 39, teal)
            txt(1654, y, "3′", 39, teal)
            if k == 3:
                tag(1510, 115, "mRNA   •   read 5′ to 3′", teal)
            if k == 5:
                tag(1545, 115, "Inside the ribosome", teal)
            if k == 6 and line == 1:
                tag(1520, 232, "Release factor", teal)
        if k == 4:
            tag(498, 772, "mRNA codon", tan)
            tag(960, 772, "5′    A    A    C    3′", tan, 42)
            if line >= 2:
                tag(498, 576, "tRNA anticodon", teal)
                tag(960, 576, "3′    U    U    G    5′", teal, 42)
            if line >= 1:
                tag(1520, 299, "Asparagine" if line == 3 else "Amino acid", teal)
        if k == 7 and line:
            txt(146, 452, "Myoglobin", 66, teal)
            if line >= 2:
                txt(150, 553, "Heme group", 45, "#ffad99")
            if line == 3:
                txt(150, 643, "Iron   +   oxygen (white)", 45, tan)
    if W != 1920:
        im = im.resize((W, H), Image.Resampling.LANCZOS)
    gl.overlay.write(im.tobytes())


def still(t):
    im = (
        Image.frombytes("RGBA", (W, H), frame(t))
        .transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        .convert("RGB")
    )
    im.save(f"cache/test{t}.jpg", quality=92)


if __name__ == "__main__":
    start = time.time()
    if preview:
        for t in [
            4,
            18,
            28,
            38,
            48,
            53,
            58,
            66,
            77,
            84,
            88,
            104,
            109,
            115,
            123,
            129,
            135,
            141,
            147,
            152,
            159,
            166,
            176,
            182,
        ]:
            still(t)
        if "bench" in sys.argv:
            for j in range(90):
                frame([2, 19, 99][j // 30] + (j % 30) / 24)
        print(time.time() - start)
    else:
        exe = imageio_ffmpeg.get_ffmpeg_exe()
        total = round((sc[-1]["end"] + 4) * fps)
        pipe = subprocess.Popen(
            [
                exe,
                "-loglevel",
                "error",
                "-y",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgba",
                "-s",
                f"{W}x{H}",
                "-r",
                str(fps),
                "-i",
                "-",
                "-vf",
                "vflip,format=yuv420p",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "16",
                "-threads",
                "5",
                "cache/clean.mp4",
            ],
            stdin=subprocess.PIPE,
        )
        for i in range(total):
            pipe.stdin.write(frame(i / fps))
            if i % 96 == 0:
                print(i, total, round(time.time() - start, 1), flush=True)
        pipe.stdin.close()
        assert pipe.wait() == 0
