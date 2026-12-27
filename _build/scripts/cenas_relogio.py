"""Desenha as 4 paisagens do Relógio (relogio/cenas/lago-*.webp): um lago entre montes, ao nascer do sol, de dia, ao pôr do sol e de noite.
São contas (ruído, reflexo e luz), não fotografias: não há direitos de ninguém. Correr só para as mudar: python3 _build/scripts/cenas_relogio.py [pasta]
Precisa de numpy e Pillow."""
import os
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

W, H, S = 1200, 1800, 2          # tamanho final e o fator de desenho (reduz-se no fim, para as arestas ficarem suaves)
AGUA = .575                       # a linha de água, em fração da altura
cor = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255
suave = lambda t: t * t * (3 - 2 * t)


def ruido1(n, oit, seed, quina=False, h=.5):
    r, x, y, a, t = np.random.default_rng(seed), np.linspace(0, 1, n), np.zeros(n), 1, 0
    for f in oit:
        p = r.random(f + 2)
        i = np.minimum((x * f).astype(int), f - 1)
        v = p[i] + (p[i + 1] - p[i]) * suave(x * f - i)
        y += a * ((1 - abs(2 * v - 1)) if quina else v)
        t += a
        a *= h
    return y / t


def ruido2(h, w, oit, seed):
    r, z, a, t = np.random.default_rng(seed), np.zeros((h, w)), 1, 0
    for fy, fx in oit:
        im = Image.fromarray(r.random((fy + 3, fx + 3)).astype('f4'))
        z += a * np.asarray(im.resize((w, h), Image.BICUBIC))
        t += a
        a *= .55
    return z / t


def degrade(y, paragens):
    ys, cs = [p[0] for p in paragens], np.array([cor(p[1]) for p in paragens])
    return np.stack([np.interp(y, ys, cs[:, k]) for k in range(3)], -1)


CENAS = {
    'dia': dict(ceu=[(0, '#2C6FCB'), (.4, '#4F8FDD'), (.8, '#B4D3F5'), (1, '#E4EFFA')], nuvem='#FFFFFF', nf=.55, longe='#A9C4E2', perto='#2C5A5C', sol=None, agua='#1F5C8C', bruma='#D5E5F5'),
    'nascer': dict(ceu=[(0, '#4A63A8'), (.4, '#8E93CB'), (.7, '#E3B4BE'), (.88, '#FFD3A6'), (1, '#FFE7BE')], nuvem='#FFD9CF', nf=.5, longe='#C2A6BE', perto='#3A4668', sol=(.70, .465, '#FFF3D6', 1), agua='#3D4E80', bruma='#FFD9BC'),
    'por': dict(ceu=[(0, '#26345F'), (.4, '#55609A'), (.68, '#B98390'), (.86, '#F2A55E'), (1, '#FFCB78')], nuvem='#F3A98C', nf=.55, longe='#94707F', perto='#1E2740', sol=(.30, .475, '#FFE9B8', 1), agua='#1F2B4A', bruma='#F0AE74'),
    'noite': dict(ceu=[(0, '#070C1C'), (.5, '#101B38'), (.85, '#22355E'), (1, '#33497A')], nuvem='#2C3E68', nf=.3, longe='#25365C', perto='#080E1C', sol=(.62, .413, '#EEF2FF', .34), agua='#0B1428', bruma='#2B3F69', estrelas=1),
}


