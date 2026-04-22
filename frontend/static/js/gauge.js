// Gauge rendering functions
export function displayScore(prob) {
  const p = Number(prob);
  if (!Number.isFinite(p)) return 0;
  const clamped = Math.max(0, Math.min(1, (p - 0.30) / (0.90 - 0.30)));
  return Math.round(clamped * 100);
}

function pt(cx, cy, radius, theta) {
  return { x: cx + radius * Math.cos(theta), y: cy - radius * Math.sin(theta) };
}

// Semicircle gauge: LEFT→RIGHT colored arc, ticks inside
export function gaugeSVG(value) {
  const v = Math.max(0, Math.min(100, Number(value) || 0));
  const W = 320, H = 160;
  const cx = 160, cy = 140, r = 120;

  const trackW = 20, tickInset = 6, tickLen = 14, tickWMaj = 4, tickWMin = 2;
  const needleA = Math.PI * (1 - v / 100);
  const bandColor = v >= 70 ? '#ff4d4f' : v >= 40 ? '#faad14' : '#52c41a';

  const a0 = pt(cx, cy, r, Math.PI), a1 = pt(cx, cy, r, 0);
  const tickOuterR = r - trackW/2 - tickInset;
  const tickInnerR = tickOuterR - tickLen;
  const deg2rad = d => (Math.PI * d) / 180;
  const majorsDeg = [180, 135, 90, 45, 0];
  const minorsDeg = [165, 150, 120, 105, 75, 60, 30, 15];

  const majorLines = majorsDeg.map(d => {
    const th = deg2rad(d);
    const o = pt(cx, cy, tickOuterR, th), i = pt(cx, cy, tickInnerR, th);
    return `<line x1="${o.x.toFixed(2)}" y1="${o.y.toFixed(2)}"
                  x2="${i.x.toFixed(2)}" y2="${i.y.toFixed(2)}"
                  stroke="#6c86a8" stroke-linecap="round" stroke-width="${tickWMaj}" />`;
  }).join('');

  const minorLines = minorsDeg.map(d => {
    const th = deg2rad(d);
    const o = pt(cx, cy, tickOuterR, th), i = pt(cx, cy, tickInnerR + 4, th);
    return `<line x1="${o.x.toFixed(2)}" y1="${o.y.toFixed(2)}"
                  x2="${i.x.toFixed(2)}" y2="${i.y.toFixed(2)}"
                  stroke="#4a5e7a" stroke-linecap="round" stroke-width="${tickWMin}" />`;
  }).join('');

  const startP = a0;
  const endP   = pt(cx, cy, r, needleA);
  const showValueArc = (Math.PI - needleA) > 0.01;
  const needleEnd = pt(cx, cy, r - 18, needleA);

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