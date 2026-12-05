# Ferry-Capacity-Utilization-Analytics
An interactive data analytics dashboard for Toronto Island Ferry ticket activity, seasonal patterns, and operational efficiency.
# Ferry Capacity Utilization & Operational Efficiency Analytics

An interactive data analytics project exploring Toronto Island Ferry ticket activity from 2015 to 2025. This project uses historical ticket sales and redemption records to identify temporal patterns, seasonal variations, and periods of relatively high or low activity.

## Project Overview

The project aims to analyse historical ferry ticket activity and present meaningful operational indicators through an interactive dashboard.

Using Python, Pandas, NumPy, Plotly, and Streamlit, the dataset was cleaned, transformed, analysed, and visualized to identify trends across different time periods.

**Important:** The dataset does not contain actual vessel capacity or onboard passenger counts. Therefore, the metrics represent ticket-activity-based proxies rather than actual vessel capacity utilization or confirmed congestion.

## Project Objectives

- Analyse historical ferry ticket sales and redemption activity.
- Identify hourly, daily, monthly, seasonal, and yearly patterns.
- Examine high-activity and low-activity periods.
- Develop activity-based operational indicators.
- Build an interactive dashboard for exploring historical trends.
- Compare activity across different seasons and time periods.

## Dataset Description

The dataset contains 261,538 records covering May 2015 to December 2025.

Original columns:
- `_id`
- `Timestamp`
- `Redemption Count`
- `Sales Count`

Additional features were created during data preparation, including:
- Year, Month, Day, Weekday, and Hour
- Season and Day Type
- Total Activity Load
- Redemption Activity Indicators
- High-Activity and Low-Activity Flags

## Technologies Used

- Python
- Pandas
- NumPy
- Plotly
- Streamlit
- Google Colab
- GitHub
- Streamlit Community Cloud

## Dashboard Features

The interactive dashboard includes:

1. **KPI Cards:** Normalized Redemption Activity, High-Activity Pressure, Low-Activity Records, Peak Activity Run Proxy, and Operational Variability.
2. **Date Range Filter:** Explore activity within a selected period.
3. **Season Filter:** Compare Spring, Summer, Autumn, and Winter.
4. **Time Granularity:** Switch between 15-minute, hourly, and daily views.
5. **Activity Timeline:** Explore normalized redemption activity over time.
6. **Monthly Trends:** Compare ticket sales and redemptions.
7. **Activity Patterns:** Examine weekday and hourly variations.
8. **Activity Heatmap:** Identify periods with relatively higher and lower ticket activity.
9. **Seasonal Comparison:** Compare average ticket activity across seasons.
10. **Ticket Activity Mix:** Visualize sales and redemption distribution.
11. **Threshold-Based Alerts:** Identify records above or below statistical activity thresholds.
12. **Yearly Analysis:** Examine long-term changes in average ticket activity.

## Key Findings

- Summer recorded the highest average ticket activity among the four seasons.
- Weekend activity was higher than weekday activity.
- Activity was concentrated around daytime hours, with noon showing the highest average activity.
- Recorded total activity declined substantially in 2020 compared with 2019, followed by recovery in subsequent years.
- The dashboard provides multiple levels of temporal analysis for exploring these patterns.

## Methodology

The project followed these stages:

1. Data inspection and cleaning.
2. Timestamp conversion and sorting.
3. Feature engineering.
4. Exploratory Data Analysis (EDA).
5. Time-based aggregation.
6. KPI and threshold calculation.
7. Data visualization.
8. Interactive dashboard development.
9. Deployment using Streamlit Community Cloud.

Missing time intervals were not automatically treated as zero activity. Aggregated activity indicators use observed records.

## Important Data Limitations

- Actual vessel capacity is not available.
- Actual onboard passenger counts are not available.
- Sales and redemptions are ticket activity events, not necessarily unique passengers.
- High-activity indicators do not confirm actual congestion.
- Low-activity indicators do not establish unused vessel capacity.
- The analysis identifies patterns but does not establish causal relationships.

These limitations are considered when interpreting the results.

## Project Links

**Live Dashboard:**  
https://e6sivnscpqh42yuxusux2z.streamlit.app/

## Project Information

**Project Title:** Ferry Capacity Utilization & Operational Efficiency Analytics System

**Internship Organization:** Unified Mentor

**Project Domain:** Data Analytics

**Author:** Nitu Singh

---

*This project demonstrates practical applications of data cleaning, exploratory data analysis, feature engineering, KPI development, data visualization, and interactive dashboard deployment.*
