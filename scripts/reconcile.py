#!/usr/bin/env python3
"""Apply data/reconciliation_2027.csv to the first coding and write the reconciled files.

Usage: python3 scripts/reconcile.py
Reads  data/coding_workflows.csv, data/coding_projects.csv (first coding, unchanged) and data/reconciliation_2027.csv.
Writes data/coding_workflows_2026-12-22.csv and data/coding_projects_2026-12-22.csv.
"""
import csv, os

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
OUT = '2026-12-22'
MANUAL = 'manual/ad hoc only'


def read(name):
    with open(os.path.join(D, name), encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def write(name, fields, rows):
    with open(os.path.join(D, name), 'w', newline='') as f:
        w = csv.DictWriter(f, fields, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


rec = read('reconciliation_2027.csv')

# Workflows: W01 to W67 follow the row order of the first coding
wf = read('coding_workflows.csv')
fields = ['id'] + list(wf[0].keys()) + ['changed_fields']
for i, r in enumerate(wf, 1):
    r['id'] = f'W{i:02d}'
    r['changed_fields'] = ''
by_id = {r['id']: r for r in wf}
for r in rec:
    if r['item'] == 'project':
        continue
    row = by_id[r['item']]
    if row['project'] != r['project']:
        raise SystemExit(f"{r['item']}: project mismatch")
    row[r['field']] = r['final']
    row['changed_fields'] = '; '.join(x for x in (row['changed_fields'], r['field']) if x)
by_id['W59']['notes'] += '; method: paired statistical comparison, a regression fails the run'

# Two projects became automated at reconciliation without a row among the 67. These rows are not double coded.
wf.append(dict(id='W68', project='CoreDNS', repo='coredns/ci', file='.circleci/config.yml (coredns-benchmark-tests)',
               commit_sha='326aa942bde33d4dcd6b19e05e0dfb4fd7b79f68', test_kind='micro-benchmark', trigger='per merge/push',
               schedule='', branches='coredns/ci', infrastructure='hosted runner (CircleCI)', decision='none (report only)',
               persistence='log only', visibility='none',
               notes='Runs go test -bench on a clone of CoreDNS. Starts when coredns/ci changes, not when CoreDNS changes',
               scope='perf-or-ci-repo', smoke_only='no', changed_fields='row added at reconciliation'))
wf.append(dict(id='W69', project='Harbor', repo='goharbor/perf', file='.github/workflows/test.yml',
               commit_sha='4c8c19d400ab3075c6a9da18307b4bcf6e30c494', test_kind='component/load', trigger='per PR;per merge/push',
               schedule='', branches='goharbor/perf', infrastructure='hosted runner (kind cluster)', decision='none (report only)',
               persistence='log only', visibility='none',
               notes='k6 suite at small size against a Harbor install. Thresholds are max>=0, so they never fail. Starts when goharbor/perf changes, not when Harbor changes',
               scope='perf-or-ci-repo', smoke_only='no', changed_fields='row added at reconciliation'))
write(f'coding_workflows_{OUT}.csv', fields, wf)

# Projects
pr = read('coding_projects.csv')
pfields = list(pr[0].keys()) + ['outcome_first_coding']
by_name = {r['project']: r for r in pr}
for r in pr:
    r['outcome_first_coding'] = r['outcome']
for r in rec:
    if r['item'] != 'project':
        continue
    row, new = by_name[r['project']], r['final']
    old = row['outcome']
    if new == old:
        continue
    for k in ('outcome_including_outside_scope', 'outcome_active'):
        if row[k] == old:
            row[k] = new
    row['outcome'] = new
    row['evidence'] = r['reason']
by_name['Dapr'].update(persisted_where='')
by_name['Flux'].update(persisted_where='')
for p in ('KEDA', 'Knative'):
    by_name[p]['automated_decision'] = 'none (limits exist but a breach does not fail the run)'
for p in ('CoreDNS', 'Harbor'):
    by_name[p]['automated_decision'] = 'none'
by_name['Harbor'].update(outcome_active=MANUAL, actions_runs_90d='0')
by_name['CoreDNS'].update(actions_runs_90d='not measured (CircleCI)')
write(f'coding_projects_{OUT}.csv', pfields, pr)
print(len(wf), 'workflow rows;', sum(r['outcome'] != r['outcome_first_coding'] for r in pr), 'project outcomes changed')
