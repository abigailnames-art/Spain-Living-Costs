# Spain-Living-Costs
Data analytics capstone project analyzing the cost of living in Spain.


### Week 2 - September 8-14
This week, I focused on setting up my capstone project and planning my approach. I finalized my project idea, which is to create an interactive data-driven recommendation model that compares cities in Spain based on affordability, employment opportunities, and quality of life.

I completed y project proposal and organized my GitHub repository. 
I also began researching potential data sources for my project. My main data source will be the Spanish National Statistics Institute (INE) Urban Indicators. This includes information such as income, rent, housing prices, employment, unemployment, population, transportation, tourism, and crime. I also plan to use the INE Household Budget Survey as a secondary source to understand household spending patterns in Spain.

### Week 3 - September 15-21

This week, I focused on collecting and organizing the data for my project. I downloaded seven INE datasets covering economic, social, transportation, tourism, education, land use, and demographic information and added them to my GitHub repository. I also reviewed the variables and began narrowing them down into my three main categories: affordability, employment, and quality of life. Since some variables have missing years, I decided to use the available data across multiple years to create representative city-level values rather than focusing on changes over time. Next week, I plan to begin cleaning the datasets and preparing them for analysis.

### Week 4 - September 22-28
This week, I began cleaning and preparing the datasets for analysis. I created Python scripts to process the economic, social, commuting, education, land use, tourism, and demographic datasets and removed information that was not needed for the project. I also selected the variables that best fit my three main categories: affordability, employment, and quality of life. For datasets with multiple years of information, I calculated averages using the available years so that each city would have a representative value. I saved the cleaned datasets separately from the original raw files so that the original data would remain unchanged.

### Week 5 - September 29 - October 5
This week, I continued refining the cleaned datasets and checked the results of the Python cleaning scripts. I finished preparing all seven datasets and verified that the selected variables were being calculated correctly. I also added information about the number of years available for each city and variable to keep track of missing data. After completing the individual datasets, I compared the city names across all seven files to make sure they could be combined consistently. The comparison showed that all seven datasets contain the same 112 cities, so the data is now ready to be combined into a master dataset for the next stage of the project.

### Week 6 - October 6-12

This week, I focused on combining the seven cleaned datasets into one master dataset. I used Python and pandas to merge the datasets using city names as the common identifier. I reviewed the resulting dataset to make sure the variables were aligned correctly and that each city had the appropriate information. I also examined missing values across the different indicators to better understand which cities had incomplete data. This master dataset will serve as the foundation for the scoring model and further analysis.

### Week 7 - October 13-19

This week, I began developing the scoring methodology for my project. I organized the selected indicators into the three main categories: affordability, employment, and quality of life. I also determined which indicators should be considered positive or negative when evaluating a city. For example, higher household income is favorable, while higher rent and crime rates are less favorable. I began exploring normalization methods so that indicators measured on different scales could be compared and combined into category scores.

### Week 8 - October 20-26

This week, I continued developing the scoring model and focused on preparing the indicators for comparison. I implemented an IQR-based winsorization process to reduce the influence of extreme values without removing cities from the dataset. I then used min-max normalization to convert the indicators into comparable scores. This allows each variable to contribute consistently to the overall model while accounting for differences in measurement scales. I also made sure that indicators where lower values are more desirable were adjusted so that higher scores consistently represented more favorable outcomes.

### Week 9 - October 27 - November 2

This week, I worked on calculating the individual category scores for each city. I developed the scoring process for affordability, employment, and quality of life based on the indicators selected for each category. I also established how missing data would be handled. Rather than automatically assigning missing values a score of zero, the model uses minimum data coverage requirements and redistributes weights among the available indicators when appropriate. This helps prevent cities from being unfairly penalized simply because certain information was unavailable.

### Week 10 - November 3-9

This week, I focused on combining the three category scores into an overall city ranking. I established default category weights of 40% for affordability, 30% for employment, and 30% for quality of life. I also developed the calculations that allow users to adjust these weights and generate personalized rankings based on their priorities. I reviewed the ranking process to ensure that cities were only included in the overall rankings when all three category scores were available. This completed the main scoring structure of my recommendation model.

### Week 11 - November 10-16

This week, I focused on validating the scoring model and reviewing the final results. I checked the calculations, examined the distribution of city scores, and reviewed how missing data affected the number of cities eligible for an overall ranking. I also developed a validation script to test important parts of the scoring process and identify potential errors. The validation process helped confirm that the model was calculating scores and rankings consistently. I also began organizing the final datasets needed for the interactive dashboard.

### Week 12 - November 17-23

This week, I began developing the interactive dashboard using Streamlit and Python. I organized the project into separate sections so users could explore Spanish cities in different ways. I started building the city profile and city comparison features, allowing users to examine individual cities and compare their performance across the three main categories. I also worked on incorporating the final scoring dataset into the dashboard so that the rankings and city information would be displayed together.

### Week 13 - November 24-30

This week, I continued developing the dashboard and added more interactive features. I worked on the personalized ranking functionality, allowing users to adjust the importance of affordability, employment, and quality of life. The rankings update based on the selected weights, making the recommendation model more flexible for different preferences. I also began incorporating geographic information so users could explore the locations of the 112 cities on an interactive map of Spain.