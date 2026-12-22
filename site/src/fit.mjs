// Fixed axes across every model and checkpoint. The target is sampled at the same inputs.
export const px = x => 258 + 202*x;
export const py = y => 170 - 100*y;
export const points = (xs, ys) => xs.map((x,i) => `${px(x)},${py(ys[i])}`).join(' ');
export const error = (xs, ys) => {
  const test = xs.flatMap((x,i) => i%2 ? [(ys[i] - x*x)**2] : []);
  return test.reduce((a,b) => a+b,0)/test.length;
};
export const caption = (xs, model, frame) =>
  `${model.name} · ${model.parameters} parameters · seed 0 · midpoint MSE ${error(xs,frame.prediction).toPrecision(4)}`;
