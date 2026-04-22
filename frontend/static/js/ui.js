// ---- VERSION TAG ----
console.log("ui.js loaded v5");

// ===== GAUGE (inlined; no imports) =====
function displayScore(prob) {
  const p = Number(prob);
  if (!Number.isFinite(p)) return 0;
  const clamped = Math.max(0, Math.min(1, (p - 0.30) / (0.90 - 0.30)));
  return Math.round(clamped * 100);
}
function _pt(cx, cy, radius, theta) {
  return { x: cx + radius * Math.cos(theta), y: cy - radius * Math.sin(theta) };
}
function gaugeSVG(value) {
  const v = Math.max(0, Math.min(100, Number(value) || 0));
  const W = 320, H = 160;
  const cx = 160, cy = 140, r = 120;

  const trackW = 20, tickInset = 6, tickLen = 14, tickWMaj = 4, tickWMin = 2;
  const needleA = Math.PI * (1 - v / 100);
  const bandColor = v >= 70 ? '#ff4d4f' : v >= 40 ? '#faad14' : '#52c41a';

  const a0 = _pt(cx, cy, r, Math.PI), a1 = _pt(cx, cy, r, 0);
  const tickOuterR = r - trackW/2 - tickInset;
  const tickInnerR = tickOuterR - tickLen;
  const deg2rad = d => (Math.PI * d) / 180;
  const majorsDeg = [180, 135, 90, 45, 0];
  const minorsDeg = [165, 150, 120, 105, 75, 60, 30, 15];

  const majorLines = majorsDeg.map(d => {
    const th = deg2rad(d);
    const o = _pt(cx, cy, tickOuterR, th), i = _pt(cx, cy, tickInnerR, th);
    return `<line x1="${o.x.toFixed(2)}" y1="${o.y.toFixed(2)}"
                  x2="${i.x.toFixed(2)}" y2="${i.y.toFixed(2)}"
                  stroke="#6c86a8" stroke-linecap="round" stroke-width="${tickWMaj}" />`;
  }).join('');

  const minorLines = minorsDeg.map(d => {
    const th = deg2rad(d);
    const o = _pt(cx, cy, tickOuterR, th), i = _pt(cx, cy, tickInnerR + 4, th);
    return `<line x1="${o.x.toFixed(2)}" y1="${o.y.toFixed(2)}"
                  x2="${i.x.toFixed(2)}" y2="${i.y.toFixed(2)}"
                  stroke="#4a5e7a" stroke-linecap="round" stroke-width="${tickWMin}" />`;
  }).join('');

  const startP = a0;
  const endP   = _pt(cx, cy, r, needleA);
  const showValueArc = (Math.PI - needleA) > 0.01;
  const needleEnd = _pt(cx, cy, r - 18, needleA);

  return `
<svg viewBox="0 0 ${W} ${H}" aria-label="phishing risk ${v}%">
  <path d="M ${a0.x.toFixed(2)} ${a0.y.toFixed(2)}
           A ${r} ${r} 0 0 1 ${a1.x.toFixed(2)} ${a1.y.toFixed(2)}"
        fill="none" stroke="#2c3b50" stroke-width="${trackW}" stroke-linecap="round" />
  ${majorLines}${minorLines}
  ${showValueArc ? `
  <path d="M ${startP.x.toFixed(2)} ${startP.y.toFixed(2)}
           A ${r} ${r} 0 0 1 ${endP.x.toFixed(2)} ${endP.y.toFixed(2)}"
        fill="none" stroke="${bandColor}" stroke-width="${trackW}" stroke-linecap="round" />
  ` : ''}
  <line x1="${cx}" y1="${cy}" x2="${needleEnd.x.toFixed(2)}" y2="${needleEnd.y.toFixed(2)}"
        stroke="${bandColor}" stroke-width="7" stroke-linecap="round"/>
  <circle cx="${cx}" cy="${cy}" r="8" fill="${bandColor}" />
  <text x="${cx}" y="${cy - 14}" text-anchor="middle" fill="${bandColor}">${v}%</text>
</svg>`;
}

// ===== Helpers & API =====
const $ = (id) => document.getElementById(id);
function esc(s){return (s||'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
function linkifyPlain(text){
  const urlRe=/(https?:\/\/[^\s)>\]]+)/g; const parts=[]; let last=0,m;
  while((m=urlRe.exec(text))!==null){const[url]=m; parts.push(esc(text.slice(last,m.index))); parts.push(`<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(url)}</a>`); last=m.index+url.length;}
  parts.push(esc(text.slice(last))); return parts.join('');
}

