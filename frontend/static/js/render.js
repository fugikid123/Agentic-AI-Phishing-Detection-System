import { displayScore, gaugeSVG } from './gauge.js';
import { esc, linkifyPlain, indicatorsHTML, $ } from './utils.js';
import { sendFeedback, deleteMessage } from './api.js';

// Rendering functions
export function renderList(items) {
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

    // Use actual email timestamp if available, otherwise fall back to ingestion time
    const emailTs = m.email_timestamp || m.ts;
    const ts = new Date(emailTs * 1000);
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
          <div class="msg-from-line">
            <span class="msg-sender">${safeName}</span>
            <span class="msg-email">${safeAddr}</span>
          </div>
          <div class="msg-subject-line">
            <span class="msg-subject">${subject}</span>
            <span class="msg-time">${timeStr}</span>
          </div>
          <div class="msg-meta">
            <span class="pill ${m.label === 1 ? 'phish' : 'safe'}">${labelText}</span>
            <span class="pill">${m.channel}</span>
          </div>
        </div>
        <div class="gauge-wrap">
          <div class="gauge">${gaugeHtml}</div>
        </div>
      </div>
      <div class="msg-body">
        <div class="msg-content-preview" id="body_${m.id}">${body.length > 200 ? body.substring(0, 200) + '...' : body}</div>
        <button class="msg-action-btn view-email" data-view="${m.id}">
          <span>👁️</span> View Full Email
        </button>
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
          ${m.gmail_message_id ? `
          <div class="gmail-actions">
            <button class="msg-action-btn gmail" data-gmail-action="quarantine" data-id="${m.id}">
              <span>🏷️</span> Create Phishing Label
            </button>
            <button class="msg-action-btn gmail" data-gmail-action="spam" data-id="${m.id}">
              <span>🚫</span> Mark as Spam
            </button>
            <button class="msg-action-btn gmail" data-gmail-action="trash" data-id="${m.id}">
              <span>🗑️</span> Move to Trash
            </button>
          </div>
          ` : ''}
        </div>
      </div>`;

  // Add event listeners
  addMessageEventListeners(el, m, items);

  // Load Gmail status and update buttons for Gmail messages
  if (m.gmail_message_id) {
    loadGmailStatusAndUpdateButtons(el, m.id);
  }

  list.appendChild(el);
  });
}

function addMessageEventListeners(el, message, allItems) {
  // Feedback buttons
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
  
  // Delete buttons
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
  
  // View email buttons (modal)
  el.querySelectorAll('button[data-view]').forEach(btn => {
    btn.addEventListener('click', () => {
      const id = btn.getAttribute('data-view');
      openEmailModal(message);
    });
  });
  
  // Gmail action buttons are now handled dynamically based on status
}

export function renderTrace(lines) {
  const wrap = $('traceView');
  if (!wrap) return;
  if (!lines || !lines.length) { 
    wrap.innerHTML = '<div class="pad muted">No traces yet.</div>'; 
    return; 
  }
  
  wrap.innerHTML = lines.map(row => { 
    const ts = new Date(row.ts * 1000).toLocaleTimeString();
    if (row.event === 'ingest') { 
      const feats = Object.entries(row.features || {}).filter(([,v]) => v).map(([k]) => k).join(', ') || 'none';
      return `<div class="trace-line"><strong>${ts}</strong> • <em>ingest</em> (${row.channel}) • label=${row.label} • prob=${row.prob}
features: ${esc(feats)}
reasons: ${esc((row.reasons || []).join(' | '))}
subject: ${esc((row.subject || '').slice(0, 120))}</div>`;
    }
    if (row.event === 'feedback') {
      return `<div class="trace-line"><strong>${ts}</strong> • <em>feedback</em> id=${esc(row.id)} • correct=${row.correct_label}
Δweights: ${Object.entries(row.deltas || {}).map(([k,v]) => `${k}:${v}`).join('  ')}
new_prob: ${row.new_prob}</div>`;
    }
    if (row.event === 'delete') {
      return `<div class="trace-line"><strong>${ts}</strong> • <em>delete</em> id=${esc(row.id)}</div>`;
    }
    if (row.event === 'gmail_action') {
      const status = row.success ? '✅' : '❌';
      const action = esc(row.action || 'unknown');
      const gmailId = esc(row.gmail_message_id || 'unknown');
      const error = row.error ? ` • error: ${esc(row.error)}` : '';
      return `<div class="trace-line"><strong>${ts}</strong> • <em>gmail_action</em> ${status} ${action} gmail_id=${gmailId}${error}</div>`;
    }
    return `<div class="trace-line"><strong>${ts}</strong> • ${esc(row.event)}</div>`;
  }).join('');
}

// Global refresh function (will be imported by main.js)
export let refresh;
export function setRefreshFunction(fn) {
  refresh = fn;
}

// Email Modal Functions
let currentModalMessage = null;

export function openEmailModal(message) {
  currentModalMessage = message;
  
  // Get modal elements
  const modal = document.getElementById('emailModal');
  const subjectEl = document.getElementById('modalSubject');
  const fromEl = document.getElementById('modalFrom');
  const dateEl = document.getElementById('modalDate');
  const contentEl = document.getElementById('modalContent');
  
  if (!modal || !subjectEl || !fromEl || !dateEl || !contentEl) {
    console.error('Modal elements not found');
    return;
  }
  
  // Populate modal content
  const emailTs = message.email_timestamp || message.ts;
  const emailDate = new Date(emailTs * 1000);
  
  subjectEl.textContent = message.subject || 'No Subject';
  fromEl.textContent = `${message.sender_name || 'Unknown'} <${message.sender_email || 'unknown@example.com'}>`;
  dateEl.textContent = emailDate.toLocaleString();
  contentEl.innerHTML = linkifyPlain(message.body || 'No content');
  
  // Show modal
  modal.style.display = 'block';
  
  // Setup modal event listeners if not already done
  setupModalEventListeners();
}

export function closeEmailModal() {
  const modal = document.getElementById('emailModal');
  if (modal) {
    modal.style.display = 'none';
  }
  currentModalMessage = null;
}

function setupModalEventListeners() {
  const modal = document.getElementById('emailModal');
  if (!modal) return;
  
  // Close modal when clicking outside
  modal.addEventListener('click', (e) => {
    if (e.target === modal) {
      closeEmailModal();
    }
  });
  
  // Close button
  const closeBtn = document.getElementById('modalClose');
  const closeBtn2 = document.getElementById('modalCloseBtn');
  if (closeBtn) closeBtn.addEventListener('click', closeEmailModal);
  if (closeBtn2) closeBtn2.addEventListener('click', closeEmailModal);
  
  // Gmail action buttons in modal
  const phishingBtn = document.getElementById('modalLabelPhishing');
  const spamBtn = document.getElementById('modalMarkSpam');
  const trashBtn = document.getElementById('modalMoveTrash');
  
  if (phishingBtn) {
    phishingBtn.addEventListener('click', async () => {
      if (currentModalMessage && currentModalMessage.gmail_message_id) {
        await performGmailAction('quarantine', currentModalMessage.id, phishingBtn, 'Create Phishing Label');
      }
    });
  }
  
  if (spamBtn) {
    spamBtn.addEventListener('click', async () => {
      if (currentModalMessage && currentModalMessage.gmail_message_id) {
        await performGmailAction('spam', currentModalMessage.id, spamBtn, 'Mark as Spam');
      }
    });
  }
  
  if (trashBtn) {
    trashBtn.addEventListener('click', async () => {
      if (currentModalMessage && currentModalMessage.gmail_message_id) {
        await performGmailAction('trash', currentModalMessage.id, trashBtn, 'Move to Trash');
      }
    });
  }
  
  // Remove event listeners to avoid duplicates
  modal.removeEventListener('click', arguments.callee);
}

async function loadGmailStatusAndUpdateButtons(element, messageId) {
  try {
    const response = await fetch(`/api/gmail/status/${messageId}`);
    const result = await response.json();
    
    if (response.ok && result.ok) {
      updateGmailButtons(element, result.status, messageId);
    }
  } catch (error) {
    console.error('Failed to load Gmail status:', error);
  }
}

function updateGmailButtons(element, status, messageId) {
  const gmailActionsDiv = element.querySelector('.gmail-actions');
  if (!gmailActionsDiv) return;
  
  // Clear existing buttons
  gmailActionsDiv.innerHTML = '';
  
  if (status.is_trashed) {
    // Show restore button if trashed
    gmailActionsDiv.innerHTML = `
      <button class="msg-action-btn gmail restore" data-gmail-action="restore" data-id="${messageId}">
        <span>♻️</span> Restore from Trash
      </button>
    `;
  } else {
    // Show normal action buttons if not labeled
    gmailActionsDiv.innerHTML = `
      <button class="msg-action-btn gmail" data-gmail-action="quarantine" data-id="${messageId}">
        <span>🏷️</span> Create Phishing Label
      </button>
      <button class="msg-action-btn gmail" data-gmail-action="spam" data-id="${messageId}">
        <span>🚫</span> Mark as Spam
      </button>
      <button class="msg-action-btn gmail" data-gmail-action="trash" data-id="${messageId}">
        <span>🗑️</span> Move to Trash
      </button>
    `;
  }
  
  // Re-add event listeners for new buttons
  addGmailButtonEventListeners(element);
}

function addGmailButtonEventListeners(element) {
  // Gmail action buttons
  element.querySelectorAll('button[data-gmail-action]').forEach(btn => {
    btn.addEventListener('click', async () => {
      const action = btn.getAttribute('data-gmail-action');
      const messageId = btn.getAttribute('data-id');
      const actionText = getActionText(action);
      
      if (!confirm(`Are you sure you want to ${actionText.toLowerCase()} this email?`)) return;
      
      const originalText = btn.innerHTML;
      btn.innerHTML = `<span>⏳</span> ${actionText}...`;
      btn.disabled = true;
      
      try {
        const response = await fetch(`/api/gmail/${action}/${messageId}`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' }
        });
        
        const result = await response.json();
        
        if (response.ok && result.ok) {
          // Show success alert
          alert(`✅ ${result.message}`);
          await refresh();
        } else {
          // Handle specific error cases
          let errorMessage = result.detail || 'Action failed';
          if (response.status === 404) {
            errorMessage = 'Email not found in database';
          } else if (response.status === 400) {
            errorMessage = 'Invalid email or action';
          } else if (response.status === 500) {
            errorMessage = 'Gmail API error: ' + errorMessage;
          }
          throw new Error(errorMessage);
        }
      } catch (error) {
        console.error('Gmail action failed:', error);
        // Show error alert
        alert(`❌ Failed to ${actionText.toLowerCase()}: ${error.message}`);
        
        // Reset button
        btn.innerHTML = originalText;
        btn.disabled = false;
      }
    });
  });
}

function getActionText(action) {
  const actionTexts = {
    'quarantine': 'Create Phishing Label',
    'spam': 'Mark as Spam',
    'trash': 'Move to Trash',
    'restore': 'Restore from Trash'
  };
  return actionTexts[action] || action;
}

async function performGmailAction(action, messageId, button, actionText) {
  if (!confirm(`Are you sure you want to ${actionText.toLowerCase()} this email?`)) return;
  
  const originalText = button.innerHTML;
  button.innerHTML = `<span>⏳</span> ${actionText}...`;
  button.disabled = true;
  
  try {
    const response = await fetch(`/api/gmail/${action}/${messageId}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' }
    });
    
    const result = await response.json();
    
    if (response.ok && result.ok) {
      // Show success alert
      alert(`✅ ${result.message}`);
      closeEmailModal();
      await refresh();
    } else {
      throw new Error(result.detail || 'Action failed');
    }
  } catch (error) {
    console.error('Gmail action failed:', error);
    // Show error alert
    alert(`❌ Failed to ${actionText.toLowerCase()}: ${error.message}`);
    
    // Reset button
    button.innerHTML = originalText;
    button.disabled = false;
  }
}
