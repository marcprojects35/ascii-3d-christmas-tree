#!/usr/bin/env python3
"""Árvore de Natal 3D feita só de caracteres, girando no seu terminal.

A ideia é a mesma do reel: você cria milhares de pontos em 3D (copa,
guirlanda, enfeites, luzinhas e estrela), gira a nuvem no eixo Y,
projeta cada ponto numa grade de caracteres e usa o brilho para
escolher o caractere. Ponto da frente vence a célula; ponto de trás
some. É renderização 3D de verdade, só que a tela é texto.

Uso:
    python arvore_ascii_3d.py            # gira até você apertar Ctrl+C
    python arvore_ascii_3d.py --frames 1 # desenha um quadro e sai
"""

import argparse
import math
import shutil
import sys
import time

import numpy as np

RAMP = ".:-=+*#%@"
# cores ANSI 256 por tipo de ponto: folha, guirlanda, enfeite, luz, estrela, tronco
COLORS = {0: 34, 1: 220, 2: 196, 3: 226, 4: 227, 5: 94}


def build_points(seed=37):
    """Monta a nuvem de pontos 3D da árvore. Retorna (pontos, tipos)."""
    rng = np.random.default_rng(seed)
    pts, kinds = [], []

    # Passo 1: a copa é um cone. Quanto mais alto, menor o raio.
    n = 9000
    y = rng.random(n) ** 0.85
    rad = (1 - y) ** 0.92 * 1.05 + 0.03
    ang = rng.random(n) * 2 * math.pi
    rr = rad * (0.55 + 0.45 * rng.random(n) ** 0.5)
    rr *= 1 + 0.10 * np.sin(y * 40 + ang * 3)  # ondulação dos galhos
    pts.append(np.c_[rr * np.cos(ang), y * 2.5, rr * np.sin(ang)])
    kinds += [0] * n

    # Passo 2: a guirlanda é uma espiral dourada descendo a copa.
    n = 1100
    t = np.linspace(0, 1, n)
    ang = t * math.pi * 2 * 5.2
    rad = (1 - t) ** 0.92 * 1.08 + 0.05
    pts.append(np.c_[rad * np.cos(ang), t * 2.5 + 0.05, rad * np.sin(ang)])
    kinds += [1] * n

    # Passo 3: enfeites e luzinhas moram na superfície do cone.
    for n, kind in ((420, 2), (900, 3)):
        y = rng.random(n)
        rad = (1 - y) ** 0.92 * 1.10 + 0.05
        ang = rng.random(n) * 2 * math.pi
        pts.append(np.c_[rad * np.cos(ang), y * 2.5, rad * np.sin(ang)])
        kinds += [kind] * n

    # Passo 4: a estrela são dois planos cruzados, pra aparecer de todo ângulo.
    star = []
    for plane in range(2):
        verts = []
        for i in range(10):
            a = math.pi / 2 + i * math.pi / 5
            r = 0.34 if i % 2 == 0 else 0.15
            verts.append((r * math.cos(a), 2.82 + r * math.sin(a)))
        for i in range(10):
            x0, y0 = verts[i]
            x1, y1 = verts[(i + 1) % 10]
            for s in np.linspace(0, 1, 60):
                x, yy = x0 + (x1 - x0) * s, y0 + (y1 - y0) * s
                star.append([x, yy, 0] if plane == 0 else [0, yy, x])
    pts.append(np.array(star))
    kinds += [4] * len(star)

    # Tronco.
    n = 500
    ang = rng.random(n) * 2 * math.pi
    pts.append(np.c_[0.13 * np.cos(ang), -rng.random(n) * 0.42, 0.13 * np.sin(ang)])
    kinds += [5] * n

    return np.vstack(pts), np.array(kinds)


def render(points, kinds, angle, cols, rows, twinkle=0.0):
    """Projeta os pontos 3D numa grade de caracteres coloridos.

    Retorna uma lista de strings, uma por linha do terminal.
    """
    ca, sa = math.cos(angle), math.sin(angle)
    x = points[:, 0] * ca + points[:, 2] * sa   # giro no eixo Y
    z = -points[:, 0] * sa + points[:, 2] * ca  # profundidade
    y = points[:, 1] - 1.15

    persp = 3.4 / (3.4 - z * 0.55)              # perspectiva simples
    sx = ((x * persp * 0.33 + 0.5) * cols).astype(int)
    # célula do terminal é ~2x mais alta que larga: compensa no eixo Y
    sy = ((0.5 - y * persp * 0.27) * rows).astype(int)

    ok = (sx >= 0) & (sx < cols) & (sy >= 0) & (sy < rows)
    sx, sy, z, kinds = sx[ok], sy[ok], z[ok], kinds[ok]

    # z-buffer manual: ordena de trás pra frente, a frente sobrescreve
    idx = sy * cols + sx
    order = np.argsort(z)
    cell = np.full(cols * rows, -1)
    cell[idx[order]] = order
    occ = cell >= 0
    sel = cell[occ]

    bright = 0.45 + 0.55 * np.clip((z[sel] + 1.2) / 2.4, 0, 1)
    luz = kinds[sel] == 3
    bright[luz] *= 0.7 + 0.6 * (0.5 + 0.5 * math.sin(twinkle * 6))
    bright[kinds[sel] == 4] = 1.3
    char_i = np.clip((bright / 1.3 * len(RAMP)).astype(int), 0, len(RAMP) - 1)

    grid = [" "] * (cols * rows)
    pos = np.flatnonzero(occ)
    for p, ci, kind in zip(pos, char_i, kinds[sel]):
        grid[p] = f"\033[38;5;{COLORS[int(kind)]}m{RAMP[ci]}\033[0m"
    return ["".join(grid[r * cols:(r + 1) * cols]) for r in range(rows)]


def main():
    parser = argparse.ArgumentParser(description="Árvore de Natal 3D em ASCII no terminal.")
    parser.add_argument("--frames", type=int, default=0,
                        help="quantos quadros desenhar (0 = até Ctrl+C)")
    parser.add_argument("--fps", type=float, default=24, help="quadros por segundo")
    args = parser.parse_args()

    points, kinds = build_points()
    cols, rows = shutil.get_terminal_size((100, 40))
    rows = max(20, rows - 2)
    angle, frame = 0.0, 0
    try:
        while args.frames == 0 or frame < args.frames:
            lines = render(points, kinds, angle, cols, rows, twinkle=time.time())
            sys.stdout.write("\033[H" + "\n".join(lines) + "\n")
            sys.stdout.flush()
            angle += 0.05
            frame += 1
            if args.frames == 0 or frame < args.frames:
                time.sleep(1 / args.fps)
    except KeyboardInterrupt:
        pass
    print("\nFeliz Natal! 🎄")


if __name__ == "__main__":
    main()
