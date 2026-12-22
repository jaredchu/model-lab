# Model Lab

Learn how machine learning models train by working through the math and
checking it in Python. If you can read a short Python function, you can
change a **learning rate**, watch a model overshoot its target, and check
backpropagation against PyTorch. The first two lessons need no GPU, account
or third-party packages.

[Start the course](https://lab.jaredchu.com/learn/what-is-a-model/) · [Course outline](https://lab.jaredchu.com/learn/) · [Python exercises](learn/README.md) · [How we check results](https://lab.jaredchu.com/methodology/)

## Run your first experiment

With Git and Python 3.11 or newer, run these commands in a terminal:

```sh
git clone https://github.com/jaredchu/model-lab.git
cd model-lab
python3 learn/gradient.py
```

The model predicts `y = w * x`. It starts at `w = 0` and learns from four
synthetic pairs: `(-2, -6)`, `(-1, -3)`, `(1, 3)` and `(2, 6)`. At a learning
rate of `0.1`, the last two lines should be:

```text
step 12   weight 2.999268   train MSE 0.00000134
Held-out MSE: 0.00001100
```

Now change just the learning rate. From the repository root:

```sh
python3 -c 'from learn.gradient import fit; print([fit(0.4, i) for i in range(6)])'
```

```text
[0.0, 6.0, 0.0, 6.0, 0.0, 6.0]
```

The weight jumps across the answer, `3`, without getting closer. The
threshold depends on the data and loss function. It is not a recommended
learning rate for neural networks.

## Course and reproducible experiments

The [guided course](https://lab.jaredchu.com/learn/) has 14 short lessons
and three practice labs. Train a one-weight model, fit a curve and generate
text one character at a time. Experiments are optional. Completion and your
last step are stored in this browser when storage is available.

The five original Python exercises below retain their filenames and experiment
numbers. Their course counterparts are lessons 05, 08, 09, 11 and 14.

| Python exercise | Question | Evidence |
| --- | --- | --- |
| [01 · Gradient descent](learn/gradient.py) | When does a larger step make training worse? | [Six learning rates](https://lab.jaredchu.com/experiments/001-learning-rate/) · [Full trajectories](https://lab.jaredchu.com/results.json) |
| [02 · Backpropagation](learn/02-backpropagation.md) | How can two nonzero gradients cancel? | [Hand gradients vs. PyTorch](https://lab.jaredchu.com/experiments/002-backprop/) · [Recorded CPU results](experiments/002-backprop.json) |
| [03 · Neural networks](learn/03-neural-networks.md) | Can a hidden layer bend a line? | [Compare four CPU models](https://lab.jaredchu.com/experiments/003-activations/) · [Training code](learn/activations.py) · [Five-seed results](experiments/003-activations.json) |
| [04 · Character bigrams](learn/04-bigrams.md) | How much does one preceding character tell us? | [Try the predictor](https://lab.jaredchu.com/learn/bigrams/) · [Compare perplexities](https://lab.jaredchu.com/experiments/004-bigrams/) · [Text and training code](learn/bigrams.py) · [Count and neural predictions](experiments/004-bigrams.json) |
| [05 · Token embeddings](learn/05-embeddings.md) | How many numbers does each character need? | [Work out a dot product](https://lab.jaredchu.com/learn/embeddings/) · [Compare three widths](https://lab.jaredchu.com/experiments/005-embeddings/) · [Training code](learn/embeddings.py) · [All CPU runs](experiments/005-embeddings.json) |

Run `python3 learn/backprop.py` to compare the chain rule with central
differences. [Exercise 02](learn/02-backpropagation.md) includes the optional
PyTorch comparison, whose command requires [uv](https://docs.astral.sh/uv/getting-started/installation/)
and downloads dependencies. The four constructed cases test derivatives, not model
accuracy on real-world data.

```sh
python3 -m unittest discover -s tests -v
```

See the [Astro site setup](site/README.md) to build the interactive notebook
and [project context](context.md) for the current scope and next experiment.

## Help, maintenance and license

[Jared Chu](https://jaredchu.com/) maintains [Model Lab](https://lab.jaredchu.com/)
as an independent learning project. [Open a GitHub issue](https://github.com/jaredchu/model-lab/issues)
for questions, incorrect results or broken examples. Include your Python
version, command, expected result and sanitized output. Never post credentials
or private data. Support is best effort.

Code and documentation are [MIT licensed](LICENSE). The site uses a
[Tabler Icons](https://tabler.io/icons) outline subset with the
[original MIT notice](site/public/tabler.svg). See [About](https://lab.jaredchu.com/about/)
for how AI assistants contributed.

## Optional: live GPU pricing

On macOS or Linux, the optional FPT AI Factory planner estimates GPU compute
costs. It cannot provision infrastructure or spend funds. Try it offline first:

```sh
./lab check experiments/000-gpu-check.toml
./lab --config lab.example.toml budget
```

The example budget is deliberately stale. `./lab` prefers a locally installed
Python 3.11+ via `uv` offline and otherwise uses `python3`.

<details>
<summary>Live pricing setup, billing assumptions and exit codes</summary>

For live stock and price information, copy [lab.example.toml](lab.example.toml) to `.lab.toml` (ignored). Under
`[fpt]`, enter the organization and workspace UUIDs, not their display names.
See [FPT's GPU VM guide](https://docs.fptcloud.com/docs/fpt-ai-factory/service-api-endpoint/gpu-vm/)
for the identifiers. Do not copy browser cookies. Use a least-privilege PAT
where available. Supply `FPTAI_PAT` through the process environment or set
`env_file` to an absolute path to your own private regular file (mode 600)
with a single `FPTAI_PAT=value` line. Environment takes precedence. No shell
expansion. Never put credentials in the example, command arguments or reports.

```sh
./lab gpu list          # available only
./lab gpu list --all    # include unavailable configurations
./lab budget            # offline, not a billing API
./lab plan experiments/000-gpu-check.toml
```

The only remote operation is POST `gpu-vm.flavor.list` over HTTPS to
`api-neo.fpt.ai` with `X-Region: all`. No redirects, browser or write endpoints.
`plan` fetches current stock and rates even if the budget is unknown.
If any in-stock row has missing or unsupported pricing, the entire catalog
is rejected rather than silently omitting it or using a fallback price.
`check` only validates the four fields in the [compute spec](experiments/000-gpu-check.toml):
exact catalog name and region, total minutes (1–60), and compute cap (1–300 US cents).

**Interpreting the numbers**

- All monetary input is integer USD cents. The planning ceiling is at most
  $100/month. Set `credit` and `spent` from the same manual reconciliation,
  including other jobs. Use local calendar month-to-date spending and today's
  local `as_of` date. Refresh after any change. Unknown spend is **not** zero.
- Headroom is the lesser of credit after its reserve and monthly limit after
  its reserve and spending, floored at zero. Existing credits don't increase
  the monthly limit. This is not a live ledger or a provider-side cap.
- Allow time for setup and cleanup. Round duration up to five-minute billing
  blocks, hourly USD rate up to cents, then total up to cents. At $2.45/h,
  20 minutes is an estimated $0.82. This excludes extra storage, transfer,
  delays and other services. Stock and price can change.
- `plan` exits 0 for a compute estimate within both limits, 2 for blocked
  estimates (also used for CLI usage errors), 1 for a data or service failure.
  It never reserves funds or authorizes a run.

</details>

## Contributing experiments

Use a separate [experiment record](experiments/template.md) alongside the
compute-only TOML; the planner does not read Markdown.
State one question, a baseline, held-out cases, seed or deterministic inputs,
exact commands, model revision, hardware and cost. Report limitations and
negative results. Keep private data, output logs and weights outside Git.
