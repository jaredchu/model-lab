import {execFileSync} from 'node:child_process';
import {readFileSync} from 'node:fs';
// npm runs both commands in site/, including Astro's bundled prerender step.
const dir = '../learn/';
export const script = readFileSync(dir+'gradient.py','utf8') + `

if __name__ == '__main__':
    import json
    rows = []
    for rate in (0.01, 0.10, 0.20, 0.30, 0.40, 0.41):
        weights = [fit(rate, step) for step in range(13)]
        rows.append(dict(rate=rate, weights=weights,
                         train=mse(weights[-1], TRAIN), test=mse(weights[-1], TEST)))
    print(json.dumps(rows, indent=2))
`;
// The reference prints a lesson first; take just the six-run JSON for the table.
const output = execFileSync('python3',['-I','-B','-'], {input:script, encoding:'utf8'});
export const rows = JSON.parse(output.slice(output.indexOf('[\n')));
