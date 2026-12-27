# Pandas from Zero to Pro: companion files

Data, notebooks and solutions for [**Pandas from Zero to Pro**](https://www.amazon.com/dp/B0HWKYH5NJ) by Mathew Kariuki (*Practical Data Skills for Analysts*, Book 22).

Every example in the book works on **Saltbush Coffee Roasters**, a fictional specialty coffee roaster in Adelaide with two cafés, an online shop and wholesale customers, from 1 July 2023 to 30 June 2026.

## Get the files

Click the green **Code** button above and choose **Download ZIP**, then extract the folder. Or clone it:

```
git clone https://github.com/Makmwa124/pandas-zero-to-pro-companion.git
```

## Set up (Chapter 1)

```
cd pandas-zero-to-pro-companion
python -m venv .venv
.venv\Scripts\Activate.ps1          # Windows PowerShell
source .venv/bin/activate           # Mac / Linux
python -m pip install -r requirements.txt
jupyter lab
```

The book was tested with Python 3.13 and pandas 3.0.5. Python 3.11 or later is required.

## What's inside

| Folder / file | Contents |
|---|---|
| `data/orders.csv` | 12,543 orders: date, customer, channel, store, status |
| `data/order_lines.csv` | 20,760 order lines: product, quantity, unit price, discount |
| `data/products.csv` | 20 products with category, origin, roast and list price |
| `data/customers.csv` | 1,320 customers: suburb, state, segment, signup date, subscriber flag |
| `data/cost_history.csv` | Product costs and the dates they took effect (for `merge_asof`) |
| `data/orders_export_raw.csv` | A deliberately messy export from an old shop platform (Chapter 14) |
| `notebooks/` | One notebook per chapter with every code example in order |
| `solutions/exercise_solutions.py` | Worked solutions to the exercises (Appendix C) |
| `saltbush.py` | `load_sales()` and `load_tables()`, used from Chapter 15 |
| `run_report.py` | The automated monthly report from Chapter 30: `python run_report.py 2026-06` |
| `tools/make_data.py` | The script that generated the fictional data |
| `output/` | Where the examples write their files |

All the data is fictional. Any resemblance to real businesses or people is coincidental.

## The book

- Kindle: https://www.amazon.com/dp/B0HWKYH5NJ
- Paperback: https://www.amazon.com/dp/B0HXWKYXLY
- More free lessons on YouTube: **Mathew K Analytics**

## Licence

The code is free to use in your own work. The data is free to use for learning and teaching.
