# Survey analysis (plan fixed in SESSION_NOTES section 15).
# Usage: LOGO_REV2=<path to revision2>/ python3 step5_survey_analysis.py <google_form_export.csv>
# Writes pair_level.csv, alignment.csv, long_anonymised.csv (no emails) to the current folder.
import pandas as pd, numpy as np, sys
from scipy import stats
rng = np.random.default_rng(42)
import os
U = os.environ.get('LOGO_REV2', '/mnt/user-data/uploads/logo_study_session/revision2/')  # path to your revision2/ folder
raw = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else 'raw.csv')
pairs = pd.read_csv(U + 'survey/survey_pairs_PRIVATE_with_AI_predictions.csv')
order = pd.read_csv(U + 'survey/PAIR_ORDER.csv')
pred = pd.read_csv(U + 'work/predictions.csv').set_index('brand_id')
PARAMS = ['approachability', 'premiumness', 'excitement']
QW = {'approachability': 'APPROACHABLE', 'premiumness': 'PREMIUM', 'excitement': 'EXCITING'}

# ---- long format, anonymised ----
raw = raw.sort_values('Timestamp').reset_index(drop=True)
raw['rid'] = ['R%03d' % (i + 1) for i in range(len(raw))]
raw['iima'] = raw['Email address'].str.lower().str.contains('iima.ac.in')
rows = []
for _, r in raw.iterrows():
    for _, o in order.iterrows():
        for p in PARAMS:
            x = r[f"{o.pair_number}. Which logo looks more {QW[p]}?"]
            rows.append(dict(rid=r.rid, iima=r.iima, pair_n=o.pair_number, pair_id=o.pair_id, param=p, x=x))
L = pd.DataFrame(rows)
L['P'] = 4 - L.x
pp = pairs.set_index('pair_id')
for p in PARAMS:
    pp[f'sB_{p}'] = np.where(pp[f'AI_B_{p}'] == 'A', 1, -1)
    pp[f'sA_{p}'] = np.where(pp[f'AI_A_{p}'] == 'A', 1, -1)
    pp[f'gapA_{p}'] = [pred.loc[a, f'baseline_{p}'] - pred.loc[b, f'baseline_{p}'] for a, b in zip(pp.logo_A_id, pp.logo_B_id)]
L['s'] = [pp.loc[i, f'sB_{p}'] for i, p in zip(L.pair_id, L.param)]
L['sA'] = [pp.loc[i, f'sA_{p}'] for i, p in zip(L.pair_id, L.param)]
L['gapB'] = [pp.loc[i, f'gap_B_{p}'] for i, p in zip(L.pair_id, L.param)]
L['gapA'] = [pp.loc[i, f'gapA_{p}'] for i, p in zip(L.pair_id, L.param)]
L['industry'] = L.pair_id.str.split('-').str[0]
L['align'] = L.P * L.s
print('n respondents', L.rid.nunique(), '| model A and B same direction on all items:', (L.s == L.sA).all())

def boot_idx(df, col='align', B=4000):
    """Alignment Index with respondent-cluster bootstrap CI"""
    m = df.groupby('rid')[col].agg(['sum', 'count'])
    s, c = m['sum'].values, m['count'].values
    est = 100 * s.sum() / c.sum() / 3
    idx = rng.integers(0, len(m), (B, len(m)))
    bs = 100 * s[idx].sum(1) / c[idx].sum(1) / 3
    return est, np.percentile(bs, 2.5), np.percentile(bs, 97.5)

print('\n=== DATA QUALITY ===')
Xw = L.pivot_table(index='rid', columns=['pair_n', 'param'], values='x')
print('straight-liners (all 24 same):', (Xw.nunique(1) == 1).sum())
print('distinct values used per person:', Xw.nunique(1).value_counts().sort_index().to_dict())
ext = Xw.isin([1, 7]).mean(axis=1)
print('share of answers at 1 or 7 overall: %.2f; respondents with >=75%% extremes: %d' % (L.x.isin([1, 7]).mean(), (ext >= .75).sum()))
print('share of answers = 4: %.2f' % (L.x == 4).mean())
halo = L.pivot_table(index=['rid', 'pair_n'], columns='param', values='x')
same3 = (halo.nunique(1) == 1).groupby('rid').mean()
print('share of pairs where all 3 answers identical: %.2f; respondents doing it on >=6/8 pairs: %d' % ((halo.nunique(1) == 1).mean(), (same3 >= .75).sum()))
print('answer distribution:', L.x.value_counts().sort_index().to_dict())
print('IIMA emails:', raw.iima.sum(), 'other:', (~raw.iima).sum())

