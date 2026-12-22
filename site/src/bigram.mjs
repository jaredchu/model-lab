import data from '../../experiments/004-bigrams.json' with {type:'json'};
const {alphabet, alpha, counts, fit} = data;
const totals = [...alphabet].map((_,j)=>counts.reduce((n,row)=>n+row[j],0));

export function predict(prefix, model) {
  const i = alphabet.indexOf(prefix.at(-1));
  if (!prefix || i<0 || [...prefix].some(c=>!alphabet.includes(c))) return [];
  const row = model==='Unigram' ? totals : counts[i];
  const total = row.reduce((x,y)=>x+y,0) + alphabet.length*alpha;
  return [...alphabet].map((token,j)=>({token, count:row[j],
    probability:model==='Neural' ? fit.probabilities[i][j] : (row[j]+alpha)/total,
  })).sort((a,b)=>b.probability-a.probability);
}

export function sample(row, draw) {
  for (const {token, probability} of row) {
    draw -= probability;
    if (draw<0) return token;
  }
  return row.at(-1).token; // rounding at the upper boundary
}
