#!/usr/bin/env python3
"""The range cone: solid angle, volume, area, deficits, the doubling chart, the fold.

`the-fold-cone.md` describes a spherical sector -- apex at the datum, rim on a
sphere of radius `R`, aperture `theta`.  Its formulas are elementary but load
several claims:

    Omega = 2 pi (1 - cos theta) = 4 pi sin^2(theta/2)
    V = (R^3 / 3) Omega
    A = R^2 (Omega + pi sin theta)
    V/A = R Omega / (3 (Omega + pi sin theta))  ->  R/3 at theta = 180 deg

The intrinsic deficit is `delta = 2 pi (1 - sin theta)`, the mirror
`delta(theta) = Omega(90 - theta)`, and they meet at `theta = 45 deg`.  The sky
fraction `z = Omega/4pi = sin^2(theta/2)` turns aperture doubling into the
logistic map `z -> 4 z (1 - z)`.  The overlap of a sector and its antipode is
`max(0, -cos theta)` of the ball.  The cap alone recovers `(R, theta)`.

The tool checks each formula at several apertures and the structural claims
(fold group, twist) on random points.

    python tools/cone_range.py
    python tools/cone_range.py --json
    python tools/cone_range.py --selftest
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys

TWO_PI = 2.0 * math.pi
FOUR_PI = 4.0 * math.pi


def omega(theta: float) -> float:
    return TWO_PI * (1.0 - math.cos(theta))


def omega_alt(theta: float) -> float:
    return FOUR_PI * math.sin(theta / 2.0) ** 2


def volume(R: float, theta: float) -> float:
    return R ** 3 / 3.0 * omega(theta)


def area(R: float, theta: float) -> float:
    return R ** 2 * (omega(theta) + math.pi * math.sin(theta))


def ratio(R: float, theta: float) -> float:
    return R * omega(theta) / (3.0 * (omega(theta) + math.pi * math.sin(theta)))


def deficit(theta: float) -> float:
    return TWO_PI * (1.0 - math.sin(theta))


def sky_fraction(theta: float) -> float:
    return omega(theta) / FOUR_PI


def overlap_fraction(theta: float) -> float:
    """`V(C cap -C) / V(ball)` for the sector of aperture `theta`."""
    if theta <= math.pi / 2.0:
        return 0.0
    # fraction with angle to the axis in [pi - theta, theta]
    return 0.5 * (math.cos(math.pi - theta) - math.cos(theta))


def reflect_plane(P, normal):
    s = sum(p * n for p, n in zip(P, normal))
    return tuple(p - 2.0 * s * n for p, n in zip(P, normal))


def rot_quarter_about_z(P):
    x, y, z = P
    return (-y, x, z)


def angle_to_axis(P, axis=(0.0, 0.0, 1.0)):
    dot = sum(p * a for p, a in zip(P, axis))
    n = math.sqrt(sum(p * p for p in P))
    return math.acos(max(-1.0, min(1.0, dot / n)))


def in_sector(P, theta, R, axis=(0.0, 0.0, 1.0)):
    r = math.sqrt(sum(p * p for p in P))
    return r <= R + 1e-12 and angle_to_axis(P, axis) <= theta + 1e-12


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    def check(name: str, condition: bool) -> bool:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
        return condition

    rules = []
    thetas = [math.radians(d) for d in (30, 45, 60, 90, 120, 150, 180)]

    rules.append(check(
        "Omega = 2 pi (1 - cos theta) = 4 pi sin^2(theta/2)",
        all(abs(omega(t) - omega_alt(t)) < 1e-12 for t in thetas),
    ))
    rules.append(check(
        "theta = 90 deg gives 2 pi; theta = 180 deg gives 4 pi",
        abs(omega(math.pi / 2) - TWO_PI) < 1e-12
        and abs(omega(math.pi) - FOUR_PI) < 1e-12,
    ))

    R = 1.0
    rules.append(check(
        "V = (R^3/3) Omega, and V scales as k^3",
        all(
            abs(volume(k * R, t) - k ** 3 * volume(R, t)) < 1e-12 * max(1.0, volume(R, t))
            for k in (0.5, 1.0, 2.0) for t in thetas
        ),
    ))
    rules.append(check(
        "A = R^2 (Omega + pi sin theta), and A scales as k^2",
        all(
            abs(area(k * R, t) - k ** 2 * area(R, t)) < 1e-12 * max(1.0, area(R, t))
            for k in (0.5, 1.0, 2.0) for t in thetas
        ),
    ))
    rules.append(check(
        "V/A = R Omega / (3 (Omega + pi sin theta))",
        all(
            abs(ratio(R, t) - R * omega(t) / (3.0 * (omega(t) + math.pi * math.sin(t)))) < 1e-12
            for t in thetas
        ),
    ))
    rules.append(check(
        "V/A -> R/3 at theta = 180 deg, and 0.17863 at theta = 60 deg",
        abs(ratio(R, math.pi) - R / 3.0) < 1e-12
        and abs(ratio(R, math.radians(60)) - 0.17863) < 5e-5,
    ))

    rules.append(check(
        "the deficit is delta = 2 pi (1 - sin theta)",
        all(abs(deficit(t) - TWO_PI * (1.0 - math.sin(t))) < 1e-12 for t in thetas),
    ))
    rules.append(check(
        "delta(theta) = Omega(90 - theta)",
        all(abs(deficit(t) - omega(math.pi / 2 - t)) < 1e-12 for t in thetas),
    ))
    rules.append(check(
        "the two angles meet at theta = 45 deg at 2 pi (1 - 1/sqrt 2)",
        abs(deficit(math.pi / 4) - omega(math.pi / 4)) < 1e-12
        and abs(deficit(math.pi / 4) - TWO_PI * (1.0 - 1.0 / math.sqrt(2.0))) < 1e-12,
    ))
    rules.append(check(
        "delta(30 deg) = Omega(60 deg) = pi",
        abs(deficit(math.radians(30)) - math.pi) < 1e-12
        and abs(omega(math.radians(60)) - math.pi) < 1e-12,
    ))

    rules.append(check(
        "the doubling chart: z(2 theta) = 4 z (1 - z), z = sin^2(theta/2)",
        all(
            abs(sky_fraction(2 * t) - 4 * sky_fraction(t) * (1 - sky_fraction(t))) < 1e-12
            for t in (math.radians(d) for d in (5, 10, 20, 30, 40, 44))
        ),
    ))
    rules.append(check(
        "z = Omega/4pi = sin^2(theta/2), between 0 and 1",
        all(
            abs(sky_fraction(t) - math.sin(t / 2) ** 2) < 1e-12
            and 0.0 <= sky_fraction(t) <= 1.0
            for t in thetas
        ),
    ))

    rules.append(check(
        "the overlap is max(0, -cos theta) of the ball",
        all(
            abs(overlap_fraction(t) - max(0.0, -math.cos(t))) < 1e-12
            for t in thetas
        ),
    ))
    rules.append(check(
        "the overlap is 0 up to 90 deg, 1/2 at 120 deg, 1 at 180 deg",
        overlap_fraction(math.pi / 2) == 0.0
        and abs(overlap_fraction(math.radians(120)) - 0.5) < 1e-12
        and abs(overlap_fraction(math.pi) - 1.0) < 1e-12,
    ))

    rules.append(check(
        "inverting 5.06% gives d = 2.2812 r",
        abs((1.0 / math.sin(math.acos(1.0 - 2.0 * 0.0506))) - 2.2812) < 5e-3,
    ))
    rules.append(check(
        "the cap alone recovers (R, theta)",
        all(
            abs(2.0 * math.asin(math.sqrt(sky_fraction(t))) - t) < 1e-12
            and abs(math.sqrt((r ** 2 * omega(t)) / omega(t)) - r) < 1e-12
            for r, t in ((1.0, math.radians(60)), (0.4, math.radians(150)),
                         (2.5, math.radians(30)))
        ),
    ))
    rules.append(check(
        "the vertex solid angle is Omega/4pi = sin^2(theta/2) = 0.25 at 60 deg",
        abs(sky_fraction(math.radians(60)) - 0.25) < 1e-12,
    ))

    # A fold plane containing the axis fixes the cone; one that does not, moves it.
    random.seed(7)
    theta = math.radians(60)
    R = 1.0
    axis_normal = (1.0, 0.0, 0.0)  # plane through the z-axis
    sample = []
    while len(sample) < 400:
        P = tuple(random.uniform(-1, 1) for _ in range(3))
        if in_sector(P, theta, R):
            sample.append(P)

    def angle_ok(P):
        return abs(angle_to_axis(reflect_plane(P, axis_normal)) - angle_to_axis(P)) < 1e-12

    rules.append(check(
        "a fold plane containing the axis fixes the cone exactly",
        all(angle_ok(P) for P in sample),
    ))
    tilted_normal = (1.0 / math.sqrt(2.0), 0.0, 1.0 / math.sqrt(2.0))
    moved = [P for P in sample
             if abs(angle_to_axis(reflect_plane(P, tilted_normal)) - angle_to_axis(P)) > 1e-6]
    rules.append(check(
        "a fold plane not containing the axis moves the cone",
        len(moved) > 100,
    ))
    rules.append(check(
        "the twist about the axis maps the sector to itself",
        all(in_sector(rot_quarter_about_z(P), theta, R) for P in sample),
    ))

    say(f"selftest: {len(rules)} checks")
    return 0 if all(rules) else 1


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError):
        pass

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args(argv)

    if args.selftest:
        return selftest()

    degrees = (30, 45, 60, 90, 120, 150, 180)
    if args.json:
        print(json.dumps({
            "schema": "the-fold/cone-range/v1",
            "apertures": {
                str(d): {
                    "theta": math.radians(d),
                    "omega": omega(math.radians(d)),
                    "volume": volume(1.0, math.radians(d)),
                    "area": area(1.0, math.radians(d)),
                    "ratio": ratio(1.0, math.radians(d)),
                    "deficit": deficit(math.radians(d)),
                    "sky_fraction": sky_fraction(math.radians(d)),
                    "overlap": overlap_fraction(math.radians(d)),
                }
                for d in degrees
            },
        }, indent=2, ensure_ascii=False))
        return 0

    print("the range cone at R = 1")
    print("  theta   Omega     V         A         V/A       delta")
    for d in degrees:
        t = math.radians(d)
        print(f"  {d:>4}   {omega(t):8.4f}  {volume(1.0, t):8.4f}  "
              f"{area(1.0, t):8.4f}  {ratio(1.0, t):8.4f}  {deficit(t):8.4f}")
    print()
    print("  sky fraction z = Omega/4pi = sin^2(theta/2);  z(2 theta) = 4 z (1-z)")
    print("  overlap of a sector and its antipode = max(0, -cos theta)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