print('\n=== PAIR-LEVEL HUMAN PREFERENCE (P: + = Logo A, - = Logo B) ===')
out = []
for (pid, p), g in L.groupby(['pair_id', 'param']):
    m = g.P.mean(); se = g.P.std(ddof=1) / np.sqrt(len(g)); lo, hi = m - 1.96 * se, m + 1.96 * se
    s = g.s.iloc[0]
    verdict = 'undecided' if lo <= 0 <= hi else ('MATCH' if np.sign(m) == s else 'MISMATCH')
    out.append(dict(pair=pid, logos=f"{pp.loc[pid,'logo_A']} vs {pp.loc[pid,'logo_B']}", param=p, pred='A' if s > 0 else 'B',
                    gapB=g.gapB.iloc[0], gapA=round(g.gapA.iloc[0], 2), human_mean=round(m, 2), lo=round(lo, 2), hi=round(hi, 2),
                    pctA=round((g.P > 0).mean() * 100), pctEq=round((g.P == 0).mean() * 100), pctB=round((g.P < 0).mean() * 100),
                    d=round(m / g.P.std(ddof=1), 2), align=round(100 * (g['align'].mean()) / 3), verdict=verdict))
T = pd.DataFrame(out)
pd.set_option('display.width', 250)
for p in PARAMS:
    print(T[T.param == p].drop(columns='param').to_string(index=False)); print()
T.to_csv('pair_level.csv', index=False)

print('=== ALIGNMENT INDEX (-100..+100), 95% respondent-bootstrap CI ===')
res = []
def add(label, df):
    e, lo, hi = boot_idx(df)
    pm = df.groupby('pair_id')['align'].mean() * 100 / 3
    t = stats.ttest_1samp(pm, 0) if len(pm) > 2 else None
    res.append(dict(group=label, index=round(e, 1), lo=round(lo, 1), hi=round(hi, 1), pairs_matched=f"{(pm>0).sum()}/{len(pm)}",
                    pair_level_p=round(t.pvalue, 3) if t is not None else np.nan))
add('OVERALL', L)
for p in PARAMS: add(p, L[L.param == p])
for ind in ['BEAU', 'BEV', 'FASH', 'FOOD']: add('ind ' + ind, L[L.industry == ind])
for p in PARAMS:
    for ind in ['BEAU', 'BEV', 'FASH', 'FOOD']: add(f'{p[:5]} x {ind}', L[(L.param == p) & (L.industry == ind)])
R = pd.DataFrame(res); print(R.to_string(index=False)); R.to_csv('alignment.csv', index=False)

print('\n=== CALIBRATION: predicted gap vs human mean P (Spearman / Pearson) ===')
pm = L.groupby(['pair_id', 'param']).agg(H=('P', 'mean'), gB=('gapB', 'first'), gA=('gapA', 'first')).reset_index()
for p in PARAMS:
    g = pm[pm.param == p]
    print(f"{p:16s} modelB rho={stats.spearmanr(g.gB, g.H)[0]:.2f} r={stats.pearsonr(g.gB, g.H)[0]:.2f} | modelA rho={stats.spearmanr(g.gA, g.H)[0]:.2f} r={stats.pearsonr(g.gA, g.H)[0]:.2f}")
z = lambda v: (v - v.mean()) / v.std()
pm['zB'] = pm.groupby('param').gB.transform(z); pm['zA'] = pm.groupby('param').gA.transform(z)
print(f"pooled 24 items (z within param): modelB r={stats.pearsonr(pm.zB, pm.H)[0]:.2f}  modelA r={stats.pearsonr(pm.zA, pm.H)[0]:.2f}")

print('\n=== HUMAN BENCHMARK (each person vs rest of crowd, leave-one-out) ===')
item = L.groupby(['pair_id', 'param']).P.agg(['sum', 'count'])
L2 = L.join(item, on=['pair_id', 'param'])
L2['loo_mean'] = (L2['sum'] - L2.P) / (L2['count'] - 1)
L2['loo_align'] = L2.P * np.sign(L2.loo_mean)
L2['loo_r'] = np.nan
for p in ['ALL'] + PARAMS:
    g = L2 if p == 'ALL' else L2[L2.param == p]
    e, lo, hi = boot_idx(g, 'loo_align')
    m = boot_idx(g)[0]
    print(f"{p:16s} typical-human index={e:.1f} [{lo:.1f},{hi:.1f}]   model index={m:.1f}   model/human = {m/e:.2f}")
# per-person correlation with crowd
rs = []
for rid, g in L2.groupby('rid'):
    if g.P.std() > 0: rs.append(stats.pearsonr(g.P, g.loo_mean)[0])
print('median person-vs-crowd r across 24 items: %.2f (IQR %.2f-%.2f); share negative: %.2f' % (np.median(rs), *np.percentile(rs, [25, 75]), np.mean(np.array(rs) < 0)))

