"""Read local, registered RGB sequences. Report image differences without judging intent."""
import argparse
import json
from pathlib import Path
import re
import stat
import warnings


def local(path, directory=False):
    p = Path(path).expanduser()
    if str(p).startswith(("//", "\\\\")):
        raise ValueError("只支持本地路径")
    info = p.lstat()
    check = stat.S_ISDIR if directory else stat.S_ISREG
    if not check(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
        raise ValueError(f"需要普通本地{'目录' if directory else '图片'}，不读取链接 {p}")
    p = p.resolve(strict=True)
    if str(p).startswith(("//", "\\\\")):
        raise ValueError("只支持本地路径")
    return p


def series(folder, example):
    base = local(folder, True)
    m = re.fullmatch(r'([^\\/:*?"<>|\r\n]*?)([0-9]{1,16})(\.(?:png|jpe?g))', example, re.I)
    if not m or len(example) > 255 or ".." in example:
        raise ValueError("--example 只写样例文件名，如 f0000.png")
    prefix, digits, suffix = m.groups()
    def at(frame):
        path = local(base / f"{prefix}{frame:0{len(digits)}d}{suffix}")
        if path.parent != base:
            raise ValueError("输入文件超出帧目录")
        return path
    return at


def trace(folder, span, regions, *, example="f0000.png", other=None,
          other_example=None, plate=None):
    from PIL import Image, ImageChops, ImageStat
    start, end = span
    if start < 0 or end < start or not regions:
        raise ValueError("需要非负、正序的闭区间和至少一个区域")
    if (other and plate) or (other_example and not other):
        raise ValueError("只能选一种对照，--other-example 仅适用于 --other")
    source = series(folder, example)
    compare = series(other, other_example or example) if other else None
    boxes = {}
    for name, *coords in regions:
        x, y, w, h = map(int, coords)
        if not name.strip() or name in boxes or min(x, y) < 0 or min(w, h) < 1:
            raise ValueError("区域名须非空且唯一，位置非负，宽高为正")
        boxes[name] = (x, y, x+w, y+h)
    size = None

    def read(path):
        nonlocal size
        with Image.open(path, formats=("PNG", "JPEG")) as im:
            if im.mode not in ("L", "RGB", "RGBA") or getattr(im, "is_animated", False):
                raise ValueError(f"需已合成的 8 位静帧 {path}")
            if "transparency" in im.info or (im.mode == "RGBA" and im.getextrema()[3] != (255, 255)):
                raise ValueError(f"请先提供相同背景上的不透明合成图 {path}")
            if size is None:
                size = im.size
                for name, (_, _, right, bottom) in boxes.items():
                    if right > size[0] or bottom > size[1]:
                        raise ValueError(f"区域越界 {name}")
            if im.size != size:
                raise ValueError(f"帧尺寸不一致 {path}")
            rgb = im.convert("RGB")
            return {name: rgb.crop(box) for name, box in boxes.items()}

    def delta(a, b):
        if b is None:
            return None
        return sum(ImageStat.Stat(ImageChops.difference(a, b)).mean)/3

    def level(a):
        return ImageStat.Stat(a.convert("L")).mean[0]

    rows = []
    previous, previous_b = {}, {}
    with warnings.catch_warnings():
        warnings.simplefilter("error", Image.DecompressionBombWarning)
        still = read(local(plate)) if plate else None
        for f in range(start, end+1):
            now = read(source(f))
            ref = read(compare(f)) if compare else still
            data = {}
            for name, a in now.items():
                d = dict(level=level(a), step=delta(a, previous.get(name)))
                if ref:
                    b = ref[name]
                    d.update(gap=delta(a, b), ref_level=level(b))
                    if compare:
                        d["ref_step"] = delta(b, previous_b.get(name))
                data[name] = d
            rows.append(dict(frame=f, regions=data))
            previous, previous_b = now, ref
    return dict(size=size, boxes_xyxy=boxes,
                comparison="sequence" if compare else "plate" if plate else None, frames=rows)


def main():
    p = argparse.ArgumentParser(description="只读固定机位逐帧局部差异，需要 Pillow")
    p.add_argument("folder")
    p.add_argument("--span", type=int, nargs=2, required=True, metavar=("FIRST", "LAST"))
    p.add_argument("--region", nargs=5, action="append", dest="regions", required=True,
                   metavar=("NAME", "X", "Y", "WIDTH", "HEIGHT"))
    p.add_argument("--example", default="f0000.png")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--other")
    group.add_argument("--plate")
    p.add_argument("--other-example")
    try:
        from PIL import Image
    except ImportError:
        p.error("当前环境没有 Pillow。可直接查看同帧与邻帧。")
    try:
        report = trace(**vars(p.parse_args()))
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError, Image.DecompressionBombWarning) as err:
        p.error(str(err))
    print(json.dumps(report, ensure_ascii=True, allow_nan=False))


if __name__ == "__main__":
    main()
