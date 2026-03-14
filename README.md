# email-cli

CLI tool for agents to read and draft emails via Gmail IMAP.

## Usage

```bash
# Get unread count
email-cli.py unread

# List recent emails (default 10)
email-cli.py list
email-cli.py list 20

# Save draft to Gmail (appears in your actual Drafts folder)
email-cli.py draft "recipient@example.com" "Subject here" "Body text here"
```

## Setup

1. Generate an **app-specific password** in Google Account:
   - Go to https://myaccount.google.com/security
   - Enable 2-Step Verification if not already on
   - Search "App passwords" → Generate one (name it "OpenClaw")

2. Set environment variables:

```bash
export EMAIL_ADDRESS="your.email@gmail.com"
export IMAP_PASSWORD="xxxx xxxx xxxx xxxx"
```

3. Make executable:

```bash
chmod +x email_cli.py
```

## Commands

| Command | Description |
|---------|-------------|
| `unread` | Get count of unread emails |
| `list [n]` | List n recent emails (default 10) |
| `draft <to> <subject> <body>` | Save draft to Gmail Drafts folder |

## Note

This tool does **NOT** send emails. It only reads and drafts. You must send emails manually from Gmail.

## License

MIT