print('\n=== RELIABILITY (split-half of item means, Spearman-Brown, 2000 splits) ===')
W = L.pivot_table(index='rid', columns=['pair_id', 'param'], values='P')
ids = W.index.values
for p in ['ALL'] + PARAMS:
    Wp = W if p == 'ALL' else W.xs(p, axis=1, level=1)
    v = []
    for _ in range(2000):
        sh = rng.permutation(ids); a, b = sh[:len(ids)//2], sh[len(ids)//2:]
        r = np.corrcoef(Wp.loc[a].mean(), Wp.loc[b].mean())[0, 1]; v.append(2 * r / (1 + r))
    print(f"{p:16s} SB reliability = {np.mean(v):.2f}")

print('\n=== STABILITY: first half vs second half of respondents (by time) ===')
h1 = raw.rid[:len(raw)//2]; A1 = L[L.rid.isin(h1)]; A2 = L[~L.rid.isin(h1)]
m1 = A1.groupby(['pair_id', 'param']).P.mean(); m2 = A2.groupby(['pair_id', 'param']).P.mean()
print('r between halves of 24 item means: %.2f; sign flips: %d/24' % (np.corrcoef(m1, m2)[0, 1], (np.sign(m1) != np.sign(m2)).sum()))
for p in PARAMS:
    print(f"  {p:16s} index first half {boot_idx(A1[A1.param==p])[0]:.1f}  second half {boot_idx(A2[A2.param==p])[0]:.1f}")

print('\n=== IIMA vs other respondents ===')
for p in ['ALL'] + PARAMS:
    g = L if p == 'ALL' else L[L.param == p]
    a = boot_idx(g[g.iima]); b = boot_idx(g[~g.iima])
    print(f"{p:16s} IIMA {a[0]:.1f} [{a[1]:.1f},{a[2]:.1f}]   other {b[0]:.1f} [{b[1]:.1f},{b[2]:.1f}]")
ma = L[L.iima].groupby(['pair_id', 'param']).P.mean(); mb = L[~L.iima].groupby(['pair_id', 'param']).P.mean()
print('r of item means IIMA vs other: %.2f' % np.corrcoef(ma, mb)[0, 1])

print('\n=== CORRELATION BETWEEN PARAMETERS (within person, across 8 pairs) ===')
for a, b in [('approachability', 'premiumness'), ('approachability', 'excitement'), ('premiumness', 'excitement')]:
    v = [stats.spearmanr(h[a], h[b])[0] for rid, h in halo.groupby('rid') if h[a].std() > 0 and h[b].std() > 0]
    print(f"{a[:5]}-{b[:5]}: median within-person rho {np.nanmedian(v):.2f}")
print('item-mean correlation:', pm.pivot(index='pair_id', columns='param', values='H').corr().round(2).to_dict())

print('\n=== POSITION (left = Logo A) ===')
print('mean P over all 24 items: %.2f  (approach+premium cancel by design: mean P of those two = %.2f)' % (L.P.mean(), L[L.param != 'excitement'].P.mean()))

print('\n=== MIXED MODEL: align ~ 1 + (1|respondent), pair as variance component ===')
import statsmodels.formula.api as smf, warnings; warnings.filterwarnings('ignore')
for p in PARAMS:
    g = L[L.param == p].copy(); g['grp'] = 1
    try:
        mm = smf.mixedlm('align ~ 1', g, groups='grp', vc_formula={'rid': '0+C(rid)', 'pair': '0+C(pair_id)'}).fit(reml=True)
        b, se = mm.params['Intercept'], mm.bse['Intercept']
        print(f"{p:16s} intercept={b:.2f} (index {100*b/3:.1f}), 95% CI index [{100*(b-1.96*se)/3:.1f},{100*(b+1.96*se)/3:.1f}], p={mm.pvalues['Intercept']:.4f}")
    except Exception as e: print(p, 'fail', e)

print('\n=== OLD CATEGORICAL RULE (1-3 A / 4 eq / 5-7 B): majority direction hit rate ===')
c = L.assign(cat=np.select([L.x <= 3, L.x == 4], ['A', 'C'], 'B'))
for p in PARAMS:
    g = c[c.param == p]; hits = 0
    for pid, h in g.groupby('pair_id'):
        maj = 'A' if (h.cat == 'A').sum() > (h.cat == 'B').sum() else 'B'
        hits += maj == ('A' if h.s.iloc[0] > 0 else 'B')
    print(f"{p:16s} {hits}/8 pairs")

print('\n=== PRECISION: CI half-width now vs projected at n=200 ===')
for p in PARAMS:
    e, lo, hi = boot_idx(L[L.param == p]); hw = (hi - lo) / 2
    print(f"{p:16s} now ±{hw:.1f}  -> n=200 approx ±{hw*np.sqrt(L.rid.nunique()/200):.1f}")
L.drop(columns=[]).to_csv('long_anonymised.csv', index=False)
