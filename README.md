<div align="center">

<a href="#!"><img src="https://capsule-render.vercel.app/api?type=waving&color=0:00f7ff,50:7928ca,100:ff007f&height=220&section=header&text=VIDEOENCODER%20PRO&fontSize=40&fontColor=ffffff&animation=twinkling&fontAlignY=38&desc=Unified%20Media%20Processing%20%7C%20FFmpeg%20Engine&descAlignY=60&descSize=18" width="100%"/></a>

<p align="center">
  <img src="https://i.pinimg.com/originals/da/fd/8f/dafd8f2f12e57d5af744cb83cc249317.png" alt="VideoEncoder Engine Banner" width="100%">
</p>

### Next-Gen Unified Media Processing, Merge & Transcoding Engine
<p align="center">
  <b>A high-throughput, asynchronous video encoding, merging, and stream-editing suite for Telegram.</b>
</p>

<a href="https://t.me/Unrated_Coder">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=700&size=20&duration=2500&pause=800&color=00F7FF&center=true&vCenter=true&width=650&lines=Welcome+To+VideoEncoder+Pro!;Single-Pass+FFmpeg+Transcoding+Engine!;Video+Merging%2C+Muxing+%26+Stream+Editing!;cbgram+%2B+cbcrypto+%26+MongoDB+Async!" alt="Typing Animation" />
</a>

<p align="center">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"></a>
  <a href="https://cbgram.pages.dev/"><img src="https://img.shields.io/badge/cbgram-3.1.9%20%2B%20cbcrypto%200.6.1-FF6B00?style=for-the-badge&logo=rust&logoColor=white" alt="cbgram"></a>
  <a href="https://ffmpeg.org/"><img src="https://img.shields.io/badge/FFmpeg-Single--Pass-007808?style=for-the-badge&logo=ffmpeg&logoColor=white" alt="FFmpeg"></a>
  <a href="https://www.mongodb.com/"><img src="https://img.shields.io/badge/MongoDB-Motor%20Async-47A248?style=for-the-badge&logo=mongodb&logoColor=white" alt="MongoDB"></a>
  <a href="https://www.docker.com/"><img src="https://img.shields.io/badge/Docker-Orchestrated-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker"></a>
</p>

<p align="center">
  <a href="https://github.com/Unrated-Coder/Encoding-Bot/network/members"><img src="https://img.shields.io/github/forks/Unrated-Coder/Encoding-Bot?style=for-the-badge&color=00f7ff&logo=git&logoColor=000000" alt="Forks" /></a>
  <a href="https://github.com/Unrated-Coder/Encoding-Bot/stargazers"><img src="https://img.shields.io/github/stars/Unrated-Coder/Encoding-Bot?style=for-the-badge&color=7928ca&logo=star&logoColor=ffffff" alt="Stars" /></a>
  <a href="https://github.com/Unrated-Coder/Encoding-Bot/issues"><img src="https://img.shields.io/github/issues/Unrated-Coder/Encoding-Bot?style=for-the-badge&color=ff007f&logo=github&logoColor=ffffff" alt="Issues" /></a>
  <a href="https://t.me/Unrated_Coder"><img src="https://img.shields.io/badge/Official_Channel-@Unrated__Coder-0088cc?style=for-the-badge&logo=telegram&logoColor=white" alt="Channel"></a>
</p>

<p align="center">
  <a href="https://t.me/Og_Luffytaro"><img src="https://img.shields.io/badge/Lead_Architect-@Og__Luffytaro-1d9bf0?style=flat-square&logo=telegram" alt="Developer"></a>
  <a href="https://github.com/Unrated-Coder/Encoding-Bot"><img src="https://img.shields.io/badge/Source-Encoding--Bot-181717?style=flat-square&logo=github" alt="Repository"></a>
</p>

</div>

<a href="#!"><img src="https://capsule-render.vercel.app/api?type=rect&color=0:00f7ff,50:7928ca,100:ff007f&height=4" width="100%"/></a>

## 📋 Table of Contents

