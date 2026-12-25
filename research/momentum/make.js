// untuned cross-sectional momentum: `look` hours back, `score` rank | raw | vol, rebalanced every `every` hours, gross `size`
const S = ['CBBTC','FARTCOIN','JITOSOL','POPCAT','RAY','SOL','WETH','WIF'];
export const make = ({ look, score, every, size = 0.8 }) => () => { const h = []; let w = {}, n = 0; return { onBar(hour) {
  h.push(S.map((s) => Math.log(hour.bars[s].c))); n++;
  if (n < 168 || (n - 168) % every) return w;
  const a = h[n - 1], b = h[Math.max(0, n - 1 - look)]; let r = a.map((x, i) => x - b[i]);
  if (score === 'vol') { const L = Math.min(n - 1, 336); r = r.map((x, i) => { let s = 0; for (let t = n - L; t < n; t++) s += (h[t][i] - h[t - 1][i]) ** 2; return x / Math.sqrt(s / L); }); }
  if (score === 'rank') { const o = [...r].sort((x, y) => x - y); r = r.map((x) => o.indexOf(x)); }
  const m = r.reduce((x, y) => x + y) / 8; r = r.map((x) => x - m); const g = r.reduce((x, y) => x + Math.abs(y), 0) || 1;
  w = Object.fromEntries(S.map((s, i) => [s, Math.trunc(size * r[i] / g * 1e6) / 1e6 + 0])); return w; } }; };
