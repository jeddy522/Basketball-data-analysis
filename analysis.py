import csv

valid_rows = []
with open("dataset.csv", "r", encoding="utf-8") as f:
    reader = csv.reader(f)
    header = next(reader)
    for row in reader:
        if len(row) == len(header):
            valid_rows.append(row)


print("Number of valid rows:", len(valid_rows))
print("Header:", header)
print("First row:", valid_rows[0])

import numpy as np

cols_needed = ['Player', 'Season', 'GP', 'MIN', 'FGM', 'FGA', '3PM', '3PA', 'FTM', 'FTA', 'PTS', 'BLK', 'STL']

header = ['League', 'Season', 'Stage', 'Player', 'Team', 'GP', 'MIN', 'FGM', 'FGA', '3PM', '3PA', 'FTM', 'FTA', 'TOV', 'PF', 'ORB', 'DRB', 'REB', 'AST', 'STL', 'BLK', 'PTS', 'birth_year', 'birth_month', 'birth_date', 'height', 'height_cm', 'weight', 'weight_kg', 'nationality', 'high_school', 'draft_round', 'draft_pick', 'draft_team']

col_indexes = [header.index(c) for c in cols_needed]

filtered_rows = []
for row in valid_rows:
    filtered_row = []
    for i, col in enumerate(cols_needed):
        val = row[col_indexes[i]]
        if col not in ['Player', 'Season']:
            try:
                val = float(val)
            except:
                val = 0.0
        filtered_row.append(val) 
    filtered_rows.append(tuple(filtered_row)) 


dtype = [('Player', 'U50'), ('Season', 'U20'), ('GP', float), ('MIN', float), ('FGM', float), ('FGA', float), ('3PM', float), ('3PA', float), ('FTM', float), ('FTA', float), ('PTS', float), ('BLK', float), ('STL', float)] 
data_np = np.array(filtered_rows, dtype=dtype)

print("numpy array shape:", data_np.shape)
print("First 5 rows:")
print(data_np[:5])

import math 

metrics_list = []

for row in data_np: 
    player = row['Player']
    season = row['Season']
    gp = row['GP']
    mins = row['MIN']
    fgm = row['FGM']
    fga = row['FGA']
    pm3 = row['3PM']
    pa3 = row['3PA']
    ftm = row['FTM']
    fta = row['FTA']
    pts = row['PTS']
    blk = row['BLK']
    stl = row['STL']

    fg_pct = fgm / fga if fga > 0 else math.nan
    three_pct = pm3 / pa3 if pa3 > 0 else math.nan
    ft_pct = ftm / fta if fta > 0 else math.nan

    pts_per_min = pts / mins if mins > 0 else math.nan 

    denom = fga + 0.44 * fta
    ts_pct = pts / (2*denom) if denom > 0 else math.nan

    blk_per_game = blk / gp if gp > 0 else math.nan
    stl_per_game = stl / gp if gp > 0 else math.nan

    metrics_list.append({'Player': player, 'Season': season, 'FG%': fg_pct, '3P%': three_pct, 'FT%': ft_pct, 'PTS/Min': pts_per_min, 'TS%': ts_pct, 'BLK/Game': blk_per_game, 'STL/Game': stl_per_game})

print("First 5 players-season metrics:")
for m in metrics_list[:5]:
    print(m)

def top_100(metric_name, reverse=True):
    def metric_key(x):
        val = x[metric_name]
        return (math.isnan(val), val if not math.isnan(val) else -9999)
    sorted_list = sorted(metrics_list, key=metric_key, reverse=reverse)
    return sorted_list[:100] 
   
metrics_to_rank = ["FG%", "3P%", "FT%", "PTS/Min", "TS%", "BLK/Game", "STL/Game"]

for metric in metrics_to_rank: 
    print(f"\nTop 5 players by {metric}:")
    top_players = top_100(metric)
    for p in top_players[:5]:
        print(f"{p['Player']} ({p['Season']}): {p[metric]:.3f}")

import csv

for metric in metrics_to_rank: 
    filename = f"tope100_{metric.replace('%', 'pct').replace('/', '_')}.csv" 
    with open(filename, "w", newline='', encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(['Player', 'Season', metric])
        for p in top_100(metric):
            writer.writerow([p["Player"], p["Season"], p[metric]])
    print(f"Saved {filename}") 

import math, csv

for i, m in enumerate(metrics_list):

    pass

orig_map = {}
for row in data_np: 
    key = (row['Player'], row['Season'])
    orig_map[key] = {'GP': row['GP'], 'PTS': row['PTS']} 

for m in metrics_list:
    key = (m['Player'], m['Season']) 
    gp = orig_map[key]['GP'] if key in orig_map else 0.0
    pts = orig_map[key]['PTS'] if key in orig_map else 0.0
    m['PTS_per_G']= pts / gp if gp > 0 else float ('nan') 

def safe_key(metric_name):
    def keyfunc(x):
        v = x.get(metric_name, float('nan'))
        return v if (not isinstance(v, float) or (not math.isnan(v))) else float('-inf')
    return keyfunc

metrics_to_rank = [("FG%", True), ("3P%", True), ("FT%", True), ("PTS/Min", True), ("TS%", True), ("BLK/Game", True), ("STL/Game", True), ("PTS_per_G", True)]

for metric, desc_order in metrics_to_rank:
    sorted_list = sorted(metrics_list, key=safe_key(metric), reverse=desc_order)
    top100 = sorted_list[:100]
    filename = f"tope100_{metric.replace('%', 'pct').replace('/', '_')}.csv" 
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(["Player", "Season", metric])
        for r in top100:
            val = r.get(metric, float('nan'))
            w.writerow([r['Player'], r['Season'], val])
    print(f"Saved {filename}") 