def cena(c):
    w, h = W * S, H * S
    ha = int(h * AGUA)
    x, y = np.linspace(0, 1, w), np.linspace(0, 1, h)[:, None] * np.ones((1, w))
    im = degrade(y / AGUA, c['ceu'])
    # nuvens compridas, mais finas junto ao horizonte
    n = ruido2(h, w, [(16, 2), (44, 4), (110, 9), (260, 26)], 11)
    k = suave(np.clip((n - .47) * 3.4, 0, 1)) * np.interp(y, [0, .12, .42, .56], [.12, .3, 1, .2]) * c['nf']
    im += (cor(c['nuvem']) - im) * k[..., None]
    if c.get('estrelas'):
        r = np.random.default_rng(3)
        for _ in range(520):
            a, b, q = int(r.random() * (w - 6)), int(r.random() ** 1.3 * h * .42), r.random() ** 3
            t = 2 + int(q * 2.2)
            im[b:b + t, a:a + t] += (.25 + .7 * q) * (1 - b / h * 1.6)
    if c['sol']:
        sx, sy, sc, f = c['sol']
        d = np.hypot((x[None, :] - sx) * W / H, y - sy)
        im += (cor(sc) - im) * np.clip(f * (.62 * np.exp(-(d / .075) ** 1.1) + .42 * np.exp(-(d / .28) ** 1.3)), 0, 1)[..., None]
        disco = np.clip((.0165 - d) * h / 3, 0, 1)
        im += (np.ones(3) * .99 - im) * disco[..., None]
    # montes: cinco linhas, cada vez mais perto e mais escuras, com bruma no pé
    bruma = cor(c['bruma'])
    for i, (topo, amp, oit) in enumerate([(.400, .105, (3, 7, 15, 34, 80, 190)), (.440, .085, (4, 9, 20, 44, 100, 230)), (.490, .060, (3, 8, 19, 41, 90, 210)), (.528, .042, (4, 10, 23, 50, 120)), (.556, .026, (3, 7, 16, 40))]):
        q = i / 4
        lin = topo + amp * (.62 - ruido1(w, oit, 40 + i * 7, quina=i < 3, h=.48)) * 1.5
        if i >= 3:                       # as árvores da margem
            lin -= (.0085 if i == 4 else .0045) * ruido1(w, (260 if i == 4 else 420, 700), 90 + i, quina=True) ** 1.6 * np.interp(ruido1(w, (6, 14), 7 + i), [.3, .6], [.35, 1.5])
        m = np.clip((y - lin[None, :]) * h / 1.5, 0, 1)
        t = cor(c['longe']) * (1 - q ** .8) + cor(c['perto']) * q ** .8
        chao = np.convolve(np.pad(lin, 300, 'edge'), np.ones(601) / 601, 'valid')      # a bruma não segue cada pico
        pe = np.clip((y - chao[None, :]) / (.105 - .055 * q), 0, 1) ** 1.5 * (.72 - .42 * q)
        gr = (ruido2(h // 4, w // 4, [(60, 40), (150, 110)], 60 + i) - .5) * .09
        gr = np.asarray(Image.fromarray(gr.astype('f4')).resize((w, h), Image.BILINEAR))
        cam = t * (1 + gr[..., None]) * (1 - pe[..., None]) + bruma * pe[..., None]
        im = im * (1 - m[..., None]) + cam * m[..., None]
    # água: o reflexo, partido por ondas que crescem para perto
    p = np.linspace(0, 1, h - ha)
    ond = ruido2(h - ha, w, [(60, 4), (150, 9), (360, 24), (700, 60)], 8) - .5
    lin = np.clip(ha - 2 - (np.arange(h - ha)[:, None] * .86 + ond * (30 + 900 * p[:, None] ** 1.2)), 0, ha - 2).astype(int)
    col = np.clip(np.arange(w)[None, :] + ond * 40 * S, 0, w - 1).astype(int)
    r = im[lin, col]
    f = np.interp(p, [0, .12, 1], [.10, .30, .80])[:, None, None]
    r = r * (1 - f) + cor(c['agua']) * f
    r *= 1 + (ond * np.interp(p, [0, .3, 1], [.25, .55, .75])[:, None])[..., None]
    if c['sol']:
        larg = .012 + .10 * p[:, None]
        b = np.exp(-((x[None, :] - c['sol'][0]) / larg) ** 2) * np.clip(ond * 6 + .42, 0, 1) * np.interp(p, [0, .5, 1], [.9, .5, .12])[:, None] * (.35 + .65 * c['sol'][3])
        r += (cor(c['sol'][2]) - r) * b[..., None]
    im[ha:] = r
    marg = np.exp(-((y - AGUA) / .0035) ** 2) * .35
    im = im * (1 - marg[..., None]) + bruma * marg[..., None]
    out = Image.fromarray((np.clip(im, 0, 1) * 255).astype('u1')).resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.4))
    g = np.random.default_rng(1).normal(0, 1.1, (H, W, 1))       # um grão muito leve, para o céu não fazer degraus
    return Image.fromarray(np.clip(np.asarray(out, float) + g, 0, 255).astype('u1'))


if __name__ == '__main__':
    pasta = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / 'relogio' / 'cenas'
    with Pool(min(4, os.cpu_count() or 1)) as ps:
        for nome, im in zip(CENAS, ps.imap(cena, CENAS.values())):
            im.save(pasta / f'lago-{nome}.webp', quality=74, method=6)
            print(nome, round((pasta / f'lago-{nome}.webp').stat().st_size / 1024), 'KB')