async function listMessages(){ const r=await fetch('/api/messages'); return r.json(); }
async function sendIngest(p){ const r=await fetch('/api/ingest',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(p)}); return r.json(); }
async function sendFeedback(id,label){ const r=await fetch('/api/feedback',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message_id:id,correct_label:label})}); return r.json(); }
async function deleteMessage(id){ const r=await fetch(`/api/messages/${id}`,{method:'DELETE'}); return r.json(); }
async function getLogs(limit=60){ const r=await fetch(`/api/logs?limit=${limit}`); return r.json(); }

// ===== Indicators (feature chips) =====
const INDICATOR_LABELS = {
  has_link: 'Has link',
  unknown_domain: 'Unknown domain',
  urgent_words: 'Urgency words',
  suspicious_tokens: 'Suspicious terms',
  reply_mismatch: 'Sender mismatch',
  suspicious_subject: 'Suspicious subject',
  shortened_urls: 'Shortened URLs',
  email_spoofing: 'Email spoofing',
  grammar_errors: 'Poor grammar',
  suspicious_attachments: 'Suspicious attachments'
};
function indicatorsHTML(f = {}) {
  const keys = Object.keys(INDICATOR_LABELS);
  const ons = keys.filter(k => f[k]);
  const offs = keys.filter(k => !f[k]);
  let chips = '';
  chips += ons.length ? ons.map(k => `<span class="chip on k-${k}">${INDICATOR_LABELS[k]}</span>`).join('')
                      : `<span class="chip off">No flags</span>`;
  chips += offs.map(k => `<span class="chip off k-${k}">${INDICATOR_LABELS[k]}</span>`).join('');
  return `<div class="indicators">${chips}</div>`;
}

// ===== Rendering (with hard guards + logs) =====
function renderList(items) {
  const list = $('list');
  if (!list) { console.warn('renderList: #list missing'); return; }
  list.innerHTML = '';

  if (!items || !items.length) {
    list.innerHTML = `
      <div class="empty-state">
        <div class="empty-icon">📧</div>
        <h3>No messages analyzed yet</h3>
        <p>Paste a suspicious message above to get started with AI-powered phishing detection.</p>
      </div>`;
    console.log('renderList: 0 messages');
    return;
  }

  console.log(`renderList: ${items.length} messages`);

  items.forEach(m => {
    const rawProb = Number(m?.prob);
    const gaugeVal = Number.isFinite(rawProb) ? displayScore(rawProb) : 0;

    let gaugeHtml = '';
    try { gaugeHtml = gaugeSVG(gaugeVal); }
    catch (e) {
      console.error('gauge render failed', e, m);
      gaugeHtml = `<div class="gauge-fallback">${isNaN(gaugeVal)?'—':gaugeVal+'%'}</div>`;
    }

    const ts = new Date(m.ts * 1000);
    const timeStr = ts.toLocaleString();
    const conf = Math.round((Number(m?.prob) || 0) * 100);
    const labelText = m.label === 1 ? 'Phishing' : 'Safe';
    const riskLevel = gaugeVal >= 70 ? 'high' : gaugeVal >= 40 ? 'medium' : 'low';
    const riskColor = gaugeVal >= 70 ? 'var(--phish)' : gaugeVal >= 40 ? 'var(--warn)' : 'var(--safe)';

    const name = (m.sender_name || '').trim();
    const addr = (m.sender_email || '').trim();
    const safeName = name ? esc(name) : 'Unknown Sender';
    const safeAddr = addr ? esc(addr) : 'unknown@example.com';
    const subject = esc(m.subject || 'No Subject');
    const body = esc(m.body || '');

    // Get first letter of sender name for avatar
    const avatarLetter = safeName.charAt(0).toUpperCase();

    const el = document.createElement('div');
    el.className = 'msg';
    el.innerHTML = `
      <div class="msg-header">
        <div class="msg-avatar" style="background: ${riskColor}">${avatarLetter}</div>
        <div class="msg-info">
          <div class="msg-sender">${safeName}</div>
          <div class="msg-subject">${subject}</div>
          <div class="msg-meta">
            <span class="msg-time">${timeStr}</span>
            <span class="pill ${m.label === 1 ? 'phish' : 'safe'}">${labelText}</span>
            <span class="pill">${m.channel}</span>
          </div>
        </div>
        <div class="gauge-wrap">
          <div class="gauge">${gaugeHtml}</div>
        </div>
      </div>
      <div class="msg-body">
        <div class="msg-content collapsed" id="body_${m.id}">${body}</div>
        ${body.split('\n').length > 8 ? `<button class="msg-action-btn" data-expand="${m.id}">Show full message</button>` : ''}
        <div class="indicators">${indicatorsHTML(m.features || {})}</div>
        <div class="reasons">
          <strong>AI Analysis:</strong> ${esc((m.reasons || []).join(' • '))}
        </div>
        <div class="msg-actions">
          <button class="msg-action-btn success" data-fb="0" data-id="${m.id}">
            <span>✅</span> Mark as Safe
          </button>
          <button class="msg-action-btn danger" data-fb="1" data-id="${m.id}">
            <span>⚠️</span> Mark as Phishing
          </button>
          <button class="msg-action-btn danger" data-del="${m.id}">
            <span>🗑️</span> Delete
          </button>
        </div>
      </div>`;

    // Feedback, Delete, Expand
    el.querySelectorAll('button[data-fb]').forEach(btn => {
      btn.addEventListener('click', async () => {
        const label = Number(btn.getAttribute('data-fb'));
        const labelText = label === 1 ? 'phishing' : 'safe';
        btn.innerHTML = `<span>⏳</span> Updating...`;
        btn.disabled = true;
        
        try {
          await sendFeedback(btn.getAttribute('data-id'), label);
          await refresh();
        } catch (error) {
          console.error('Feedback failed:', error);
          btn.innerHTML = `<span>❌</span> Failed`;
          setTimeout(() => {
            btn.innerHTML = `<span>${label === 1 ? '⚠️' : '✅'}</span> Mark as ${labelText}`;
            btn.disabled = false;
          }, 2000);
        }
      });
    });
    
    el.querySelectorAll('button[data-del]').forEach(btn => {
      btn.addEventListener('click', async () => {
        if (!confirm('Are you sure you want to delete this message?')) return;
        btn.innerHTML = `<span>⏳</span> Deleting...`;
        btn.disabled = true;
        
        try {
          const r = await deleteMessage(btn.getAttribute('data-del'));
          if (r?.ok) {
            await refresh();
          } else {
            throw new Error('Delete failed');
          }
        } catch (error) {
          console.error('Delete failed:', error);
          btn.innerHTML = `<span>❌</span> Failed`;
          setTimeout(() => {
            btn.innerHTML = `<span>🗑️</span> Delete`;
            btn.disabled = false;
          }, 2000);
        }
      });
    });
    
    el.querySelectorAll('button[data-expand]').forEach(btn => {
      btn.addEventListener('click', () => {
        const id = btn.getAttribute('data-expand');
        const content = document.getElementById(`body_${id}`);
        if (!content) return;
        
        content.classList.remove('collapsed');
        content.innerHTML = linkifyPlain(body);
        btn.remove();
      });
    });

    list.appendChild(el);
  });
}

