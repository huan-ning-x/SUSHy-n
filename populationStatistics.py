import rasterio
from pyproj import Transformer
import pandas as pd
import numpy as np

tif_file = "GHS_POP_GPW42015_GLOBE_R2015A_54009_1k_v1_0.tif"
excel_file = "HRS_info.xlsx" # refer to Fig.1+2-HRS_info.xlsx

df = pd.read_excel(excel_file)
assert {'no', 'lon', 'lat'}.issubset(df.columns), "Excel must contain columns: no, lon, lat"

with rasterio.open(tif_file) as src:
    data = src.read(1)
    transform = src.transform
    nodata = src.nodata
    crs = src.crs

    transformer = Transformer.from_crs("EPSG:4326", crs, always_xy=True)

    pop_grids = {f"pop_{i}": [] for i in range(1, 10)}
    local_x_list, local_y_list = [], []

    for _, row_point in df.iterrows():
        lon, lat = row_point['lon'], row_point['lat']
        x_proj, y_proj = transformer.transform(lon, lat)
        col_float, row_float = ~transform * (x_proj, y_proj)
        row_idx, col_idx = int(row_float), int(col_float)

        grid_values = []
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                r, c = row_idx + dr, col_idx + dc
                if 0 <= r < src.height and 0 <= c < src.width:
                    pop = data[r, c]
                    if pop == nodata or np.isnan(pop):
                        pop = 0
                else:
                    pop = 0
                grid_values.append(pop)

        for i in range(9):
            pop_grids[f"pop_{i+1}"].append(grid_values[i])

        local_x = col_float - col_idx
        local_y = row_float - row_idx
        local_x_list.append(local_x)
        local_y_list.append(local_y)

for i in range(1, 10):
    df[f"pop_{i}"] = pop_grids[f"pop_{i}"]
df["local_x_in_cell"] = local_x_list
df["local_y_in_cell"] = local_y_list

df.to_excel("HRS_selected_with_population_9grid.xlsx", index=False)
print("Process completed. Output saved as HRS_selected_with_population_9grid.xlsx")
