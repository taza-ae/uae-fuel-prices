# Sources and conflicts

How each month of [`data/prices.csv`](data/prices.csv) was checked, and what to know where the sources disagree.

## Where the prices come from

The UAE Fuel Price Committee, chaired by the Ministry of Energy and Infrastructure, sets the retail price of petrol and
diesel every month since deregulation on 1 August 2015. It announces the new prices in the last days of the month
before; the fuel retailers (ADNOC Distribution, ENOC, Emarat) and the news agency WAM carry the announcement, and the
UAE press reports it the same day. There is no official archive of past months, and the WAM pages need JavaScript to
show their text, so most rows point to newspaper reports.

For every month:

1. the four prices were read from the page of an announcement or a news report (`source_url`);
2. a second outlet was found that gives the same four prices (`check_url`). Often this is the next month's report, which
   states the previous month's prices for comparison;
3. a copy of the source page in the Wayback Machine was found or requested (`archive_url`);
4. every disagreement, and every grade that rests on one outlet only, is written in the `note` column.

From January 2023 on, every month also matches the Gulf News
[historical fuel rates](https://gulfnews.com/gold-forex/historical-fuel-rates) table.

## Where sources disagree

| Month | What differs | Kept |
|---|---|---|
| 2016-08 | Emirates 24\|7 text says Super 98 1.72; its own table, Khaleej Times and Gulf News say 1.73 | 1.73 |
| 2016-09 | Emirates 24\|7 text says Super 98 1.74; its own table and Gulf News say 1.75 | 1.75 |
| 2020-03 | Gulf Today gives diesel 2.15; The National 2.25, and Gulf News in April says diesel fell "from Dh2.25" | 2.25 |
| 2021-05 | Gulf News gives diesel 2.22 (April's price); Khaleej Times 2.17, and its June article says "up from Dh2.17 in May" | 2.17 |
| 2025-03, 2025-10, 2025-12 | A Time Out Abu Dhabi price-history table has errors (wrong E-Plus 91 in March and December 2025, October 2025 copied from November) | the announcement figures |

Other slips that did not change a figure: a Khaleej Times headline with Dh1.00 for Dh2.00 (February 2017), articles that
name the wrong month for a comparison (May 2019, August 2026), and a Khaleej Times link whose address says January 2021
for an article about January 2022.

## Weaker months

- **One outlet only:** 2017-05, 2017-07, 2018-12. The prices follow on smoothly from the months around them.
- **No archived copy:** 2018-03 (Gulf Business).
- **E-Plus 91 from a single outlet:** several months in 2018–2021 (named in each row's note). Many reports give only Super
  98, Special 95 and diesel.
- **E-Plus 91 from a price-history site only:** 2018-10 (2.40) and 2021-03 (1.93).
- **E-Plus 91 inferred:** 2020-01 (2.05; petrol prices unchanged from December 2019) and 2020-04, 2020-05, 2020-06,
  2020-08 (1.72; prices held from April 2020 to January 2021, and 1.72 is printed for July and for September to December
  2020).
- **Later articles only:** for 2015-10, 2017-08 and 2018-08 no announcement-day article was found; the prices come
  from the next month's reports.

If you have an announcement that settles one of these, please
[open an issue](https://github.com/taza-ae/uae-fuel-prices/issues) with the link.

## VAT

The UAE introduced 5% VAT on 1 January 2018. From that month the announced prices include it (Gulf News, 27 December
2017: the January prices "are inclusive of the 5 per cent value-added tax"). The `vat_included` column marks this.

## New months

From January 2027 on, new months are added by [`scripts/update.py`](scripts/update.py) when the Gulf News table and
ADNOC Distribution's [current fuel prices](https://www.adnocdistribution.ae/en/consumer-fuel) agree.
