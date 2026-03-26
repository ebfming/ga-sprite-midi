#!/usr/bin/env python3
"""
Extract packed music assets from legacy game resource files.

Designed for Demonstar-like archives where table entries look like:
- name[16 bytes, ASCII, zero padded]
- unknown_u32
- offset_u32 (little endian)
- size_u32 (little endian)

Example:
    python extract_packed_music.py --root . --out extracted_music_batch --convert-rmi
    python extract_packed_music.py --input Game.glb Game3.glb --prefix MID_ MDS_
"""

from __future__ import annotations

import argparse
import re
import struct
from pathlib import Path
from typing import List, Sequence, Tuple

ENTRY_SIZE = 28
NAME_SIZE = 16

NAME_RE = re.compile(r"^[A-Z0-9_:\-]{3,16}$")


def parse_args() -> argparse.Namespace:
    examples = (
        "示例:\n"
        "  1) 扫描当前目录常见资源包并提取音乐\n"
        "     python extract_packed_music.py --root . --out extracted_music_batch --convert-rmi\n"
        "\n"
        "  2) 只处理指定文件\n"
        "     python extract_packed_music.py --input Game.glb Game3.glb --out out_music\n"
        "\n"
        "  3) 自定义前缀(例如只提取 MID_)\n"
        "     python extract_packed_music.py --input Game3.glb --prefix MID_\n"
    )

    p = argparse.ArgumentParser(
        prog="extract_packed_music.py",
        description="从老游戏资源包中提取音乐条目(MID_/MDS_等)。",
        epilog=examples,
        formatter_class=argparse.RawTextHelpFormatter,
    )
    p.add_argument(
        "--input",
        nargs="*",
        default=[],
        metavar="FILE",
        help="指定输入文件列表；若不传则按 --root + --ext 自动扫描。",
    )
    p.add_argument("--root", default=".", help="自动扫描模式下的根目录。默认: 当前目录")
    p.add_argument("--out", default="extracted_music_batch", help="输出目录。默认: extracted_music_batch")
    p.add_argument(
        "--ext",
        nargs="*",
        default=[".glb", ".ifr", ".dat", ".pak"],
        metavar="EXT",
        help="自动扫描时匹配的扩展名。默认: .glb .ifr .dat .pak",
    )
    p.add_argument(
        "--prefix",
        nargs="*",
        default=["MID_", "MDS_"],
        metavar="PREFIX",
        help="仅提取这些前缀的条目名。默认: MID_ MDS_",
    )
    p.add_argument(
        "--convert-rmi",
        action="store_true",
        help="若提取到 RIFF/MIDS(.rmi)，尝试进一步拆出内嵌 .mid。",
    )
    return p.parse_args()


def detect_ext(blob: bytes) -> str:
    if blob.startswith(b"MThd"):
        return "mid"
    if blob.startswith(b"RIFF") and len(blob) >= 12:
        form = blob[8:12]
        if form == b"MIDS":
            return "rmi"
        if form == b"WAVE":
            return "wav"
        return "riff"
    return "bin"


def decode_name(raw16: bytes) -> str:
    name = raw16.split(b"\x00", 1)[0]
    try:
        s = name.decode("ascii")
    except UnicodeDecodeError:
        return ""
    return s


