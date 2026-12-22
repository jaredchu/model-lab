// Course order is independent of experiment numbers and historical Python filenames.
export const parts = [
  {id:'I', title:'How machines learn', goal:'Train a model with one adjustable number.'},
  {id:'II', title:'Neural networks', goal:'Fit a curve and check it on points the model never saw.'},
  {id:'III', title:'Learning language', goal:'Build a character model that can generate text.'},
];

const outline = [
  ['I','01','what-is-a-model','What is a model?',3,'Find the adjustable number in a prediction rule.'],
  ['I','02','predictions','Predictions and errors',3,'Tell how far a guess missed, and in which direction.'],
  ['I','03','loss','Loss functions',4,'Combine several mistakes without letting them cancel.'],
  ['I','04','gradients','Understanding gradients',5,'Use two nearby guesses to read the slope of a loss curve.'],
  ['I','05','gradient-descent','Gradient descent',6,'Turn a slope into a better guess and find out when a step is too large.','001-learning-rate'],
  ['I','A','train-a-model','Train your first model',7,'Run twelve updates and test the learned rule on two new inputs.'],
  ['II','06','neurons','Neurons and biases',3,'Give a model a second way to change its predictions.'],
  ['II','07','forward-pass','The forward pass',4,'Trace a number through two layers and record each intermediate value.'],
  ['II','08','backpropagation','Backpropagation',6,'Trace two paths back to a shared weight and check for cancellation.','002-backprop'],
  ['II','09','neural-networks','Activation functions',6,'Use a hinge to do something a straight line cannot.','003-activations'],
  ['II','B','fit-a-curve','Fit a curve',7,'Compare a straight line, ReLU and Tanh on unseen midpoints.'],
  ['III','10','tokens','Turning text into numbers',3,'Encode a sentence and pair each token with its successor.'],
  ['III','11','bigrams','Character bigrams',5,'Predict a letter from its neighbor and see what the model forgets.','004-bigrams'],
  ['III','12','softmax','Softmax',4,'Turn arbitrary scores into probabilities that add up to one.'],
  ['III','13','perplexity','Cross-entropy and perplexity',5,'Measure the cost of a surprising letter on new text.'],
  ['III','14','embeddings','Token embeddings',6,'Build a table of predictions from two smaller tables.','005-embeddings'],
  ['III','C','generate-text','Build a language model',8,'Count pairs, sample a letter and feed it back into the model.'],
];

export const steps = outline.map(([part,number,slug,label,minutes,summary,experiment],index)=>({
  part, number, slug, label, minutes, summary, index,
  series: /^\d/.test(number) ? `Lesson ${number}` : `Lab ${number}`,
  path:`/learn/${slug}/`, experiment:experiment ? `/experiments/${experiment}/` : null,
}));
export const stepFor = path => steps.find(s=>s.path===path || s.experiment===path);
