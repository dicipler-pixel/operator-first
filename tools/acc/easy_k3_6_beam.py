#!/usr/bin/env python3
"""Beam every short row held by 3-6 teams (either board); report AC / Stable lines at or under the live record."""
import json, gzip, os, sys, subprocess, time
from multiprocessing import Pool
S = '/tmp/claude-0/-home-user-operator-first/644f7765-aca6-5d39-980a-3e4ddc6288c0/scratchpad'
sys.path.insert(0, '/home/user/operator-first/tools/acc/upgh')
import symmetry_recog as SR
from verifier import core, stable_core
L = '/home/user/operator-first/research/acc/live/'; TS = '20261130T1336Z'; W = sys.argv[1]; RMAX = int(sys.argv[2])
NO = {"09839", "02257", "09311", "06403", "04718", "05378"}
B = {p: {x['challengeId']: x for x in json.load(gzip.open(L + f'boards/{p}_{TS}.json.gz'))['data']['items']} for p in ('ac', 'stable_ac')}
mine = {}
for it in json.load(open(L + 'mine_20261129T2331Z.json'))['items']:
    for r in it.get('results') or []:
        if r.get('ok'): c = r['challenge_id']; mine[c] = min(mine.get(c, 10 ** 9), r['length'])
nums = set()
for p, pre in (('ac', 'ac-'), ('stable_ac', 'sac-')):
    for c, x in B[p].items():
        n = c.split('-')[1]
        if x['status'] == 'solved' and 3 <= x['kTeams'] <= 6 and x['currentBestLength'] <= RMAX and n not in NO and mine.get(c) != x['currentBestLength']:
            nums.add(n)
E = {1: 0, -1: 1, 2: 2, -2: 3}
def run(n):
    a, b = SR.CH['ac-' + n]['initial_relators']; ra = B['ac']['ac-' + n]; rs = B['stable_ac']['sac-' + n]
    env = dict(os.environ, BEAM_H='1', BEAM_DIV='0.8', BEAM_QUOTA='16', BEAM_ELITE='5000', BEAM_DUAL='0.75')
    t0 = time.time(); out = ''
    try:
        out = subprocess.run([S + '/cstd/bin/acc_beam', S + '/cstd/bin/T8.tab', W, str(ra['currentBestLength'] + 4), str(len(a)), *[str(E[x]) for x in a],
                              str(len(b)), *[str(E[x]) for x in b]], capture_output=True, text=True, env=env, timeout=1500).stdout
    except subprocess.TimeoutExpired: pass
    res = dict(num=n, ac_rec=ra['currentBestLength'], ac_k=ra['kTeams'], sac_rec=rs['currentBestLength'], sac_k=rs['kTeams'], sec=round(time.time() - t0))
    for l in out.splitlines():
        f = l.split()
        if not f or f[0] not in ('AC', 'SAC') or f[1] == 'NONE': continue
        p = [int(x) for x in f[3:]]
        if f[0] == 'AC' and core.verify(SR.CH['ac-' + n], p, 'ac-r2-v1', SR.LIM)['ok']:
            res['ac'] = p
            if stable_core.verify(SR.CH['sac-' + n], p + [16, 15], 'sac-r8-v1', SR.LIM).get('ok'):
                if 'sac' not in res or len(p) + 2 < len(res['sac']): res['sac'] = p + [16, 15]
        if f[0] == 'SAC' and stable_core.verify(SR.CH['sac-' + n], p, 'sac-r8-v1', SR.LIM).get('ok'):
            if 'sac' not in res or len(p) < len(res['sac']): res['sac'] = p
    return res
if __name__ == '__main__':
    nums = sorted(nums, key=lambda n: B['ac']['ac-' + n]['currentBestLength'])
    print('rows', len(nums), 'W', W, flush=True); res = []; hits = []
    with Pool(4) as P:
        for r in P.imap_unordered(run, nums):
            res.append(r); json.dump(res, open(f'res_W{W}.json', 'w'))
            for key, rec, k in (('ac', r['ac_rec'], r['ac_k']), ('sac', r['sac_rec'], r['sac_k'])):
                if key in r and len(r[key]) <= rec and 3 <= k <= 6:
                    cid = ('ac-' if key == 'ac' else 'sac-') + r['num']
                    hits.append(f'{cid}: {r[key]}'); print('HIT', cid, len(r[key]), 'record', rec, 'k', k, flush=True)
    open(f'hits_W{W}.txt', 'w').write('\n'.join(hits) + ('\n' if hits else ''))
    print('done', len(res), 'rows; hits', len(hits), flush=True)
