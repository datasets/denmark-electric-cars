Almost every new car a Danish household gets is now electric: 96% in January to November 2026, up from under 1% in 2018. Companies are further behind, at 58%. This dataset counts new cars in Denmark by fuel, for households and companies, every month since January 2018, and by municipality every year.

Updated monthly. The latest figures are for November 2026, so 2026 is 11 months.

## What stands out

- **Households have all but stopped getting new petrol cars.** They got 3,400 new petrol cars in the first 11 months of 2026. In all of 2019 it was 100,000.
- **Companies are catching up.** Electric cars were 39% of their new cars in January to November 2025 and 58% in the same months of 2026. In November alone it was 72%.
- **Taken together, more than four in five new cars in 2026 were electric:** 83%, up from 67% in the same months of 2025. In November it was 90%.
- **Plug-in hybrids came and went.** They peaked at 40,000 new cars in 2021, more than one in five. In 2026 there were about 800.
- **It is the same all over the country.** In every municipality where households got at least 100 new cars in 2026, at least 93% of them were electric.

## Data

### data/monthly.csv and data/yearly.csv

One row per period and buyer (`households`, `companies` or `all`), with the number of new cars by fuel and the share that were electric. In the yearly file, `months_covered` says how much of the year is in.

### data/municipalities.csv

One row per year and municipality: all new cars and those of households, and how many were electric.

## Caveats

- **Electric means battery only.** Plug-in hybrids have their own column. Statistics Denmark has no group for hybrids you can't plug in, and they seem to be counted as petrol or diesel. For 2025 the carmakers' association ACEA [counted](https://www.unrae.it/files/mercatoeu_69789223f3aa4.pdf) 23,000 petrol cars and 25,000 such hybrids in Denmark, where this table has 44,000 petrol cars.
- **New cars, not all cars.** Most cars on Danish roads were bought in earlier years, and most of those run on petrol or diesel.
- **Households include leased cars.** The split is by the registered user, a person or a business. So a company car can count under companies even if a family drives it. Companies include public bodies.
- **Single months jump around,** with peaks in December in several years. Compare whole years, or the same months.
- **Town figures for all buyers can mislead.** A few towns with many company cars, such as Tårnby, have a low electric share overall. For local comparisons, use the household columns. The tiny island of Christiansø is listed too, though it isn't a municipality. Fewer than one car in 1,000 has no municipality recorded.

## Source and licence

Source: Statistics Denmark, StatBank table [BIL53](https://www.statbank.dk/BIL53), new registration of motor vehicles (passenger cars), updated 10 December 2026 and retrieved 23 December 2026. The figures come from the Danish vehicle register ([how it is done](https://www.dst.dk/en/Statistik/dokumentation/documentationofstatistics/car-register-and-publications)).

Licence: CC BY 4.0. [Statistics Denmark says](https://www.dst.dk/en/presse/kildeangivelse) its figures "can be used free of charge commercially as well as non-commercially" with credit, and that this corresponds to that licence. DataHub added up the months and worked out the shares.

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/denmark-electric-cars/blob/main/.github/workflows/update.yml) downloads the table on the 11th and 14th of each month, after the monthly update. The build stops if a month or municipality is missing, or if the fuels or buyers don't add up to the total. To refresh by hand, run `scripts/fetch.py` and then `scripts/build.py` (Python 3, standard library only, no key).