- [✨ Key Features](#-key-features)
- [🏗️ Architecture & Pipeline](#️-architecture--pipeline)
- [🚀 Deployments](#-deployments)
- [⚙️ Environment Variables](#️-environment-variables)
- [🤖 Bot Commands](#-bot-commands)
- [❣️ Developers & Credits](#️-developers--credits)
- [⚠️ Notes & Disclaimer](#️-notes--disclaimer)

<a href="#!"><img src="https://capsule-render.vercel.app/api?type=rect&color=0:00f7ff,50:7928ca,100:ff007f&height=4" width="100%"/></a>

## ✨ Key Features

> [!NOTE]
> A high-throughput, asynchronous Telegram media processing engine built on **cbgram + cbcrypto**, **single-pass FFmpeg**, and **Motor (MongoDB Async)**—engineered for blazing-fast encoding, merging, and stream editing with minimal overhead.

- ⚡ **Single-Pass FFmpeg Engine:** Optimized encoding pipeline for `x264` / `x265` (HEVC), CRF control, presets, resolution scaling (`480p`, `720p`, `1080p`), and bitrate tuning without redundant temp passes.
- 🦀 **cbgram + cbcrypto Acceleration:** Powered by `cbgram 3.1.9` and Rust-backed `cbcrypto 0.6.1` for ultra-fast MTProto file transfers and low-latency bot responsiveness.
- 🔗 **Video Merging & Concatenation:** Seamlessly merge multiple videos, attach intro/outro clips, and combine media queues with fast container remuxing.
- 🎛️ **Stream Editing & Muxing:** Add, remove, extract, or reorder audio and subtitle tracks, burn-in soft/hard subtitles, and strip unwanted streams cleanly.
- 🛠️ **Metadata & Watermark Controls:** Inject custom title, author, audio/subtitle tags, watermarks, and custom thumbnails directly into output files.
- 📸 **Media Inspection & Samples:** Generate quick screenshots, preview samples, and detailed stream diagnostics (`MediaInfo` / `ffprobe`).
- 🗄️ **Async MongoDB Persistence:** Non-blocking database layer powered by `Motor` to store user preferences, encoding presets, queues, thumbnails, and authorization state.
- 📦 **Large File Handling:** Designed for smooth processing of heavy media files with clean progress updates, ETA tracking, and task cancellation.
- 🔒 **Access Control & F-Sub:** Built-in admin/sudo authorization and optional Force Subscribe (F-Sub) channel enforcement.
- 🐳 **Docker Orchestrated:** Container-ready deployment with reproducible FFmpeg, Python, and native dependencies for VPS and cloud hosts.

<a href="#!"><img src="https://capsule-render.vercel.app/api?type=rect&color=0:00f7ff,50:7928ca,100:ff007f&height=4" width="100%"/></a>

## 🏗️ Architecture & Pipeline

```mermaid
flowchart LR
    A["01. Telegram Input\n(Video • Audio • Sub • Batch)"]
    B["02. MTProto Engine\n(cbgram 3.1.9 + cbcrypto)"]
    C["03. Async Queue\n(MongoDB • Motor State)"]
    D["04. FFmpeg Worker\n(Single-Pass Encode • Merge\nMux • Watermark • Subs)"]
    E["05. Output & Logs\n(Upload • Cleanup • Log Channel)"]

    A --> B --> C --> D --> E
    D -. "Live Progress / State" .-> C

    style A fill:#082a3b,stroke:#00f7ff,stroke-width:2px,color:#ffffff
    style B fill:#2e1808,stroke:#ff6b00,stroke-width:2px,color:#ffffff
    style C fill:#0d2614,stroke:#47a248,stroke-width:2px,color:#ffffff
    style D fill:#241142,stroke:#b378ff,stroke-width:3px,color:#ffffff
    style E fill:#330c23,stroke:#ff007f,stroke-width:2px,color:#ffffff
```

<div align="center">

| Layer | Technology | Role |
| :---: | :---: | :--- |
| **Runtime** | `Python 3.10+` | Fully asynchronous event-driven bot core |
| **MTProto Engine** | `cbgram 3.1.9` + `cbcrypto 0.6.1` | High-speed encrypted file upload/download |
| **Media Engine** | `FFmpeg` (Single-Pass) | Transcoding, merging, muxing & stream edits |
| **Database** | `MongoDB` (`Motor` Async) | Non-blocking user configs, queues & logs |
| **Deployment** | `Docker` / `VPS` | Isolated, repeatable production orchestration |

</div>

<a href="#!"><img src="https://capsule-render.vercel.app/api?type=rect&color=0:00f7ff,50:7928ca,100:ff007f&height=4" width="100%"/></a>

## 🚀 Deployments

<div align="center">

| Platform | Deployment Action |
| :---: | :---: |
| **Koyeb** | <a href="https://app.koyeb.com/deploy?type=git&repository=github.com/Unrated-Coder/Encoding-Bot&branch=main&name=videoencoder-pro"><img src="https://www.koyeb.com/static/images/deploy/button.svg" alt="Deploy to Koyeb" width="160"></a> |
| **Render** | <a href="https://render.com/deploy?repo=https://github.com/Unrated-Coder/Encoding-Bot"><img src="https://render.com/images/deploy-to-render-button.svg" alt="Deploy to Render" width="160"></a> |
| **Railway** | <a href="https://railway.app/new"><img src="https://railway.app/button.svg" alt="Deploy on Railway" width="160"></a> |
| **Heroku** | <a href="https://heroku.com/deploy?template=https://github.com/Unrated-Coder/Encoding-Bot"><img src="https://img.shields.io/badge/Deploy%20To%20Heroku-7928CA?style=for-the-badge&logo=heroku&logoColor=white" alt="Deploy to Heroku" height="32"></a> |

</div>

<details open>
<summary>🐳 <b>Deploy with Docker (Recommended for Production)</b></summary>
<br>

```bash
# Clone the repository
git clone [https://github.com/Unrated-Coder/Encoding-Bot.git](https://github.com/Unrated-Coder/Encoding-Bot.git)
cd Encoding-Bot

# Configure environment variables
cp .env.example .env
nano .env

# Build and launch with Docker Compose
docker compose up -d --build

# View live logs
docker compose logs -f
```
</details>

<details>
<summary>🖥️ <b>Deploy on VPS / Local Server (Click to expand)</b></summary>
<br>

```bash
# Install system dependencies (Ubuntu/Debian)
sudo apt update && sudo apt install -y ffmpeg python3 python3-pip git

# Clone the repository
git clone [https://github.com/Unrated-Coder/Encoding-Bot.git](https://github.com/Unrated-Coder/Encoding-Bot.git)
cd Encoding-Bot

# Install required Python packages
pip3 install -U -r requirements.txt

# Start the bot
python3 bot.py
```
</details>

> [!TIP]
> For heavy **HEVC (`x265`)** or **1080p** transcoding queues, deploying on a dedicated **VPS with Docker** and multi-core CPU allocation is strongly recommended over free-tier PaaS containers.

<a href="#!"><img src="https://capsule-render.vercel.app/api?type=rect&color=0:00f7ff,50:7928ca,100:ff007f&height=4" width="100%"/></a>

## ⚙️ Environment Variables

| Variable | Status | Description |
| :--- | :---: | :--- |
| `BOT_TOKEN` | `Required` | Telegram Bot Token obtained from [@BotFather](https://t.me/BotFather) |
| `API_ID` | `Required` | Telegram Application API ID from [my.telegram.org](https://my.telegram.org) |
| `API_HASH` | `Required` | Telegram Application API Hash from [my.telegram.org](https://my.telegram.org) |
| `OWNER_ID` | `Required` | Telegram User ID of the bot owner / lead admin |
| `MONGO_URI` | `Required` | MongoDB connection string from [MongoDB Atlas](https://cloud.mongodb.com) |
| `DB_NAME` | `Optional` | MongoDB database name *(e.g., `VideoEncoderPro`)* |
| `SUDO_USERS` | `Optional` | Space-separated Telegram User IDs allowed to manage tasks |
| `LOG_CHANNEL` | `Optional` | Telegram Channel ID for activity, error, and completion logs |
| `FORCE_SUB` | `Optional` | Channel username for Force Subscribe *(without the `@` symbol)* |
| `WORKERS` | `Optional` | Number of concurrent async worker tasks *(defaults to `4`)* |
| `FFMPEG_PRESET` | `Optional` | Default FFmpeg encoding preset *(e.g., `veryfast`, `faster`, `medium`)* |
| `START_PIC` | `Optional` | Direct image URL displayed with the `/start` command |

<a href="#!"><img src="https://capsule-render.vercel.app/api?type=rect&color=0:00f7ff,50:7928ca,100:ff007f&height=4" width="100%"/></a>

## 🤖 Bot Commands

<details open>
<summary><b>👤 General & Utility Commands</b></summary>
<br>

| Command | Action |
| :--- | :--- |
| `/start` | Check bot status, banner, and quick overview |
| `/help` | Display the full command guide and usage tips |
| `/settings` | Open interactive encoding & user preference panel |
| `/ping` | Check live bot latency and response speed |
| `/queue` | View active and pending media processing tasks |
| `/cancel` | Cancel an ongoing encoding or merge task |
| `/mediainfo` | Inspect detailed video, audio, and subtitle stream info |

</details>

<details open>
<summary><b>🎬 Encoding, Merge & Stream Commands</b></summary>
<br>

| Command | Action |
| :--- | :--- |
| `/encode` | Transcode video using default or custom preset settings |
| `/compress` | Compress media size with single-pass CRF optimization |
| `/480p` / `/720p` / `/1080p` | Quick-encode video to target resolution presets |
| `/merge` | Concatenate and merge multiple queued videos |
| `/mux` | Combine video with external audio or subtitle files |
| `/extract` | Extract audio or subtitle streams from a media container |
| `/sub` | Add soft subtitles or hardcode (burn-in) subtitles |
| `/watermark` | Apply custom watermark overlay to video output |
| `/metadata` | Inject custom title, author, and stream metadata tags |
| `/set_thumb` | Save a persistent custom thumbnail for encoded outputs |
| `/del_thumb` | Remove your saved custom thumbnail |
| `/sample` | Generate a short encoded preview clip |
| `/ss` | Capture screenshots from a video file |

</details>

<details open>
<summary><b>👑 Admin & System Commands</b></summary>
<br>

| Command | Action |
| :--- | :--- |
| `/stats` | Check CPU, RAM, disk usage, and uptime metrics |
| `/logs` | Fetch live runtime log files |
| `/broadcast` | Send an announcement to all database users |
| `/ban` / `/unban` | Restrict or restore user access to the bot |
| `/addsudo` / `/delsudo` | Manage authorized sudo operators |
| `/clear` | Purge temporary cache and leftover working files |
| `/restart` | Safely reboot the bot process |

</details>

<a href="#!"><img src="https://capsule-render.vercel.app/api?type=rect&color=0:00f7ff,50:7928ca,100:ff007f&height=4" width="100%"/></a>

## ❣️ Developers & Credits

This project is designed, built, and maintained by:

<p align="center">
  <a href="https://t.me/Og_Luffytaro"><img src="https://img.shields.io/badge/Lead%20Architect-Luffytaro-00F7FF?style=for-the-badge&logo=telegram&logoColor=black" alt="Luffytaro" /></a>
  &nbsp;&nbsp;&nbsp;&nbsp;
  <a href="https://t.me/Unrated_Coder"><img src="https://img.shields.io/badge/Official%20Channel-Unrated%20Coder-7928CA?style=for-the-badge&logo=telegram&logoColor=white" alt="Unrated Coder" /></a>
  &nbsp;&nbsp;&nbsp;&nbsp;
  <a href="https://github.com/Unrated-Coder/Encoding-Bot"><img src="https://img.shields.io/badge/GitHub-Encoding--Bot-FF007F?style=for-the-badge&logo=github&logoColor=white" alt="GitHub Repository" /></a>
</p>

## ⚠️ Notes & Disclaimer

- Feel free to **Fork** this repository and customize it for your own encoding workflows.
- **Please retain original developer credits** when redistributing, modifying, or hosting forks.
- Respect copyright laws and Telegram's Terms of Service when processing media files.
- Found a bug or want to request a feature? Open an issue or reach out via [Unrated Coder™](https://t.me/Unrated_Coder).

<div align="center">
<a href="#!"><img src="https://capsule-render.vercel.app/api?type=waving&color=0:00f7ff,50:7928ca,100:ff007f&height=120&section=footer" width="100%"/></a>
</div>
