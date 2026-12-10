"""Convert the Google Form export (.csv) of the 7-point logo survey to human_responses.csv for step4 (1-3 -> A, 4 -> C = about equal, 5-7 -> B). Also writes <out>_with_scores.csv with the raw 1-7 scores.
Usage: python convert_survey_export.py <form_export.csv> <out human_responses.csv> [PAIR_ORDER.csv]"""
import sys, re, pandas as pd
src, out = sys.argv[1], sys.argv[2]
order = pd.read_csv(sys.argv[3] if len(sys.argv) > 3 else '../survey/PAIR_ORDER.csv').set_index('pair_number').pair_id
PAR = {'approachable': 'approachability', 'premium': 'premiumness', 'exciting': 'excitement'}
def choice(v):
    v = float(v)
    return 'A' if v < 4 else ('B' if v > 4 else 'C')   # 1-3 = Logo A, 4 = about equal, 5-7 = Logo B
d = pd.read_csv(src); rows = []
for i, r in d.iterrows():
    rid = f'R{i+1:03d}'
    for c in d.columns:
        m = re.match(r'^\s*(\d+)\.\s*Which logo looks more (\w+)', c, re.I)
        if not m: continue
        try: sc = float(r[c])
        except (TypeError, ValueError): print('skipped', rid, c, repr(r[c])); continue
        rows.append(dict(respondent_id=rid, pair_id=order[int(m.group(1))], parameter=PAR[m.group(2).lower()], choice=choice(sc), score_1A_to_7B=sc, preference_for_B=sc - 4))
o = pd.DataFrame(rows); o[['respondent_id','pair_id','parameter','choice']].to_csv(out, index=False)
o.to_csv(out.replace('.csv', '_with_scores.csv'), index=False)
print(len(d), 'respondents ->', len(o), 'rows; expected', len(d) * 24)
