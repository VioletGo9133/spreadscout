"""Optional daily delivery to an existing GitHub issue or Telegram chat."""
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen


def post(url, payload, headers):
    req = Request(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json", **headers})
    with urlopen(req, timeout=30) as res:
        return json.load(res)


def main():
    root = Path(__file__).resolve().parent.parent
    body = (root / "reports/latest.md").read_text()
    issue, repo = os.getenv("DIGEST_ISSUE_NUMBER"), os.getenv("GITHUB_REPOSITORY")
    token = os.getenv("GITHUB_TOKEN")
    if issue and repo and token:
        if not issue.isdigit() or repo.count("/") != 1:
            raise ValueError("Invalid GitHub issue destination")
        post(f"https://api.github.com/repos/{repo}/issues/{issue}/comments", {"body": body},
             {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})
        print("Daily digest posted to the configured GitHub issue.")
    bot, chat = os.getenv("TELEGRAM_BOT_TOKEN"), os.getenv("TELEGRAM_CHAT_ID")
    if bot and chat:
        # Plain text avoids Markdown injection and Telegram formatting errors.
        for start in range(0, len(body), 3800):
            result = post(f"https://api.telegram.org/bot{bot}/sendMessage",
                          {"chat_id": chat, "text": body[start:start+3800], "disable_web_page_preview": True}, {})
            if result.get("ok") is not True:
                raise RuntimeError("Telegram delivery failed")
        print("Daily digest delivered to the configured Telegram chat.")
    if not (issue and repo and token) and not (bot and chat):
        print("No optional push destination configured. Digest remains available in reports/latest.md and the Actions summary.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        # A Telegram URL contains the bot secret: never print exception URLs.
        raise SystemExit(f"Notification failed ({type(exc).__name__}); check destination and credentials.") from None
