# SlantSolver

A local-first learning workspace for Sparx Maths, Sparx Reader and Sparx Science.

## Architecture
- **GitHub Pages** hosts the responsive HTML/CSS/JavaScript dashboard.
- **Chromebook companion** is a Python API at `127.0.0.1:8765` for local OCR and future subject engines.
- GitHub Pages cannot run Python. Both parts are needed for local companion features.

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

## Current foundation
- Responsive dashboard and three subject modes.
- Saved speed and companion URL preferences.
- Local companion status check.
- Screenshot upload and local Tesseract OCR when installed.
- Reader passage input scoped to the current session.
- Honest low-confidence responses rather than fabricated answers.

## Still to build
The subject-specific reasoning engines, persistent passage-session manager, browser launch workflow, diagram understanding and automated tests are not implemented yet. The current analysis endpoint explicitly reports that reasoning is not configured.

## Security
The companion binds to loopback only. Do not expose port 8765 publicly. Do not enter Sparx credentials into SlantSolver. Review OCR output for errors. The user remains in control of their homework session and submissions.
