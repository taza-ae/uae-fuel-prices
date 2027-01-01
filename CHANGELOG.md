# Changelog

The monthly workflow adds each new month and makes a release of it; the entry says which month. The other entries record changes to
past months and to the format.

## 1.0.3 (2027-01-01)

- New month: January 2027 prices.

## 1.0.2 (2026-12-24)

No price changed.

- A new month is now a release of its own, made by the monthly job right after it adds the prices, so the tables on
  Hugging Face and Kaggle and the archive on Zenodo get it within a day. If the month is still missing on the 3rd, the job
  fails and a person adds it.
- The texts say which months have no archived copy (March 2018) or no second outlet; the cover no longer promises an
  archived copy for every month.
- The starter notebook reads the tables of the release it came with.
- Checks of the links and of the release number on every push.

## 1.0.1 (2026-12-17)

- First release archived on Zenodo, with a DOI. No change in the data.
- README: short FAQ, BibTeX, links to the editions on other platforms and to the rest of Taza's open data. No data
  changed.

## 1.0.0 (2026-12-14)

- First edition: every month from August 2015, four grades, with a source for every month and an archived copy and a
  second source for nearly all.
- Notes on every month where sources disagree or a grade rests on one outlet; summary in SOURCES.md.
- Monthly GitHub Action (Gulf News historical fuel rates + ADNOC Distribution pump prices).
