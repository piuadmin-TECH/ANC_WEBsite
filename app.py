"""
AlphaNode Consultancy LLP - company website
---------------------------------------
A Flask web app. To change the firm's details (email, address, etc.)
edit the SITE dictionary below - every page reads from it.
Page wording in English lives in translations.py and translations_new.py.

Run locally:   python app.py        then open http://127.0.0.1:5000
Deploy on Vercel Hobby (primary):  connect this repo in the Vercel dashboard
Optional local prod-style:         gunicorn app:app
"""

import os
import smtplib
from datetime import date, datetime
from email.message import EmailMessage

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory, abort, Response

from translations import DEFAULT_LANGUAGE, TEXT
from translations_new import NEW_EN

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "public", "static")

app = Flask(__name__, template_folder=BASE_DIR, static_folder=None)

PUBLIC_FILES = {
    "style.css", "hero.css", "home.css", "home-demo.css",
    "home-demo.js", "network.js", "globe.js",
    "favicon-96.png", "favicon-192.png", "logo-square.png", "mark.png",
    "og-banner.png", "og-services.png", "og-about.png", "og-careers.png",
    "hero-1.mp4", "hero-2.mp4", "hero-1.webm", "hero-2.webm",
    "hero-1.jpg", "hero-2.jpg",
    "ai-hero-1.jpg", "ai-hero-2.jpg", "ai-command.jpg",
    "live-hero.css", "live-hero.js",
}
PUBLIC_FILES |= {"institutes/%s.png" % n for n in (
    "iitd", "iitm", "iitr", "iitbhu", "nlud", "iimc-cal", "iima", "du", "tiss", "jnu", "iimc-mc",
    "gtu", "pu", "uor", "iitj", "mnit")}


@app.route("/static/<path:filename>", endpoint="static")
def static_files(filename):
    if filename not in PUBLIC_FILES:
        abort(404)
    return send_from_directory(STATIC_DIR, filename, max_age=3600)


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
    "grievance_officer": "Ishaan Agarwal",
    "grievance_email": "admin@alphanc.in",                            # data deletion + complaints
    "policy_effective_date": "18 December 2026",
    "domain": "alphanc.in",
    "url": "https://www.alphanc.in",                                  # main address: sitemap, robots.txt, canonical links
    "google_tag": "G-011X9BF2GE",                                     # Google Analytics Measurement ID
}

# Wording for the home page lives in translations_new.py
TEXT["en"].update(NEW_EN)

SERVICES = ["service1", "service2", "service3"]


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
    return render_template("careers.html", form={})


@app.route("/privacy-policy")
def privacy():
    return render_template("privacy.html")


@app.route("/data-deletion")
def data_deletion():
    return render_template("data_deletion.html")


@app.route("/terms")
def terms():
    return render_template("terms.html")


ASSET_VERSION = (os.environ.get("VERCEL_GIT_COMMIT_SHA") or "v6live")[:8]


@app.url_defaults
def static_asset_version(endpoint, values):
    if endpoint == "static" and values.get("filename", "").endswith((".css", ".js")):
        values.setdefault("v", ASSET_VERSION)


@app.before_request
def drop_trailing_slash():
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
        phone = request.form.get("phone", "").strip()
        inquiry_type = request.form.get("inquiry_type", "Strategy Briefing").strip()
        state_city = request.form.get("state_city", "").strip()
        message = request.form.get("message", "").strip()

        if request.form.get("website"):
            return redirect(url_for("contact"))

        if not name or "@" not in email or not message:
            flash(t("contact.invalid"), "error")
            return render_template("contact.html", form=request.form), 400

        extra_lines = []
        if inquiry_type:
            extra_lines.append(f"Enquiry Type: {inquiry_type}")
        if phone:
            extra_lines.append(f"Phone: {phone}")
        if state_city:
            extra_lines.append(f"Constituency / State / City: {state_city}")
        full_body = ("\n".join(extra_lines) + "\n\n" + message).strip()

        recipient = os.environ.get("CONTACT_TO", SITE["contact_email"])
        status = send_contact_email(name, email, full_body, subject_prefix=inquiry_type or "Website enquiry", to_addr=recipient)
        if status == "sent":
            flash(t("contact.sent"), "success")
        elif status == "logged_local":
            flash("Thank you - your message was saved locally (local_submissions.log). Add SMTP credentials in .env to enable live email delivery.", "success")
        else:
            flash(t("contact.failed", email=SITE["contact_email"]), "error")
        return redirect(url_for("contact"))

    prefill = {
        "state_city": request.args.get("region", ""),
        "inquiry_type": request.args.get("type", "Strategy Briefing"),
    }
    return render_template("contact.html", form=prefill)


