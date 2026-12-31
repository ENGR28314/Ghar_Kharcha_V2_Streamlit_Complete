# Ghar Kharcha V2 — Streamlit

## Run locally
Python 3.11 or 3.12 recommended.

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Streamlit Community Cloud
Upload the contents of this folder to the repository root. Set the app main file to `app.py`.

## Included modules
- Project area and preliminary grey-structure / finishing estimate
- City material planning rates dataset
- Punjab MRS 2nd Bi-Annual 2026 selected work-item register
- City labour wage survey dataset (November 2026)
- Worker payroll calculator with overtime, deductions and minimum-wage screening
- Finishing, turnkey, boundary wall and extra-room allowances
- CSV and PDF reports
- Methodology and source register

## Data provenance and caveats
1. `data/punjab_mrs_2nd_biannual_2026.csv` transcribes selected entries from Patwari.pk's presentation of Punjab MRS 2nd Bi-Annual 2026, effective 01-Jul-2026 to 31-Dec-2026. It is a historical schedule valid for that period, not a current quote after its end date. The app labels the period.
2. `data/city_labour_wages_nov_2026.csv` transcribes a November 2026 city wage survey from SmartConstruction.pk. It is a market survey, not a statutory wage notification.
3. `data/city_material_planning_rates.csv` transcribes city planning rates shown by ConstructionCostPK methodology page. These are planning references, not supplier quotations.
4. The default steel price is a national planning assumption (PKR 265/kg) from the methodology page; confirm grade, brand, tax and delivered price with suppliers.
5. For unlisted cities, the app uses Sargodha only as a visible comparison row for material pricing; it warns users to obtain local quotes. It does not label Sargodha prices as Bhalwal prices.
6. Minimum wage values in the wage calculator are source-page reference values and some provincial values are described by that page as unconfirmed or not newly notified. Verify current legal notifications with the relevant Labour Department.

## Engineering limitations
Material quantity factors (cement 0.42 bags/sq ft, steel 3.6 kg/sq ft, bricks 27/sq ft, sand 1.1 cft/sq ft, crush 0.85 cft/sq ft) are screening assumptions copied from the referenced methodology. They are not structural design quantities. Do not use for procurement, tendering or construction without engineer-reviewed measured take-off. The estimator does not design foundations, beams, columns, slabs, reinforcement, seismic details or load paths.

## Files
```text
app.py
calculator.py
labour.py
reports.py
requirements.txt
README.md
.gitignore
.streamlit/config.toml
data/punjab_mrs_2nd_biannual_2026.csv
data/city_labour_wages_nov_2026.csv
data/city_material_planning_rates.csv
```
