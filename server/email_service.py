"""
Email notification service using Gmail SMTP.
Sends registration, entry, and exit confirmation emails.

Configuration (server/.env):
  SMTP_EMAIL       - Gmail address used as the sender  (e.g. yourname@gmail.com)
  SMTP_APP_PASSWORD - 16-character Gmail App Password   (not your regular password)
  SMTP_SERVER      - SMTP host  (default: smtp.gmail.com)
  SMTP_PORT        - SMTP port  (default: 587 for STARTTLS)

Errors are logged to the application logger and never propagate to the caller,
so a misconfigured or unavailable mail server cannot crash the API.
"""
import logging
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("smart_visitor.email")

SMTP_EMAIL = os.getenv("SMTP_EMAIL", "").strip()
SMTP_APP_PASSWORD = os.getenv("SMTP_APP_PASSWORD", "").strip()
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com").strip()
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))


def _send_email(to_email: str, subject: str, body_plain: str, body_html: str | None = None) -> bool:
    """
    Open an SMTP connection with STARTTLS and send a single email.

    Parameters
    ----------
    to_email    : Recipient email address.
    subject     : Email subject line.
    body_plain  : Plain-text fallback body.
    body_html   : Optional HTML body. When provided the email becomes multipart/alternative.

    Returns
    -------
    True  – email delivered successfully.
    False – credentials not configured or SMTP error (details logged).
    """
    if not SMTP_EMAIL or not SMTP_APP_PASSWORD:
        logger.warning(
            "SMTP credentials not configured (SMTP_EMAIL / SMTP_APP_PASSWORD missing). "
            "Skipping email to <%s>.",
            to_email,
        )
        return False

    try:
        msg = MIMEMultipart("alternative")
        msg["From"] = f"Smart Visitor System <{SMTP_EMAIL}>"
        msg["To"] = to_email
        msg["Subject"] = subject

        # Plain-text part (always attached first as fallback)
        msg.attach(MIMEText(body_plain, "plain", "utf-8"))

        # HTML part (optional – renders if the client supports it)
        if body_html:
            msg.attach(MIMEText(body_html, "html", "utf-8"))

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=10) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(SMTP_EMAIL, SMTP_APP_PASSWORD)
            server.send_message(msg)

        logger.info(
            "Email sent successfully | To: <%s> | Subject: %s", to_email, subject
        )
        return True

    except smtplib.SMTPAuthenticationError:
        logger.error(
            "SMTP authentication failed for %s. "
            "Make sure SMTP_APP_PASSWORD is a valid Gmail App Password "
            "(16 characters, generated at https://myaccount.google.com/apppasswords).",
            SMTP_EMAIL,
        )
    except smtplib.SMTPException as exc:
        logger.error("SMTP error while sending to <%s>: %s", to_email, exc)
    except OSError as exc:
        logger.error(
            "Network error while connecting to %s:%s – %s", SMTP_SERVER, SMTP_PORT, exc
        )
    except Exception as exc:  # pylint: disable=broad-except
        logger.error("Unexpected error sending email to <%s>: %s", to_email, exc)

    return False


# ---------------------------------------------------------------------------
# Public helpers
# ---------------------------------------------------------------------------

def send_registration_email(to_email: str, name: str, visitor_id: str) -> bool:
    """Send a registration-confirmation email after a visitor signs up."""
    subject = "✅ Visitor Registration Successful – Smart Visitor System"

    body_plain = (
        f"Hello {name},\n\n"
        f"Your registration was completed successfully.\n\n"
        f"  Visitor ID : {visitor_id}\n\n"
        f"Please present your face at the entry camera when you arrive.\n\n"
        f"Thank you,\n"
        f"Smart Visitor Management System"
    )

    body_html = f"""
    <html><body style="font-family:Arial,sans-serif;color:#333;max-width:520px;margin:0 auto">
      <div style="background:#2563eb;padding:24px;border-radius:8px 8px 0 0;text-align:center">
        <h2 style="color:#fff;margin:0">Smart Visitor System</h2>
      </div>
      <div style="background:#f8faff;padding:28px;border-radius:0 0 8px 8px;border:1px solid #e2e8f0">
        <p style="font-size:16px">Hello <strong>{name}</strong>,</p>
        <p>Your registration was completed <span style="color:#16a34a;font-weight:bold">successfully</span>. 🎉</p>
        <table style="background:#fff;border:1px solid #e2e8f0;border-radius:6px;padding:16px;width:100%;margin:16px 0">
          <tr><td style="color:#64748b;padding:6px 0">Visitor ID</td>
              <td style="font-weight:bold;font-family:monospace">{visitor_id}</td></tr>
        </table>
        <p style="color:#475569;font-size:14px">
          Please present your face at the entry camera when you arrive.
        </p>
        <hr style="border:none;border-top:1px solid #e2e8f0;margin:20px 0">
        <p style="color:#94a3b8;font-size:12px;text-align:center">
          Smart Visitor Management System
        </p>
      </div>
    </body></html>
    """

    result = _send_email(to_email, subject, body_plain, body_html)
    if not result:
        logger.warning(
            "Registration confirmation email could NOT be delivered to <%s>.", to_email
        )
    return result


