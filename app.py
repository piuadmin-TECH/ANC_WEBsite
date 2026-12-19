"""
AlphaNode Consultancy LLP - company website
---------------------------------------
A small Flask web app. To change the firm's details (email, address, etc.)
edit the SITE dictionary below - every page reads from it.
Page wording in English and Hindi lives in translations.py.

Run locally:   python app.py        then open http://127.0.0.1:5000
Deploy on Vercel Hobby (primary):  connect this repo in the Vercel dashboard
Optional local prod-style:         gunicorn app:app
"""

import os
import smtplib
from datetime import date
from email.message import EmailMessage

from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory, abort, Response

from translations import DEFAULT_LANGUAGE, TEXT
from translations_new import NEW_EN

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# CSS/JS/images live under public/static so Vercel serves them from the CDN.
# Locally, Flask still serves the same /static/... URLs from this folder.
STATIC_DIR = os.path.join(BASE_DIR, "public", "static")

# Pages (.html) stay next to app.py (Jinja templates). Only PUBLIC_FILES are
# downloadable via the /static route when Flask serves them locally.
app = Flask(__name__, template_folder=BASE_DIR, static_folder=None)

PUBLIC_FILES = {"style.css", "hero.css", "home.css", "home-demo.css", "home-demo.js", "network.js", "globe.js",
                "favicon.png", "favicon-48.png", "favicon-96.png", "favicon-192.png", "logo-square.png", "mark.png", "og-banner.png", "og-services.png", "og-about.png", "og-careers.png",
                "hero-1.mp4", "hero-2.mp4", "hero-1.webm", "hero-2.webm", "hero-1.jpg", "hero-2.jpg"}
# Institute logos shown under "Our Team's Background" on the home page.
PUBLIC_FILES |= {"institutes/%s.png" % n for n in (
    "iitd", "iitm", "iitr", "iitbhu", "nlud", "iimc-cal", "iima", "du", "tiss", "jnu", "iimc-mc",
    "gtu", "pu", "uor", "iitj", "mnit")}


@app.route("/static/<path:filename>", endpoint="static")
def static_files(filename):
    if filename not in PUBLIC_FILES:
        abort(404)
    return send_from_directory(STATIC_DIR, filename, max_age=3600)
# Secret key protects form submissions. Set SECRET_KEY on your host;
# the fallback is only for running on your own computer.
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")

# ---------------------------------------------------------------------------
# EDIT THESE DETAILS - they appear across the whole website
# ---------------------------------------------------------------------------
SITE = {
    "name": "AlphaNode Consultancy LLP",
    "tagline": "Data-driven political research and analytics",
    "email": os.environ.get("SITE_EMAIL", "admin@alphanc.in"),       # general enquiries (legal pages)
    "contact_email": "contact@alphanc.in",                            # Contact page + footer
    "phone": "+91 93588 69445",
    "phone_link": "+919358869445",
    "address_lines": [
        "Sudarshanpura",
        "Bais Godam",
        "Jaipur, Rajasthan 302006, India",
    ],
    "city": "Jaipur, Rajasthan",
    "legal_name": "AlphaNode Consultancy LLP",
    "careers_email": "hr@alphanc.in",
    "grievance_officer": "Ishaan Agarwal",
    "grievance_email": "admin@alphanc.in",                        # data deletion + complaints
    "policy_effective_date": "18 December 2026",
    "domain": "alphanc.in",
    "url": "https://www.alphanc.in",                                  # main address: sitemap, robots.txt, canonical links
    "google_tag": "G-011X9BF2GE",                                     # Google Analytics Measurement ID (public, not a secret)
    "linkedin": "https://www.linkedin.com/company/alpha-node-consultancy/",
}

# Wording for the home page lives in translations_new.py
TEXT["en"].update(NEW_EN)

# Service titles and descriptions are in translations.py (service1 ... service3)
SERVICES = ["service1", "service2", "service3"]

# ---------------------------------------------------------------------------
# Wording (English only)
# ---------------------------------------------------------------------------
def t(key, **values):
    """Return the text for `key` from translations.py."""
    text = TEXT[DEFAULT_LANGUAGE].get(key, key)
    return text.format(**values) if values else text


@app.context_processor
def inject_globals():
    """Make SITE, the current year and the wording helper available in every template."""
    return {"site": SITE, "year": date.today().year, "t": t, "lang": DEFAULT_LANGUAGE}


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/services")
def services():
    return render_template("services.html")


@app.route("/careers")
def careers():
    return render_template("careers.html")


@app.route("/privacy-policy")
def privacy():
    return render_template("privacy.html")


