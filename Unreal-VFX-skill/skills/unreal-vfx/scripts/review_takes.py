"""Create a private, self-contained blind review for short, aligned captures."""
import argparse
import base64
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
import random
import warnings

from trace_regions import local, series

def build(dest, takes, span, fps, example="f0000.png"):
    from PIL import Image
    start,end = span
    if not 2 <= len(takes) <= 26:
        raise ValueError("需要 2 到 26 组实拍")
    if start < 0 or end <= start or end > 2**53-1 or not math.isfinite(fps) or fps <= 0:
        raise ValueError("需要至少两帧的正序区间和正帧率")
    if (end-start+1)*len(takes) > 1000:
        raise ValueError("请选择较短的连续片段，总计不超过 1000 张")
    dst = Path(dest)
    if dst.name in ("", ".", "..") or str(dst).startswith(("//", "\\\\")):
        raise ValueError("请指定新建的本地目录")
    out = local(dst.parent,True)/dst.name
    if out.exists() or out.is_symlink():
        raise ValueError("已有文件或目录，请另取名称")
    readers, roots, names = [], set(), set()
    for label,folder in takes:
        name = label.strip()
        root = local(folder,True)
        if not name or name.casefold() in names or root in roots:
            raise ValueError("请用不同标识和独立的版本目录")
        readers.append((name,series(root,example)))
        roots.add(root)
        names.add(name.casefold())
    random.SystemRandom().shuffle(readers)
    size,total,frames,key = None,0,{},{}
    with warnings.catch_warnings():
        warnings.simplefilter("error",Image.DecompressionBombWarning)
        for i,(name,read) in enumerate(readers):
            code = chr(65+i)
            mapping = key[code] = dict(label=name,sha256=[])
            images = frames[code] = []
            for n in range(start,end+1):
                path = read(n)
                if path.stat().st_size > 48*1024**2:
                    raise ValueError("单帧过大，改用较小的显示副本")
                raw = path.read_bytes()
                with Image.open(BytesIO(raw),formats=("PNG","JPEG")) as im:
                    if im.mode not in ("RGB","RGBA","L") or getattr(im,"is_animated",False):
                        raise ValueError("请提供已合成的普通静帧")
                    if "transparency" in im.info or (im.mode=="RGBA" and im.getextrema()[3]!=(255,255)):
                        raise ValueError("存在透明像素，请先同底合成")
                    if im.getexif().get(274,1)!=1:
                        raise ValueError("先统一旋转方向，导出正向显示的静帧")
                    if size is None:
                        size = im.size
                        if size[0]*size[1]*(end-start+1)*len(readers)>125_000_000:
                            raise ValueError("像素总数过高，请缩短盲看片段")
                    if im.size!=size:
                        raise ValueError("帧尺寸不一致")
                    clean = im.convert("RGB")
                    clean.info.clear()
                    buf = BytesIO()
                    clean.save(buf,format="PNG",compress_level=2)
                    total += buf.tell()
                    if total>96*1024**2:
                        raise ValueError("请选择较短片段，图像总量限 96 MiB")
                    images.append(base64.b64encode(buf.getvalue()).decode("ascii"))
                    mapping["sha256"].append(sha256(raw).hexdigest())
    info = dict(first=start,last=end,fps=fps,size=list(size))
    template = Path(__file__).with_name("review_takes.html").read_text("utf8")
    page = template.replace("__TAKES_DATA__",json.dumps(dict(info,frames=frames),separators=(",",":")))
    out.mkdir()
    (out/"key.json").write_text(json.dumps(dict(info,key=key),ensure_ascii=False,indent=2),encoding="utf8")
    (out/"review.html").write_text(page,encoding="utf8")
    return out

def main():
    parser=argparse.ArgumentParser(description="把同步连续帧制成独立的本地匿名对照，需 Pillow")
    parser.add_argument("dest")
    parser.add_argument("--take",action="append",nargs=2,metavar=("LABEL","FOLDER"),required=True)
    parser.add_argument("--span",nargs=2,required=True,type=int)
    parser.add_argument("--fps",type=float,required=True)
    parser.add_argument("--example",default="f0000.png")
    args=parser.parse_args()
    try:
        path=build(args.dest,args.take,args.span,args.fps,args.example)
    except ImportError:
        parser.error("未找到 Pillow。可直接按原流程逐版盲看。")
    except (OSError,ValueError,Warning,OverflowError) as exc:
        parser.error(str(exc))
    print("本地盲看",path/"review.html")
    print("先留首读，再看同目录的 key.json")
if __name__=="__main__":
    main()
