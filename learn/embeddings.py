"""Lesson 05: can two smaller tables replace one bigram table?

With PyTorch installed, run from the repository root: python -m learn.embeddings
"""
import argparse
import json
from statistics import median

from learn import bigrams as bg

# Fixed before fitting. Do not use the test set from Lesson 04 again.
TEST = (
    'a robin hops along the fence.',
    'two oars rest on the sand.',
    'we hear the kettle whistle.',
    'a grey cloud drifts past the sun.',
    'fresh paint dries on the door.',
    'the farmer carries a basket of plums.',
    'a lantern swings in the breeze.',
    'the last bus climbs the hill.',
)
WIDTHS = (2, 4, 8)
SEEDS = range(5)
PRIMARY = 4
MARGIN = 0.25


def fit(table, width, seed):
    """Each row of inputs is an embedding. Each output is a shared direction."""
    import torch

    generator = torch.Generator().manual_seed(seed)
    shape = (bg.SIZE, width)
    inputs = torch.nn.Parameter(torch.randn(shape, generator=generator, dtype=torch.float64))
    outputs = torch.nn.Parameter(torch.zeros_like(inputs))
    optimizer = torch.optim.Adam([inputs, outputs], lr=bg.RATE)
    weights = torch.tensor(table, dtype=torch.float64) + bg.ALPHA
    for _ in range(bg.STEPS):
        optimizer.zero_grad()
        logits = inputs @ outputs.T  # all 28 by 28 dot products at once
        loss = -(weights * logits.log_softmax(dim=1)).sum() / weights.sum()
        loss.backward()
        optimizer.step()
    with torch.no_grad():
        logits = inputs @ outputs.T
        probabilities = logits.softmax(dim=1)
        # A small worked example, not a checkpoint. Keep all 28 alternatives
        # in the softmax denominator even though we inspect only three.
        examples = []
        if (width, seed) == (2, 0):
            for context in 'lp':
                i = bg.ALPHABET.index(context)
                for target in 'loe':
                    j = bg.ALPHABET.index(target)
                    examples.append({'context': context, 'target': target,
                                     'terms': (inputs[i] * outputs[j]).tolist(),
                                     'denominator': logits[i].exp().sum().item(),
                                     'probability': probabilities[i, j].item()})
        return probabilities.tolist(), examples


def measure(model):
    return {'train': bg.score(model, bg.TRAIN), 'test': bg.score(model, TEST)}


def experiment():
    import torch

    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    counts = bg.counts(bg.TRAIN)
    full = {'parameters': bg.SIZE ** 2, **measure(bg.neural(counts))}
    models = []
    for width in WIDTHS:
        runs = []
        for seed in SEEDS:
            model, examples = fit(counts, width, seed)
            runs.append({'seed': seed, **measure(model)})
            if examples:
                runs[-1]['examples'] = examples
        bits = median(run['test']['bits'] for run in runs)
        models.append({'width': width, 'parameters': 2 * bg.SIZE * width, 'runs': runs,
                       'median_bits': bits, 'median_perplexity': 2 ** bits,
                       'delta_bits': bits - full['test']['bits']})
    return {'torch': str(torch.__version__), 'alphabet': bg.ALPHABET,
            'steps': bg.STEPS, 'rate': bg.RATE, 'alpha': bg.ALPHA,
            'test_lines': list(TEST), 'primary_width': PRIMARY, 'margin_bits': MARGIN,
            'full': full, 'embeddings': models}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', action='store_true', help='print every run')
    args = parser.parse_args()
    result = experiment()
    if args.json:
        print(json.dumps(result, indent=2, allow_nan=False))
    else:
        full = result['full']
        print('Model   Parameters   Test bits   Perplexity (median for embeddings)')
        print(f"Full    {full['parameters']:10}   {full['test']['bits']:9.5f}   {full['test']['perplexity']:10.5f}")
        for row in result['embeddings']:
            print(f"d={row['width']:<5} {row['parameters']:10}   {row['median_bits']:9.5f}   {row['median_perplexity']:10.5f}")