function bodyBlock(id, body){
  const maxLines=8; const lines=(body||'').split(/\r?\n/); const collapsed=lines.length>maxLines;
  const shortTxt=lines.slice(0,maxLines).join('\n');
  const shortHTML=linkifyPlain(shortTxt);
  const fullHTML=linkifyPlain(body||'');
  return `
    <div class="email-body ${collapsed?'collapsed':''}" id="body_${id}">
      <div class="email-body-content">${collapsed?shortHTML:fullHTML}</div>
      ${collapsed?'<div class="fade"></div>':''}
    </div>
    ${collapsed?`<button class="secondary tiny" data-expand="${id}">Show full message</button>`:''}
  `;
}

function renderTrace(lines){
  const wrap=$('traceView'); if(!wrap) return;
  if(!lines || !lines.length){ wrap.innerHTML='<div class="pad muted">No traces yet.</div>'; return; }
  wrap.innerHTML=lines.map(row=>{ const ts=new Date(row.ts*1000).toLocaleTimeString();
    if(row.event==='ingest'){ const feats=Object.entries(row.features||{}).filter(([,v])=>v).map(([k])=>k).join(', ')||'none';
      return `<div class="trace-line"><strong>${ts}</strong> • <em>ingest</em> (${row.channel}) • label=${row.label} • prob=${row.prob}
features: ${esc(feats)}
reasons: ${esc((row.reasons||[]).join(' | '))}
subject: ${esc((row.subject||'').slice(0,120))}</div>`;}
    if(row.event==='feedback'){return `<div class="trace-line"><strong>${ts}</strong> • <em>feedback</em> id=${esc(row.id)} • correct=${row.correct_label}
Δweights: ${Object.entries(row.deltas||{}).map(([k,v])=>`${k}:${v}`).join('  ')}
new_prob: ${row.new_prob}</div>`;}
    if(row.event==='delete'){return `<div class="trace-line"><strong>${ts}</strong> • <em>delete</em> id=${esc(row.id)}</div>`;}
    return `<div class="trace-line"><strong>${ts}</strong> • ${esc(row.event)}</div>`;
  }).join('');
}

