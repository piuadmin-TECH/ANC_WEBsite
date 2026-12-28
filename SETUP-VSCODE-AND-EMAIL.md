# AlphaNode website: run in VS Code + working email

## What changed in this version
- Home page hero is the same as the live site (GitHub main): cream background, the two Rajasthani video clips, and the original turning earth.
- Everything else is the updated version: Apply Now, careers form, India map, services, working email via SMTP.

## Run in VS Code (Windows)
1. Install Python 3.12+ from python.org (tick "Add Python to PATH") and VS Code.
2. Unzip, then in VS Code: File > Open Folder > `ANC_WEBsite-main`. Install the recommended extensions when asked.
3. Open Terminal > New Terminal and run:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   python app.py
   ```
   If PowerShell blocks activation, run once: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`
4. Open http://127.0.0.1:5000
   You can also press F5 ("Run AlphaNode Flask Website").

## Make the contact and Apply forms send real email
Without SMTP details, form messages are only saved to `local_submissions.log`.

### Gmail / Google Workspace (recommended)
1. In the Google account that will send the mail, turn on 2-Step Verification.
2. Go to https://myaccount.google.com/apppasswords, create an App Password named "Website", copy the 16 characters.
3. Edit `.env` in the project folder:
   ```
   SMTP_HOST=smtp.gmail.com
   SMTP_PORT=465
   SMTP_USER=your-sending-address@alphanc.in
   SMTP_PASSWORD=abcdefghijklmnop
   CONTACT_TO=contact@alphanc.in
   SITE_EMAIL=admin@alphanc.in
   SECRET_KEY=any-long-random-text
   ```
   (App password without spaces.)
4. Stop the app (Ctrl+C) and run `python app.py` again. Submit the contact form: the mail goes to CONTACT_TO, and Reply-To is the visitor's address.

### Other providers
- Zoho Mail: `SMTP_HOST=smtp.zoho.in`, `SMTP_PORT=465`
- Microsoft 365 / Outlook: `SMTP_HOST=smtp.office365.com`, `SMTP_PORT=587` (SMTP AUTH must be enabled for the mailbox)
- Hostinger: `SMTP_HOST=smtp.hostinger.com`, `SMTP_PORT=465`

### On Vercel (live site)
`.env` is not uploaded. In Vercel: Project > Settings > Environment Variables, add the same keys (SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, CONTACT_TO, SITE_EMAIL, SECRET_KEY), then redeploy.

Never share or commit `.env` with a real password (it is already in .gitignore).
