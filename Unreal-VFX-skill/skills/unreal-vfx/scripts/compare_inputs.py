"""Read four aligned local takes and report each control's marginal image differences."""
import argparse
import json
from trace_regions import local, trace

def compare(base,only_a,only_b,both,span,regions,example="f0000.png"):
    paths=[local(p,True) for p in (base,only_a,only_b,both)]
    if len(set(paths))!=4:
        raise ValueError("请分别保留四组采集的独立目录")
    pairs={"A_alone":(1,0),"A_with_B":(3,2),"B_alone":(2,0),"B_with_A":(3,1)}
    result={}
    for key,(take,ref) in pairs.items():
        data=trace(paths[take],span,regions,example=example,other=paths[ref])
        if not result:
            boxes=data["boxes_xyxy"]
            result=dict(size=data["size"],boxes_xyxy=boxes,
                        frames=[dict(frame=f["frame"],regions={k:{} for k in boxes}) for f in data["frames"]])
        for out,actual in zip(result["frames"],data["frames"]):
            for region,value in actual["regions"].items():
                out["regions"][region][key]=value["gap"]
    result["peak_frames"]={region:{
        key:max(result["frames"],key=lambda row:row["regions"][region][key])["frame"]
        for key in pairs} for region in result["boxes_xyxy"]}
    return result

def main():
    p=argparse.ArgumentParser(description="同一条件四组画面，比较两项输入单独与合用时的输出差异。需要 Pillow。")
    for arg in ("base","only_a","only_b","both"):p.add_argument(arg)
    p.add_argument("--span",type=int,nargs=2,required=True,metavar=("FIRST","LAST"))
    p.add_argument("--region",nargs=5,action="append",dest="regions",required=True,
                   metavar=("NAME","X","Y","WIDTH","HEIGHT"))
    p.add_argument("--example",default="f0000.png")
    args=p.parse_args()
    try:
        from PIL import Image
    except ImportError:
        p.error("缺少 Pillow。请直接对齐并查看四组实拍画面。")
    try:
        report=compare(**vars(args))
    except (OSError,ValueError,SyntaxError,Image.DecompressionBombError,Image.DecompressionBombWarning) as exc:
        p.error(str(exc))
    print(json.dumps(report,ensure_ascii=True,allow_nan=False))

if __name__=="__main__":
    main()
