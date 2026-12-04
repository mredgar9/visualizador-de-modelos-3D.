"""Measure actual CPU render time; excludes the window and frame-rate limiter."""
import argparse
import json
from pathlib import Path
from time import perf_counter

import numpy as np

from animation import KEYFRAMES
from math3d import look_at, perspective
from obj_loader import load_obj
from renderer import MODES, Renderer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', type=Path, default=Path(__file__).resolve().parent.parent / 'models/botella.obj')
    parser.add_argument('--samples', type=int, default=120)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--width', type=int, default=640)
    parser.add_argument('--height', type=int, default=480)
    args = parser.parse_args()
    if args.samples < 1 or args.width < 1 or args.height < 1:
        parser.error('--samples, --width and --height must be positive')
    mesh = load_obj(args.model)
    renderer = Renderer(args.width, args.height)
    view = look_at([0, 0, 3.5], [0, 0, 0])
    projection = perspective(np.radians(45), args.width / args.height, .1, 100)
    results = []
    for lit in (True, False):
        for mode in MODES:
            renderer.render(mesh, KEYFRAMES[0], view, projection, mode, lit)
            times = []
            for i in range(args.samples):
                model = KEYFRAMES[(i * len(KEYFRAMES) // args.samples) % len(KEYFRAMES)]
                start = perf_counter()
                renderer.render(mesh, model, view, projection, mode, lit)
                times.append((perf_counter() - start) * 1000)
            row = dict(mode=mode, lit=lit, mean_fps=1000 / float(np.mean(times)),
                       p95_ms=float(np.percentile(times, 95)), max_ms=max(times),
                       over_budget=sum(t > 1000 / 24 for t in times), samples=args.samples)
            results.append(row)
            print(json.dumps(row), flush=True)
    report = dict(resolution=[args.width, args.height], triangles=len(mesh.faces), target_fps=24,
                  measurement='CPU rendering only, no display or frame limiter', results=results)
    if args.output:
        args.output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