@app.route("/data-deletion")
def data_deletion():
    return render_template("data_deletion.html")


@app.route("/terms")
def terms():
    return render_template("terms.html")


# Stylesheets and scripts get "?v=<release>" so browsers can keep them
# cached for a long time yet still pick up changes after each release.
ASSET_VERSION = (os.environ.get("VERCEL_GIT_COMMIT_SHA") or "dev")[:8]


@app.url_defaults
def static_asset_version(endpoint, values):
    if endpoint == "static" and values.get("filename", "").endswith((".css", ".js")):
        values.setdefault("v", ASSET_VERSION)


@app.before_request
def drop_trailing_slash():
    # /about/ -> /about (keeps one address per page)
    path = request.path
    if path != "/" and path.endswith("/"):
        target = path.rstrip("/") or "/"
        qs = request.query_string.decode()
        return redirect(target + ("?" + qs if qs else ""), code=308)


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        message = request.form.get("message", "").strip()
        # Simple spam trap: real people leave this hidden field empty
        if request.form.get("website"):
            return redirect(url_for("contact"))

        if not name or "@" not in email or not message:
            flash(t("contact.invalid"), "error")
            return render_template("contact.html", form=request.form), 400

        if send_contact_email(name, email, message):
            flash(t("contact.sent"), "success")
        else:
            flash(t("contact.failed", email=SITE["contact_email"]), "error")
        return redirect(url_for("contact"))

    return render_template("contact.html", form={})


@app.route("/ai-lab")
@app.route("/rajasthan-map")
def removed_pages():
    """The AI Lab and Rajasthan map pages were taken down (Dec 2026); old links go to the home page."""
    return redirect(url_for("home"), code=301)


@app.route("/healthz")
def healthz():
    """Used by the hosting service to check the site is running."""
    return "ok"


@app.route("/favicon.ico")
@app.route("/apple-touch-icon.png")
def root_icons():
    """Site icons at the addresses browsers and Google look for first.
    On Vercel these files are served straight from public/."""
    return send_from_directory(os.path.join(BASE_DIR, "public"), request.path.lstrip("/"), max_age=86400)


@app.route("/robots.txt")
def robots_txt():
    """Tells search engines they may index the site and where the sitemap is."""
    text = "User-agent: *\nAllow: /\nDisallow: /healthz\n\nSitemap: " + SITE["url"] + "/sitemap.xml\n"
    return Response(text, mimetype="text/plain")


@app.route("/sitemap.xml")
def sitemap_xml():
    """Lists the public pages for search engines. Always uses the main address in SITE["url"]."""
    base = SITE["url"]  # always the main address, whichever address the visitor used
    paths = ["/", "/about", "/services", "/careers", "/contact",
             "/privacy-policy", "/terms", "/data-deletion"]
    items = "".join("  <url><loc>%s%s</loc></url>\n" % (base, p) for p in paths)
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + items + '</urlset>\n')
    return Response(xml, mimetype="application/xml")


@app.errorhandler(404)
def not_found(_e):
    return render_template("404.html"), 404


# ---------------------------------------------------------------------------
# Email sending for the contact form
# Set these on your host: SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD
# (Google Workspace / Gmail: smtp.gmail.com, port 465, use an App Password)
# ---------------------------------------------------------------------------
def send_contact_email(name, sender_email, message):
    host = os.environ.get("SMTP_HOST")
    user = os.environ.get("SMTP_USER")
    password = os.environ.get("SMTP_PASSWORD")
    port = int(os.environ.get("SMTP_PORT", "465"))

    if not (host and user and password):
        # Email not configured yet - log it so nothing is silently lost
        app.logger.warning("Contact form (email not configured): %s <%s>: %s",
                           name, sender_email, message)
        return False

    msg = EmailMessage()
    msg["Subject"] = f"Website enquiry from {name}"
    msg["From"] = user
    msg["To"] = os.environ.get("CONTACT_TO", "contact@alphanc.in")
    msg["Reply-To"] = sender_email
    msg.set_content(f"Name: {name}\nEmail: {sender_email}\n\n{message}")

    try:
        if port == 465:
            with smtplib.SMTP_SSL(host, port, timeout=15) as server:
                server.login(user, password)
                server.send_message(msg)
        else:
            with smtplib.SMTP(host, port, timeout=15) as server:
                server.starttls()
                server.login(user, password)
                server.send_message(msg)
        return True
    except Exception:
        app.logger.exception("Failed to send contact email")
        return False


if __name__ == "__main__":
    app.run(debug=True)
