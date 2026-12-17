import json, glob, statistics as st, sys
tag = sys.argv[1]; rows = {}
for f in sorted(glob.glob(f'audit/data/{tag}-*-[123].json')):
    d = json.load(open(f, encoding='utf-8')); c = d['categories']; a = d['audits']; k = f.replace('\\', '/').split('/')[-1].split('-')[1]
    r = dict(perf=round(c['performance']['score'] * 100), a11y=round(c['accessibility']['score'] * 100), bp=round(c['best-practices']['score'] * 100), seo=round(c['seo']['score'] * 100),
      fcp=a['first-contentful-paint']['numericValue'] / 1000, lcp=a['largest-contentful-paint']['numericValue'] / 1000, cls=a['cumulative-layout-shift']['numericValue'], tbt=a['total-blocking-time']['numericValue'], tti=a['interactive']['numericValue'] / 1000, si=a['speed-index']['numericValue'] / 1000,
      kb=a['total-byte-weight']['numericValue'] / 1024, req=len(a['network-requests']['details']['items']))
    rows.setdefault(k, []).append(r); print(f[-22:], {x: (round(y, 2) if isinstance(y, float) else y) for x, y in r.items()})
    for cat in ('accessibility', 'seo', 'best-practices'):
        bad = [x['id'] for x in c[cat]['auditRefs'] if a[x['id']]['score'] == 0]
        if bad: print('   failed', cat, bad)
med = {k: {x: round(st.median([r[x] for r in v]), 2) for x in v[0]} for k, v in rows.items()}
for k, v in med.items(): print(k, 'MEDIAN', v)
json.dump(med, open(f'audit/data/{tag}-median.json', 'w'), indent=1)
