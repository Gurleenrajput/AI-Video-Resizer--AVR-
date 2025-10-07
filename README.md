# AI Video Resizer (FFmpeg + PySide6)

A focused, cross‑platform desktop app to **shrink or resize videos** using smart presets
or precise controls. Built with **Python + PySide6** and powered by **FFmpeg** with
real-time progress. Choose target **resolution**, **bitrate**, **percentage scale**, or
a **target file size** (uses intelligent bitrate estimation).

## ✨ Features
- Resize by **Resolution** (e.g., 1920x1080 → 1280x720)
- Resize by **Percentage** (e.g., 60% of original)
- Resize by **Bitrate** (video/audio kbps)
- Resize to **Target File Size** (e.g., 50 MB) via 2‑pass encoding
- **Real-time progress** parsed from FFmpeg logs
- **Background worker** so the GUI stays responsive
- Automatic **FFmpeg/FFprobe** detection

## 🛠️ Requirements
- Python 3.9+
- FFmpeg (ffmpeg & ffprobe available on PATH)
- Install Python deps:
  ```bash
  pip install -r requirements.txt
  ```

## 🚀 Quick Start
```bash
python main.py
```

1. Select a video.
2. Pick a mode (Resolution / % Scale / Bitrate / Target Size).
3. Choose output file and **Start**.

## 🧠 Smart Bitrate for Target Size
The app estimates a suitable **video bitrate** from your desired final size and the media
duration (from ffprobe). Audio bitrate defaults to a safe value unless overridden.

## ⚠️ Notes
- H.264 + AAC defaults, MP4 output recommended for compatibility.
- 2‑pass encoding is used for the **Target Size** mode for better size accuracy.

---
## 🛡️ Copyright Notice

**© 2025 Gurleen Rajput. All Rights Reserved.**  
This software, its documentation, and all associated files are the exclusive intellectual property of **Gurleen Rajput (Owner)**.  
Unauthorized copying, modification, redistribution, or usage of this software, in whole or in part, is strictly prohibited without explicit written permission from the owner.  

**Official Website:** https://gurleenrajput.online
