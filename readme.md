下面是根据你这个脚本整理的一份**简洁 README 文档**，可以直接用在项目里👇

---

# 📦 extract_packed_music

从老游戏资源包中提取音乐资源（如 `MID_`、`MDS_`），支持批量扫描和简单格式识别。

适用于类似 **Demonstar** 风格的资源文件结构。

---

## ✨ 功能特性

* 🔍 自动扫描目录中的资源包文件（`.glb`, `.ifr`, `.dat`, `.pak`）
* 🎵 提取指定前缀的音乐资源（默认：`MID_`, `MDS_`）
* 📁 自动按文件分类输出
* 🧠 简单格式识别（`mid` / `rmi` / `wav` 等）
* 🔄 支持将 `.rmi` 转换为 `.mid`

---

## 🚀 使用方法

### 1. 扫描当前目录并提取音乐

```bash
python extract_packed_music.py --root . --out extracted_music_batch --convert-rmi
```

---

### 2. 只处理指定文件

```bash
python extract_packed_music.py --input Game.glb Game3.glb --out out_music
```

---

### 3. 仅提取指定前缀

```bash
python extract_packed_music.py --input Game3.glb --prefix MID_
```

---

## ⚙️ 参数说明

| 参数              | 说明                               |
| --------------- | -------------------------------- |
| `--input`       | 指定输入文件（可多个）                      |
| `--root`        | 扫描目录（默认当前目录）                     |
| `--out`         | 输出目录（默认 `extracted_music_batch`） |
| `--ext`         | 扫描的文件扩展名                         |
| `--prefix`      | 过滤条目前缀（默认 `MID_ MDS_`）           |
| `--convert-rmi` | 是否将 `.rmi` 转为 `.mid`             |

---

## 📂 输出结构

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

## 🧩 支持的格式识别

* MIDI (`.mid`)
* RIFF MIDI (`.rmi`)
* WAV (`.wav`)
* 其他二进制（`.bin`）

---

## ⚠️ 注意事项

* 该工具基于特定资源结构，可能不适用于所有游戏
* 提取结果依赖启发式判断，可能存在误判
* 大文件扫描可能耗时较长

---

## 📜 许可证

This project is licensed under the MIT License.

Copyright (c) 2026 tiger