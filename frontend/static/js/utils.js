// Utility functions
export const $ = (id) => document.getElementById(id);

export function esc(s) {
  return (s || '').replace(/[&<>"']/g, c => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#39;'
  }[c]));
}

export function linkifyPlain(text) {
  const urlRe = /(https?:\/\/[^\s)>\]]+)/g;
  const parts = [];
  let last = 0, m;
  while ((m = urlRe.exec(text)) !== null) {
    const [url] = m;
    parts.push(esc(text.slice(last, m.index)));
    parts.push(`<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(url)}</a>`);
    last = m.index + url.length;
  }
  parts.push(esc(text.slice(last)));
  return parts.join('');
}

// Indicators (feature chips)
export const INDICATOR_LABELS = {
  has_link: 'Has link',
  unknown_domain: 'Unknown domain',
  urgent_words: 'Urgency words',
  suspicious_tokens: 'Suspicious terms',
  reply_mismatch: 'Sender mismatch'
};

export function indicatorsHTML(f = {}) {
  const keys = Object.keys(INDICATOR_LABELS);
  const ons = keys.filter(k => f[k]);
  const offs = keys.filter(k => !f[k]);
  let chips = '';
  chips += ons.length ? ons.map(k => `<span class="chip on k-${k}">${INDICATOR_LABELS[k]}</span>`).join('')
                      : `<span class="chip off">No flags</span>`;
  chips += offs.map(k => `<span class="chip off k-${k}">${INDICATOR_LABELS[k]}</span>`).join('');
  return `<div class="indicators">${chips}</div>`;
}
