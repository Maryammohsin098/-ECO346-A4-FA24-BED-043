# ECO346-A4-FA24-BED-043
Data Visualization and Techniques - Assignment 4
Name: Maryam Mohsin
Roll No: FA24-BED-043

N = 43, so k = ((43 - 1) mod 126) + 1 = 43. Focus district: **Hafizabad** (dist_code 211).
Language: Python. Data read directly from the course repository.
To reproduce: `pip install -r requirements.txt`, then `python code/assignment4.py`.

Food insecure = FIES raw score of 4 or more out of 8. Households with missing `fies_raw` are dropped. All shares use `hhweight`.

## 1. District shares  
`Districts with a value:` 126. The map file has 133 units, so 7 are unsurveyed: five Balochistan districts, Azad Jammu and Kashmir, and Gilgit-Baltistan.  
`Districts with fewer than 50 households:` 7 (Sherani 26, Duki 37, Shaheed Sikandar Abad 37, Lasbela 43, Kohlu 44, Awaran 46, etc).  
`Range of district shares:` 0.7% to 58.8%.  

## 2. Two classifications
![Figure 1](figures/fig1_district_maps.svg)

| Method | Upper limit of each class | (%) Districts per class |
|:---|:---|:---|
| Quantile | 6.4 / 9.7 / 14.3 / 21.1 / 58.8	| 26 / 25 / 25 / 25 / 25
| Fisher-Jenks | 7.5 / 14.8 / 23.0 / 32.0 / 58.8 | 34 / 44 / 31 / 12 / 5

- **Why are the two maps different?**  
Quantile puts roughly the same number of districts in each class causing the map to look equally red, even when shares are very close. For example 14.2% vs 14.4%.  
Whereas Jenks keeps a pale color except for extreme cases of severity in districts with a dark red color. Jenks looks for natural gaps in data to assign colors to districts.  
When publishing, Jenks is more honest about the severity of the districts, however the top class is driven by Awaran, 58% for 46 households which is not ideal.  


## 3. Province against district
| Province | Share |
|:---|:---|
| Khyber Pakhtunkhwa | 9.0% |
| Punjab (with Islamabad) |	12.7% |
| Sindh |	13.8% |
| Balochistan	| 20.9% ||


![Figure 2](figures/fig2_province_vs_district.svg)

**Difference between Provincial and District maps**  
The provincial map hides variations in districts and waters down information. For example, the district share, Layyah (Punjab, 80 households) is about 41.0% against a provincial 12.7%.  
Hence, a reader would naturally think that Layyah is a low-insecurity area, which it is not.  
Similarly, Barkhan (Balochistan, 64 households) which is about 49.9% against the provincial 20.9%.  
This can have negative impacts as vague information can lead to inaccurate policies and wrong solutions to problems of each district according to provincial maps.  


## 4. Your district: Hafizabad
|**Share:**| 6.4% |
|:---|:---|
|**Households:** | 153 | 
|**Rank:** | 26th of 126 |
|**Class:** | 1, the lowest class on both maps |  
  
- **Reliability** Yes, the estimates are reasonably reliable as the focus district contains more than 50 households and so it can be colored well on maps.   
- **Caution for readers:** 6.4% is the exactly upper limit of the quantile class, and Hafizabad sits exactly on the boundary. Moreover, the 95% confidence interval is about 2.8%-10.0%, which is not tiny.  


## 5. Critique and redesign
![Figure 3](figures/fig3_redesign_dotplot.svg)

**The Original:**  
The original graph was a comparison between two maps, one colored by district, while the other colored by province. The gradient color suggests the level of food insecure households, grouped into five classes. The graph's main message is to tell apart from areas with high or low food insecurity.  

**The Redesign:**  
The redesign shows the 126 districts ranked by share from lowest to highest. Each has a dot for its estimate and a line for its 95% confidence interval. Dot size shows how many households were surveyed, color shows province, and a black ring marks districts with fewer than 50 households. The dot plot is rich in accurate information with proper labels, titles, and legends to make accurate comparisons.  

**What the Redesign excels at:**  
- :white_check_mark: The redesign treats small samples fairly by showing wide lines and small dots directly, as can be seen from the seven districts with less than fifty households.  
- :white_check_mark: It also avoids classification clashes, such as, the five classes force districts with almost identical values into different colors, and creates sharp edges where the data is smooth. But the dot plot has no such breaks.  
- :white_check_mark: Exact values and rankings are readable, you can read that Hafizabad is about 6.4%, 26th lowest, and compare it directly with the national 12.9% line.  

**What the Redesign lacks:**  
However, the redesign has its downsides as well.  
- :x: It loses geography which the maps give to compare how the neighbors of a district are affected, for example Balochistan and its surroundings are a cluster with similar issues.  
- :x: Moreover, 126 rows of data is lot to fit in a single graph, causing it to be tall.

**Conclusion:**
Overall, the redesign is better for accurate values and telling which districts are actually worse off but is poor at answering problem areas geographically.The maps are good for a general outlook on the clusters and problem areas, whereas dot plot is better for a more in depth analysis.
