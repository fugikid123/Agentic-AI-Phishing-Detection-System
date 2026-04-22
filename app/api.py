from fastapi import APIRouter, HTTPException
from uuid import uuid4
import time, hashlib
from .schemas import Ingest, Feedback
from .db import (
  init_db, upsert_message, list_messages as db_list_messages, get_message,
  add_feedback, save_trace, get_traces, update_message_score, delete_message as db_delete_message
)
from .model import load_weights, feature_vector, score, explain, update_weights, MODEL
from .gmail_worker import _get_service

api = APIRouter()

# ensure DB and weights ready
init_db()
load_weights()

@api.get("/status")
def status():
  return {"ok": True, "model": MODEL, "messages": len(db_list_messages())}

@api.get("/favicon.ico")
def favicon():
  """Handle favicon requests to prevent 404 errors."""
  from fastapi.responses import FileResponse
  import os
  favicon_path = os.path.join(os.path.dirname(__file__), "..", "frontend", "static", "favicon.svg")
  if os.path.exists(favicon_path):
    return FileResponse(favicon_path, media_type="image/svg+xml")
  else:
    # Return a simple SVG favicon as fallback
    svg_content = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
      <defs><linearGradient id="g" x1="0" x2="1">
        <stop offset="0" stop-color="#52c41a"/><stop offset="1" stop-color="#ff4d4f"/>
      </linearGradient></defs>
      <path d="M32 4l20 8v14c0 13-8.8 25.3-20 30-11.2-4.7-20-17-20-30V12l20-8z" fill="url(#g)"/>
      <path d="M32 16v22" stroke="#fff" stroke-width="4" stroke-linecap="round"/>
      <circle cx="32" cy="44" r="3" fill="#fff"/>
    </svg>'''
    from fastapi.responses import Response
    return Response(content=svg_content, media_type="image/svg+xml")

@api.get("/actions")
def actions():
  return {"ok": True, "supported": ["quarantine","release","escalate"]}

@api.get("/messages")
def messages():
  """Recompute prob/label from CURRENT weights for consistent UI."""
  rows = db_list_messages()
  out = []
  for r in rows:
    feats = r["features"]
    prob, _, _ = score(feats)
    label = 1 if prob >= 0.5 else 0
    r2 = dict(r)
    r2["prob"] = float(prob)
    r2["label"] = int(label)
    r2["reasons"] = explain(feats)
    out.append(r2)
  return {"messages": out}

@api.get("/messages/{message_id}")
def message_get(message_id: str):
  rec = get_message(message_id)
  if not rec: return {"error":"not_found"}
  prob, _, _ = score(rec["features"])
  rec["prob"] = float(prob)
  rec["label"] = 1 if prob >= 0.5 else 0
  rec["reasons"] = explain(rec["features"])
  return {"message": rec}

@api.delete("/messages/{message_id}")
def message_delete(message_id: str):
  rec = get_message(message_id)
  if not rec:
    return {"ok": False, "error": "not_found"}
  db_delete_message(message_id)
  save_trace("delete", {"id": message_id})
  return {"ok": True}

@api.get("/logs")
def logs(limit: int = 60):
  limit = max(1, min(limit, 200))
  return {"logs": get_traces(limit)}

@api.post("/ingest")
def ingest(msg: Ingest):
  norm = lambda s: (s or "").strip().lower()
  sig_src = "|".join([norm(msg.channel), norm(msg.sender_email), norm(msg.subject), norm(msg.body)])
  signature = hashlib.sha256(sig_src.encode()).hexdigest()

  feats = feature_vector(msg.sender_email, msg.subject, msg.body)
  prob, logit, _ = score(feats)
  label = 1 if prob >= 0.5 else 0
  reasons = explain(feats)

  rec = {
    "id": str(uuid4()), "ts": int(time.time()), "channel": msg.channel,
    "sender_name": msg.sender_name, "sender_email": msg.sender_email,
    "subject": msg.subject, "body": msg.body, "signature": signature,
    "prob": float(prob), "label": int(label),
    "features": feats, "reasons": reasons
  }
  mid, dedup = upsert_message(rec)

  save_trace("ingest", {
    "dedup": bool(dedup), "id": mid, "channel": msg.channel,
    "sender_email": msg.sender_email, "subject": msg.subject,
    "features": feats, "weights": {**MODEL}, "logit": round(float(logit),4),
    "prob": round(float(prob),4), "label": label, "reasons": reasons
  })

  # Return recomputed (fresh) record
  rec_out = get_message(mid)
  prob2, _, _ = score(rec_out["features"])
  rec_out["prob"] = float(prob2)
  rec_out["label"] = 1 if prob2 >= 0.5 else 0
  rec_out["reasons"] = explain(rec_out["features"])
  return {"ok": True, "message": rec_out, "dedup": bool(dedup)}

@api.post("/feedback")
def feedback(fb: Feedback):
  rec = get_message(fb.message_id)
  if not rec:
    return {"ok": False, "error": "message_not_found"}

  add_feedback(fb.message_id, fb.correct_label)
  deltas = update_weights(rec["features"], rec["prob"], fb.correct_label)

  new_prob, new_logit, _ = score(rec["features"])
  new_label = 1 if new_prob >= 0.5 else 0
  new_reasons = explain(rec["features"])
  update_message_score(fb.message_id, float(new_prob), int(new_label), new_reasons)

  save_trace("feedback", {
    "id": fb.message_id, "correct_label": fb.correct_label,
    "deltas": {k: round(v,6) for k,v in deltas.items()},
    "new_prob": round(float(new_prob),4), "new_logit": round(float(new_logit),4),
    "new_model": {**MODEL}
  })

  updated = get_message(fb.message_id)
  updated["prob"] = float(new_prob)
  updated["label"] = int(new_label)
  updated["reasons"] = new_reasons
  return {"ok": True, "message": updated, "model": MODEL}

@api.post("/gmail/quarantine/{message_id}")
def gmail_quarantine(message_id: str):
  """Quarantine a Gmail message by adding the SPAM label."""
  return _perform_gmail_action(message_id, "quarantine")

@api.post("/gmail/spam/{message_id}")
def gmail_spam(message_id: str):
  """Mark a Gmail message as spam."""
  return _perform_gmail_action(message_id, "spam")

@api.post("/gmail/trash/{message_id}")
def gmail_trash(message_id: str):
  """Move a Gmail message to trash."""
  return _perform_gmail_action(message_id, "trash")

# Remove endpoints disabled - only keeping trash restore functionality
# @api.post("/gmail/remove-quarantine/{message_id}")
# @api.post("/gmail/remove-spam/{message_id}")

@api.post("/gmail/restore/{message_id}")
def gmail_restore(message_id: str):
  """Restore a Gmail message from trash."""
  return _perform_gmail_action(message_id, "restore")

@api.get("/gmail/status/{message_id}")
def gmail_status(message_id: str):
  """Get the current status of a Gmail message (labels, trash status)."""
  message = get_message(message_id)
  if not message:
    raise HTTPException(status_code=404, detail="Message not found")
  
  gmail_id = message.get("gmail_message_id")
  if not gmail_id:
    raise HTTPException(status_code=400, detail="Message is not a Gmail message")
  
  try:
    service = _get_service()
    gmail_message = service.users().messages().get(userId='me', id=gmail_id).execute()
    labels = gmail_message.get('labelIds', [])
    
    status = {
      "is_trashed": 'TRASH' in labels
    }
    
    return {"ok": True, "status": status}
    
  except Exception as e:
    raise HTTPException(status_code=500, detail=f"Failed to get message status: {str(e)}")

def _perform_gmail_action(message_id: str, action: str):
  """Perform Gmail actions on a message."""
  # Get the message from our database
  message = get_message(message_id)
  if not message:
    raise HTTPException(status_code=404, detail="Message not found")
  
  gmail_id = message.get("gmail_message_id")
  if not gmail_id:
    raise HTTPException(status_code=400, detail="Message is not a Gmail message")
  
  try:
    service = _get_service()
    
    if action == "quarantine":
      # Create or get "Phishing emails" label and apply it
      phishing_label_id = _get_or_create_phishing_label(service)
      service.users().messages().modify(
        userId='me', 
        id=gmail_id,
        body={'addLabelIds': [phishing_label_id]}
      ).execute()
      action_description = "labeled with 'Phishing emails' and moved to quarantine"
      
    elif action == "spam":
      # Mark as spam (same as quarantine for Gmail)
      service.users().messages().modify(
        userId='me', 
        id=gmail_id,
        body={'addLabelIds': ['SPAM']}
      ).execute()
      action_description = "marked as spam"
      
    elif action == "trash":
      # Move to trash
      service.users().messages().trash(userId='me', id=gmail_id).execute()
      action_description = "moved to trash"
      
    # Remove quarantine and remove spam actions disabled
    # elif action == "remove_quarantine":
    # elif action == "remove_spam":
      
    elif action == "restore":
      # Restore from trash - first check if it's actually trashed
      try:
        gmail_message = service.users().messages().get(userId='me', id=gmail_id).execute()
        current_labels = gmail_message.get('labelIds', [])
        
        if 'TRASH' in current_labels:
          service.users().messages().untrash(userId='me', id=gmail_id).execute()
          action_description = "restored from trash"
        else:
          # Return 400 Bad Request if not in trash
          raise HTTPException(status_code=400, detail="Email is not in trash")
      except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to restore from trash: {str(e)}")
      
    else:
      raise HTTPException(status_code=400, detail="Invalid action")
    
    # Log the action
    save_trace("gmail_action", {
      "message_id": message_id,
      "gmail_message_id": gmail_id,
      "action": action,
      "success": True
    })
    
    return {"ok": True, "message": f"Email {action_description} successfully"}
    
  except Exception as e:
    # Log the failed action
    save_trace("gmail_action", {
      "message_id": message_id,
      "gmail_message_id": gmail_id,
      "action": action,
      "success": False,
      "error": str(e)
    })
    
    raise HTTPException(status_code=500, detail=f"Gmail action failed: {str(e)}")

def _get_or_create_phishing_label(service):
  """Get or create a 'Phishing emails' label in Gmail."""
  label_name = "Phishing emails"
  
  try:
    # First, try to find existing label
    labels_response = service.users().labels().list(userId='me').execute()
    labels = labels_response.get('labels', [])
    
    for label in labels:
      if label['name'] == label_name:
        print(f"Found existing label: {label_name} (ID: {label['id']})")
        return label['id']
    
    # Label doesn't exist, create it
    print(f"Creating new label: {label_name}")
    label_object = {
      'name': label_name,
      'labelListVisibility': 'labelShow',
      'messageListVisibility': 'show'
      # Note: Removed color specification to use Gmail's default color palette
      # Gmail will assign a default color that works with their system
    }
    
    created_label = service.users().labels().create(userId='me', body=label_object).execute()
    print(f"Created label: {label_name} (ID: {created_label['id']})")
    return created_label['id']
    
  except Exception as e:
    # If label creation fails, raise the error instead of falling back to SPAM
    print(f"Failed to create/get Phishing emails label: {e}")
    raise HTTPException(status_code=500, detail=f"Failed to create Phishing emails label: {str(e)}")
