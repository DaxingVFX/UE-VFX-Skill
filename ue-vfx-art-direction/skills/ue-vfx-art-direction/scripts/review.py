"""Apply the art-direction rubrics to human-reviewed scores. No UE access."""
import argparse
from decimal import Decimal, InvalidOperation

RUBRICS = {
    "slash": (
        ("轮廓与锋利感", 30),
        ("速度与力量传递", 25),
        ("色彩与明暗", 20),
        ("内部纹理与能量", 15),
        ("消散与余韵", 10),
    ),
    "general": (
        ("形态与力量传递", 25),
        ("运动节奏", 25),
        ("色彩与明度", 20),
        ("母材质与参数应用", 15),
        ("Niagara 分层与实现", 10),
        ("性能与工程规范", 5),
    ),
}


def number(value):
    return format(value.normalize(), "f") if value else "0"


def score(rubric, values):
    criteria = RUBRICS[rubric]
    if len(values) != len(criteria):
        raise ValueError(f"{rubric} 需要 {len(criteria)} 项分数。缺少证据的项请用 ? 占位。")
    total = Decimal(0)
    covered = 0
    unknown = []
    lines = []
    for (label, weight), raw in zip(criteria, values):
        if raw == "?":
            unknown.append(label)
            continue
        message = f"{label} 需要 0 至 10 的有限数值，或 ?。"
        try:
            value = Decimal(raw)
        except InvalidOperation as exc:
            raise ValueError(message) from exc
        if not value.is_finite() or not 0 <= value <= 10:
            raise ValueError(message)
        points = value * weight / 10
        covered += weight
        total += points
        lines.append(f"{label}  {number(value)}/10  →  {number(points)}/{weight}")
    if not covered:
        lines.append("暂无可评分证据。")
    elif unknown:
        lines.append(f"已评部分  {number(total)}/{covered}")
    else:
        lines.append(f"总分  {number(total)}/100")
    if unknown:
        lines.append("待核实  " + "、".join(unknown))
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="按评审表顺序输入 0 至 10 分，缺证据的项填 ?。",
        epilog="   ".join(name + "  " + "、".join(k for k, _ in items)
                           for name, items in RUBRICS.items()),
    )
    parser.add_argument("rubric", choices=RUBRICS)
    parser.add_argument("scores", nargs="+")
    args = parser.parse_args()
    try:
        print(score(args.rubric, args.scores))
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
