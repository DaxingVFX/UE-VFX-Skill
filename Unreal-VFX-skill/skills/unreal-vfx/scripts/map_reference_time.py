"""Map a local inspect_shot JSON report to SQ ticks and output frames. Read only."""
import argparse
from collections import Counter
from fractions import Fraction
import json
import math
from pathlib import Path
import re
import sys


def rate(value):
    if not re.fullmatch(r"[0-9]+(?:/[0-9]+)?", str(value)):
        raise ValueError("速率须为正整数或正整数之比，如 30000/1001")
    parts = [int(x) for x in str(value).split("/")]
    if min(parts) <= 0:
        raise ValueError("速率的分子与分母必须为正")
    return Fraction(*parts)


def nearest(value):
    # At exactly half a step, prefer the later instant, also before tick zero.
    return math.floor(value + Fraction(1, 2))


def ms(seconds):
    return round(float(seconds * 1000), 6)


def map_reference(report, tick_rate, fps, anchor=(0, 0)):
    if not isinstance(report, dict):
        raise ValueError("需要原片报告 JSON 对象")
    base, pts = report.get("time_base"), report.get("pts")
    if not (isinstance(base, list) and len(base) == 2 and all(type(v) is int and v > 0 for v in base)):
        raise ValueError("time_base 须为两个正整数")
    if not (isinstance(pts, list) and pts and all(type(v) is int for v in pts)):
        raise ValueError("pts 须为非空整数列表")
    if any(a >= b for a, b in zip(pts, pts[1:])):
        raise ValueError("原片 PTS 重复或倒退，请复核解码，不自动排序或去帧")
    if not (isinstance(anchor, (tuple, list)) and len(anchor) == 2
            and all(type(v) is int for v in anchor) and 0 <= anchor[0] < len(pts)):
        raise ValueError("对齐点需要有效的零基原片帧号和整数 SQ tick")
    unit, ticks, output = Fraction(*base), rate(tick_rate), rate(fps)
    source, target = anchor
    rows = []
    for i, stamp in enumerate(pts):
        delta = (stamp - pts[source]) * unit
        time = target / ticks + delta
        tick, frame = nearest(time * ticks), nearest(time * output)
        warnings = []
        duration = None
        if i + 1 < len(pts):
            duration = (pts[i + 1] - stamp) * unit
            if duration * output < 1:
                warnings.append("short_interval")
            # Output frame starts in the half-open source interval [t, t_next).
            if math.ceil(time * output) == math.ceil((time + duration) * output):
                warnings.append("no_output_sample")
        if nearest(tick * output / ticks) != frame:
            warnings.append("tick_changes_frame")
        rows.append(dict(source_frame=i, pts=stamp, source_ms=ms(stamp * unit), delta_ms=ms(delta),
                         duration_ms=None if duration is None else ms(duration),
                         sq_tick=tick, tick_error_ms=ms(tick / ticks - time),
                         output_frame=frame, error_ms=ms(frame / output - time), warnings=warnings))
    for key, flag in (("sq_tick", "shared_tick"), ("output_frame", "shared_frame")):
        counts = Counter(row[key] for row in rows)
        for row in rows:
            if counts[row[key]] > 1:
                row["warnings"].append(flag)
    return dict(time_base=base, tick_rate=[ticks.numerator, ticks.denominator],
                fps=[output.numerator, output.denominator], anchor=dict(source_frame=source, sq_tick=target),
                warning_counts=dict(Counter(w for row in rows for w in row["warnings"])), rows=rows)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("report", type=Path, help="local inspect_shot.py JSON")
    cli.add_argument("--tick-rate", required=True, help="SQ ticks per second")
    cli.add_argument("--fps", required=True, help="output rate, e.g. 30000/1001")
    cli.add_argument("--anchor", nargs=2, type=int, default=(0, 0), metavar=("SOURCE_FRAME", "SQ_TICK"))
    args = cli.parse_args()
    try:
        if not args.report.is_file():
            raise ValueError("请指定已有原片报告文件")
        result = map_reference(json.loads(args.report.read_bytes()), args.tick_rate, args.fps, args.anchor)
        print(json.dumps(result, separators=(",", ":"), allow_nan=False))
    except (OSError, ValueError, OverflowError) as exc:
        print("STOP " + str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
