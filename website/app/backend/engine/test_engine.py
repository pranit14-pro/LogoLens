"""Run from the package root:  python engine/test_engine.py   -> checks the engine against data/test_cases.json"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from logo_engine import LogoEngine, PARAMS
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
eng = LogoEngine(os.path.join(root, "data/model_config.json"), os.path.join(root, "data/reference_brands.csv"))
ok = True
for c in json.load(open(os.path.join(root, "data/test_cases.json"))):
    r = eng.analyse(open(os.path.join(root, "sample_logos", c["file"]), "rb").read(), c["industry"],
                    descriptiveness=c["descriptiveness"], filename=c["file"])
    for p in PARAMS:
        for k in ("score", "score_model_B"):
            got, exp = r["scores"][p][k], c["expected"]["scores"][p][k]
            if abs(got - exp) > c["tolerance"]:
                ok = False; print(f"FAIL {c['file']} {p} {k}: got {got}, expected {exp}")
    print(("ok  " if ok else "    ") + c["file"])
print("ALL PASSED" if ok else "SOME TESTS FAILED"); sys.exit(0 if ok else 1)
