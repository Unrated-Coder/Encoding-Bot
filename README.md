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
> A high-throughput, asynchronous Telegram media processing engine built on **cbgram + cbcrypto**, **single-pass FFmpeg**, and **Motor (MongoDB Async)**—engineered for blazing-fast encoding, merging, lossless stream editing, and hardened production reliability.

- ⚡ **Single-Pass FFmpeg Engine:** Optimized encoding pipeline for `x264` / `x265` (HEVC & 10-bit `main10`), CRF control (`-crf23` or `-crf 23`), presets, resolution scaling (`360p`, `480p`, `540p`, `576p`, `720p`, `1080p`), and automatic software-decode fallback.
- 🦀 **cbgram + cbcrypto Acceleration:** Powered by `cbgram==3.1.9` and Rust-backed `cbcrypto==0.6.1` for ultra-fast MTProto file transfers (~20–40 MB/s avg upload / near 50 MB/s download on free accounts) with `FloodWait` and stale `FileReference` retries.
- 🖼️ **Auto 1920×1080 FHD Cover:** Your saved thumbnail (`/setthumb`) is automatically upscaled/cropped into a crisp **1920×1080 FHD Cover** when uploading videos—no separate cover commands needed. Toggle ON/OFF anytime inside `/viewthumb` or `/settings`.
- 🔀 **Interactive Merge Studio (`/merge` & `/add`):** Combine Video + Video (concat), Video + Multi-Audio, Video + Custom Subtitles (softsub/hardsub), or All-in-One Combo with `MKV`/`MP4` switching (`mov_text` + `+faststart`).
- ✂️ **Lossless Track Removal (`/streams`):** Interactively toggle individual audio and subtitle tracks to keep (`✅`) or remove (`❌`) with `-c copy` remuxing (zero quality loss) and quick Keep All / Remove All controls.
- 🛠️ **Metadata, Rename & Watermark Controls:** Dynamic tokenized renamer, metadata stripping/stamping, custom audio/subtitle tags, static & motion watermarks, and Google Drive upload support.
- 🧰 **Full Bundled Encoding Toolchain:** Docker image includes `ffmpeg`, `ffprobe`, `mkvtoolnix`, `mediainfo`, `aria2`, `p7zip-full`, `unzip`, `tar`, `gzip`, `bzip2`, `xz-utils`, `fontconfig`, and `fonts-dejavu-core` with startup verification.
- 🗄️ **Async MongoDB Persistence:** Non-blocking database layer powered by `Motor` to store user preferences, encoding presets, thumbnails, FHD Cover toggle, and authorization lists.
- 🔒 **Hardened Access Control:** Fail-closed Owner/Sudo/Chat authorization across all commands and callbacks, with `/exec` and `/sh` strictly locked to `OWNER_ID`. See [`SECURITY.md`](SECURITY.md) for responsible disclosure.
- 🐳 **Docker Orchestrated:** Container-ready deployment with isolated per-task working directories, automatic cleanup, and reproducible builds.

<a href="#!"><img src="https://capsule-render.vercel.app/api?type=rect&color=0:00f7ff,50:7928ca,100:ff007f&height=4" width="100%"/></a>

## 🏗️ Architecture & Pipeline

```mermaid
flowchart LR
    A["01. Telegram / URL / Torrent\n(Media • Batch • Merge Queue)"]
    B["02. MTProto Engine\n(cbgram 3.1.9 + cbcrypto)"]
    C["03. Async Queue & State\n(MongoDB • Motor State)"]
    D["04. FFmpeg Worker\n(Encode • Merge Studio\nLossless /streams • Subs)"]
    E["05. Auto FHD Cover & Upload\n(1920×1080 • Cleanup • Logs)"]

    A --> B --> C --> D --> E
    D -. "Live Progress / ETA" .-> C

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
| **MTProto Engine** | `cbgram 3.1.9` + `cbcrypto 0.6.1` | High-speed Rust-encrypted upload/download |
| **Media Engine** | `FFmpeg` + `mkvtoolnix` + `mediainfo` | Transcoding, merging, muxing & lossless track edits |
| **Database** | `MongoDB` (`Motor` Async) | Non-blocking user configs, thumbs & auth state |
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
git clone https://github.com/Unrated-Coder/Encoding-Bot.git
cd Encoding-Bot

# Configure environment variables
cp .env.example .env
nano .env

# Build and launch with Docker Compose
docker compose up -d --build

# View live bot logs
docker compose logs -f bot
```
</details>

