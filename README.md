# AlphaNode Consultancy LLP – Full-Screen Website

A Python (Flask) website featuring:
- **Full-Screen Widescreen Layout**: Edge-to-edge responsive layout spanning 100% of the screen width with balanced alignment and zero blank side margins.
- **White, Metallic Gold, Royal Blue & Obsidian Black Theme**: Keeps the official AlphaNode logo and all core company information.
- **Floating & Clickable Animations**: Floating Indian city/state constellation marquee, levitating hero city nodes, interactive clickable India Operations Map, 3D rotating globe, and interactive node-network page headers.
- **Highlighted `Apply Now` Option**: Highlighted in the header navigation, hero CTA, full-width Careers highlight banner, bottom-right levitating action button, and working online `/careers#apply-now` application portal.
- **Working Email + Local Dev Fallback**: Automatic `.env` loading via `python-dotenv`, SMTP support, and automatic local submission logging (`local_submissions.log`) while testing locally.

## Quick Run in VS Code

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000** in your browser.
