#!/usr/bin/env python3
"""
Email CLI for agents - Read and draft emails via Gmail IMAP.

Usage:
    email-cli.py unread                    # Get unread count
    email-cli.py list [limit]              # List recent emails
    email-cli.py draft <to> <subject> <body> # Save draft to Gmail

Environment variables:
    IMAP_PASSWORD: App-specific password for IMAP (reading)
    EMAIL_ADDRESS: Your Gmail address (default: edwards.lukec@gmail.com)
"""

import os
import sys
import imaplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email import encoders
from email.message import Message

# Config
EMAIL = os.environ.get("EMAIL_ADDRESS", "edwards.lukec@gmail.com")
IMAP_SERVER = "imap.gmail.com"
IMAP_PORT = 993

def get_password():
    """Get IMAP password from environment."""
    imap_pw = os.environ.get("IMAP_PASSWORD")
    
    if not imap_pw:
        print("Error: IMAP_PASSWORD must be set", file=sys.stderr)
        sys.exit(1)
    
    return imap_pw

def cmd_unread():
    """Get unread email count."""
    imap_pw = get_password()
    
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
    imap_pw = get_password()
    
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
                    
                    print(f"[{email_id.decode()}] {from_header}")
                    print(f"  Subject: {subject}")
                    print(f"  Date: {date}")
                    print()
        
        mail.logout()
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

def cmd_draft(to, subject, body):
    """Save draft to Gmail."""
    imap_pw = get_password()
    
    try:
        # Create the email message
        msg = MIMEMultipart()
        msg["From"] = EMAIL
        msg["To"] = to
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))
        
        # Connect and append to Drafts
        mail = imaplib.IMAP4_SSL(IMAP_SERVER)
        mail.login(EMAIL, imap_pw)
        
        # Append to Drafts folder (flags: \Draft)
        mail.append("Drafts", "\\Draft", None, msg.as_bytes())
        mail.logout()
        
        print(f"Draft saved to Gmail: {to} — {subject}")
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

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