// ===== DOM Ready wiring =====
window.addEventListener('DOMContentLoaded', () => {
  console.log('DOMContentLoaded → wiring UI');

  // Update results count
  function updateResultsCount() {
    const countEl = $('resultsCount');
    if (countEl) {
      const messages = document.querySelectorAll('.msg');
      countEl.textContent = `${messages.length} message${messages.length !== 1 ? 's' : ''} analyzed`;
    }
  }

  // Analyze message from AI prompt
  $('analyzeBtn')?.addEventListener('click', async ()=>{
    const promptText = $('aiPrompt')?.value?.trim();
    if (!promptText) {
      alert('Please enter a message to analyze');
      return;
    }

    // Parse the prompt text to extract email-like information
    const lines = promptText.split('\n');
    let senderName = '';
    let senderEmail = '';
    let subject = '';
    let body = promptText;

    // Try to extract email-like structure
    const fromMatch = promptText.match(/from:\s*(.+)/i);
    const subjectMatch = promptText.match(/subject:\s*(.+)/i);
    
    if (fromMatch) {
      const fromText = fromMatch[1].trim();
      const emailMatch = fromText.match(/(.+?)\s*<(.+?)>/);
      if (emailMatch) {
        senderName = emailMatch[1].trim();
        senderEmail = emailMatch[2].trim();
      } else if (fromText.includes('@')) {
        senderEmail = fromText;
      } else {
        senderName = fromText;
      }
    }

    if (subjectMatch) {
      subject = subjectMatch[1].trim();
      // Remove subject line from body
      body = body.replace(/subject:\s*.+/i, '').trim();
    }

    const payload = {
      channel: 'email',
      sender_name: senderName,
      sender_email: senderEmail || 'unknown@example.com',
      subject: subject || 'Analyzed message',
      body: body
    };

    // Show loading state
    const btn = $('analyzeBtn');
    const originalText = btn.innerHTML;
    btn.innerHTML = '<span class="btn-icon">⏳</span>Analyzing...';
    btn.disabled = true;

    try {
      await sendIngest(payload);
      await refresh();
      updateResultsCount();
      
      // Clear the prompt
      $('aiPrompt').value = '';
    } catch (error) {
      console.error('Analysis failed:', error);
      alert('Analysis failed. Please try again.');
    } finally {
      btn.innerHTML = originalText;
      btn.disabled = false;
    }
  });

  // Quick example button
  $('seedBtn')?.addEventListener('click', ()=>{
    const exampleText = `From: Microsoft Security <security-alert@microsoft.com>
Subject: Action required: your account will be locked

Dear user,

We detected unusual sign-in activity on your account. To avoid losing access, please verify your identity immediately by clicking the link below:

https://microsoft-verify.security-alerts-login.bad-example.xyz/reset

If you don't verify your account within 24 hours, it may be suspended for security reasons.

Thanks,
Microsoft Security Team`;

    $('aiPrompt').value = exampleText;
  });

  // Toggle trace panel
  $('toggleTrace')?.addEventListener('click', () => {
    const card = $('traceCard');
    const btn = $('toggleTrace');
    if (card) {
      card.classList.toggle('collapsed');
      btn.textContent = card.classList.contains('collapsed') ? 'Show Details' : 'Hide Details';
    }
  });

  // Refresh button
  $('refreshBtn')?.addEventListener('click', async () => {
    const btn = $('refreshBtn');
    const originalText = btn.innerHTML;
    
    btn.classList.add('loading');
    btn.innerHTML = '<span class="btn-icon">⏳</span>Refreshing...';
    btn.disabled = true;
    
    try {
      await refresh();
      await refreshTrace();
      updateResultsCount();
      
      // Show success state briefly
      btn.innerHTML = '<span class="btn-icon">✅</span>Updated';
      setTimeout(() => {
        btn.innerHTML = originalText;
        btn.classList.remove('loading');
        btn.disabled = false;
      }, 1500);
    } catch (error) {
      console.error('Refresh failed:', error);
      btn.innerHTML = '<span class="btn-icon">❌</span>Failed';
      setTimeout(() => {
        btn.innerHTML = originalText;
        btn.classList.remove('loading');
        btn.disabled = false;
      }, 2000);
    }
  });

  // Auto-resize textarea
  const textarea = $('aiPrompt');
  if (textarea) {
    textarea.addEventListener('input', function() {
      this.style.height = 'auto';
      this.style.height = this.scrollHeight + 'px';
    });
  }

  // Initial load
  refresh(); 
  refreshTrace();
  updateResultsCount();
});

// ===== Periodic updaters =====
async function refresh() {
  try {
    const data = await listMessages();
    renderList(data.messages || []);
    
    // Update results count
    const countEl = $('resultsCount');
    if (countEl) {
      const messages = data.messages || [];
      countEl.textContent = `${messages.length} message${messages.length !== 1 ? 's' : ''} analyzed`;
    }
  } catch (e) {
    console.error('refresh() failed', e);
  }
}
async function refreshTrace() {
  try {
    const data = await getLogs(60);
    renderTrace(data.logs || []);
  } catch (e) {
    console.error('refreshTrace() failed', e);
  }
}
