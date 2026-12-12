# SlantSolver.Sparx

A local-first learning workspace for Sparx Maths, Sparx Reader and Sparx Science.

## Architecture
- **GitHub Pages** hosts the responsive HTML/CSS/JavaScript dashboard.
- **Chromebook companion** is a Python API at `127.0.0.1:8765` for local OCR, admin authentication and future subject engines.
- GitHub Pages cannot run Python. Both parts are needed for companion features, including the password-protected command console.

## Publish the website
1. Open repository **Settings → Pages**.
2. Select **GitHub Actions** as the deployment source.
3. The workflow at `.github/workflows/pages.yml` deploys on pushes to `main`.
4. Open the Pages URL shown in Settings → Pages. Expected: https://kdbroskii-droid.github.io/SLANTSOLVER/

## Start on the Chromebook
In the Linux terminal:
```bash
cd companion
chmod +x start.sh
./start.sh
```
Keep the terminal open. First run creates a virtual environment and installs Python packages. For OCR, also install Tesseract:
```bash
sudo apt update
sudo apt install -y tesseract-ocr
```

## Set the command-console password
Set a password in the same terminal before starting the companion:
```bash
export SLANTSOLVER_ADMIN_PASSWORD='choose-a-long-unique-password'
./start.sh
```
Replace the example with your own password. Do not put the password in `app.js`, HTML, GitHub commits, or a public file. The companion checks it and issues a temporary administrator token. If you close the terminal or restart the companion, set the variable again. Use a long unique password and do not share it.

Open the **⌘** button in the top bar, enter the password, then type commands in the terminal.

## Command list
| Command | Action |
|---|---|
| `/help` | List commands |
| `/status` | Show companion and task status |
| `/FStop` | Cancel SlantSolver jobs, clear the result and pause new tasks |
| `/FSTall` | Cancel all active SlantSolver tasks while keeping the current result |
| `/OCRStop` | Cancel the current OCR request |
| `/pause` | Pause new analysis and OCR tasks |
| `/resume` | Resume task processing |
| `/clear` | Clear terminal output |
| `/clearall` | Clear current inputs, image and result |
| `/maths`, `/reader`, `/science` | Switch workspace |
| `/version` | Show app version |
| `/logout` | End administrator session |

**Scope:** these commands control SlantSolver only. A browser website cannot force-close other tabs, terminate other apps, or stop operating-system processes. `/FSTall` cancels requests started by this SlantSolver page; it does not affect other websites.

## Current foundation
- Responsive dashboard with Maths, Reader and Science modes.
- Rebranded as SlantSolver.Sparx.
- Password-authenticated administrator command console.
- Companion-side password verification; password is not stored in frontend files.
- Cancel controls for SlantSolver analysis and OCR requests.
- Saved speed and companion URL preferences.
- Screenshot upload and local Tesseract OCR when installed.
- Reader passage input scoped to the current session.
- Honest low-confidence responses rather than fabricated answers.

## Still to build
The subject-specific reasoning engines, persistent passage-session manager, browser launch workflow, diagram understanding and automated tests are not implemented yet. The current analysis endpoint explicitly reports that reasoning is not configured.

## Security
The companion binds to loopback only. Do not expose port 8765 publicly. Do not enter Sparx credentials into SlantSolver. Keep the admin password private. The command console controls this app only. Review OCR output for errors. The user remains in control of their homework session and submissions.
