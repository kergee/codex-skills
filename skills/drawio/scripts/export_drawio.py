# SPDX-License-Identifier: AGPL-3.0-only
"""Export local .drawio files with verified, editable diagrams by default."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

FORMATS = ("pdf", "svg", "png")


def desktop(override):
    if override:
        return str(override.expanduser().resolve(strict=True))
    if sys.platform == "win32":
        for key, rel in (("LOCALAPPDATA", "Programs/draw.io/draw.io.exe"),
                         ("ProgramFiles", "draw.io/draw.io.exe")):
            if os.getenv(key) and (path := Path(os.environ[key]) / rel).is_file():
                return str(path)
    if sys.platform == "darwin":
        for base in (Path("/Applications"), Path.home() / "Applications"):
            path = base / "draw.io.app/Contents/MacOS/draw.io"
            if path.is_file():
                return str(path)
    path = shutil.which("draw.io.exe" if sys.platform == "win32" else "drawio")
    if not path:
        raise RuntimeError("找不到 draw.io Desktop，请用 --cli 指定可执行文件。")
    return path


def convert(cli, source, dest, *options):
    args = [cli, "-x", "-f", dest.suffix[1:], *options, "-o", str(dest), str(source)]
    proc = subprocess.run(args, stdin=subprocess.DEVNULL, capture_output=True,
                          creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), timeout=120)
    if proc.returncode or not dest.is_file() or not dest.stat().st_size:
        log = (proc.stdout + proc.stderr).decode("utf-8", "replace").strip()
        raise RuntimeError(f"{source.name} → {dest.name} 失败 (exit {proc.returncode}) {log[-300:]}")


def pages(cli, source, dest):
    # Let Desktop decode compressed pages and normalize raw mxGraphModel inputs.
    # Bare models get a new page ID each time. Compare named pages and their
    # complete cell trees, independent of generated IDs and editor viewport data.
    convert(cli, source, dest, "--uncompressed")
    result = []
    for page in ET.parse(dest).findall("diagram"):
        root = page.find("mxGraphModel/root")
        if root is None or root.find(".//mxCell") is None:
            raise ValueError(f"{source.name} 中有无法回读的图表页。")
        result.append((page.get("name"), ET.canonicalize(ET.tostring(root, encoding="unicode"))))
    if not result:
        raise ValueError(f"{source.name} 中没有可回读的源图。")
    return result


def targets(args, source):
    if args.output and (len(args.format) != 1 or args.output.suffix.lower() != "." + args.format[0]):
        raise ValueError("-o 限单一格式使用，文件扩展名须与 -f 一致。")
    folder = args.out_dir or source.parent
    stem = source.stem if args.no_embed else source.name
    result = {}
    for fmt in args.format:
        target = (args.output or folder / f"{stem}.{fmt}").absolute()
        if os.path.lexists(target):
            raise FileExistsError(f"已存在，未覆盖。请另选文件名或目录 {target}")
        result[fmt] = target
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("source", type=Path, help="原生 .drawio 源文件")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("-f", "--format", nargs="+", choices=FORMATS, type=str.lower)
    action.add_argument("--verify", type=Path, nargs="+", help="只回读并核对已有导出文件")
    dest = parser.add_mutually_exclusive_group()
    dest.add_argument("-o", "--output", type=Path, help="指定单个输出文件")
    dest.add_argument("--out-dir", type=Path, help="默认输出到源文件所在目录")
    parser.add_argument("--cli", type=Path, help="draw.io Desktop 程序路径")
    parser.add_argument("--keep-page-size", action="store_true", help="PDF 保留源图纸张和页边空白")
    parser.add_argument("--no-embed", action="store_true", help="仅在明确要求去掉源图时使用")
    args = parser.parse_args()
    source = args.source.resolve(strict=True)
    if source.suffix.lower() != ".drawio" or not source.is_file():
        parser.error("请先准备原生 .drawio 文件。")
    if args.verify and (args.output or args.out_dir or args.keep_page_size or args.no_embed):
        parser.error("--verify 不能和输出选项一起使用。")
    outputs = {} if args.verify else targets(args, source)
    cli = desktop(args.cli)
    with tempfile.TemporaryDirectory(prefix="drawio-export-") as tmp:
        work = Path(tmp)
        # Use one consistent snapshot even if the original is edited during export.
        snapshot = work / source.name
        shutil.copyfile(source, snapshot)
        baseline = pages(cli, snapshot, work / "source.xml")
        files = []
        for fmt in outputs:
            path = work / f"export.{fmt}"
            flags = [] if args.no_embed else ["--embed-diagram"]
            if fmt == "pdf":
                if not args.keep_page_size:
                    flags.append("--crop")
                if len(baseline) > 1:
                    flags.append("--all-pages")
            convert(cli, snapshot, path, "-b", "10", *flags)
            files.append(path)
        if not args.no_embed:
            for i, path in enumerate(args.verify or files):
                if path.suffix.lower()[1:] not in FORMATS:
                    parser.error("只支持回读 PDF、SVG、PNG。")
                if pages(cli, path.resolve(strict=True), work / f"read-{i}.xml") != baseline:
                    raise ValueError(f"{path.name} 回读结果与源图不一致，未交付。")
        # Publish only after the entire batch passes. Exclusive creation also
        # protects files created by someone else during a long export.
        for path, target in zip(files, outputs.values()):
            target.parent.mkdir(parents=True, exist_ok=True)
            with path.open("rb") as src, target.open("xb") as dst:
                shutil.copyfileobj(src, dst)
        for path in args.verify or outputs.values():
            status = "未嵌入源图" if args.no_embed else f"源图回读一致，共 {len(baseline)} 页"
            print(f"{path}  [{status}]")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired, ET.ParseError) as exc:
        sys.exit(f"draw.io: {exc}")
