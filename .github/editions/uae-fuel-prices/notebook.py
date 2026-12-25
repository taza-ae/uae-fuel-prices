# %% [markdown]
# # UAE fuel prices: starter notebook
#
# Petrol and diesel prices in the United Arab Emirates for every month since deregulation in August 2015: Super 98,
# Special 95, E-Plus 91 and diesel, AED per litre, as set by the UAE Fuel Price Committee. Every month has a source
# link, and nearly every month an archived copy and a second source. Compiled by [Taza](https://taza.ae/).
#
# [Taza](https://taza.ae/): the best map of Dubai property, open and free, with AI chat. Open data and tools from the people who know Dubai homes best.
#
# GitHub: [taza-ae/uae-fuel-prices](https://github.com/taza-ae/uae-fuel-prices) ·
# Map of Dubai home prices and rents: [taza.ae](https://taza.ae/)

# %%
import glob

import matplotlib.pyplot as plt
import pandas as pd

pd.set_option("display.width", 160)
pd.set_option("display.max_colwidth", 80)

RELEASE = "v1.0.2"  # the GitHub release this edition was built from
GRADES = {"super98": "Super 98", "special95": "Special 95", "eplus91": "E-Plus 91", "diesel": "Diesel"}
COLOURS = {"super98": "#0f3b5f", "special95": "#2f7fb8", "eplus91": "#7cc4c0", "diesel": "#c9772b"}
CREDIT = "Source: Taza (https://taza.ae), uae-fuel-prices, CC BY 4.0"


def find(name):
    """Path of a file of the dataset on Kaggle; elsewhere its address in the GitHub release."""
    hits = glob.glob(f"/kaggle/input/**/{name}", recursive=True)
    if hits:
        return hits[0]
    return f"https://raw.githubusercontent.com/taza-ae/uae-fuel-prices/{RELEASE}/data/{name}"


fuel = pd.read_csv(find("prices.csv"))
fuel["date"] = pd.to_datetime(fuel["month"] + "-01")
print(len(fuel), "months, from", fuel["month"].iloc[0], "to", fuel["month"].iloc[-1])
fuel[["month", *GRADES, "vat_included"]].tail(12)

# %% [markdown]
# ## Every month has a source
#
# The latest month, with the page the prices were read from, its archived copy and the second outlet:

# %%
fuel.iloc[-1][["month", *GRADES, "source_name", "source_url", "archive_url", "check_name", "check_url", "note"]]

# %% [markdown]
# Months with a note (a conflict between sources, or a grade that rests on one outlet) are worth reading before you
# rely on a single figure; `SOURCES.md` explains each case.

# %%
noted = fuel[fuel["note"].notna()]
print(len(noted), "of", len(fuel), "months have a note")
noted[["month", "note"]].tail(5)

# %% [markdown]
# ## Monthly price by grade
#
# Prices are set for a whole month, so a step chart shows them as they were at the pump.

# %%
fig, ax = plt.subplots(figsize=(10, 4.5))
for col, label in GRADES.items():
    ax.step(fuel["date"], fuel[col], where="post", label=label, color=COLOURS[col], linewidth=1.8)
vat = fuel.loc[fuel["vat_included"] == "yes", "date"].min()
ax.axvline(vat, color="#999", linestyle=":", linewidth=1)
ax.text(vat, ax.get_ylim()[1], " 5% VAT included from here", va="top", fontsize=8, color="#555")
ax.set_ylabel("AED per litre")
ax.set_title("UAE pump prices by month")
ax.legend(frameon=False, ncol=4, loc="upper left", bbox_to_anchor=(0, -0.08))
ax.spines[["top", "right"]].set_visible(False)
fig.text(0.01, 0.005, CREDIT, fontsize=8, color="#555")
plt.tight_layout()
plt.show()

# %% [markdown]
# ## Year by year
#
# Average of the monthly prices, and how far diesel sits above or below Super 98.

# %%
fuel["year"] = fuel["date"].dt.year
years = fuel.groupby("year").agg(months=("month", "size"), **{g: (g, "mean") for g in GRADES}).round(2)
years["diesel_minus_super98"] = (years["diesel"] - years["super98"]).round(2)
years

# %% [markdown]
# ## What a month of driving costs
#
# A car that uses 8 litres per 100 km on a 40 km round trip, 22 working days a month, burns about 70 litres of
# Special 95 a month. The same driving, priced at each month's pump price:

# %%
litres = 8 / 100 * 40 * 22
fuel["monthly_bill_aed"] = (fuel["special95"] * litres).round(0)
print(f"{litres:.0f} litres a month; every 10 fils on the pump price is about AED {litres * 0.10:.0f} a month")

fig, ax = plt.subplots(figsize=(10, 3.8))
ax.fill_between(fuel["date"], fuel["monthly_bill_aed"], step="post", color="#2f7fb8", alpha=0.25)
ax.step(fuel["date"], fuel["monthly_bill_aed"], where="post", color="#2f7fb8", linewidth=1.6)
ax.set_ylabel("AED a month")
ax.set_title(f"Fuel for a {litres:.0f}-litre commute each month, Special 95")
ax.set_ylim(0)
ax.spines[["top", "right"]].set_visible(False)
fig.text(0.01, 0.005, CREDIT, fontsize=8, color="#555")
plt.tight_layout()
plt.show()

fuel.loc[[fuel["monthly_bill_aed"].idxmin(), fuel["monthly_bill_aed"].idxmax()], ["month", "special95", "monthly_bill_aed"]]

# %% [markdown]
# ## Next steps
#
# - A flat far from work can cost less to rent and more to reach. Dubai home prices and rents, building by building,
#   from registered deals: [taza.ae](https://taza.ae/).
# - Yield after the service charge by area of Dubai:
#   [dubai-net-rental-yields](https://github.com/taza-ae/dubai-net-rental-yields).
#
# **Credit:** Source: Taza (https://taza.ae), uae-fuel-prices, CC BY 4.0.
