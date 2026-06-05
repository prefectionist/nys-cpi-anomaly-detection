# NYS CPI Anomaly Detection, 2019 - 2026

## Preamble
This project was developed as a code sample that demonstrates analytical pipeline construction, data cleaning, data visualization, anomaly/outlier detection, and written analysis of findings. Prior experience in full-stack development informed the project structure and coding best-practices.

## Project Time Frame
This project was started and completed over the course of 3 weekdays.

## Analysis Findings

### Anomalies / Outlier
The time period in focus for this analysis did not reveal any percentage change divergence higher than 10% compared to the US national average for any of the selected items. 

### Maximum Year-Over-Year % Divergence
#### Maximum - 6.75% - June 2024, `SA0E - Energy`
This period showed the highest percentage divergence up from the national average, which continued through to present day.

#### Minimum - -9.90% - February 2022, `SA0E - Energy`
A notable trough in NY Metro percentage change divergence appears during this period following lower % divergence for the majority of the previous year before moving back to follow the national average more closely. This finding would indicate the CPI YoY percentage change in the NY Metro area was less impacted by the 2022 Energy crisis, peaking around February of 2022[^1] NY Metro consumers saw comparatively lower energy price acceleration during this period, suggesting regional supply or pricing dynamics partially buffered the national shock.

### Pre-COVID - Pre-2020
Pre-COVID YoY change % trended slightly lower than the national average for `SA0 - All Items`, with `SAM - Medical` close to 2% higher and `SAH1 - Shelter` 1% higher. `SA0E - Energy` started 2019 with percentage change divergence trending higher than the US national, but moved to trend lower by 5% or less through the start of the COVID emergency. The remaining 2 items percentage change closely tracked the national average, with `SAF11 - Food at Home` exhibiting more fluctuation than `SAT - Transportation`.

### COVID Emergency - 2020-2021
Here the trend flips to show a higher trending percentage change YoY for the NY Metro area compared to the national average. The notable exception during this time is `SAH1 - Shelter`, showing a 1% or less divergence lower than the national average. `SAF11 - Food at Home` also shows a notable spike in YoY % change divergence higher than the national percentage change in the months after the start of the COVID emergency, with CPI change % for the NY Metro area rising over 6% during the period.

### Post-COVID Recovery - 2022-2023 
Following the COVID emergency, and until roughly 2024, NY Metro CPI YoY % change trended lower than the national average for BLS items in the analysis, with the notable exception of `SAM - Medical Care`. Following 2024, the trend shifted higher than the national average, again with the notable exception of `SAM - Medical Care`.

### 2024 and later
Following the start of 2024, the year-over-year percentage change divergence trends higher, splitting 1% or more from the national average on `SA0 - All Items`. Where we do not see generally higher percentage divergence is `SAM - Medical Care`, where the percentage divergence stayed roughly between 2-4%.

## Methodology
The ETL pipeline is designed so minimal-to-no coding changes need to be done to add/remove BLS series, items, or to adjust the year range and price gouge threshold. All parameters can be updated in `config.yaml`.

Since the Bureau of Labor Statistics (BLS) Consumer Price Index (CPI) data shows the relative change over time[^2], we will be comparing the CPI rates of change for `item_codes` between the US National and New York Consolidated Metropolitan Statistical Areas (CMSA's).

### Series Seasonality Adjustment
BLS publishes CPI series for both seasonally adjusted and unadjusted data. However, **metro-area series are only available unadjusted**. To ensure a valid comparison, both `0000 - U.S. city average` and `S12A - New York-Newark-Jersey City, NY-NJ-PA` are queried for unadjusted series data. 

### Geography
We are comparing these two geographies, noted by their area codes[^3]:
`0000` - `U.S. city average`
`S12A` - `New York-Newark-Jersey City, NY-NJ-PA`

### Price Categories
We are looking at 6 categories of items (limited due to coding sample scope) for anomalies and indications of possible price gouging. These categories (`item_code`s) are from BLS CPI time series[^4]
- `SA0` - `All Items`
- `SAF11` - `Food at home`. Groceries, which excludes restaurants. This indicator may be the most significant as it reflects what New Yorkers pay at the market.
- `SAH1` - `Shelter`. Rent of primary residence and owners' equivalent rent.
- `SA0E` - `Energy`. Gasoline, fuel oil, natural gas, electricity. 
- `SAM` - `Medical care` Includes prescription and over the counter drugs, medical equipment and supplies.
- `SAT` - `Transportation`. New/used vehicles, insurance, maintenance, and fuel. Includes public transit fares.

### Year-Over-Year Percentage Calculations
When requesting the BLS API payload, we are intentionally getting 2018 for the purposes of calculating a year-over-year percentage for 2019 and avoiding null values. Additionally, monthly comparisons carry seasonal noise, so the year-over-year percentage change is the primary metric.

### Price Gouging Threshold
In the interest of finding and highlighting potential CPI change anomalies, the NY OAG's proposed rules for identifying price gouging[^5] was referenced to produce the 10% figure used in the analysis.

### Data Cleaning
BLS source data uses `'-'` as a placeholder for missing or unreported values. These records are excluded from analysis. Affected series and periods are noted in footnotes where available.

## Tools
- Python 3.x
    - pandas
    - requests
    - matplotlib
    - pyyaml
    - python-dotenv

## Data Sources
- [BLS Public Data API, Version 2.0](https://www.bls.gov/developers/api_signature_v2.htm)
- [BLS Inflation & Prices - Prices - Consumer - All Urban Consumers (Current Series)](https://download.bls.gov/pub/time.series/cu/)

## Other Resources
[^1] 2022 Energy Crisis - The crisis and global responses, https://www.iea.org/topics/2022-energy-crisis
[^2] Consumer Price Index (CU), https://download.bls.gov/pub/time.series/cu/cu.txt, Section 1
[^3] CU Areas, https://download.bls.gov/pub/time.series/cu/cu.area
[^4] CU Items, https://download.bls.gov/pub/time.series/cu/cu.item
[^5] [Attorney General James Launches Rulemaking Process to Combat Illegal Price Gouging and Corporate Greed](https://ag.ny.gov/press-release/2022/attorney-general-james-launches-rulemaking-process-combat-illegal-price-gouging)
