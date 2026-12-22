export function run(rate) {
  const weights = [0];
  for (let i=0; i<12; i++) {
    const w = weights[i];
    weights.push(w - rate * 5 * (w - 3));
  }
  return weights;
}
export function behavior(n) {
  if (n === 41) return 'Diverging';
  if (n === 40) return 'Oscillating';
  if (n > 20) return 'Converging · zigzag';
  return n === 20 ? 'One-step fit' : 'Converging';
}
export const x = step => 40 + 36 * step;
export const y = weight => 20 + (9 - weight) * 17;
export const points = weights => weights.map((v,i)=>`${x(i)},${y(v)}`).join(' ');
export function summary(n, weights) {
  const w = weights[12], mse = 2.5*(w-3)**2;
  const loss = mse > 0 && mse < .001 ? mse.toExponential(2) : mse.toPrecision(3);
  return `${behavior(n)} · Step 12 · weight ${w.toFixed(6)} · train MSE ${loss}`;
}
