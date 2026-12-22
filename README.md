<div align="center">
 <img src="https://i.pinimg.com/originals/da/fd/8f/dafd8f2f12e57d5af744cb83cc249317.png" alt="VideoEncoder Engine Banner" width="100%" style="border-radius: 12px; box-shadow: 0 10px 30px rgba(0,0,0,0.3);">

  # ⚡ VideoEncoder Pro
  ### Next-Gen Unified Media Processing, Merge & Transcoding Engine
  <p align="center">
    <b>A high-throughput, asynchronous video encoding, merging, and stream-editing suite for Telegram.</b><br>
    <i>Powered by <b>cbgram + cbcrypto (Rust MTProto core)</b> with automatic 1920×1080 FHD Covers, Merge Studio, and lossless track removal.</i>
  </p>

  <p align="center">
    <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"></a>
    <a href="https://cbgram.pages.dev/"><img src="https://img.shields.io/badge/cbgram-3.1.9%20%2B%20cbcrypto%200.6.1-FF6B00?style=for-the-badge&logo=rust&logoColor=white" alt="cbgram"></a>
    <a href="https://ffmpeg.org/"><img src="https://img.shields.io/badge/FFmpeg-Single--Pass-007808?style=for-the-badge&logo=ffmpeg&logoColor=white" alt="FFmpeg"></a>
    <a href="https://www.mongodb.com/"><img src="https://img.shields.io/badge/MongoDB-Motor%20Async-47A248?style=for-the-badge&logo=mongodb&logoColor=white" alt="MongoDB"></a>
    <a href="https://www.docker.com/"><img src="https://img.shields.io/badge/Docker-Orchestrated-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker"></a>
  </p>

  <p align="center">
    <a href="https://t.me/Unrated_Coder"><img src="https://img.shields.io/badge/Official_Channel-@Unrated__Coder-0088cc?style=flat-square&logo=telegram" alt="Channel"></a>
    <a href="https://t.me/Og_Luffytaro"><img src="https://img.shields.io/badge/Lead_Architect-@Og__Luffytaro-1d9bf0?style=flat-square&logo=telegram" alt="Developer"></a>
    <a href="https://github.com/Unrated-Coder/Encoding-Bot"><img src="https://img.shields.io/badge/Source-Encoding--Bot-181717?style=flat-square&logo=github" alt="Repository"></a>
  </p>

</div>

---

## 📊 Pipeline Architecture

All encoding, merging, and lossless track-editing jobs run through a resilient, per-task isolated async pipeline:

```mermaid
flowchart LR
    subgraph Ingest ["📥 INGESTION"]
        A["Telegram Media / URL / Torrent"] --> B["cbgram + cbcrypto Rust DL"]
    end

    subgraph CoreEngine ["⚡ PROCESSING ENGINE"]
        B --> C["Per-Task Isolated Dir"]
        C --> D["Encode (Single-Pass FFmpeg)"]
        C --> E["Merge Studio (/merge, /add)"]
        C --> F["Lossless Track Editor (/streams)"]
    end

    subgraph Output ["🚀 DELIVERY"]
        D & E & F --> G["Auto 1920×1080 FHD Cover"]
        G --> H[("MongoDB Motor State")]
        G --> I["cbgram + cbcrypto Fast UL"]
    end
```

---

## ⚡ Performance Paradigm

| Operational Parameter | Standard Transcode Bots | ⚡ VideoEncoder Pro |
| :--- | :--- | :--- |
| **MTProto Engine** | Pyrogram / Hydrogram + TgCrypto | **cbgram==3.1.9 + cbcrypto==0.6.1 (Rust Core)** |
| **Transfer Throughput** | Baseline Python MTProto | **20–40 MB/s Avg UL · Near 50 MB/s DL** |
| **FFmpeg Passes** | 3 to 4 sequential passes | **Single Deterministic Pass / `-c copy` Remux** |
| **Reliability & Retries** | Fails on FloodWait / stale refs | **Auto-retry, FileRef refresh & SW decode fallback** |
| **Stream Management** | Hardcoded static selectors | **Interactive Merge Studio & Track Removal** |
| **Media Artwork** | Tiny 320px thumbnail only | **Auto 1920×1080 FHD Cover (from `/setthumb`)** |