<details>
<summary>🖥️ <b>Deploy on VPS / Local Server (Click to expand)</b></summary>
<br>

```bash
# Install system dependencies (Ubuntu/Debian)
sudo apt update && sudo apt install -y ffmpeg mkvtoolnix mediainfo aria2 p7zip-full unzip fontconfig fonts-dejavu-core python3 python3-pip git

# Clone the repository
git clone https://github.com/Unrated-Coder/Encoding-Bot.git
cd Encoding-Bot

# Install required Python packages (includes cbgram==3.1.9 + cbcrypto==0.6.1)
pip3 install -r requirements.txt

# Start the bot
python3 -m VideoEncoder
```
</details>

> [!TIP]
> For heavy **HEVC (`x265`)** or **1080p** transcoding queues, deploying on a dedicated **VPS with Docker** and multi-core CPU allocation is strongly recommended over free-tier PaaS containers.
> If upgrading from an older Hydrogram session inside Docker, delete the stale session file once before starting:
> `docker compose run --rm --no-deps --entrypoint sh bot -c "rm -f /app/sessions/VideoEncoder.session*"`

<a href="#!"><img src="https://capsule-render.vercel.app/api?type=rect&color=0:00f7ff,50:7928ca,100:ff007f&height=4" width="100%"/></a>

## ⚙️ Environment Variables