def send_entry_email(to_email: str, name: str, entry_time: str) -> bool:
    """Send an entry-notification email when a visitor checks in."""
    subject = "🚪 Entry Recorded – Smart Visitor System"

    body_plain = (
        f"Hello {name},\n\n"
        f"Your entry has been recorded successfully.\n\n"
        f"  Entry Time : {entry_time}\n\n"
        f"Welcome! We hope you have a great visit.\n\n"
        f"Smart Visitor Management System"
    )

    body_html = f"""
    <html><body style="font-family:Arial,sans-serif;color:#333;max-width:520px;margin:0 auto">
      <div style="background:#2563eb;padding:24px;border-radius:8px 8px 0 0;text-align:center">
        <h2 style="color:#fff;margin:0">Smart Visitor System</h2>
      </div>
      <div style="background:#f8faff;padding:28px;border-radius:0 0 8px 8px;border:1px solid #e2e8f0">
        <p style="font-size:16px">Hello <strong>{name}</strong>,</p>
        <p>Your <span style="color:#2563eb;font-weight:bold">entry</span> has been recorded successfully.</p>
        <table style="background:#fff;border:1px solid #e2e8f0;border-radius:6px;padding:16px;width:100%;margin:16px 0">
          <tr><td style="color:#64748b;padding:6px 0">Entry Time</td>
              <td style="font-weight:bold">{entry_time}</td></tr>
        </table>
        <p style="color:#475569;font-size:14px">Welcome! We hope you have a great visit. 😊</p>
        <hr style="border:none;border-top:1px solid #e2e8f0;margin:20px 0">
        <p style="color:#94a3b8;font-size:12px;text-align:center">
          Smart Visitor Management System
        </p>
      </div>
    </body></html>
    """

    result = _send_email(to_email, subject, body_plain, body_html)
    if not result:
        logger.warning(
            "Entry notification email could NOT be delivered to <%s>.", to_email
        )
    return result


def send_exit_email(to_email: str, name: str, exit_time: str) -> bool:
    """Send an exit-notification email when a visitor checks out."""
    subject = "👋 Exit Recorded – Smart Visitor System"

    body_plain = (
        f"Hello {name},\n\n"
        f"Your exit has been recorded successfully.\n\n"
        f"  Exit Time : {exit_time}\n\n"
        f"Thank you for visiting! We look forward to seeing you again.\n\n"
        f"Smart Visitor Management System"
    )

    body_html = f"""
    <html><body style="font-family:Arial,sans-serif;color:#333;max-width:520px;margin:0 auto">
      <div style="background:#2563eb;padding:24px;border-radius:8px 8px 0 0;text-align:center">
        <h2 style="color:#fff;margin:0">Smart Visitor System</h2>
      </div>
      <div style="background:#f8faff;padding:28px;border-radius:0 0 8px 8px;border:1px solid #e2e8f0">
        <p style="font-size:16px">Hello <strong>{name}</strong>,</p>
        <p>Your <span style="color:#dc2626;font-weight:bold">exit</span> has been recorded successfully.</p>
        <table style="background:#fff;border:1px solid #e2e8f0;border-radius:6px;padding:16px;width:100%;margin:16px 0">
          <tr><td style="color:#64748b;padding:6px 0">Exit Time</td>
              <td style="font-weight:bold">{exit_time}</td></tr>
        </table>
        <p style="color:#475569;font-size:14px">
          Thank you for visiting! We look forward to seeing you again. 👋
        </p>
        <hr style="border:none;border-top:1px solid #e2e8f0;margin:20px 0">
        <p style="color:#94a3b8;font-size:12px;text-align:center">
          Smart Visitor Management System
        </p>
      </div>
    </body></html>
    """

    result = _send_email(to_email, subject, body_plain, body_html)
    if not result:
        logger.warning(
            "Exit notification email could NOT be delivered to <%s>.", to_email
        )
    return result
