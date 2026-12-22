"""Run with python -B tests/check_material.py. A scalar illustration, not a UE render."""
from math import isclose, sin, tau
from pathlib import Path

references = Path(__file__).resolve().parents[1]/"Unreal-VFX-skill"/"skills"/"unreal-vfx"/"references"
assert "M × Lerp(1, N, w)" in (references/"material-motion.md").read_text("utf8")
assert "G(u) × Lerp(1, N(u × scale + offset(t)), w)" in (references/"fx-dissolve.md").read_text("utf8")


def mix(base, detail, weight):
    return base * ((1 - weight) + weight * detail)


def visible(value, threshold):
    return value > threshold


def soft_coverage(value, threshold, width):
    # A fixed-width transition. UE parent conventions vary.
    x = max(0.,min(1.,(value - threshold + width)/(2*width)))
    return x*x*(3-2*x)


if __name__=="__main__":
    print("数值演示只检查指定公式，不代表任何 UE 项目的实际接线、播放或材质输出。")
    for main in (0,0.3,0.8,1,5):
        for n in (0,0.25,0.5,1):
            for w in (0,0.125,0.5,0.75,1):
                assert mix(main,1,w)==main and mix(main,n,0)==main
                assert isclose(mix(main,n,1),main*n)
                assert 0 <= mix(main,n,w) <= main
    print("主图 0.8 乘灰度 0.25。权重为 0、0.5、1 时分别得到",
          [round(mix(.8,.25,w),2) for w in (0,.5,1)])
    # Two consecutive lookups in an animated texture under a rising threshold.
    d0,d1 = (mix(.8,n,.75) for n in (.1,.9))
    assert isclose(d0,.26) and isclose(d1,.74)
    assert not visible(d0,.40) and visible(d1,.50)
    print(f"同一处的阈值从 0.40 升到 0.50，混合灰度却从 {d0:.2f} 升到 {d1:.2f}，出现一次回填。")
    # A translating texture can affect brightness without reopening coverage.
    n_points=129
    frames=121
    for i in range(n_points):
        u=i/(n_points-1)
        g=u*u
        previous=1.
        for j in range(frames):
            t=j/(frames-1)
            n=.5+.5*sin(tau*(3*u+1.7*t))
            threshold=t*1.2-.1
            cover=soft_coverage(g,threshold,.05)
            light=cover*mix(2.,n,.8)
            assert cover<=previous and (cover>0 or light==0)
            assert j or cover==1.
            previous=cover
        assert cover==0
    print(f"改用稳定的保留图与固定软边，让流动细纹只调亮度。{n_points} 个采样点各检查 {frames} 个时刻，覆盖均未回升，完全退出处无残光。")
