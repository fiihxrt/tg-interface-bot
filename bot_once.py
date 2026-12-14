#!/usr/bin/env python3
"""Backup runner for GitHub Actions: process pending updates once, then exit.
Token comes from the TG_BOT_TOKEN Actions secret. Offset persists in state.json
(restored/saved by the workflow cache)."""
import json, os, sys, time, urllib.request, urllib.error
TOKEN = os.environ["TG_BOT_TOKEN"]
LINK = "https://gh-proxy.org/https://raw.githubusercontent.com/fiihxrt/cat/refs/heads/main/index.js.md5"
STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "state.json")

def call(method, params=None, timeout=30):
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{TOKEN}/{method}",
        data=json.dumps(params or {}).encode(),
        headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try: return json.loads(e.read().decode())
        except Exception: return {"ok": False, "error_code": e.code}

def main():
    try: offset = json.load(open(STATE)).get("offset", 0)
    except Exception: offset = 0
    r = call("getUpdates", {"offset": offset, "timeout": 0, "allowed_updates": ["message"]})
    if not r.get("ok"):
        print("getUpdates failed", r.get("error_code"), r.get("description", "")); return 1
    for u in r.get("result", []):
        offset = max(offset, u["update_id"] + 1)
        m = u.get("message") or {}; chat = m.get("chat") or {}
        if chat.get("type") not in ("group", "supergroup"): continue
        if (m.get("text") or "").strip() != "接口": continue
        if (m.get("from") or {}).get("is_bot"): continue
        sent = call("sendMessage", {"chat_id": chat["id"], "text": LINK,
                    "reply_to_message_id": m["message_id"],
                    "disable_web_page_preview": True})
        print("replied", chat.get("title"), sent.get("ok"))
        if sent.get("ok"):
            time.sleep(5)
            d = call("deleteMessage", {"chat_id": chat["id"],
                     "message_id": sent["result"]["message_id"]})
            print("deleted", d.get("ok"))
    json.dump({"offset": offset}, open(STATE, "w"))
    return 0

if __name__ == "__main__":
    sys.exit(main())
