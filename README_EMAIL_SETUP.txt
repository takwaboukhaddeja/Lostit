LOSTIT PRIVATE CLAIM CONTACT — SETUP

The email feature sends a message only when:
- the logged-in user is the claimant who submitted the claim; and
- the claim status is Accepted or Rejected.

The finder email is read from the finder's existing User.email field. It is never
rendered in the page. The email is sent from the configured Lostit sender address,
with the claimant's registered email in Reply-To. This avoids spoofing the sender.

Configure these environment variables before starting Flask:

SMTP_HOST       SMTP server hostname (example: smtp.gmail.com)
SMTP_PORT       SMTP port (usually 587 for STARTTLS or 465 for SSL)
SMTP_USERNAME   SMTP account username
SMTP_PASSWORD   SMTP password or provider app password
SMTP_FROM_EMAIL Verified sender address for Lostit
SMTP_USE_TLS    true for STARTTLS (default true)
SMTP_USE_SSL    true only for implicit SSL (default false)

For a Gmail account, use a Google App Password if Google requires one; do not use
your normal account password. Keep credentials private and never commit them to Git.

PowerShell example for the current terminal session (replace the example values):

$env:SMTP_HOST = "smtp.gmail.com"
$env:SMTP_PORT = "587"
$env:SMTP_USERNAME = "your-sender@gmail.com"
$env:SMTP_PASSWORD = "your-app-password"
$env:SMTP_FROM_EMAIL = "your-sender@gmail.com"
$env:SMTP_USE_TLS = "true"
$env:SMTP_USE_SSL = "false"

If SMTP is not configured, the app remains usable, but sending a contact message
will show a friendly error and will not expose the finder's email address.

No new database columns are required. Existing users' registered email addresses
are reused. The existing database should be backed up before replacing project files.
