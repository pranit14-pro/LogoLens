# Recompute raw attributes for all 697 logos after the web pre-processing (trim to ink + 2% margin)
import sys, numpy as np, pandas as pd, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0, 'website'); import logo_engine as E
b = pd.read_csv('work/brands.csv'); rows = []
part = int(sys.argv[1]); ids = b.brand_id.tolist()[part::3]
for bid in ids:
    im = E.prepare_image(open(f'work/logos/{bid}.png', 'rb').read())
    raw = E.raw_attributes(*E.to_arrays(im)); raw.pop('palette', None); raw['brand_id'] = bid; rows.append(raw)
pd.DataFrame(rows).to_csv(f'website/raw_trim_{part}.csv', index=False)
print(part, len(rows))