---

## 🌟 Core Feature Matrix

### 🚀 Ultra-Fast `cbgram` × `cbcrypto` Transfer Engine
* **Compiled Rust Core:** Uses `cbgram==3.1.9` paired with `cbcrypto==0.6.1` for AES-IGE/AES-CTR encryption (AES-NI / VAES), packed MTProto I/O, pacing, reconnects, and high-speed file transfers.
* **Resilient Download & Upload:** Unique per-task download directories (`task_<msg_id>`), automatic `FloodWait` handling (`e.value` / `e.x`), `FileReferenceExpired` / `FileReferenceInvalid` message refreshes, chunk upload retries, and 0-byte output validation.
* **Zero-Config Startup Audit:** Automatically logs the active transfer engine and verifies all required (`ffmpeg`, `ffprobe`) and optional (`mkvextract`, `mkvmerge`, `mediainfo`, `aria2c`, `7z`, `unzip`, `fc-cache`) tools on boot.

### 🖼️ Automatic 1920×1080 FHD Cover
* **No Separate Cover Commands:** Your existing saved thumbnail (`/setthumb`) is automatically upscaled/cropped to a crisp **1920×1080 FHD Cover** (`lanczos`, high quality) when uploading videos—giving every file a clean, cinematic Telegram cover look.
* **Smart Fallback & Toggle:** Enabled by default (`fhd_cover=True`). Toggle it ON/OFF anytime directly inside **`/viewthumb`** or **Extra Settings** (`/settings`). If no thumbnail is saved, the bot extracts a sharp FHD frame from the video itself.
* **Compatibility Safe:** Passes Telegram's native `video_cover` / `cover` parameter alongside a ≤320px fallback thumbnail, automatically retrying without cover metadata if a client rejects it.

### 🔀 Interactive Merge Studio (`/merge` & `/add`)
* **All Merge Modes:** Combine media right from Telegram with inline controls:
  * **Video + Video:** Fast concat merge (stream copy with automatic re-encode fallback when needed).
  * **Video + Multi-Audio:** Add multiple custom audio tracks into a single video with optional keep/replace original audio.
  * **Video + Custom Subtitles:** Mux softsubs or burn-in hardsubs directly into the output.
  * **All-in-One Combo:** Merge video, multiple audio tracks, and custom subtitles in one workflow.
* **Container Control:** Switch seamlessly between **`MKV`** and **`MP4`** (`+faststart`, `mov_text` subtitle conversion, and automatic skipping of incompatible bitmap subtitles like PGS/VOBSUB).

### ✂️ Lossless Selective Track Removal (`/streams`)
* **Remove Unwanted Tracks:** Reply to any video or document with `/streams` (aliases: `/rmstream`, `/rmaudio`, `/rmsub`) to inspect all embedded audio and subtitle streams.
* **Interactive Toggle UI:** Tap any track to toggle keep (`✅`) or remove (`❌`)—plus quick **Keep All / Remove All** buttons for audio and subtitles.
* **Zero Quality Loss:** Remuxes with `-c:v copy -c:a copy` (and `-c:s copy` for MKV / `mov_text` for MP4) in seconds, preserving chapters and metadata.

### 🎞️ Precision Transcoding & Full Toolset
* **Modern Codecs & Quality:** Full **H.264 (AVC)** and **H.265 (HEVC, 10-bit `main10`)** support with CRF control (`14` – `32`), tuning presets, and resolution presets (`360p`, `480p`, `540p`, `576p`, `720p`, `1080p`).
* **Full Bundled Docker Toolchain:** Pre-installs `ffmpeg`, `mkvtoolnix`, `mediainfo`, `aria2`, `p7zip-full`, `unzip`, `tar`, `gzip`, `bzip2`, `xz-utils`, `fontconfig`, and `fonts-dejavu-core`.
* **Automatic Software Fallback:** If hardware-accelerated decode (`-hwaccel auto`) fails on a problematic input, the bot automatically retries using software decode.

