# email-cli

CLI tool for agents to read, draft, and send emails via Gmail IMAP/SMTP.

## Usage

```bash
# Get unread count
email-cli.py unread

# List recent emails (default 10)
email-cli.py list
email-cli.py list 20

# Send an email
email-cli.py send "recipient@example.com" "Subject here" "Body text here"

# Show draft (won't send)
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
export SMTP_PASSWORD="xxxx xxxx xxxx xxxx"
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
| `send <to> <subject> <body>` | Send email |
| `draft <to> <subject> <body>` | Show draft without sending |

## Agent Integration

Add to your agent's environment or safeBins:

```python
import subprocess
import os

result = subprocess.run(
    ["./email_cli.py", "unread"],
    capture_output=True,
    text=True,
    env={**os.environ, "IMAP_PASSWORD": "...", "SMTP_PASSWORD": "..."}
)
print(result.stdout)
```

## License

MIT