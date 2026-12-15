"""Send a message to the owner's Discord channel.

Usage: DISCORD_WEBHOOK=<url> python3 tools/notify.py "message text"
The webhook URL is a secret: it lives only in the scheduled task's prompt.
Never write it to a file in this repo, a commit, or a log.
"""
import json, os, sys, urllib.request

url = os.environ.get("DISCORD_WEBHOOK", "").strip()
if not url:
    sys.exit("DISCORD_WEBHOOK is not set")
ROLE = os.environ.get("DISCORD_ROLE", "1582407892068343848")  # @Owner role, pinged on every message
msg = sys.argv[1][:1900]
payload = {"content": f"<@&{ROLE}> {msg}" if ROLE else msg,
           "allowed_mentions": {"parse": [], "roles": [ROLE] if ROLE else []}}
req = urllib.request.Request(url, data=json.dumps(payload).encode(),
                             headers={"Content-Type": "application/json", "User-Agent": "FactsFromPedro-bot"})
try:
    with urllib.request.urlopen(req, timeout=20) as r:
        print("sent", r.status)
except Exception as e:
    print("FAILED:", type(e).__name__, str(e).replace(url, "<webhook>"))
    sys.exit(1)
