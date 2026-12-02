<div align="center">

<img src="assets/logo.png" width="140" alt="WebP Converter Pro logo"/>

# 🖼️ WebP Converter Pro

**Fast, free, offline .webp → .png / .jpg conversion — with a modern Windows 11-style UI and a Windows 8-inspired startup chime.**

[![License: MIT](https://img.shields.io/badge/License-MIT-E4338C?style=for-the-badge&logo=platinum&logoColor=white)](https://github.com/pinkythegawd/webp-converter-pro/blob/main/LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%20%7C%2011-7B3FE4?style=for-the-badge&logo=windows95&logoColor=white)](https://github.com/pinkythegawd/webp-converter-pro)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![GitHub Release](https://img.shields.io/badge/Release-v1.1.0-8A2BE2?style=for-the-badge&logo=github)](https://github.com/pinkythegawd/webp-converter-pro/releases/latest)
[![GitHub Stars](https://img.shields.io/github/stars/pinkythegawd/webp-converter-pro?style=for-the-badge&logo=github&color=E4338C)](https://github.com/pinkythegawd/webp-converter-pro/stargazers)
[![GitHub Forks](https://img.shields.io/github/forks/pinkythegawd/webp-converter-pro?style=for-the-badge&logo=github&color=7B3FE4)](https://github.com/pinkythegawd/webp-converter-pro/network/members)
[![Author](https://img.shields.io/badge/Made%20by-pinkythegawd%20%7C%20MikePinku-FF69B4?style=for-the-badge&logo=githubsponsors&logoColor=white)](https://github.com/pinkythegawd)

**100% Open-Source** · **MIT Licensed** · **No ads · No watermarks · No file limits · No internet required**

</div>

---

## 🌸 About This Program

**WebP Converter Pro** turns your `.webp` images into clean, universally supported **`.png`** or **`.jpg`** files in seconds — locally, on your machine, with nothing ever uploaded anywhere. Drop in a single screenshot or an entire folder of hundreds of images; the app handles the batch on a background thread while you keep browsing the queue in real time.

And because it's made by **[pinkythegawd (MikePinku)](https://github.com/pinkythegawd)**, it ships with a promise: this tool is **100% open-source and completely free for everyone** — forever. No ads, no watermarks, no "premium" tiers, no accounts, no telemetry. Just download, convert, done. It even greets you with a warm, crystalline **Windows 8-style startup sound**, lovingly synthesized from scratch (fully copyright-free).

`#WebPConverter #WebPtoPNG #WebPtoJPG #ImageConverter #WindowsApp #OpenSource #FreeSoftware #Python #DesktopApp #MikePinku #pinkythegawd`

---

## ✨ Key Features

- 🖱️ **Drag & Drop or Browse** — a large drop zone that lights up on hover, plus *Add Files* / *Add Folder* (with optional subfolder recursion, controlled by a checkbox).
- 📋 **Live File Queue** — file names, original sizes, and per-file status icons (○ Pending → ◐ Converting → ● Done / ✖ Error), with per-item removal (select + `Delete`) and a one-click *Clear List*.
- 🎨 **PNG or JPG output** — PNG is lossless and **preserves transparency**; JPG offers an adjustable quality slider (1–100, default 92).
- 🧊 **Smart JPG transparency handling** — transparent backgrounds are flattened onto white (or any color you pick with the color picker), so JPEGs never come out with ugly black boxes.
- 🎞️ **Animated WebP support** — animated files are converted gracefully using their first frame, with a note in the status banner; no crashes, ever.
- 📂 **Flexible destinations** — save next to the originals or into any custom output folder, with **overwrite protection** that auto-renames (`image_1.png`, `image_2.png`, …).
- ⚡ **Never freezes** — conversions run on a background worker thread; the UI stays silky-smooth with an animated gradient progress bar and live percentage.
- 🏁 **Quick summary & follow-up** — a finished banner tells you *"Converted 12/12 files in 1.4s"* and an **Open Output Folder** button shows the results instantly. A *Cancel* button stops long batches mid-flight.
- 🌙 **Dark mode by default**, smooth **Light mode toggle**, rounded corners, gentle hover transitions, and a pink→magenta→purple accent gradient inspired by MikePinku's branding.
- 🔊 **Windows 8-style startup chime** — a synthesized major-seventh/add9 bell chord (≈2.6 s), played asynchronously non-blocking, and fully **mutable** in Settings (persisted too).
- 💾 **Everything remembered** — theme, sound preference, default format, JPG quality, background color, output folder and all toggles are saved to `config.json`.
- 🔒 **100% private & offline** — your images never leave your computer. No network access, no analytics.

- 📋 **Live presets** — save setups like *"Web JPG 85% + 1200px"* or *"Lossless PNG"* and apply them in one click.
- 🖱️ **Clipboard paste (Ctrl+V)** — paste any image from your clipboard and convert instantly, no temp files needed.
- 🔄 **Recycle-bin cleanup** — optionally send original .webp files to the Windows Recycle Bin (recoverable!) after conversion.
- 🧬 **EXIF / GPS metadata stripper** — a privacy toggle that removes camera info and GPS coordinates from every output.
- 🎚️ **Resize while converting** — scale by percentage or exact dimensions (aspect-locked by default).
- 🎞️ **Animated WebP controls** — keep the first frame, extract any frame number, or export the full animation as a `.gif`.
- 🌇 **System tray mode + Watch Folder** — minimize to tray and let the app auto-convert new .webp files that land in a chosen folder.
- 🖱️ **Explorer right-click menu** — optional "Convert to PNG / JPG" on .webp files, straight from Explorer.
- 🎨 **6 accent color schemes** — stay MikePinku, or switch to Windows Blue, Teal, Sunset, Forest, or Deep Violet.
- 🌐 **Bilingual — English & French** — one-click language switch in Settings (persisted).
- 🐍 **Before/After Compare slider** — preview original vs converted side-by-side with the exact byte-size difference before you commit.
- 📊 **Stats & history dashboard** — total files converted, total disk space used, and a 100-entry conversion history log.
- 🔔 **Sound controls** — the famous Windows 8 startup chime *and* a subtle "conversion complete" ding — both toggleable.
- 🚁 **Professional installer packaging** — classic Inno Setup `Setup.exe` wizard *and* native WiX `.msi` for enterprise silent installs.

- 📦 **Standalone `.exe`** — built with PyInstaller, all assets embedded, running portably without installing Python.

---

## 🚀 How It Works (Step-by-Step)

1. **Launch the app.** The pink-to-purple splash of the window appears and, if unmuted, the pleasant startup chime plays.
2. **Add files.** Drag `.webp` images (or whole folders) onto the drop zone, or click **＋ Add Files** / **📁 Add Folder**. Tick *Include subfolders* if you want deep folders converted too.
3. **Pick your output.** In the settings card choose **PNG** (lossless + transparency) or **JPG** (with the quality slider and background color for transparency flattening).
4. **Choose where to save.** Same folder as the originals, or a custom output folder; keep overwrite protection on to avoid clobbering files.
5. **Click **Convert Now**.** Watch the progress bar fill as each file flips from ○ Pending → ◐ Converting → ● Done. Errors never stop the batch.
6. **Open the output folder** from the summary banner and enjoy your brand-new images. 🎉

---

## 📥 Installation

### Option A — Download the ready-to-use `.exe` (recommended)

1. Go to the [**Releases page**](https://github.com/pinkythegawd/webp-converter-pro/releases/latest).
2. Download **`WebPConverterPro.exe`** from the latest `v1.0.0` release.
3. Double-click it. That's it — no installer, no Python, no internet needed.

> ⚠️ *First-run note:* Windows SmartScreen may show an "unknown publisher" warning for unsigned open-source apps. This is normal — see the [FAQ](#-faq-frequently-asked-questions) below.

### Option B — Run from source

Requires **Python 3.10+** (tested on Windows 10/11).

```bat
git clone https://github.com/pinkythegawd/webp-converter-pro.git
cd webp-converter-pro
pip install -r requirements.txt
python scripts\generate_assets.py   :: generate the logo, .ico and startup sound (once)
python main.py                      :: launch the app
```

### Option C — Build your own `.exe`

Just run the one-click build script (it does all of the above steps, then compiles with PyInstaller into `dist\WebPConverterPro.exe`):

```bat
build.bat
```

---

## ❓ FAQ (Frequently Asked Questions)

<details>
<summary><b>Is this program really 100% free and open-source?</b></summary>
Yes. 100%. WebP Converter Pro is released under the <b>MIT License</b>: free for personal <i>and</i> commercial use, with no ads, no watermarks, no file limits, no subscriptions, and no "pro" upsell — despite the name 😄. You can read, modify, and redistribute the code freely.
</details>

<details>
<summary><b>Does it require an internet connection, or are my images uploaded anywhere?</b></summary>
No and no. The app works entirely offline on your local machine. It makes zero network requests — your images never leave your computer. This makes it safe for private photos, work documents, or anything else you don't want in the cloud.
</details>

<details>
<summary><b>Can I convert hundreds of .webp images at once?</b></summary>
Absolutely. Drop in entire folders (with optional subfolder recursion) and the batch runs on a background thread while a progress bar tracks each file. If any single file fails, the rest keep converting — you get a per-file done/error report at the end.
</details>

<details>
<summary><b>Does converting .webp to .png keep transparency?</b></summary>
Yes. PNG output is lossless and preserves the alpha channel, so transparent PNG/WebP sources stay transparent after conversion.
</details>

<details>
<summary><b>What happens to transparent backgrounds when converting to .jpg?</b></summary>
JPG has no alpha channel, so transparent areas are automatically flattened onto a <b>white</b> background by default — or any color you choose with the built-in color picker. No more ugly black artifacts in your JPEGs.
</details>

<details>
<summary><b>How do I mute or disable the startup sound?</b></summary>
Go to the <b>Settings</b> page and untick <i>"Play the Windows 8-style startup chime on launch."</i> The preference is saved to <code>config.json</code> and respected on every future launch.
</details>

<details>
<summary><b>Windows SmartScreen showed a warning when opening the .exe — is it safe?</b></summary>
Yes. Code-signing certificates cost money that free open-source projects usually don't have. SmartScreen shows this <i>"unknown publisher"</i> warning for any unsigned .exe; it's a normal, expected dialog. Click <i>More info → Run anyway</i>. If you don't want to trust it, clone the repo and run it from source with Python instead.
</details>

<details>
<summary><b>Can I contribute to the project or report a bug?</b></summary>
Yes please! Open an <a href="https://github.com/pinkythegawd/webp-converter-pro/issues">Issue</a> for bugs or feature ideas, or fork + submit a <b>Pull Request</b> for fixes and improvements. Every contribution is warmly welcomed.
</details>

---

## 💗 Who is MikePinku?

<p align="center">
  <img src="https://img.shields.io/badge/GitHub-pinkythegawd-8A2BE2?style=flat-square&logo=github" alt="GitHub badge"/>
  <img src="https://img.shields.io/badge/Online_Alias-MikePinku-FF69B4?style=flat-square" alt="Alias badge"/>
</p>

**MikePinku**, known on GitHub as **[pinkythegawd](https://github.com/pinkythegawd)**, is a software engineer and creative technologist who builds practical, polished desktop utilities and shares them with the community at zero cost. From image tools to UI experiments, his projects share a common spirit: make something genuinely useful, make it beautiful, and give it away freely under open-source licenses.

This app — including its custom logo, favicon, and the synthesized Windows 8-inspired startup sound — was built entirely from scratch with that philosophy in mind. No third-party assets, no attribution chains to chase, just clean code you can trust and extend.

> 🔗 Profile: **[github.com/pinkythegawd](https://github.com/pinkythegawd)** · Project repo: **[github.com/pinkythegawd/webp-converter-pro](https://github.com/pinkythegawd/webp-converter-pro)**

---

## 🤝 Contributing

1. **Fork** the repository and create your branch: `git checkout -b feature/my-feature`
2. **Commit** your changes: `git commit -m "Add my feature"`
3. **Push** to your fork: `git push origin feature/my-feature`
4. Open a **Pull Request** describing what changed and why.

Bug reports, feature suggestions, and translations are all welcome over at [**Issues**](https://github.com/pinkythegawd/webp-converter-pro/issues).

## 📄 License

This project is licensed under the **[MIT License](LICENSE)** — you are free to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the software, as long as the original copyright notice is included. See [LICENSE](LICENSE) for the full text.

---

<div align="center">
<sub>Program made by <b>pinkythegawd (MikePinku)</b> · <a href="https://github.com/pinkythegawd">github.com/pinkythegawd</a> · v1.0.0</sub><br/>
<sub>⭐ If this tool saved you time, a star on the repo is the best thank-you possible!</sub>
</div>
