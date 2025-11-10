import pandas as pd
from scipy.stats import binom_test, mannwhitneyu

file_path = r'acceptance_test.xlsx' # refer to Fig.6-acceptance_test.xlsx
sheet_name = 'sheet1'

df = pd.read_excel(file_path, sheet_name=sheet_name)
alpha = 0.05

sign_pairs = [
    ("JP_gp1", "JP_gp2"),
    ("JP_gp2", "JP_gp3"),
    ("ES_gp1", "ES_gp2"),
    ("ES_gp2", "ES_gp3"),
    ("NO_gp1", "NO_gp2"),
    ("NO_gp2", "NO_gp3"),
    ("J_aware_now", "J_aware_past"),
    ("E_aware_now", "E_aware_past"),
    ("N_aware_now", "N_aware_past")
]

print("=== Sign Tests ===")
for col1, col2 in sign_pairs:
    data = df[[col1, col2]].dropna()
    diff = data[col1] - data[col2]
    diff_nonzero = diff[diff != 0]
    n_pos = sum(diff_nonzero > 0)
    n_neg = sum(diff_nonzero < 0)
    n_total = n_pos + n_neg
    if n_total == 0:
        continue
    p_value = binom_test(n_pos, n=n_total, p=0.5, alternative='two-sided')
    print(f"{col1} vs. {col2}: p = {p_value:.4f}  ({'Significant' if p_value < alpha else 'Not significant'})")

mann_pairs = [
    ("JP_informed_current", "JP_aware_current"),
    ("ES_informed_current", "ES_aware_current"),
    ("NO_informed_current", "NO_aware_current")
]

print("\n=== Mann–Whitney U Tests ===")
for col1, col2 in mann_pairs:
    data1 = df[col1].dropna()
    data2 = df[col2].dropna()
    stat, p = mannwhitneyu(data1, data2, alternative='two-sided')
    print(f"{col1} vs. {col2}: U = {stat:.2f}, p = {p:.4f}  ({'Significant' if p < alpha else 'Not significant'})")
