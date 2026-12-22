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