### ✏️ Dynamic Tokenized Renamer & Metadata Engine
* **Tag Interpolation:** Format automated output names using `{filename} · {resolution} · {codec} · {quality} · {ext}` with full cross-platform filename sanitization.
* **Metadata Stamping:** Strip unwanted source metadata and inject custom Title, Author, Year, and stream tags directly into the container headers.

---

## 🕹️ Command Reference

| Command | Arguments | Operational Scope |
| :--- | :--- | :--- |
| `/start` | — | Check bot online status |
| `/help` | — | Open interactive help menu |
| `/status` | — | View server stats, RAM load & active tasks |
| `/fetch` | `[url] \| [filename]` | Download & encode direct URL, magnet, or torrent |
| `/batch` | — | Batch encode multiple links |
| `/queue` | — | View current task queue |
| `/clear` | — | Clear processing queue *(Admin)* |
| `/360p` – `/1080p` | `[-crf23]` | Reply to media to encode directly (`360p`, `480p`, `540p`, `576p`, `720p`, `1080p`) |
| `/settings` | — | Manage encoding, rename & FHD Cover settings |
| `/af` | — | Audio stream & language selector |
| `/merge` | *(Reply / Interactive)* | Open Merge Studio (video+video, multi-audio, subs, combo) |
| `/add` | *(Reply / File)* | Add file to active merge queue |
| `/streams` | *(Reply / Video)* | Remove/keep specific audio & subtitle tracks (`/rmstream`, `/rmaudio`, `/rmsub`) |
| `/setthumb` | *(Reply / Photo)* | Save thumbnail (auto-rendered as **1920×1080 FHD Cover**) |
| `/viewthumb` | — | View saved thumbnail & toggle FHD Cover ON/OFF (`/thumb`) |
| `/delthumb` | — | Delete saved thumbnail from database |
| `/clean` | — | Clear temporary junk files *(Admin)* |
| `/update` | — | Pull latest bot updates *(Admin)* |
| `/restart` | — | Reboot the bot engine *(Admin)* |

---

## ⚙️ Environment Variables

Set these in your host environment or define them inside `.env`:

```env
# ── Core Telegram Settings ──────────────────────────────────
API_ID=12345678                          # Obtained via my.telegram.org
API_HASH=your_api_hash_here              # Obtained via my.telegram.org
BOT_TOKEN=123456789:ABCdefGHIjklMNOpqr   # Obtained via @BotFather

# ── Permissions & Logging ───────────────────────────────────
OWNER_ID=123456789                       # Master Administrator ID
SUDO_USERS=987654321 1122334455          # Space-separated Administrator IDs
LOG_CHANNEL=-1007273593616               # File storage/log channel ID

# ── Storage & Directories ───────────────────────────────────
MONGO_URI=mongodb://localhost:27017/VideoEncoder
DOWNLOAD_DIR=downloads
ENCODE_DIR=encode
```

---

## 🐳 Docker Deployment *(Recommended)*

Production-ready container includes all encoding, muxing, extraction, and font tools pre-installed:

```bash
# 1. Clone repository
git clone https://github.com/Unrated-Coder/Encoding-Bot.git
cd Encoding-Bot

# 2. Configure environment
cp .env.example .env
nano .env

# 3. Spin up daemonized services
docker compose up -d --build

# 4. Stream real-time logs
docker compose logs -f bot
```

---

## 💻 Bare-Metal Setup

Ensure **Python 3.10+**, **FFmpeg**, and optional tools (`mkvtoolnix`, `mediainfo`, `aria2`, `p7zip-full`) are installed on your host system.

```bash
# Install pinned dependencies (includes cbgram + cbcrypto Rust engine)
pip install -r requirements.txt

# Package execution
python3 -m VideoEncoder

# Direct script entry point
python3 main.py
```

---

<div align="center">

  <sub>Crafted with engineering discipline by <a href="https://t.me/Og_Luffytaro">Luffytaro</a> · Channel: <a href="https://t.me/Unrated_Coder">Unrated Coder</a></sub>

</div>
