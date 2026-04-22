# app/gmail_worker.py
import os, time, base64, re, json, threading, traceback
from email.utils import parseaddr
from typing import Dict, Any, Optional
from uuid import uuid4
from pathlib import Path

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

from .db import upsert_message, save_trace
from .model import feature_vector, score, explain, MODEL

SCOPES = ['https://www.googleapis.com/auth/gmail.readonly', 'https://www.googleapis.com/auth/gmail.modify', 'https://www.googleapis.com/auth/gmail.labels']
ROOT = Path(__file__).resolve().parent.parent
CREDS_PATH = ROOT / 'gmail_credentials.json'   # <- you place this file
TOKEN_PATH = ROOT / 'gmail_token.json'         # <- created on first auth
STATE_PATH = ROOT / 'gmail_state.json'         # <- remembers last msg ids

def _get_service():
    from google.auth.transport.requests import Request
    creds = None
    if TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())  # rarely needed; pulling avoids import
            except Exception:
                pass
        if not creds or not creds.valid:
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDS_PATH), SCOPES)
            creds = flow.run_local_server(port=0)
        TOKEN_PATH.write_text(creds.to_json())
    return build('gmail', 'v1', credentials=creds, cache_discovery=False)

def _load_state() -> Dict[str, Any]:
    if STATE_PATH.exists():
        try:
            return json.loads(STATE_PATH.read_text())
        except Exception:
            return {}
    return {}

def _save_state(s: Dict[str, Any]):
    try:
        STATE_PATH.write_text(json.dumps(s))
    except Exception:
        pass

def _decode_body(payload: Dict[str, Any]) -> str:
    """Extract visible text from Gmail payload (handles plain/html)."""
    def _b64(s): return base64.urlsafe_b64decode(s.encode('utf-8')).decode('utf-8', errors='replace')
    def _html_to_text(html: str) -> str:
        html = re.sub(r'(?is)<(script|style).*?>.*?</\1>', '', html)
        html = re.sub(r'(?is)<br\s*/?>', '\n', html)
        html = re.sub(r'(?is)</p>', '\n', html)
        return re.sub(r'(?is)<.*?>', '', html)
    if 'parts' in payload:
        # prefer text/plain
        for p in payload['parts']:
            if p.get('mimeType') == 'text/plain' and p.get('body', {}).get('data'):
                return _b64(p['body']['data'])
        for p in payload['parts']:
            if p.get('mimeType') == 'text/html' and p.get('body', {}).get('data'):
                return _html_to_text(_b64(p['body']['data']))
    # single-part
    data = payload.get('body', {}).get('data')
    if data:
        if payload.get('mimeType') == 'text/html':
            return _html_to_text(_b64(data))
        return _b64(data)
    return ''

def _header(headers, name):
    for h in headers:
        if h.get('name', '').lower() == name.lower():
            return h.get('value', '')
    return ''

def poll_once():
    """Pull unread messages (last ~24h) and ingest them."""
    if not CREDS_PATH.exists():
        print("[gmail] credentials file gmail_credentials.json not found; Gmail worker disabled.")
        return
    try:
        service = _get_service()
        q = 'is:unread newer_than:7d'  # pull emails from last 7 days
        resp = service.users().messages().list(userId='me', q=q, maxResults=100).execute()
        msgs = resp.get('messages', [])
        if not msgs: return

        state = _load_state()
        seen = set(state.get('seen', []))

        for m in msgs:
            mid = m['id']
            if mid in seen:
                continue
            full = service.users().messages().get(userId='me', id=mid, format='full').execute()
            headers = full['payload'].get('headers', [])
            subj = _header(headers, 'Subject') or ''
            fromv = _header(headers, 'From') or ''
            sender_name, sender_email = parseaddr(fromv)
            body = _decode_body(full['payload']) or ''
            
            # Extract actual email timestamp (received time)
            email_timestamp = full.get('internalDate', int(time.time() * 1000))  # Gmail returns milliseconds

            # your model pipeline
            feats = feature_vector(sender_email, subj, body)
            prob, logit, _ = score(feats)
            label = 1 if prob >= 0.5 else 0
            reasons = explain(feats)

            from hashlib import sha256
            def norm(s): return (s or '').strip().lower()
            signature = sha256(f"email|{norm(sender_email)}|{norm(subj)}|{norm(body)}".encode()).hexdigest()

            rec = {
                "id": str(uuid4()),
                "ts": int(time.time()),
                "channel": "email",
                "sender_name": sender_name or "",
                "sender_email": sender_email or "",
                "subject": subj,
                "body": body,
                "signature": signature,
                "prob": float(prob),
                "label": int(label),
                "features": feats,
                "reasons": reasons,
                "gmail_message_id": mid,
                "email_timestamp": int(email_timestamp) // 1000,  # Convert to seconds
            }
            new_id, dedup = upsert_message(rec)

            save_trace("ingest", {
                "dedup": bool(dedup), "id": new_id, "channel": "email",
                "sender_email": sender_email, "subject": subj,
                "features": feats, "weights": {**MODEL},
                "logit": round(float(logit),4), "prob": round(float(prob),4),
                "label": label, "reasons": reasons
            })

            # mark as processed in our local state (we do not modify Gmail read state)
            seen.add(mid)

        # keep only recent entries to avoid growth
        if len(seen) > 5000:
            seen = set(list(seen)[-2000:])
        _save_state({"seen": list(seen)})

    except HttpError as e:
        print("[gmail] API error:", e)
    except Exception:
        traceback.print_exc()

def start_background_gmail():
    """Run a simple polling loop in the background thread."""
    if not CREDS_PATH.exists():
        print("[gmail] To enable, place gmail_credentials.json in project root.")
        return
    interval = int(os.getenv("GMAIL_POLL_SECONDS", "60"))
    def _loop():
        print(f"[gmail] Poller started. Checking every {interval}s …")
        while True:
            try:
                poll_once()
            except Exception:
                traceback.print_exc()
            time.sleep(interval)
    t = threading.Thread(target=_loop, name="gmail_poller", daemon=True)
    t.start()
