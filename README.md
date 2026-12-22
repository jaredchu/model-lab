# Model Lab

[Interactive notebook](https://lab.jaredchu.com/) · [Learning path](learn/README.md) · [MIT](LICENSE)

Learn how models train by running small experiments and checking the math.

| Lesson | Exercise | Reproduce |
| --- | --- | --- |
| [01 · Gradient descent](https://lab.jaredchu.com/learn/gradient-descent/) | When does a larger step make training worse? | [One-weight model](learn/gradient.py) |
| [02 · Backpropagation](learn/02-backpropagation.md) | When can two gradient paths cancel? | [Manual vs PyTorch](experiments/002-backprop.json) |

Both lessons run locally with the standard library. PyTorch is optional for
the independent autograd comparison. See [site setup](site/README.md) for
the Astro notebook. The optional planner reads FPT AI Factory GPU prices. **It cannot provision resources,
modify cloud infrastructure, pay bills or run jobs remotely.**

## Start without an account

From the checkout root on macOS or Linux, use Python 3.11+ (standard library
only). The `./lab` launcher prefers an already installed interpreter via
`uv` offline, otherwise `python3`. You can also use `python3 -m model_lab`.
If your system Python is older, use `uv run --offline --no-project --python 3.12 python`
with an installed 3.12 for the Python commands below.

```sh
python3 learn/gradient.py
python3 learn/backprop.py
python3 -m unittest discover -s tests -v
./lab check experiments/000-gpu-check.toml
./lab --config lab.example.toml budget
```

[Project context](context.md)

## Optional: live GPU pricing

Copy [lab.example.toml](lab.example.toml) to `.lab.toml` (ignored). Under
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

### Interpreting the numbers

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

## Contributing experiments

Use a separate [experiment record](experiments/template.md) alongside the
compute-only TOML; the planner does not read Markdown.
State one question, a baseline, held-out cases, seed or deterministic inputs,
exact commands, model revision, hardware and cost. Report limitations and
negative results. Keep private data, output logs and weights outside Git.
