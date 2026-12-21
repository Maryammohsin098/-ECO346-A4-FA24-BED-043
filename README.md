EC0346 — Assignment 3 (Section A)
Data Visualization and Techniques    
Name: Maryam Mohsin  
Roll No: FA24-BED-043  
Focus country: Comoros (COM)  
Language: Python (main analysis) and R (bonus cartogram)
The analysis uses the supplied OWID solar electricity data, WDI population data, Natural Earth world map, and country list. The figures and calculations are produced from these files.
To reproduce the main analysis, install the required Python packages and run `python create\_maps.py`. The bonus cartogram is generated separately using `bonus\_cartogram.R`.
---
1. Joining data to a world map
1.1 Data preparation
The 2023 observations with a non-missing `solar\_share\_elec` value were selected. Rows with a missing `iso\_code` or an aggregate `OWID\_` code were removed.
Step	Rows
2023 rows with a non-missing solar share	248
Rows removed (missing or aggregate country code)	38
Country-level rows remaining	210
1.2 Comparing the join keys
Each key was used to join the solar data to the Natural Earth map. The table shows the number of map units that received a non-missing solar-share value.
Join key	Map units with a value
`ISO\_A3`	167
`ISO\_A3\_EH`	169
`ADM0\_A3`	167
Best join key: `ISO\_A3\_EH`. It matches the largest number of map units, so it is used for the remaining maps.
1.3 Map units with no value
Excluding Antarctica, seven map units do not receive a solar-share value:
Western Sahara; French Southern and Antarctic Lands; Lesotho; Ukraine; Northern Cyprus; Somaliland; Kosovo.
There are also 41 country-level data rows that do not match a map unit in the supplied Natural Earth file.
Why does `ISO\_A3` miss two large countries, and why are most unmatched data rows small countries?
Natural Earth uses the placeholder code `-99` for France and Norway in `ISO\_A3`, so their standard country codes do not match. `ISO\_A3\_EH` corrects these codes. Most unmatched data rows are small island countries or territories that are not represented as separate polygons in this map file.
1.4 Focus country — Comoros
The assignment calculates the focus-country row using:
[
k = ((N - 1) \bmod 217) + 1
]
For roll number (N = 43):
[
k = ((43 - 1) \bmod 217) + 1 = 43
]
The 43rd country in `countries.csv` is Comoros (COM).
Item	Result
Focus-country number, (k)	43
Focus country	Comoros
2023 solar electricity share	0.0%
Separate map unit in the supplied map	No
Comoros has a solar electricity share of 0.0% in 2023, but it does not appear as a separate polygon in the supplied Natural Earth map layer.
1.5 2023 solar-share map
![Figure 1 — Solar share of electricity in 2023](Q1_solar_2023_equal_earth.png)
Figure 1. Solar share of electricity by country in 2023, using the Equal Earth projection. Grey areas indicate missing values or unmatched map units.
---
2. Projection change: what a map says
The area of each continent was calculated as a percentage of total mapped area, excluding Antarctica. Both projections use the same Natural Earth map data.
2.1 Comparing continent areas
Continent	Web Mercator (EPSG:3857)	Equal Earth (EPSG:8857)
Africa	10.24%	22.18%
Asia	14.37%	23.14%
Europe	31.13%	17.08%
North America	34.62%	18.13%
Oceania	3.27%	6.30%
South America	6.36%	13.15%
Seven seas (open ocean)	0.01%	0.01%
2.2 Projection comparison
![Figure 2 — Web Mercator and Equal Earth comparison](Q2_projection_comparison.png)
Figure 2. The 2023 solar-share map shown in Web Mercator and Equal Earth projections.
2.3 What changes between the projections?
Web Mercator exaggerates areas farther from the equator. Europe appears to cover 31.13% of mapped area and North America 34.62%, compared with 17.08% and 18.13% in Equal Earth. Africa, Asia, and South America appear much smaller in Web Mercator.
Equal Earth is more suitable for comparing continent sizes because it is an equal-area projection. Web Mercator is useful for web mapping, but it can give a misleading impression of the relative size of countries and continents.
---
3. Mapping change
3.1 Change in solar share, 2013–2023
For each country with a value in both years, the change was calculated as:
[
\text{Change} = \text{Solar share}{2023} - \text{Solar share}{2013}
]
The result is measured in percentage points.
Result	Number of mapped countries
Solar share increased	148
Solar share decreased	1
No change	20
Total with a value in both years	169
The largest increase was in Cook Islands (COK).
Cook Islands	Solar share
2013	0.0%
2023	50.0%
Change	+50.0 percentage points
3.2 Focus-country change — Comoros
Year	Solar share
2013	0.0%
2023	0.0%
Change	0.0 percentage points
3.3 Change map
![Figure 3 — Change in solar share from 2013 to 2023](Q3_solar_share_change.png)
Figure 3. Change in solar share of electricity from 2013 to 2023. Green indicates an increase, red indicates a decrease, and grey indicates no matched data.
3.4 Palette choice
A diverging palette is appropriate because the variable can be positive or negative, and zero is the meaningful midpoint. It clearly separates countries where solar share increased from those where it decreased. A sequential palette would show magnitude but would not communicate the direction of change as clearly.
---
Conclusion
`ISO\_A3\_EH` was the best join key, matching 169 map units. The projection comparison shows that Web Mercator substantially distorts continent-area comparisons, while Equal Earth gives a more accurate representation of relative area. From 2013 to 2023, solar share increased in 148 mapped countries, decreased in one, and remained unchanged in 20. Comoros recorded no change in the supplied data and is not represented as a separate polygon in the map layer.
---
Bonus — Population cartogram
The bonus map uses 2023 population to resize countries and 2023 solar electricity share to colour them. A country with a larger population is shown with a larger cartogram area, while its fill colour represents its solar share.
Method
Select 2023 solar-share observations and remove missing and aggregate OWID rows.
Select 2023 population values from `wdi\_multi.csv`.
Join the solar and population data to the Natural Earth map using `ISO\_A3\_EH`.
Exclude Antarctica and transform the map to Equal Earth (EPSG:8857).
Use a contiguous cartogram algorithm to resize countries according to population.
Colour each country by its 2023 solar electricity share.
Interpretation
A population cartogram changes the size of countries according to population rather than geographical area. More populated countries become larger, while less populated countries become smaller. The colour still represents solar electricity share. This makes it possible to compare population size and solar-energy performance in the same figure.
Running the bonus
The R script is `bonus\_cartogram.R`. Install the required packages and run it from the directory containing the input datasets:
```r
install.packages(c("sf", "dplyr", "readr", "cartogram", "ggplot2"))
source("bonus\_cartogram.R")
```
The script saves the output as `Bonus\_population\_cartogram.png`. The bonus map is generated by running the R script; it is not included as a rendered figure in this repository yet.
---
Files in this repository
File	Description
`create\_maps.py`	Python calculations and main maps
`bonus\_cartogram.R`	R script for the population cartogram
`Q1\_solar\_2023\_equal\_earth.png`	2023 solar-share map
`Q2\_projection\_comparison.png`	Projection comparison
`Q3\_solar\_share\_change.png`	Solar-share change map
`solar\_share\_change\_2013\_2023.csv`	Country-level change data
`owid\_energy\_solar.csv`	OWID solar electricity data
`wdi\_multi.csv`	WDI population data
`world\_ne110.gpkg`	Natural Earth map
`countries.csv`	Country reference list
