"""Step 4 - Compare the AI's choices with the students' choices.

Input : survey_pairs.csv (from step 3)
        human_responses.csv  - one row per respondent x pair x parameter:
            respondent_id, pair_id, parameter, choice
            choice = A, B, or C (C = "Cannot say / no difference")
Output: agreement_by_question.csv, agreement_summary.csv

Two measures are reported for each AI version (B = trained model, A = literature baseline):
  majority agreement   - share of questions where the AI matches the students' majority
  respondent agreement - share of all individual answers that match the AI
Each is tested against 50% (chance) with a binomial test.
"Cannot say" answers are left out of the agreement figures and reported separately:
a high cannot-say share shows a parameter people find hard to judge from the logo alone.
"""
import pandas as pd
from scipy.stats import binomtest

PARAMS = ["approachability", "premiumness", "excitement", "trustworthiness"]

pairs = pd.read_csv("survey_pairs.csv")
h = pd.read_csv("human_responses.csv")
h["choice"] = h.choice.str.strip().str.upper()
h["parameter"] = h.parameter.str.strip().str.lower()

ai = pairs.melt(id_vars=["pair_id", "industry"], value_vars=[f"AI_B_{p}" for p in PARAMS],
                var_name="parameter", value_name="AI_B")
ai["parameter"] = ai.parameter.str.replace("AI_B_", "")
aiA = pairs.melt(id_vars=["pair_id"], value_vars=[f"AI_A_{p}" for p in PARAMS],
                 var_name="parameter", value_name="AI_A")
aiA["parameter"] = aiA.parameter.str.replace("AI_A_", "")
ai = ai.merge(aiA, on=["pair_id", "parameter"])

h["choice"] = h.choice.replace({"CANNOT SAY": "C", "INDIFFERENT": "C"})
q = (h.groupby(["pair_id", "parameter"]).choice
       .agg(n_all="size", n_A=lambda s: (s == "A").sum(), n_C=lambda s: (s == "C").sum()).reset_index())
q["n"] = q.n_all - q.n_C                       # answers that picked A or B
q["share_cannot_say"] = q.n_C / q.n_all
q["share_A"] = q.n_A / q.n.where(q.n > 0)
q["human_majority"] = q.share_A.map(lambda s: "A" if s > 0.5 else ("B" if s < 0.5 else "tie"))
q = q.merge(ai, on=["pair_id", "parameter"])
for m in ("AI_B", "AI_A"):
    q[f"{m}_matches_majority"] = q[m] == q.human_majority
    q[f"{m}_respondent_agree"] = q.apply(lambda r: r.n_A if r[m] == "A" else r.n - r.n_A, axis=1)
q.to_csv("agreement_by_question.csv", index=False)


def summarise(g):
    out = {}
    g2 = g[(g.human_majority != "tie") & (g.n > 0)]
    for m in ("AI_B", "AI_A"):
        k, n = int(g2[f"{m}_matches_majority"].sum()), len(g2)
        out[f"{m}_majority_agree"] = k / n if n else float("nan")
        out[f"{m}_majority_p"] = binomtest(k, n, 0.5).pvalue if n else float("nan")
        k2, n2 = int(g[f"{m}_respondent_agree"].sum()), int(g.n.sum())
        out[f"{m}_respondent_agree"] = k2 / n2 if n2 else float("nan")
        out[f"{m}_respondent_p"] = binomtest(k2, n2, 0.5).pvalue if n2 else float("nan")
    out["cannot_say_share"] = g.n_C.sum() / g.n_all.sum()
    out["questions"] = len(g); out["answers_A_or_B"] = int(g.n.sum())
    return pd.Series(out)


summary = pd.concat([
    q.groupby("parameter").apply(summarise).assign(level="by parameter"),
    q.groupby("industry").apply(summarise).assign(level="by industry"),
    q.groupby(["industry", "parameter"]).apply(summarise).assign(level="industry x parameter"),
    summarise(q).to_frame("all").T.assign(level="overall"),
])
summary.to_csv("agreement_summary.csv")
print(summary.round(3).to_string())
