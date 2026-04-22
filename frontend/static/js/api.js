// API functions
export async function listMessages() { 
  const r = await fetch('/api/messages'); 
  return r.json(); 
}

export async function sendIngest(p) { 
  const r = await fetch('/api/ingest', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(p)
  }); 
  return r.json(); 
}

export async function sendFeedback(id, label) { 
  const r = await fetch('/api/feedback', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({message_id: id, correct_label: label})
  }); 
  return r.json(); 
}

export async function deleteMessage(id) { 
  const r = await fetch(`/api/messages/${id}`, {method: 'DELETE'}); 
  return r.json(); 
}

export async function getLogs(limit = 60) { 
  const r = await fetch(`/api/logs?limit=${limit}`); 
  return r.json(); 
}