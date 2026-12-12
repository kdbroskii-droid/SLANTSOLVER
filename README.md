# SlantSolver.Sparx

A local-first learning workspace for Maths, Reader and Science.

## Architecture
- **GitHub Pages** hosts the responsive HTML/CSS/JavaScript dashboard.
- **Chromebook companion** runs the Python API at `127.0.0.1:8765`.
- The companion provides local question analysis, OCR, admin authentication and the command console. GitHub Pages alone cannot run the Python engine.

## Publish the website
1. Open repository **Settings → Pages**.
2. Select **GitHub Actions** as the deployment source.
3. The workflow at `.github/workflows/pages.yml` deploys on pushes to `main`.
4. Open the Pages URL shown in Settings → Pages. Expected: https://kdbroskii-droid.github.io/SLANTSOLVER/

## Start on the Chromebook
In the Linux terminal, from the repository folder:
```bash
cd companion
chmod +x start.sh
./start.sh
```
The first run creates a virtual environment and installs the dependencies, including SymPy for Maths. Keep the terminal open while using the site.

For screenshot OCR, install Tesseract once:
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
Replace the example with your own unique password. Do not put it in `app.js`, HTML, GitHub commits or a public file. The companion checks it and issues a temporary administrator token. If you close the terminal or restart the companion, set the variable again.

## Question-solving engine

The engine runs locally and does not require an API key or internet connection after dependencies have installed.

- **Maths:** arithmetic and order of operations, simple linear equations in `x`, percentages, ratio sharing, mean/median/range, rectangle area/perimeter and circle area/circumference.
- **Reader:** searches the passage supplied for relevant sentences and returns possible evidence. It does not claim to replace full literary interpretation.
- **Science:** provides concise explanations for selected core topics, including photosynthesis, respiration, osmosis, diffusion, natural selection, atomic structure, bonding, density, forces, electricity, energy and ecosystems.
- **OCR:** extracts text from an uploaded screenshot when Pillow, pytesseract and the Tesseract system package are installed.

The engine deliberately reports when it cannot confidently solve a question. It is not a general-purpose AI tutor: advanced algebra, unfamiliar word problems, complex diagrams, broad literary analysis and Science topics outside its built-in reference may not be supported. Always check extracted text and working against your class materials.

## Command console
Open the **⌘** button in the top bar, authenticate, then enter commands.

| Command | Action |
|---|---|
| `/help` | List commands |
| `/status` | Show companion and task status |
| `/FStop` | Cancel SlantSolver jobs, clear the result and pause new tasks |
| `/FSTall` | Cancel active SlantSolver requests while keeping the current result |
| `/OCRStop` | Cancel the current OCR request |
| `/pause` | Pause new analysis and OCR tasks |
| `/resume` | Resume task processing |
| `/clear` | Clear terminal output |
| `/clearall` | Clear current inputs, image and result |
| `/maths`, `/reader`, `/science` | Switch workspace |
| `/version` | Show app version |
| `/logout` | End administrator session |

These commands control SlantSolver only. A browser website cannot force-close other tabs, terminate other apps or stop operating-system processes.

## Tests
From the `companion` directory, with its virtual environment active:
```bash
python -m unittest -v
```

## Security and privacy
The companion binds to loopback only. Do not expose port 8765 publicly. Do not enter Sparx credentials into SlantSolver. Keep the admin password private. Text sent to the local companion is processed on the Chromebook; the static website is hosted by GitHub Pages.