def candidate_entries(data: bytes, prefixes: Sequence[str]) -> List[Tuple[int, str, int, int, int]]:
    out: List[Tuple[int, str, int, int, int]] = []
    max_len = len(data)

    for pos in range(0, max_len - ENTRY_SIZE + 1, 4):
        raw_name = data[pos : pos + NAME_SIZE]
        name = decode_name(raw_name)
        if not name:
            continue
        if not NAME_RE.match(name):
            continue
        if prefixes and not any(name.startswith(pref) for pref in prefixes):
            continue

        unknown = struct.unpack_from("<I", data, pos + 16)[0]
        off = struct.unpack_from("<I", data, pos + 20)[0]
        size = struct.unpack_from("<I", data, pos + 24)[0]

        if size <= 0 or off < 0:
            continue
        if off + size > max_len:
            continue

        blob = data[off : off + min(size, 16)]
        # Reduce false positives: extracted payload should look somewhat binary-format-like.
        if not (
            blob.startswith(b"MThd")
            or blob.startswith(b"RIFF")
            or blob.startswith(b"GLB")
            or blob.startswith(b"\x89PNG")
            or blob.startswith(b"BM")
            or blob.startswith(b"OggS")
            or blob.startswith(b"ID3")
            or blob.startswith(b"PK\x03\x04")
            or blob[:4].isalpha()
        ):
            # still allow tiny entries because some tables include metadata blobs.
            if size > 1024:
                continue

        out.append((pos, name, unknown, off, size))

    # Deduplicate by (name, off, size), prefer earliest table position.
    seen = set()
    unique: List[Tuple[int, str, int, int, int]] = []
    for rec in sorted(out, key=lambda x: x[0]):
        key = (rec[1], rec[3], rec[4])
        if key in seen:
            continue
        seen.add(key)
        unique.append(rec)
    return unique


def extract_midi_from_rmi(rmi_bytes: bytes) -> bytes | None:
    if not (rmi_bytes.startswith(b"RIFF") and len(rmi_bytes) >= 12 and rmi_bytes[8:12] == b"MIDS"):
        return None

    pos = 12
    total = len(rmi_bytes)
    while pos + 8 <= total:
        cid = rmi_bytes[pos : pos + 4]
        size = int.from_bytes(rmi_bytes[pos + 4 : pos + 8], "little", signed=False)
        data_start = pos + 8
        data_end = data_start + size
        if data_end > total:
            return None

        if cid == b"data":
            chunk = rmi_bytes[data_start:data_end]
            i = chunk.find(b"MThd")
            if i != -1:
                return chunk[i:]

        pos = data_end + (size % 2)
    return None


def scan_files(args: argparse.Namespace) -> List[Path]:
    if args.input:
        files = [Path(x).resolve() for x in args.input]
        return [f for f in files if f.is_file()]

    root = Path(args.root).resolve()
    wanted = {e.lower() if e.startswith(".") else f".{e.lower()}" for e in args.ext}
    files = [p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in wanted]
    return sorted(files)


def safe_name(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9_\-.]+", "_", s)


def main() -> int:
    args = parse_args()
    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    files = scan_files(args)
    if not files:
        print("No input files found.")
        return 1

    total_chunks = 0
    total_mid_from_rmi = 0

    for fp in files:
        try:
            data = fp.read_bytes()
        except OSError as e:
            print(f"[skip] {fp}: {e}")
            continue

        entries = candidate_entries(data, args.prefix)
        if not entries:
            continue

        file_out_dir = out_dir / fp.stem
        file_out_dir.mkdir(parents=True, exist_ok=True)

        print(f"\n[{fp.name}] entries={len(entries)}")

        for _, name, unknown, off, size in entries:
            blob = data[off : off + size]
            ext = detect_ext(blob)
            out_name = f"{safe_name(name)}_{off:08X}_{size}.{ext}"
            out_path = file_out_dir / out_name
            out_path.write_bytes(blob)
            total_chunks += 1
            print(f"  + {out_path.name}  (unk={unknown})")

            if args.convert_rmi and ext == "rmi":
                midi = extract_midi_from_rmi(blob)
                if midi is not None:
                    mid_path = out_path.with_suffix(".mid")
                    mid_path.write_bytes(midi)
                    total_mid_from_rmi += 1
                    print(f"    -> {mid_path.name}")

    print("\nDone.")
    print(f"Extracted chunks: {total_chunks}")
    if args.convert_rmi:
        print(f"Converted RMI->MID: {total_mid_from_rmi}")
    print(f"Output: {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
