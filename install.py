"""Preview or copy selected skills into a user directory. Python >= 3.10."""
import argparse
import os
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent
HOME = Path.home()
DEFAULT = HOME / ".codex" / "skills"
OTHER = HOME / ".agents" / "skills"


def main():
    parser = argparse.ArgumentParser(description="安装中文技能。默认预览，添加 --apply 才会写入。")
    parser.add_argument("skills", nargs="*", help="技能名，可同时选择多项。省略时选择全部")
    parser.add_argument("--dest", type=Path, default=DEFAULT, help="技能目录，默认 ~/.codex/skills")
    parser.add_argument("--apply", action="store_true", help="复制不存在的技能，跳过同名项")
    args = parser.parse_args()
    root = (ROOT / "skills").resolve()
    available = {f.parent.name: f.parent for f in root.glob("*/SKILL.md")}
    if not available:
        parser.error("未找到技能目录，请完整解压下载包。")
    names = list(dict.fromkeys(args.skills)) or sorted(available)
    if missing := set(names) - available.keys():
        parser.error("未找到 " + ", ".join(sorted(missing)))
    dest = args.dest.expanduser().resolve()
    if dest.is_relative_to(root):
        parser.error("请使用包外的技能目录。")
    locations = {dest}
    if dest in (DEFAULT.resolve(), OTHER.resolve()):
        locations.update((DEFAULT, OTHER))
    print("写入" if args.apply else "预览", dest)
    for name in names:
        src = available[name]
        if src.is_symlink() or any(f.is_symlink() for f in src.rglob("*")):
            parser.error(f"跳过含符号链接的目录 {name}。请核查文件来源。")
        if hit := next((p / name for p in locations if os.path.lexists(p / name)), None):
            print("保留已有", hit)
            continue
        if args.apply:
            # copytree refuses a destination created between the check and copy.
            shutil.copytree(src, dest / name)
        print("已安装" if args.apply else "可安装", name)


if __name__ == "__main__":
    main()
