#!/usr/bin/env python3
# Copyright © DAZRLABS 2026 — Licensed under the Apache License, Version 2.0
"""Genera material sintético (audio 12 s estéreo + portada) para pruebas: no usa obras reales del autor."""
import sys, numpy as np
from scipy.io import wavfile
from PIL import Image
out = sys.argv[1]; SR = 48000; t = np.arange(SR * 12) / SR; rng = np.random.default_rng(7)
kick = sum(np.sin(2 * np.pi * (50 + 90 * np.exp(-((t - k) % 0.5) * 30)) * ((t - k) % 0.5)) * np.exp(-((t - k) % 0.5) * 9) for k in [0.0]) * (t >= 0)
bass = 0.35 * np.sin(2 * np.pi * 55 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.5 * t)); lead = 0.12 * np.sin(2 * np.pi * 440 * t + 3 * np.sin(2 * np.pi * 2 * t)); hat = 0.04 * rng.standard_normal(len(t)) * ((t % 0.25) < 0.02)
L = 0.8 * kick + bass + lead + hat; R = 0.8 * kick + bass + 0.9 * lead + 0.9 * hat; x = np.stack([L, R], 1); x = 0.89 * x / np.abs(x).max()
wavfile.write(f"{out}/sintetico.wav", SR, x.astype(np.float32))
y, xx = np.mgrid[0:800, 0:800]; img = np.stack([30 + 60 * xx / 800, 10 + 40 * y / 800, 80 + 120 * (1 - xx / 800)], -1).astype(np.uint8); Image.fromarray(img).save(f"{out}/portada.jpg", quality=92)
print("sintético listo en", out)
