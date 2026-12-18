# AlphaNode Consultancy LLP – Website

A Python (Flask) website with: Home, Contact (with working form), Privacy Policy,
Terms of Service and Data Deletion pages – everything Meta asks for.

**Primary host:** [Vercel Hobby](https://vercel.com/docs/plans/hobby) (free).  
Static assets (CSS, JS, GIFs, images) live in `public/static/` and are served by Vercel’s CDN. Jinja templates and `app.py` stay at the repo root.

## Pages
| Page | Address |
|---|---|
| Home | `/` |
| About | `/about` |
| Careers | `/careers` |
| Contact | `/contact` |
| Privacy Policy (give this to Meta) | `/privacy-policy` |
| Data Deletion Instructions (give this to Meta) | `/data-deletion` |
| Terms of Service (give this to Meta) | `/terms` |

## Before going live – fill in your details
All company details are filled in, in the `SITE` section at the top of `app.py`.

## Run it on your own computer (optional)
1. Install Python 3.12 from python.org (tick "Add Python to PATH" on Windows).
2. Open a terminal in this folder and run:
   ```
   python -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   python app.py
   ```
3. Open http://127.0.0.1:5000 in your browser.

## Put it online (GitHub + Vercel Hobby)

1. Push this repository to GitHub (already done for `AB-FAIER/alphanode_website-`).
2. Sign up / sign in at [vercel.com](https://vercel.com) with the **Hobby** (free) plan.
3. **Add New Project** → Import the GitHub repo → Framework Preset should detect **Flask** → Deploy.
4. In the project → **Settings → Environment Variables**, add the variables below (Production, and Preview if you want the contact form on preview URLs too). Redeploy after saving secrets.
5. Your site will be live at `https://<project-name>.vercel.app`.

### Required / recommended environment variables

| Name | Required? | Purpose |
|---|---|---|
| `SECRET_KEY` | Recommended | Flask session/flash signing. Use a long random string. |
| `SITE_EMAIL` | Optional | Overrides general enquiry email (defaults in `app.py`). |
| `CONTACT_TO` | Recommended | Inbox that receives contact-form messages. |
| `SMTP_HOST` | Required for email | e.g. `smtp.gmail.com` |
| `SMTP_PORT` | Optional | Defaults to `465` (SSL). |
| `SMTP_USER` | Required for email | Full mailbox address used to send. |
| `SMTP_PASSWORD` | Required for email | App password (not your normal login). |

Do not commit secret values. Set them only in the Vercel dashboard (or `vercel env`).

## Connect your custom domain later
1. In Vercel: Project → **Settings → Domains** → add `alphanc.in` and `www.alphanc.in`.
2. Vercel shows the DNS records to add at your domain registrar / Cloudflare.
3. Wait for DNS (often minutes; can take longer). Vercel provisions HTTPS automatically on Hobby.

## Making changes later
Edit on GitHub or push a branch → Vercel creates a Preview deployment. Merging to the production branch updates the live site.

## Hobby plan notes (honest)
- The Flask app runs as a **serverless function** (Fluid compute). Idle traffic can mean a short **cold start**.
- Hero GIFs (`hero-1.gif` / `hero-2.gif`) are ~3 MB each; they are under `public/static/` so the **CDN** serves them (avoids the ~4.5 MB function response limit).
- Hobby includes free monthly quotas (CPU, invocations, bandwidth). Stay within them for a small company site.

## Optional: Render blueprint
`render.yaml` remains for anyone still using Render, but **Vercel is the supported path**. Prefer the steps above.

## Adding features later
- Database (client logins, saved enquiries, research archive): add Flask-SQLAlchemy + a free Postgres (e.g. Neon free tier) if needed.
- User accounts: Flask-Login.
- Interactive charts / dashboards: Chart.js or Plotly in the templates.
- Facebook / Meta API integration: new routes in `app.py` that call the Graph API.
