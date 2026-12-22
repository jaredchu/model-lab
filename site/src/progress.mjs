import {steps} from './course.mjs';

export const key = 'model-lab:course:v1';
const paths = steps.map(step=>step.path);

// Never navigate to a URL read directly from browser storage.
export function readProgress(raw) {
  let data;
  try { data = JSON.parse(raw); } catch { /* Ignore malformed or older data. */ }
  const done = paths.filter(p=>Array.isArray(data?.done) && data.done.includes(p));
  return {done, last:paths.includes(data?.last) ? data.last : null};
}

export function resume({done,last}) {
  const start = Math.max(0,paths.indexOf(last));
  return [...steps.slice(start), ...steps.slice(0,start)].find(step=>!done.includes(step.path));
}
