"""Summarize particle samples. Export rot in degrees, omega in degrees/second.
The exporter must ensure stable IDs without reuse for the full capture.
No UE connection and no art score."""
import argparse
from collections import Counter, defaultdict
import json
from math import isfinite
from pathlib import Path


SCALARS = ('times', 'lifetime', 'rot', 'omega', 'base_alpha', 'opacity', 'prog')
VECTORS = {'points': 'xyz', 'velocity': 'xyz', 'sizes': 'wh', 'rgb': 'rgb', 'base_rgb': 'rgb'}
LABELS = ('ids', 'variant', 'cell')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def numeric(x):
    return type(x) in (int, float) and isfinite(x)


def columns(sample, tiles):
    require(isinstance(sample, dict) and isinstance(sample.get('times'), list), '需要 times 数组')
    n = len(sample['times'])
    data = {}
    for k in (*SCALARS, *VECTORS, *LABELS):
        xs = sample.get(k)
        if xs is None or (xs == [] and n and k != 'times'):
            continue
        require(isinstance(xs, list) and len(xs) == n, f'{k} 与 times 数量不符')
        if k in LABELS:
            require(all(type(x) in (str, int) and x != '' for x in xs), f'{k} 仅接受整数或非空字符串')
            if k == 'ids':
                require(len(set(xs)) == n, '帧内 ID 有重复')
        elif k in VECTORS:
            axes = VECTORS[k]
            require(all(isinstance(v, list) and len(v) == len(axes)
                        and all(map(numeric, v)) for v in xs), f'{k} 向量无效')
            for axis, col in zip(axes, zip(*xs)):
                data[k + '.' + axis] = list(col)
            if k == 'sizes' and n and all(h != 0 for w, h in xs):
                data['aspect'] = [w / h for w, h in xs]
            continue
        else:
            require(all(map(numeric, xs)), f'{k} 需要有限数值')
        data[k] = [x % 360 for x in xs] if k == 'rot' else xs
    if 'lifetime' in data:
        require(all(t > 0 for t in data['lifetime']), 'lifetime 必须为正')
        data['age_fraction'] = [t / l for t, l in zip(data['times'], data['lifetime'])]
    if tiles is not None:
        require(type(tiles) is int and tiles > 0 and ('prog' in data or not n), '估算格号需要正整数格数和 prog')
        phases = data.get('prog', [])
        require(all(0 <= t <= 1 for t in phases), '只对 [0,1] 的 prog 估算格号')
        data['cell_est'] = [min(int(t * tiles), tiles - 1) for t in phases]
    return data


def stats(xs, angle=False):
    freq = Counter(xs)
    out = {'range': [min(xs), max(xs)], 'distinct': len(freq), 'most': max(freq.values())}
    if angle:
        angles = sorted(freq)
        gaps = [b - a for a, b in zip(angles, angles[1:] + [angles[0] + 360])]
        out['arc_deg'] = 360 - max(gaps)
    return out


def repeated_group(data, k):
    groups = defaultdict(list)
    for i, t in enumerate(data[k]):
        groups[t].append(i)
    # One representative for each population, to avoid flooding the report.
    indices = max(groups.values(), key=len)
    if len(indices) < 2:
        return None
    out = {'at': data[k][indices[0]], 'n': len(indices), 'distinct': {}, 'ranges': {}}
    for name, col in data.items():
        if name in ('ids', k):
            continue
        values = [col[i] for i in indices]
        out['distinct'][name] = len(set(values))
        if name not in (*LABELS, 'cell_est'):
            out['ranges'][name] = [min(values), max(values)]
        if name == 'rot':
            out['rot_arc_deg'] = stats(values, angle=True)['arc_deg']
    return out


def follow(prev, cur):
    if 'ids' not in prev or 'ids' not in cur:
        return None
    old = {key: i for i, key in enumerate(prev['ids'])}
    paired = [(old[key], i) for i, key in enumerate(cur['ids']) if key in old]
    out = {'shared': len(paired), 'left': len(old) - len(paired), 'new': len(cur['ids']) - len(paired)}
    out['same_age_skipped'] = 0
    slopes, deltas = [], []
    for a, b in paired:
        dt = cur['times'][b] - prev['times'][a]
        require(dt >= 0, '相同 ID 年龄倒退，检查重置、循环或 ID 复用')
        if not dt:
            out['same_age_skipped'] += 1
        elif 'rot' in prev and 'rot' in cur:
            delta = (cur['rot'][b] - prev['rot'][a] + 180) % 360 - 180
            slopes.append(delta / dt)
            deltas.append(abs(delta))
    if slopes:
        out['short_arc_deg_s'] = dict(n=len(slopes), **stats(slopes))
        out['abs_delta_deg'] = [min(deltas), max(deltas)]
    return out


def analyze(cache, emitter, frames=None, mode='fixed', tiles=None):
    stream = cache[mode]
    keys = sorted(set(map(int, stream if frames is None else frames)))
    require(keys, '采样为空')
    result = {}
    prev = {}
    for f in keys:
        try:
            data = columns(stream[str(f)][emitter], tiles)
            n = len(data['times'])
            row = result[str(f)] = {'n': n}
            row['from_previous_sample'] = follow(prev, data)
            prev = data
            if not n:
                continue
            row['observed'] = {k: stats(xs, k == 'rot') for k, xs in data.items()
                               if k not in (*LABELS, 'cell_est')}
            for k in ('variant', 'cell', 'cell_est'):
                if k in data:
                    freq = Counter(data[k])
                    row[k] = {'distinct': len(freq), 'most': max(freq.values())}
            for k in ('times', 'age_fraction'):
                if k in data:
                    row['largest_equal_' + k] = repeated_group(data, k)
            if n > 1:
                row['shared_by_all'] = [k for k, xs in data.items() if k != 'ids' and len(set(xs)) == 1]
        except (KeyError, TypeError, ValueError, OverflowError) as e:
            raise ValueError(f'{mode}/{f}/{emitter} 数据错误 {e}') from e
    return {'mode': mode, 'emitter': emitter, 'assumed_tiles': tiles, 'samples': result}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('cache', type=Path)
    p.add_argument('emitter')
    p.add_argument('--frames', nargs='+', type=int, help='local frame numbers; default all')
    p.add_argument('--mode', default='fixed')
    p.add_argument('--tiles', type=int, help='hypothetical cell=floor(prog*N), clamped, no interpolation')
    args = p.parse_args()
    try:
        cache = json.loads(args.cache.read_text(encoding='utf-8-sig'))
        result = analyze(cache, args.emitter, args.frames, args.mode, args.tiles)
        print(json.dumps(result, ensure_ascii=True, indent=2, allow_nan=False))
    except (OSError, KeyError, TypeError, ValueError, OverflowError) as error:
        p.error(str(error))


if __name__ == '__main__':
    main()
