# Daily Commute Time Predictor 

## Problem Statement
Commuters often face unpredictable delays due to varying weather conditions, rush hour traffic, and unexpected calendar events. These uncertainties make it difficult to plan departure times effectively.  
This project aims to help users predict their daily commute duration by integrating data from weather forecasts, traffic APIs, and calendar events, enabling smarter and more informed travel decisions.

## Objectives
- To develop a Python-based tool that estimates daily commute time between a user’s home and workplace.  
- To integrate real-time weather data** and calendar schedules to adjust travel time predictions.  
- To design a modular and reusable program structure using Object-Oriented Programming (OOP) principles.  
- To store daily commute predictions and factors influencing them for trend analysis.  
- To provide a convenient way for users to plan their travel and avoid unnecessary delays.

## Dataset Description

### 1. Weather Data
- Source: [OpenWeatherMap API](https://openweathermap.org/api)  
- Features: 
  - Temperature  
  - Weather Condition  
- Type: Real-time API data  
- Size: Dynamic (fetched daily based on location)

### 2. Commute/Traffic Data
- Source: [Google Maps Distance Matrix API](https://developers.google.com/maps/documentation/distance-matrix) 
- Features:  
  - Origin and destination addresses  
  - Base travel time  
  - Distance (in kilometers)  
  - Suggested routes  
- Type: Real-time API data  
- Size: Dynamic (queried per request)

## Tools and Technologies to Be Used
- Programming Language: Python 3
- APIs: OpenWeatherMap & Google Maps Distance Matrix
- Libraries: `requests`, `json`, `datetime`, `csv`, `pandas`, `gspread`
- Development Tools: VS Code
- Version Control: Git & GitHub 

## Proposed Methodology / Approach

1. Requirement Analysis: 
Identify user needs such as location, commute route, and data frequency (daily or weekly).

2. Data Collection:
   - Fetch weather information using the OpenWeatherMap API.  
   - Retrieve base commute time using Google Maps or OpenRouteService API.  

3. Data Processing & Integration:
   - Clean and normalize API responses (JSON to structured data).  
   - Apply logic-based adjustments to the base commute time:
     - Add delays for rain and traffic.  
     - Add/subtract minutes based on day of the week or meeting schedules.  

4. Prediction Engine:
   - Compute an adjusted commute time using weighted rules or statistical models.  
   - Store results (date, weather, travel time) in a CSV file for trend tracking.

5. Output & Visualization:
   - Display predicted commute duration in the terminal or a simple GUI.  

6. Evaluation & Iteration: 
   - Compare predicted vs actual travel times (if available).  
   - Refine rules or introduce machine learning models in later versions.

## Expected Outcomes
- A fully functional Python program that predicts daily commute times using real-world data sources.  
- Automatic adjustments in commute predictions based on weather and day-specific conditions.  
- A historical dataset of commute predictions for performance and trend analysis.  
- Modular OOP-based code structure that supports easy integration of new APIs or features.  





