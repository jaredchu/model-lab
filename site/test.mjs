import assert from 'node:assert/strict';
import test from 'node:test';
import {rows} from './reference.mjs';
import {run,behavior} from './src/model.mjs';
assert.deepEqual(rows.map(r=>r.rate),[.01,.1,.2,.3,.4,.41]);
for (const row of rows) test(`Python parity at ${row.rate}`,()=>{
  const w=run(row.rate);
  assert.equal(w.length,13);
  w.forEach((x,i)=>assert.ok(Math.abs(x-row.weights[i]) < 1e-12));
  assert.ok(Math.abs(2.5*(w[12]-3)**2-row.train)<1e-10);
  assert.ok(Math.abs(20.5*(w[12]-3)**2-row.test)<1e-10);
});
test('boundary behavior',()=>{
  assert.equal(behavior(20),'One-step fit');
  assert.equal(behavior(40),'Oscillating');
  assert.equal(behavior(41),'Diverging');
  assert.deepEqual(run(.40).slice(0,4),[0,6,0,6]);
});
import {x,y,summary} from './src/model.mjs';
test('every slider trajectory fits with clearance for markers and labels',()=>{
  for(let n=1;n<=41;n++) run(n/100).forEach((w,i)=>{
    assert.ok(x(i)-4.2>=30 && x(i)+4.2<494);
    assert.ok(y(w)-4.2>=20 && y(w)+4.2<=224);
  });
  assert.match(summary(30,run(.3)),/1.34e-6/);
  assert.match(summary(40,run(.4)),/Oscillating/);
});

import fits from '../experiments/003-activations.json' with {type:'json'};
import {px,py,points,error,caption} from './src/fit.mjs';
test('all measured checkpoints fit the fixed chart axes',()=>{
  assert.deepEqual(fits.models.map(m=>m.name),['Linear','Stacked','ReLU','Tanh']);
  assert.equal(fits.frame_seed,0);
  for(const model of fits.models){
    assert.deepEqual(model.frames.map(f=>f.epoch),[0,1,5,10,25,50,100,200,500,1000]);
    for(const {prediction} of model.frames){
      assert.equal(prediction.length,33);
      assert.equal(points(fits.grid,prediction).split(' ').length,33);
      prediction.forEach((p,i)=>{
        assert.ok(px(fits.grid[i])>=56 && px(fits.grid[i])<=460);
        assert.ok(py(p)>=18 && py(p)<=230);
      });
    }
  }
});
test('chart readout uses the seed-zero midpoint MSE, not the median',()=>{
  for(const model of fits.models){
    const frame=model.frames.at(-1);
    const expected=model.scores[0].held_out;
    assert.ok(Math.abs(error(fits.grid,frame.prediction)-expected)<1e-14);
    assert.ok(caption(fits.grid,model,frame).endsWith(expected.toPrecision(4)));
  }
});

import data from '../experiments/004-bigrams.json' with {type:'json'};
import {predict,sample} from './src/bigram.mjs';
test('each predictor matches the recorded counts or fitted probabilities',()=>{
  const {alphabet,counts,alpha,fit} = data;
  for(const model of ['Unigram','Counts','Neural']) [...alphabet].forEach((c,i)=>{
    const row=predict(c,model);
    assert.equal(new Set(row.map(r=>r.token)).size,28);
    let sum=0;
    row.forEach(({token,probability},k)=>{
      const j=alphabet.indexOf(token);
      const n=counts[i].reduce((a,b)=>a+b,0);
      const expected=model==='Neural'?fit.probabilities[i][j]:model==='Counts'?
        (counts[i][j]+alpha)/(n+28*alpha):(counts.reduce((s,r)=>s+r[j],0)+alpha)/(747+28*alpha);
      assert.ok(Math.abs(probability-expected)<1e-12);
      if(k) assert.ok(row[k-1].probability>=probability);
      assert.equal(sample(row,sum+probability/2), token);
      sum+=probability;
    });
    assert.ok(Math.abs(sum-1)<1e-12);
  });
});
test('only the last character matters for a bigram; a unigram ignores even that',()=>{
  for(const model of ['Neural','Counts']) {
    assert.deepEqual(predict('hell',model),predict('bell',model));
    assert.notDeepEqual(predict('hell',model),predict('help',model));
  }
  assert.deepEqual(predict('l','Unigram'),predict('p','Unigram'));
  for(const prefix of ['', 'X', '2abc', 'é']) assert.deepEqual(predict(prefix,'Counts'),[]);
});

import compression from '../experiments/005-embeddings.json' with {type:'json'};
test('the six worked dot products recover their 28-way probabilities',()=>{
  const examples=compression.embeddings.find(r=>r.width===2).runs.find(r=>r.seed===0).examples;
  assert.deepEqual(examples.map(e=>e.context+e.target),['ll','lo','le','pl','po','pe']);
  for(const {terms:[a,b],denominator,probability} of examples){
    assert.ok(Math.abs(Math.exp(a+b)/denominator-probability)<1e-12);
  }
  const [lo,po]=examples.filter(e=>e.target==='o');
  assert.ok(lo.terms[0]+lo.terms[1]>po.terms[0]+po.terms[1]);
  assert.ok(lo.probability<po.probability);
});
test('the width comparison uses the new test scores and all five seeds',()=>{
  const {full,embeddings}=compression;
  assert.equal(full.test.pairs,234);
  for(const row of embeddings){
    assert.deepEqual(row.runs.map(r=>r.seed),[0,1,2,3,4]);
    const middle=row.runs.map(r=>r.test.bits).sort((a,b)=>a-b)[2];
    assert.equal(row.median_bits,middle);
    assert.equal(row.delta_bits,middle-full.test.bits);
    assert.ok(row.delta_bits>0);
  }
});

import {parts,steps,stepFor} from './src/course.mjs';
import {membersOf,pageFor as notebookPage} from './src/notebook.mjs';
import {readProgress,resume} from './src/progress.mjs';

test('course order is shared by the syllabus, lesson identities and five experiment detours',()=>{
  assert.equal(steps.length,17);
  assert.equal(new Set(steps.map(s=>s.path)).size,steps.length);
  assert.deepEqual(membersOf('/learn/').map(p=>p.path),steps.map(s=>s.path));
  assert.deepEqual(steps.filter(s=>s.experiment).map(s=>s.experiment),membersOf('/experiments/').map(p=>p.path));
  for(const part of parts){
    const group=steps.filter(s=>s.part===part.id);
    assert.match(group.at(-1).series,/^Lab /);
  }
  steps.forEach((step,i)=>{
    assert.equal(step.index,i);
    assert.equal(stepFor(step.path),step);
    assert.equal(notebookPage(step.path).series,step.series);
    if(step.experiment) assert.equal(stepFor(step.experiment),step);
  });
});

test('resume ignores corrupt data, unknown destinations and duplicate completions',()=>{
  for(const value of [null,'{','null','[]','false','{"done":1,"last":"https://example.com"}']){
    assert.deepEqual(readProgress(value),{done:[],last:null});
    assert.equal(resume(readProgress(value)),steps[0]);
  }
  const first=steps[0].path;
  const state=readProgress(JSON.stringify({last:first,done:[first,first,'/about/']}));
  assert.deepEqual(state.done,[first]);
  assert.equal(resume(state),steps[1]);
});

test('resume stays on unfinished work, advances after completion and wraps to skipped steps',()=>{
  const last=steps.at(-1).path;
  assert.equal(resume({last,done:[]}),steps.at(-1));
  assert.equal(resume({last,done:[last]}),steps[0]);
  assert.equal(resume({last,done:steps.map(s=>s.path)}),undefined);
});
