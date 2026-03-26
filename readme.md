# 📦 extract_packed_music

Extract music assets (e.g., `MID_`, `MDS_`) from legacy game resource files, with support for batch scanning and basic format detection.

Designed for resource formats similar to **Demonstar-style archives**.

---

## ✨ Features

* 🔍 Automatically scan resource files (`.glb`, `.ifr`, `.dat`, `.pak`) in a directory
* 🎵 Extract music entries with specific prefixes (default: `MID_`, `MDS_`)
* 📁 Organize output files by source file
* 🧠 Basic file type detection (`mid`, `rmi`, `wav`, etc.)
* 🔄 Optional conversion from `.rmi` to `.mid`

---

## 🚀 Usage

### 1. Scan current directory and extract music

```bash
python extract_packed_music.py --root . --out extracted_music_batch --convert-rmi
```

---

### 2. Process specific files only

```bash
python extract_packed_music.py --input Game.glb Game3.glb --out out_music
```

---

### 3. Extract only specific prefixes

```bash
python extract_packed_music.py --input Game3.glb --prefix MID_
```

---

## ⚙️ Arguments

| Argument        | Description                                              |
| --------------- | -------------------------------------------------------- |
| `--input`       | Input files (multiple supported)                         |
| `--root`        | Root directory for scanning (default: current directory) |
| `--out`         | Output directory (default: `extracted_music_batch`)      |
| `--ext`         | File extensions to scan                                  |
| `--prefix`      | Entry name prefixes to filter (default: `MID_ MDS_`)     |
| `--convert-rmi` | Convert `.rmi` files to `.mid`                           |

---

## 📂 Output Structure

```text
extracted_music_batch/
├── Game/
│   ├── MID_xxx_XXXXXXXX_size.mid
│   ├── MDS_xxx_XXXXXXXX_size.rmi
│   └── ...
├── Game3/
│   └── ...
```

---

## 🧩 Supported Format Detection

* MIDI (`.mid`)
* RIFF MIDI (`.rmi`)
* WAV (`.wav`)
* Other binary files (`.bin`)

---

## ⚠️ Notes

* This tool relies on a specific archive structure and may not work for all games
* Extraction is based on heuristic detection and may produce false positives
* Scanning large files may take time

---

## 📜 License

This project is licensed under the MIT License.

Copyright (c) 2026 tiger