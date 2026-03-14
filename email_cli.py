#!/usr/bin/env python3
"""
Email CLI for agents - Read, draft, and send emails via Gmail IMAP/SMTP.

Usage:
    email-cli.py unread                    # Get unread count
    email-cli.py list [limit]              # List recent emails
    email-cli.py send <to> <subject> <body>  # Send email
    email-cli.py draft <to> <subject> <body> # Show draft (don't send)

Environment variables:
    IMAP_PASSWORD: App-specific password for IMAP (reading)
    SMTP_PASSWORD: App-specific password for SMTP (sending)
    EMAIL_ADDRESS: Your Gmail address (default: edwards.lukec@gmail.com)
"""

import os
import sys
import ssl
import smtplib
import imaplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# Config
EMAIL = os.environ.get("EMAIL_ADDRESS", "edwards.lukec@gmail.com")
IMAP_SERVER = "imap.gmail.com"
SMTP_SERVER = "smtp.gmail.com"
IMAP_PORT = 993
SMTP_PORT = 587

def get_passwords():
    """Get IMAP and SMTP passwords from environment."""
    imap_pw = os.environ.get("IMAP_PASSWORD")
    smtp_pw = os.environ.get("SMTP_PASSWORD")
    
    if not imap_pw or not smtp_pw:
        print("Error: IMAP_PASSWORD and SMTP_PASSWORD must be set", file=sys.stderr)
        sys.exit(1)
    
    return imap_pw, smtp_pw

def cmd_unread():
    """Get unread email count."""
    imap_pw, _ = get_passwords()
    
    try:
        mail = imaplib.IMAP4_SSL(IMAP_SERVER)
        mail.login(EMAIL, imap_pw)
        mail.select("INBOX")
        
        # Search for unseen emails
        _, data = mail.search(None, "UNSEEN")
        unread_count = len(data[0].split()) if data[0] else 0
        
        print(f"Unread: {unread_count}")
        mail.logout()
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

def cmd_list(limit=10):
    """List recent emails."""
    imap_pw, _ = get_passwords()
    
    try:
        mail = imaplib.IMAP4_SSL(IMAP_SERVER)
        mail.login(EMAIL, imap_pw)
        mail.select("INBOX")
        
        # Fetch recent emails
        _, data = mail.search(None, "ALL")
        email_ids = data[0].split()
        
        # Get most recent
        for email_id in email_ids[-limit:]:
            _, msg_data = mail.fetch(email_id, "(RFC822)")
            for response_part in msg_data:
                if isinstance(response_part, tuple):
                    msg = response_part[1]
                    # Parse headers
                    from_header = ""
                    subject = ""
                    date = ""
                    for line in msg.decode().split('\n'):
                        if line.startswith("From:"):
                            from_header = line[5:].strip()
                        elif line.startswith("Subject:"):
                            subject = line[8:].strip()
                        elif line.startswith("Date:"):
                            date = line[5:].strip()
                    
                    # Get preview (first 100 chars of body)
                    preview = "[body]"
                    if "Content-Type: text/plain" in msg.decode():
                        try:
                            body_start = msg.decode().find("\n\n") + 2
                            preview = msg.decode()[body_start:body_start+100].replace("\n", " ")
                        except:
                            pass
                    
                    print(f"[{email_id.decode()}] {from_header}")
                    print(f"  Subject: {subject}")
                    print(f"  Date: {date}")
                    print(f"  Preview: {preview[:80]}...")
                    print()
        
        mail.logout()
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

def cmd_send(to, subject, body):
    """Send an email."""
    _, smtp_pw = get_passwords()
    
    try:
        msg = MIMEMultipart()
        msg["From"] = EMAIL
        msg["To"] = to
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))
        
        # Connect to SMTP and send
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL, smtp_pw)
        server.sendmail(EMAIL, to, msg.as_string())
        server.quit()
        
        print(f"Sent email to {to}")
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

def cmd_draft(to, subject, body):
    """Show draft (don't send)."""
    print(f"=== DRAFT (not sent) ===")
    print(f"To: {to}")
    print(f"Subject: {subject}")
    print(f"Body:")
    print(body)
    print(f"========================")
    print("Use 'send' command to actually send this.")

def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    cmd = sys.argv[1]
    
    if cmd == "unread":
        cmd_unread()
    elif cmd == "list":
        limit = int(sys.argv[2]) if len(sys.argv) > 2 else 10
        cmd_list(limit)
    elif cmd == "send":
        if len(sys.argv) < 5:
            print("Usage: email-cli.py send <to> <subject> <body>", file=sys.stderr)
            sys.exit(1)
        # Join remaining args as body (in case it has spaces)
        cmd_send(sys.argv[2], sys.argv[3], " ".join(sys.argv[4:]))
    elif cmd == "draft":
        if len(sys.argv) < 5:
            print("Usage: email-cli.py draft <to> <subject> <body>", file=sys.stderr)
            sys.exit(1)
        cmd_draft(sys.argv[2], sys.argv[3], " ".join(sys.argv[4:]))
    else:
        print(f"Unknown command: {cmd}", file=sys.stderr)
        print(__doc__)
        sys.exit(1)

if __name__ == "__main__":
    main()