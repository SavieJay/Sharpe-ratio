const { abs, max, min } = Math; const M=8,JITOSOL=2,SOL=5,PAIR_SWEEPS=3; let GROSS_BONUS=0; export const setBonus=(x)=>{GROSS_BONUS=x;}; let CAP=1; export const setCap=(x)=>{CAP=x;};
// Best weight of one symbol for 0.5 v x^2 - g x + k |x - held| + price |x|: the better of a long and a short position.
function leg(g, v, k, held, price) {
  const side = (h) => held + (h > k ? h - k : h < -k ? h + k : 0) / v;
  const loss = (x) => x * (0.5 * v * x - g) + k * abs(x - held) + price * abs(x);
  const long = max(0, side(g - price - v * held)), short = min(0, side(g + price - v * held));
  return loss(long) <= loss(short) ? long : short;
}

const exposure = (w, beta) => w.reduce((sum, x, i) => sum + x * beta[i], 0);
const grossOf = (w) => w.reduce((sum, x) => sum + abs(x), 0);

// All legs against one charge per unit of market exposure; the right charge is the exposure's own marginal variance.
// JITOSOL and SOL also carry each other's shared shocks (cross) and are settled against each other.
function bookAt(price, { mu, v, k, held, beta, factor, cross }) {
  const w = new Float64Array(M);
  let low = -2 * factor, high = 2 * factor;
  for (let round = 0; round < 18; round++) {
    const charge = 0.5 * (low + high);
    const settle = (i, shared) => { w[i] = leg(mu[i] - charge * beta[i] - shared, v[i], k[i], held[i], price); };
    for (let i = 0; i < M; i++) settle(i, 0);
    for (let sweep = 0; sweep < PAIR_SWEEPS; sweep++) {
      settle(JITOSOL, cross * w[SOL]);
      settle(SOL, cross * w[JITOSOL]);
    }
    if (factor * exposure(w, beta) > charge) low = charge;
    else high = charge;
  }
  return w;
}

// The book with the gross bonus, or with the lowest price on gross that keeps it within one.
export function bestBook(problem) {
  const w = bookAt(-GROSS_BONUS, problem);
  if (grossOf(w) <= CAP) return w;
  let low = -GROSS_BONUS, high = 1e-4;
  while (grossOf(bookAt(high, problem)) > CAP) { low = high; high *= 2; }
  for (let round = 0; round < 9; round++) {
    const price = 0.5 * (low + high);
    if (grossOf(bookAt(price, problem)) > CAP) low = price;
    else high = price;
  }
  return bookAt(high, problem);
}

