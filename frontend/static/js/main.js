// Main application logic
import { $ } from './utils.js';
import { listMessages, sendIngest, getLogs } from './api.js';
import { renderList, renderTrace, setRefreshFunction } from './render.js';

// ---- VERSION TAG ----
console.log("main.js loaded v6");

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

// Set the refresh function for render.js
setRefreshFunction(refresh);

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
  $('analyzeBtn')?.addEventListener('click', async () => {
    const promptText = $('aiPrompt')?.value?.trim();
    if (!promptText) {
      alert('Please enter a message to analyze');
      return;
    }

    // Parse the prompt text to extract email-like information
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
  $('seedBtn')?.addEventListener('click', () => {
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
