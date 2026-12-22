#!/usr/bin/env python3
"""Agreement between the two independent codings (amendment 1, section 3).

Usage: python3 scripts/agreement_full.py
Compares the first coding with the second coder's sheets as returned, before any discussion.
Writes analysis/agreement_full_2026-12-22.json and .md.

The first coding uses free text with details, the second uses a fixed list of values.
The functions below map both to the same categories. Manual dispatch is ignored when a
workflow has another trigger, because the coding sheet had no way to record it.
"""
import csv, json, os, random
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED, N = 20261217, 2000
LEVELS = ['none', 'manual/ad hoc only', 'on demand only', 'automated, not persisted',
          'automated and persisted', 'automated, persisted and compared']
# Projects named in an example in the codebook copy that the second coder worked from
NAMED = {'Vitess', 'KubeVirt', 'Envoy', 'OpenTelemetry', 'Kubeflow', 'Meshery', 'Open Policy Agent (OPA)',
         'KEDA', 'Karmada', 'Falco', 'Istio', 'Kubernetes', 'Knative'}


def read(name):
    with open(os.path.join(ROOT, 'data', name), encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def kind(t):
    for p in ('micro-benchmark', 'component/load', 'end-to-end cluster scale'):
        if t.startswith(p): return p
    return t


def trigger(t):
    t = t.lower()
    k = [n for n, s in (('per PR', 'per pr'), ('per merge/push', 'per merge/push'), ('scheduled', 'scheduled'),
                        ('on demand', 'on demand'), ('release', 'release')) if s in t]
    return ';'.join(k) or 'manual only'


def infra(t):
    t = t.lower()
    if t.startswith('cloud'): return 'cloud cluster'
    if t.startswith(('self-hosted', 'external bench', 'dedicated')): return 'self-hosted or bare metal'
    if 'prow' in t: return 'Prow cluster'
    if t.startswith('hosted'): return 'hosted runner'
    return t


def decision(t):
    for p in ('none', 'fixed threshold', 'statistical', 'baseline', 'unknown'):
        if t.startswith(p): return p
    return t


def persistence(t):
    if t.startswith('log'): return 'log only'
    if t.startswith(('CI art', 'CI cache')): return 'CI artifact'
    if t.startswith('repository'): return 'repository history'
    if t.startswith(('external bucket', 'external storage')): return 'external storage'
    if t.startswith('external dash'): return 'external dashboard or database'
    if t.startswith('release assets'): return 'release assets'
    return t


def kappa(x, y, cats, weights):
    n, k = len(x), len(cats)
    idx = {c: i for i, c in enumerate(cats)}
    d = {'none': lambda a, b: float(a != b), 'linear': lambda a, b: abs(a - b) / (k - 1),
         'quadratic': lambda a, b: ((a - b) / (k - 1)) ** 2}[weights]
    obs = sum(d(idx[a], idx[b]) for a, b in zip(x, y)) / n
    cx, cy = Counter(x), Counter(y)
    exp = sum(cx[a] * cy[b] * d(idx[a], idx[b]) for a in cx for b in cy) / n ** 2
    return 1 - obs / exp if exp else None


def compare(name, x, y, cats=None, weights='none'):
    cats = cats or sorted(set(x) | set(y))
    rng, boot, n = random.Random(SEED), [], len(x)
    for _ in range(N):
        s = [rng.randrange(n) for _ in range(n)]
        k = kappa([x[i] for i in s], [y[i] for i in s], cats, weights)
        if k is not None: boot.append(k)
    boot.sort()
    same = sum(a == b for a, b in zip(x, y))
    return {'comparison': name, 'n': n, 'same': same, 'agreement': round(same / n, 3), 'weights': weights,
            'kappa': round(kappa(x, y, cats, weights), 3),
            'ci95': [round(boot[int(0.025 * len(boot))], 2), round(boot[int(0.975 * len(boot)) - 1], 2)]}


a, b = read('coding_workflows.csv'), read('second_coder_workflows_2026-12-21.csv')
assert all((p['repo'], p['file'], p['commit_sha']) == (q['repo'], q['file'], q['commit_sha']) for p, q in zip(a, b)) and len(a) == len(b) == 67
pa = {r['project']: r['outcome'] for r in read('coding_projects.csv')}
pb = {r['project']: r['outcome'] for r in read('second_coder_projects_2026-12-21.csv')}
assert set(pa) == set(pb) and len(pa) == 77
names = sorted(pa)
x, y = [pa[n] for n in names], [pb[n] for n in names]
res = [compare('project outcome', x, y, LEVELS, w) for w in ('none', 'linear', 'quadratic')]
u = [n for n in names if n not in NAMED]
res += [compare('project outcome, without projects named in codebook examples', [pa[n] for n in u], [pb[n] for n in u], LEVELS, w)
        for w in ('none', 'linear')]
for field, f in (('test_kind', kind), ('trigger', trigger), ('infrastructure', infra), ('decision', decision), ('persistence', persistence)):
    res.append(compare(field, [f(r[field]) for r in a], [f(r[field]) for r in b]))
g = lambda t: 'cloud cluster' if infra(t) == 'Prow cluster' else infra(t)
res.append(compare('infrastructure, Prow counted as cloud cluster', [g(r['infrastructure']) for r in a], [g(r['infrastructure']) for r in b]))

out = os.path.join(ROOT, 'analysis', 'agreement_full_2026-12-22')
with open(out + '.json', 'w') as f:
    json.dump({'seed': SEED, 'resamples': N, 'results': res}, f, indent=1)
L = ['# Agreement between the two codings (generated by scripts/agreement_full.py)', '',
     'Both codings as first made, before discussion. 95% intervals: percentile bootstrap, 2,000 resamples, seed 20261217.', '',
     '| Comparison | Same | Agreement | Weights | Kappa | 95% interval |', '|---|---|---|---|---|---|']
L += [f"| {r['comparison']} | {r['same']} of {r['n']} | {r['agreement']:.0%} | {r['weights']} | {r['kappa']:.2f} | {r['ci95'][0]:.2f} to {r['ci95'][1]:.2f} |" for r in res]
open(out + '.md', 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
