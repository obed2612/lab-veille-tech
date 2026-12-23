"""Premier test plateforme : DuckDB sur données de démonstration synthétiques.
Conversions multi-devises fictives, étiquetées démo, aucun taux réel revendiqué.
Mesure : génération, agrégation SQL DuckDB vs pandas, export Parquet/CSV.
"""
import time, random
from pathlib import Path
import duckdb
import pandas as pd

random.seed(42)
BASE = Path(__file__).parent
N = 200_000
devises = ["EUR", "USD", "GBP", "CHF", "JPY", "CAD", "AUD"]
rows = [{
    "id": i,
    "date": f"2026-{random.randint(1,12):02d}-{random.randint(1,28):02d}",
    "devise_source": random.choice(devises),
    "devise_cible": random.choice(devises),
    "montant": round(random.uniform(10, 5000), 2),
    "taux_demo": round(random.uniform(0.5, 1.8), 4),
    "canal": random.choice(["web", "api", "mobile"]),
} for i in range(N)]
df = pd.DataFrame(rows)
df["montant_converti"] = (df["montant"] * df["taux_demo"]).round(2)
csv = BASE / "conversions_demo.csv"
df.to_csv(csv, index=False)

con = duckdb.connect()
t0 = time.perf_counter()
res_duck = con.execute(f"""
  SELECT devise_cible, canal, COUNT(*) AS nb,
         ROUND(SUM(montant_converti),2) AS total_converti,
         ROUND(AVG(montant_converti),2) AS moyenne
  FROM read_csv_auto('{csv}')
  GROUP BY devise_cible, canal ORDER BY total_converti DESC
""").fetchdf()
t_duck = time.perf_counter() - t0

t0 = time.perf_counter()
res_pd = (df.groupby(["devise_cible", "canal"])
            .agg(nb=("id", "count"), total_converti=("montant_converti", "sum"),
                 moyenne=("montant_converti", "mean")).reset_index()
            .sort_values("total_converti", ascending=False))
t_pd = time.perf_counter() - t0

# Fenêtre analytique : top jour par devise cible
top = con.execute(f"""
  SELECT * FROM (
    SELECT date, devise_cible, SUM(montant_converti) AS total,
           ROW_NUMBER() OVER (PARTITION BY devise_cible ORDER BY SUM(montant_converti) DESC) AS rang
    FROM read_csv_auto('{csv}') GROUP BY date, devise_cible)
  WHERE rang = 1 ORDER BY total DESC
""").fetchdf()

con.execute(f"COPY (SELECT * FROM read_csv_auto('{csv}')) TO '{BASE}/conversions_demo.parquet' (FORMAT PARQUET)")
res_duck.to_csv(BASE / "resultat_agregation.csv", index=False)

print(f"DuckDB {duckdb.__version__} | lignes démo : {N:,}")
print(f"Agrégation DuckDB SQL direct CSV : {t_duck*1000:.1f} ms")
print(f"Agrégation pandas équivalente    : {t_pd*1000:.1f} ms")
print("\nTop 5 devise/canal :")
print(res_duck.head(5).to_string(index=False))
print("\nMeilleur jour par devise cible :")
print(top.to_string(index=False))
print(f"\nCSV {csv.stat().st_size/1e6:.1f} Mo -> Parquet {(BASE/'conversions_demo.parquet').stat().st_size/1e6:.2f} Mo")
