import pandas as pd
import numpy as np
from scipy.stats import ranksums

file_path = "factor_score_dist.xlsx" # refer to Fig.4-factor_score_dist.xlsx
df = pd.read_excel(file_path, sheet_name="sheet1")

country_mapping = {1: 'JP', 2: 'ES', 3: 'NO'}
df['country'] = df['country'].map(country_mapping)
year_mapping = {2022: 'General public', 2023: 'Local resident'}
df['year'] = df['year'].map(year_mapping)

constructs = ['PUE', 'TA', 'FCVA', 'PUF', 'PRL', 'PRS']
df_selected = df[['country', 'year'] + constructs]

print("===== Wilcoxon rank-sum tests (Local resident vs General public within each country) =====\n")

for idx, construct in enumerate(constructs):
    label = chr(ord('a') + idx)
    print(f"Subplot ({label})  Construct: {construct}")
    for country in ['JP', 'ES', 'NO']:
        gdata = df_selected[df_selected['country'] == country]
        g1 = gdata[gdata['year'] == 'Local resident'][construct].dropna()
        g2 = gdata[gdata['year'] == 'General public'][construct].dropna()
        if len(g1) > 0 and len(g2) > 0:
            stat, pval = ranksums(g1, g2)
            print(f"  {country}: Local resident vs General public → p = {pval:.4f}")
        else:
            print(f"  {country}: Not enough data.")
    print("-" * 60)

print("\n===== Wilcoxon rank-sum tests (Between countries, per construct) =====")

def compute_between_countries_p(data, group_name):
    print(f"\nSubplot ({group_name})")
    for construct in constructs:
        gvals = data[['country', construct]].dropna()
        jp = gvals[gvals['country'] == 'JP'][construct]
        es = gvals[gvals['country'] == 'ES'][construct]
        no = gvals[gvals['country'] == 'NO'][construct]

        pairs = [
            ("JP vs ES", jp, es),
            ("JP vs NO", jp, no),
            ("ES vs NO", es, no)
        ]

        print(f"  Construct: {construct}")
        for pair_name, a, b in pairs:
            if len(a) > 0 and len(b) > 0:
                stat, pval = ranksums(a, b)
                print(f"    {pair_name} → p = {pval:.4f}")
            else:
                print(f"    {pair_name}: Not enough data.")
        print("  " + "-" * 40)

gp_data = df_selected[df_selected['year'] == 'General public']
lr_data = df_selected[df_selected['year'] == 'Local resident']

compute_between_countries_p(gp_data, "g: General public")
compute_between_countries_p(lr_data, "h: Local resident")

print("\n===== All p-values calculated successfully. =====")
