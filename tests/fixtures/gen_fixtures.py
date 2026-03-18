"""Run once to generate non-uniform PNG fixtures for template matching tests."""
import cv2
import numpy as np
import os

os.makedirs(os.path.dirname(os.path.abspath(__file__)), exist_ok=True)

FIXTURES = {
    "tmpl_idle":       lambda: _noise(30, 100, seed=1),
    "tmpl_searching":  lambda: _noise(30, 100, seed=2),
    "tmpl_in_match":   lambda: _noise(30, 100, seed=3),
    "tmpl_result":     lambda: _noise(30, 100, seed=4),
}

def _gradient(h, w, c1, c2):
    img = np.zeros((h, w, 3), dtype=np.uint8)
    for x in range(w):
        t = x / (w - 1)
        img[:, x] = [int(c1[i] + t * (c2[i] - c1[i])) for i in range(3)]
    return img

def _noise(h, w, seed):
    return np.random.RandomState(seed).randint(50, 200, (h, w, 3), dtype=np.uint8)

if __name__ == "__main__":
    out = os.path.dirname(os.path.abspath(__file__))
    for name, fn in FIXTURES.items():
        path = os.path.join(out, f"{name}.png")
        cv2.imwrite(path, fn())
        print(f"Written: {path}")
