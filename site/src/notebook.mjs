// One public identity per document. Dates record actual publication and editorial changes.
export const author = 'Jared Chu';
export const repo = 'https://github.com/jaredchu/model-lab';
const revision = '5ca1c4b1916897f8e16d674e1dcab0cf1f4f6ab0';
const first = {published:'2026-12-22', modified:'2026-12-22', revision};
const activations = {published:'2026-12-22', modified:'2026-12-22', revision:'73bba1388456c25dc7c73c032ee0f73273a4df16'};
const bigrams = {published:'2026-12-22', modified:'2026-12-22', revision:'b6d6bff215e0713ff95f31198f946f801f93adf1'};
const embeddings = {published:'2026-12-22', modified:'2026-12-22', revision:'caab13d79097d9f6533b95b17c30931b8451f66d'};
const summaries = {
  'embeddings': 'Work out a dot product and see how two short vectors predict the next letter.',
  '005-embeddings': 'Compare three embedding widths with the full table on eight new sentences.',
  'bigrams': 'Type a prefix and sample a character. See why a model gives the same odds after “hell” and “bell”.',
  '004-bigrams': 'Measure the value of one character of context and check a learned table against counts.',
  'neural-networks': 'Try to bend a line with 49 parameters. Switch on an activation and replay the same training task.',
  '003-activations': 'Compare linear layers, ReLU and Tanh on 16 unseen midpoints across five seeds.',
  'gradient-descent': 'Work out a single update. Change the learning rate and see when training stops converging.',
  'backpropagation': 'Trace a shared weight along two paths and find out why their gradients can cancel.',
  '002-backprop': 'Compare the chain rule, central differences and automatic differentiation on four inputs.',
  '001-learning-rate': 'Compare six runs with the same starting point and twelve updates apiece.',
};
const entries = [
  ['/', 'Home', 'WebPage', 'Model training', 'from first principles'],
  ['/learn/', 'Lessons', 'CollectionPage', 'Machine learning', 'lessons in Python'],
  ['/learn/gradient-descent/', 'Gradient descent', 'LearningResource', 'Gradient descent', 'One weight, one step', 'Lesson 01', first],
  ['/learn/backpropagation/', 'Backpropagation', 'LearningResource', 'Backpropagation', 'One weight, two paths', 'Lesson 02', first],
  ['/learn/neural-networks/', 'Neural networks', 'LearningResource', 'Neural networks', 'Bending a line', 'Lesson 03', activations],
  ['/learn/bigrams/', 'Character bigrams', 'LearningResource', 'Character bigrams', 'Predict the next token', 'Lesson 04', bigrams],
  ['/learn/embeddings/', 'Token embeddings', 'LearningResource', 'Token embeddings', 'Two smaller tables', 'Lesson 05', embeddings],
  ['/experiments/', 'Experiments', 'CollectionPage', 'Reproducible', 'experiments'],
  ['/experiments/001-learning-rate/', 'Learning rate and convergence', 'TechArticle', 'Six learning rates', 'Twelve steps', 'Experiment 001', first],
  ['/experiments/002-backprop/', 'Hand gradients vs. PyTorch', 'TechArticle', 'Hand gradients', 'vs. PyTorch', 'Experiment 002', first],
  ['/experiments/003-activations/', 'Linear layers vs. ReLU and Tanh', 'TechArticle', 'Linear layers', 'vs. ReLU and Tanh', 'Experiment 003', activations],
  ['/experiments/004-bigrams/', 'Count vs. neural bigrams', 'TechArticle', 'Count vs. neural', 'character bigrams', 'Experiment 004', bigrams],
  ['/experiments/005-embeddings/', 'Embedding width vs. a full table', 'TechArticle', 'Embedding width', 'vs. a full table', 'Experiment 005', embeddings],
  ['/methodology/', 'Method', 'WebPage', 'How to check', 'a result'],
  ['/about/', 'About', 'AboutPage', 'About Model Lab', 'Jared Chu'],
];
export const pages = entries.map(([path,label,type,line1,line2,series,record]) => ({
  path,label,type,line1,line2,series,
  slug:path.split('/').at(-2) || 'home',
  parent:path.split('/').length === 4 ? `/${path.split('/')[1]}/` : '/',
  ...(series ? {...record,citationTitle:`${series}: ${label}`,source:record.draft ? undefined : `${repo}/blob/${record.revision}/`,summary:summaries[path.split('/').at(-2)]} : {}),
}));

export function membersOf(path) {
  const members = pages.filter(p => p.series && p.parent === path);
  return path === '/experiments/' ? members.reverse() : members;
}

export function pageFor(path) {
  const page = pages.find(p => p.path === path);
  if (!page) throw new Error(`No notebook metadata for ${path}`);
  return page;
}

export function describe(site, path, title, description) {
  const page = pageFor(path);
  const url = route => new URL(route, site).href;
  const canonical = url(path);
  const preview = url(`/previews/${page.slug}.png`);
  const trail = path === '/' ? [] : [pageFor('/'), ...(page.parent === '/' ? [] : [pageFor(page.parent)]), page];
  const ref = id => ({'@id':id});
  const person = {...ref(url('/about/#jared-chu')), '@type':'Person', name:author, url:url('/about/'), sameAs:['https://jaredchu.com/','https://github.com/jaredchu']};
  const by = ref(person['@id']);
  const web = {...ref(url('/#website')), '@type':'WebSite', name:'Model Lab', url:url('/'), publisher:by};
  const doc = {...ref(canonical+'#page'), '@type':page.type.endsWith('Page') ? page.type : 'WebPage',
    url:canonical, name:title, description, inLanguage:'en', image:preview, author:by, isPartOf:ref(web['@id'])};
  const graph = [person, web, doc];
  if (trail.length) {
    doc.breadcrumb = ref(canonical+'#breadcrumb');
    graph.push({...doc.breadcrumb, '@type':'BreadcrumbList',itemListElement:trail.map((p,i)=>({
      '@type':'ListItem', position:i+1, name:p.label, item:url(p.path),
    }))});
  }
  if (page.type === 'CollectionPage') {
    const members = membersOf(path);
    doc.mainEntity = {'@type':'ItemList', itemListElement:members.map((p,i)=>({
      '@type':'ListItem',position:i+1, name:p.label, url:url(p.path),
    }))};
  }
  if (page.type === 'AboutPage') doc.mainEntity = by;
  if (path === '/' || page.series) {
    const code = {...ref(url('/#source')), '@type':'SoftwareSourceCode', name:'Model Lab',
      codeRepository:repo, programmingLanguage:'Python',license:repo+'/blob/main/LICENSE',author:by};
    graph.push(code);
    if (!page.series) doc.about = ref(code['@id']);
    else {
      doc.mainEntity = ref(canonical+'#entry');
      graph.push({...doc.mainEntity, '@type':page.type, headline:page.type === 'TechArticle' ? page.citationTitle : title, name:page.label, description,
        mainEntityOfPage:ref(doc['@id']), url:canonical, image:preview, author:by, publisher:by,
        datePublished:page.published,dateModified:page.modified, inLanguage:'en',
        isBasedOn:page.draft ? undefined : repo+'/tree/'+page.revision, mentions:ref(code['@id'])});
    }
  }
  return {page,canonical,preview,trail,schema:{'@context':'https://schema.org','@graph':graph}};
}
