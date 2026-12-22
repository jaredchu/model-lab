"""Lesson 04: predict the next character from a single character.

No packages needed for counting. Add --torch to fit a softmax layer.
"""
import argparse
import json
import math
import random
import string

# Fixed before fitting. Each original sentence is a separate sequence.
ALPHABET = ' ' + string.ascii_lowercase + '.'
SIZE = len(ALPHABET)
ALPHA = 0.1
STEPS = 400
RATE = 0.08
TRAIN = (
    'the bell rings at dawn.',
    'a red boat waits by the pier.',
    'rain taps on the cabin roof.',
    'we lift the latch and step outside.',
    'the lake holds a pale blue sky.',
    'a gull glides over the water.',
    'two children wave from the bridge.',
    'hello calls the keeper of the light.',
    'the little ferry leaves at noon.',
    'a small dog sleeps under a bench.',
    'we pack bread and apples for the trip.',
    'a quiet breeze fills the sail.',
    'the old clock ticks in the hall.',
    'a fox slips into the tall grass.',
    'the tide turns near the stone wall.',
    'june brings long evenings to the bay.',
    'we watch a silver fish jump.',
    'a yellow kite floats above the hill.',
    'three lamps glow in the window.',
    'the last train rolls past the station.',
    'a warm meal waits on the table.',
    'the wind rattles the gate.',
    'we follow the path back to town.',
    'a thin moon shines over the harbor.',
)
HELD_OUT = (
    'a green canoe rocks beside the dock.',
    'mist hides the far shore.',
    'the baker sets out a tray of rolls.',
    'our muddy boots dry by the fire.',
    'a heron lands among the reeds.',
    'the stars appear above the village.',
)


def encode(text):
    return [ALPHABET.index(c) for c in text]  # Reject unsupported characters.


def pairs(lines):
    for line in lines:
        ids = encode(line)
        yield from zip(ids, ids[1:])


def counts(lines):
    table = [[0] * SIZE for _ in ALPHABET]
    for i, j in pairs(lines):
        table[i][j] += 1
    return table


def smooth(row):
    total = sum(row) + ALPHA * SIZE
    return [(n + ALPHA) / total for n in row]


def neural(table):
    """One-hot input times a learned matrix selects one row of logits."""
    import torch

    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    weights = torch.tensor(table, dtype=torch.float64) + ALPHA
    logits = torch.nn.Parameter(torch.zeros_like(weights))
    optimizer = torch.optim.Adam([logits], lr=RATE)
    for _ in range(STEPS):
        optimizer.zero_grad()
        log_probs = logits.log_softmax(dim=1)
        loss = -(weights * log_probs).sum() / weights.sum()
        loss.backward()
        optimizer.step()
    return logits.detach().softmax(dim=1).tolist()


def score(model, lines):
    costs = [-math.log2(model[i][j]) for i, j in pairs(lines)]
    bits = math.fsum(costs) / len(costs)
    return {'pairs': len(costs), 'bits': bits, 'perplexity': 2**bits}


def generate(model, prefix, seed=0, steps=40):
    rng = random.Random(seed)
    current = encode(prefix)[-1]
    for _ in range(steps):
        current = rng.choices(range(SIZE), weights=model[current])[0]
        prefix += ALPHABET[current]
        if ALPHABET[current] == '.':
            break
    return prefix


def experiment(with_torch=False):
    table = counts(TRAIN)
    # Pool the same training targets, ignoring the preceding character.
    unigram = smooth([sum(column) for column in zip(*table)])
    bigram = [smooth(row) for row in table]
    models = {'Unigram': [unigram] * SIZE, 'Counts': bigram}
    result = {'alphabet': ALPHABET, 'alpha': ALPHA, 'counts': table}
    if with_torch:
        import torch
        fitted = neural(table)
        models['Neural'] = fitted
        result['fit'] = {'torch': str(torch.__version__), 'steps': STEPS, 'rate': RATE,
                         'max_gap': max(abs(a-b) for i in range(SIZE)
                                        for a,b in zip(bigram[i], fitted[i])),
                         'probabilities': fitted}
    result['unseen_events'] = sum(table[i][j] == 0 for i, j in pairs(HELD_OUT))
    result['scores'] = {name: {'train': score(model, TRAIN), 'test': score(model, HELD_OUT)}
                        for name, model in models.items()}
    result['sample'] = generate(bigram, 'hell')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--torch', action='store_true', help='also train the neural bigram')
    parser.add_argument('--json', action='store_true', help='print complete experiment data')
    args = parser.parse_args()
    report = experiment(args.torch)
    if args.json:
        print(json.dumps(report, indent=2, allow_nan=False))
    else:
        for name, splits in report['scores'].items():
            test = splits['test']
            print(f"{name}: {test['bits']:.6f} bits/character, perplexity {test['perplexity']:.6f}")
        if args.torch:
            print(f"Largest probability gap: {report['fit']['max_gap']:.3g}")
        print('Sample from counts:', report['sample'])
