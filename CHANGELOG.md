# Changelog

All notable changes are documented here. The project follows [Semantic Versioning](https://semver.org/) once it reaches 1.0.

## [Unreleased]

### Added
- Application list: categories (Running, Background, Saved, Installed programs, Installed games …) can be folded with a click on their header and show how many entries they hold. They start collapsed; the last fold state is kept, also after a restart. A search shows matches in folded categories too

### Changed
- Analysis → Frames: a short explanation of what is recorded and how to read the values, a tooltip on every value, and a hint when no frames arrive (idle or minimised window)
- "Apply" now appears right on the entry you newly chose (over the GPU card, or in the "Windows default" row) instead of at the bottom right, and only while there is something to apply

### Fixed
- Frame analysis recorded nothing for apps that draw from a child process – browsers, Electron apps such as VS Code or Discord, many launchers: PresentMon followed only the window's process. It now records by program name and keeps the frames of the selected app's whole process group (other instances of the same program are left out, also from the CSV). A recording stops when the app exits, also while the overlay is closed
- The keyboard shortcuts in the overlay footer (A, L, F, P, ↑/↓, Enter) did nothing while the application list was open: its search field took the keyboard focus and turned the letters into search text, and a click into the list caught letters and arrow keys too. Now the search starts when you type any other character (or press `Ctrl+F`); `Esc` clears the search, a second `Esc` hands the keys back to the shortcuts

## [0.2.0] – 2026-12-02

### Added
- Analysis panel, stage D "Render passes": open RenderDoc with one click, capture a DX12/Vulkan frame there and import the `.rdc` – SetWhichGPU replays it in RenderDoc and shows the marker/pass tree with GPU times and render targets (RenderDoc does the capturing, SetWhichGPU never injects)
- Analysis panel, stage C "GPU timeline": import of timestamped traces (Nsight Systems SQLite export incl. WDDM DMA packets, DXGI frames, Vulkan workloads, CUDA kernels and NVTX; Chrome/PyTorch-profiler JSON; own CSV) shown as queue lanes with frame windows, zoom and filter. A live ETW timeline is not implemented yet
- Analysis panel (right side, button "📈 Analysis" or key F, ADR-0004): **Overview** – engine load (3D/Compute/Copy/Video), video memory and temperature/power of the selected app over 30 s / 2 min / 5 min; **Frames** – live frame analysis with the bundled Intel PresentMon (FPS, 1 %/0.1 % lows, frame time, GPU busy share with "GPU-limited / not GPU-limited" verdict, display latency, dropped frames, present mode, frame-time chart, CSV export). Nothing is injected into games. The required Windows permission (group "Performance Log Users") is requested once, the first time the panel is opened
- Close button (✕) in the overlay header – closes the overlay also when it is pinned
- Loading animation in the application list (rotating arrows with the app icon in the middle) while the first scan or list is loading
- "+ Add program …" in the application list: add any .exe the scanners missed (own group "Added by you", removable via right-click); only existing .exe files are accepted and nothing is started
- Each graphics card has its own colour (NVIDIA green, AMD red, Intel blue, extra colours for a second card of a vendor): card name, total load and chart line; applications in the list take the colour of the GPU they run on – full brightness while they cause load, a darker shade while they only hold GPU memory
- Load chart per GPU (last 30 s) in the style of a download graph: whole graphics card vs. the selected application; the big number is now labelled "Total" and the app's share is shown separately
- Game libraries: the new per-user Epic Games Launcher (2026) and Meta Horizon Link / Oculus VR libraries
- Loaded local AI models (on by default, can be switched off in the tray menu): the overlay lists the models of Ollama, LM Studio/Bionic, Lemonade, KoboldCpp, llama.cpp, Stable Diffusion WebUI (A1111, Forge, SD.Next) and text-generation-webui next to the measured GPU – queried on 127.0.0.1 only (ADR-0003)
- Release workflow: the installer is built by GitHub Actions (manual run or tag `vX.Y.Z`); a tag creates a draft release with the installer and its SHA-256 checksum

### Fixed
- Uninstalling one installation no longer removes the autostart entry of another installation or of a source checkout
- First opening of the application list could freeze for seconds (e.g. while a sleeping hard disk spins up): version info of games and saved programs is now read on the scan thread

### Security
- Local AI queries treat answers as hostile: fixed loopback URLs only, size cap, 3-second total deadline, deep-nesting protection, invisible/bidi characters stripped, plain-text display
- Launcher files are size-limited and executable paths must stay inside the game folder

## [0.1.0] – 2026-11-18

First installable release.

### Added
- Windows installer (`SetWhichGPU-0.1.0-setup.exe`): per-user install without administrator rights (all users optional), start with Windows, desktop shortcut, installer in English/German/Spanish/French. Updates close a running instance cleanly. Uninstall removes autostart, re-enables a GPU left disabled by game mode and optionally restores all GPU preferences SetWhichGPU changed
- Tray app with `Ctrl+Alt+G` overlay, pin mode that follows the active application
- GPU discovery (DXGI + D3DKMT + SetupAPI) with stable PCI-based identity; virtual adapters filtered
- Monitoring: Windows GPU counters, NVML (NVIDIA), IGCL (Intel Arc); per-application attribution
- Per-app GPU selection via the Windows graphics preference (specific GPU, see ADR-0001), journaled and reversible
- "Restart required" only when the app predates the change; detection of apps that pick their GPU themselves
- Application list: running, background, saved, installed programs (Start Menu) and games (Steam, Epic, GOG)
- Autostart option
- Optional game mode for games that ignore the Windows preference (ADR-0002): temporarily disables the unwanted GPU while the game runs, always re-enables it
- UI in English, German, Spanish and French; language selectable in the tray menu
- Click on "GPU usage of the application" expands/collapses the per-GPU breakdown (previously only via `P`)

### Fixed
- Overlay was capped at 2/3 of the screen height, squeezing the GPU cards when the status text wrapped onto several lines
- Long program paths were clipped next to the header buttons instead of being shortened with "…"
- The Microsoft Basic Display Adapter (PCs without a GPU driver, virtual machines) was listed as a GPU; implausible PCI locations are now rejected
- CUDA/OptiX load (e.g. Blender Cycles) was shown as 0 % because Windows' engine counters have no compute engine for NVIDIA; utilization now uses the maximum of all sources and NVML compute processes