| Variable | Status | Description |
| :--- | :---: | :--- |
| `BOT_TOKEN` | `Required` | Telegram Bot Token obtained from [@BotFather](https://t.me/BotFather) |
| `API_ID` | `Required` | Telegram Application API ID from [my.telegram.org](https://my.telegram.org) |
| `API_HASH` | `Required` | Telegram Application API Hash from [my.telegram.org](https://my.telegram.org) |
| `OWNER_ID` | `Required` | Space-separated Telegram User ID(s) of the bot owner(s) |
| `MONGO_URI` | `Required` | MongoDB connection string *(defaults to `mongodb://localhost:27017/VideoEncoder`)* |
| `SUDO_USERS` | `Optional` | Space-separated Telegram User IDs allowed to run Sudo/admin commands |
| `EVERYONE_CHATS` | `Optional` | Space-separated authorized chat/user IDs (leave empty for public access) |
| `LOG_CHANNEL` | `Optional` | Telegram Channel ID or `@username` for activity, startup, and completion logs |
| `SESSION_NAME` | `Optional` | SQLite session path/name *(defaults to `VideoEncoder`)* |
| `DOWNLOAD_DIR` | `Optional` | Download working directory *(defaults to `downloads`)* |
| `ENCODE_DIR` | `Optional` | Encoded output directory *(defaults to `encode`)* |
| `DRIVE_DIR` | `Optional` | Google Drive folder name/ID *(defaults to `drive`)* |
| `INDEX_URL` | `Optional` | Optional Cloudflare/index base URL for Drive links |
| `TZ` | `Optional` | Container timezone *(Docker Compose defaults to `Asia/Dhaka`)* |

<a href="#!"><img src="https://capsule-render.vercel.app/api?type=rect&color=0:00f7ff,50:7928ca,100:ff007f&height=4" width="100%"/></a>

## 🤖 Bot Commands

<details open>
<summary><b>👤 General & Utility Commands</b></summary>
<br>

| Command | Action |
| :--- | :--- |
| `/start` | Check bot alive status, banner, and handle FileShare deep links |
| `/help` | Display the full interactive help menu and command list |
| `/status` | View active task status, server CPU, RAM, disk, and uptime |
| `/stats` | Display live engine condition and system statistics |
| `/speedtest` | Run a live network upload/download speed test |
| `/queue` | View active and pending media processing tasks |
| `/settings` | Open the interactive encoding, audio, metadata, rename & FHD Cover panel |
| `/vset` | View your own (or replied user's) saved encoding settings |
| `/reset` | Reset your saved encoding settings back to defaults |

</details>

<details open>
<summary><b>🎬 Encoding, Merge, Stream & Thumbnail Commands</b></summary>
<br>

| Command | Action |
| :--- | :--- |
| `/360p` | Quick-encode replied video to **360p** *(optional: `-crf23` or `-crf 23`)* |
| `/480p` | Quick-encode replied video to **480p** *(optional: `-crf23` or `-crf 23`)* |
| `/540p` | Quick-encode replied video to **540p** *(optional: `-crf23` or `-crf 23`)* |
| `/576p` | Quick-encode replied video to **576p** *(optional: `-crf23` or `-crf 23`)* |
| `/720p` | Quick-encode replied video to **720p** *(optional: `-crf23` or `-crf 23`)* |
| `/1080p` | Quick-encode replied video to **1080p** *(optional: `-crf23` or `-crf 23`)* |
| `/fetch` | Download & encode direct URL, magnet, or torrent (`/fetch [url] \| [filename]`) |
| `/batch` | Batch download and encode multiple links |
| `/af` | Open interactive audio stream & language selector for replied media |
| `/merge` | Open **Merge Studio** (video+video concat, multi-audio, custom subs, combo) |
| `/add` | Add a replied file to your active `/merge` session queue |
| `/streams` | Losslessly keep (`✅`) or remove (`❌`) audio & subtitle tracks *(aliases: `/rmstream`, `/rmaudio`, `/rmsub`)* |
| `/setthumb` | Save a custom thumbnail *(auto-rendered as **1920×1080 FHD Cover** on video upload)* |
| `/viewthumb` | View your saved thumbnail & toggle FHD Cover ON/OFF *(alias: `/thumb`)* |
| `/delthumb` | Delete your saved custom thumbnail |

</details>

<details open>
<summary><b>👑 Owner & Sudo Admin Commands</b></summary>
<br>

| Command | Access | Action |
| :--- | :---: | :--- |
| `/addchat` | `Owner` | Authorize a chat or user ID in the database |
| `/rmchat` | `Owner` | Remove an authorized chat or user ID |
| `/addsudo` | `Owner` | Grant Sudo operator privileges to a user ID |
| `/rmsudo` | `Owner` | Revoke Sudo operator privileges |
| `/exec` | `Owner` | Execute async Python code *(strictly Owner-only)* |
| `/sh` | `Owner` | Execute shell commands on host *(strictly Owner-only)* |
| `/clear` | `Sudo` | Clear pending tasks from the processing queue |
| `/clean` | `Sudo` | Purge temporary downloads and junk working files |
| `/logs` | `Sudo` | Fetch live runtime log file (`logs.txt`) |
| `/dupload` | `Sudo` | Upload a local file as a Telegram document |
| `/vupload` | `Sudo` | Upload a local file as a Telegram video |
| `/gupload` | `Sudo` | Upload a local file to Google Drive |
| `/update` | `Sudo` | Pull latest updates from Git and restart |
| `/restart` | `Sudo` | Safely reboot the bot process |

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
- Found a bug or security issue? Check [`SECURITY.md`](SECURITY.md) or reach out via [Unrated Coder™](https://t.me/Unrated_Coder).

<div align="center">
<a href="#!"><img src="https://capsule-render.vercel.app/api?type=waving&color=0:00f7ff,50:7928ca,100:ff007f&height=120&section=footer" width="100%"/></a>
</div>
