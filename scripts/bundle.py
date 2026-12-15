"""Build the stand-alone instructions from the directory edition."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "portable/frontend-code-review.md"


def render():
    entry = (ROOT / "SKILL.md").read_text(encoding="utf-8").split("---\n", 2)[2]
    start = entry.index("按变更和调用链读取")
    groups = re.findall(r"\[([^\]]+)\]\((rules/[\w-]+\.md)\)", entry)
    table = entry[entry.index("| 变更信号"):entry.index("## 可选的差异定位")]
    for title, path in groups:
        table = table.replace(f"[{title}]({path})", title)
    table = table.replace("[阿里 F2E 条款索引](references/f2e.md)", "文末的阿里 F2E 条款索引")
    sections = [entry[:start] + "按下表选读文末内嵌规则。请将所附补丁或代码作为审查对象。\n\n" + table.strip()]
    for _, path in groups:
        sections.append((ROOT / path).read_text(encoding="utf-8").strip())
    index = (ROOT / "references/f2e.md").read_text(encoding="utf-8")
    # Keep one fixed source link per language in the compact edition.
    sources = dict(re.findall(r"\[([A-Z]+) [^]]+\]\((https://[^#)]+)#L[0-9]+\)", index))
    for tag, url in sources.items():
        index = index.replace(f"## {tag} ·", f"## [{tag}]({url}) ·")
    index = re.sub(r"\[([A-Z]+ [^]]+)\]\(https://[^#)]+#L([0-9]+)\)", r"\1 · L\2", index)
    index = index.replace("链接固定到来源版本行号", "组首链接指向来源版本，L 表示原文行号")
    sections.append(index.strip())
    return "\n\n".join(sections).strip() + "\n"


if __name__ == "__main__":
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(render(), encoding="utf-8")