@app.route("/apply", methods=["POST"])
def apply_now():
    """Handles the Apply Now online application form on the Careers page."""
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    phone = request.form.get("phone", "").strip()
    role = request.form.get("role", "Research & Data Analysts").strip()
    location = request.form.get("location", "").strip()
    portfolio = request.form.get("portfolio", "").strip()
    message = request.form.get("message", "").strip()

    if request.form.get("website"):
        return redirect(url_for("careers"))

    if not name or "@" not in email or not message:
        flash(t("contact.invalid"), "error")
        return render_template("careers.html", form=request.form), 400

    details = (
        f"Role Applied For: {role}\n"
        f"Phone: {phone or 'Not provided'}\n"
        f"Current City / State: {location or 'Not provided'}\n"
        f"CV / Portfolio Link: {portfolio or 'Not provided'}\n\n"
        f"Applicant Note:\n{message}"
    )
    recipient = os.environ.get("CONTACT_TO", SITE["contact_email"])
    status = send_contact_email(
        name, email, details,
        subject_prefix=f"Application ({role})",
        to_addr=recipient,
    )
    if status == "sent":
        flash("Application submitted! Our team will review your profile and get in touch.", "success")
    elif status == "logged_local":
        flash("Application recorded locally (local_submissions.log)! Configure SMTP in .env for live email delivery.", "success")
    else:
        flash(t("contact.failed", email=SITE["contact_email"]), "error")
    return redirect(url_for("careers") + "#apply-now")


@app.route("/ai-lab")
@app.route("/rajasthan-map")
def removed_pages():
    return redirect(url_for("home"), code=301)


@app.route("/healthz")
def healthz():
    return "ok"


@app.route("/favicon.ico")
@app.route("/apple-touch-icon.png")
def root_icons():
    return send_from_directory(os.path.join(BASE_DIR, "public"), request.path.lstrip("/"), max_age=86400)


@app.route("/robots.txt")
def robots_txt():
    text = "User-agent: *\nAllow: /\nDisallow: /healthz\n\nSitemap: " + SITE["url"] + "/sitemap.xml\n"
    return Response(text, mimetype="text/plain")


@app.route("/sitemap.xml")
def sitemap_xml():
    base = SITE["url"]
    paths = ["/", "/about", "/services", "/careers", "/contact",
             "/privacy-policy", "/terms", "/data-deletion"]
    items = "".join("  <url><loc>%s%s</loc></url>\n" % (base, p) for p in paths)
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + items + '</urlset>\n')
    return Response(xml, mimetype="application/xml")


@app.errorhandler(404)
def not_found(_e):
    return render_template("404.html"), 404


def log_submission_locally(subject, name, sender_email, to_addr, message):
    try:
        log_path = os.path.join(BASE_DIR, "local_submissions.log")
        stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = (
            f"=== [{stamp}] {subject} ===\n"
            f"To: {to_addr}\nFrom: {name} <{sender_email}>\n"
            f"{message}\n{'=' * 48}\n\n"
        )
        with open(log_path, "a", encoding="utf-8") as lf:
            lf.write(entry)
        return True
    except OSError:
        return False


def send_contact_email(name, sender_email, message, subject_prefix="Website enquiry", to_addr=None):
    host = os.environ.get("SMTP_HOST", "").strip()
    user = os.environ.get("SMTP_USER", "").strip()
    password = os.environ.get("SMTP_PASSWORD", "").strip()
    port = int(os.environ.get("SMTP_PORT", "465"))
    destination = to_addr or os.environ.get("CONTACT_TO", SITE["contact_email"])
    subject = f"{subject_prefix} from {name}"

    placeholder_creds = user in ("", "your-email@alphanc.in") or password in ("", "your-16-char-app-password")
    if not (host and user and password) or placeholder_creds:
        app.logger.warning("Form submission (SMTP not configured): %s <%s> -> %s: %s",
                           name, sender_email, destination, message)
        is_serverless = bool(os.environ.get("VERCEL"))
        if not is_serverless and log_submission_locally(subject, name, sender_email, destination, message):
            return "logged_local"
        return "failed"

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = user
    msg["To"] = destination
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
        log_submission_locally(subject, name, sender_email, destination, message)
        return "sent"
    except Exception:
        app.logger.exception("Failed to send email via SMTP")
        return "failed"


if __name__ == "__main__":
    app.run(debug=True)
