
import requests
import json
from datetime import datetime
import csv
import os

# Load settings from config file

def load_config():
    """Load configuration from config.json file"""
    try:
        with open('config.json', 'r') as file:
            config = json.load(file)
            print(" Configuration loaded successfully!")
            return config
    except FileNotFoundError:
        print(" Error: config.json file not found!")
        print("Please create a config.json file with your API keys.")
        return None

# Get current weather in Nairobi

class WeatherChecker:
    """Simple class to check weather conditions"""
    
    def __init__(self, api_key, lat, lon):
        self.api_key = api_key
        self.lat = lat
        self.lon = lon
    
    def get_current_weather(self):
        """Fetch weather from OpenWeatherMap"""
        print("\n  Checking weather conditions...")
        
        # OpenWeatherMap API endpoint
        url = "https://api.openweathermap.org/data/2.5/weather"
        
        # Parameters for the API request
        params = {
            'lat': self.lat,
            'lon': self.lon,
            'appid': self.api_key,
            'units': 'metric'  # Get temperature in Celsius
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                # Extract the weather information we need
                weather_info = {
                    'condition': data['weather'][0]['main'],
                    'description': data['weather'][0]['description'],
                    'temperature': data['main']['temp'],
                    'humidity': data['main']['humidity']
                }
                
                print(f"   Weather: {weather_info['description'].title()}")
                print(f"   Temperature: {weather_info['temperature']}°C")
                
                return weather_info
            else:
                print(f"     Weather API returned error code: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"    Error getting weather: {e}")
            return None


# Get commute time with current traffic

class TrafficChecker:
    """Simple class to check traffic and commute time"""
    
    def __init__(self, api_key, mode):
        self.api_key = api_key
        self.mode = mode
    
    def get_commute_time(self, origin, destination):
        """Fetch commute time from Google Maps"""
        print("\n Checking traffic and commute time...")
        
        # Google Maps Distance Matrix API endpoint
        url = "https://maps.googleapis.com/maps/api/distancematrix/json"
        
        # Map the mode to Google Maps API format
        mode_mapping = {
            'driving': 'driving',
            'public transport': 'transit',
            'walking': 'walking',
            'bicycling': 'bicycling'
        }
        
        travel_mode = mode_mapping.get(self.mode.lower(), 'transit')
        
        # Parameters for the API request
        params = {
            'origins': origin,
            'destinations': destination,
            'mode': travel_mode,
            'departure_time': 'now',
            'key': self.api_key
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                # Check if we got valid results
                if data['status'] == 'OK':
                    element = data['rows'][0]['elements'][0]
                    
                    if element['status'] == 'OK':
                        # Extract travel information
                        traffic_info = {
                            'distance_km': element['distance']['value'] / 1000,
                            'distance_text': element['distance']['text'],
                            'duration_minutes': element['duration']['value'] / 60,
                            'duration_text': element['duration']['text']
                        }
                        
                        print(f"   Distance: {traffic_info['distance_text']}")
                        print(f"   Current travel time: {traffic_info['duration_text']}")
                        
                        return traffic_info
                    else:
                        print(f"     Route status: {element['status']}")
                        return None
                else:
                    print(f"     API status: {data['status']}")
                    return None
            else:
                print(f"     Traffic API returned error code: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"    Error getting traffic data: {e}")
            return None


# Calculate adjusted commute time

class CommutePrediction:
    """Calculate predicted commute time with adjustments"""
    
    def __init__(self):
        # Weather delay adjustments (in minutes)
        self.weather_delays = {
            'Rain': 15,
            'Drizzle': 10,
            'Thunderstorm': 20,
            'Clouds': 5,
            'Clear': 0,
            'Fog': 10,
            'Mist': 10
        }
        
        # Day of week adjustments for Nairobi traffic
        self.day_delays = {
            'Monday': 10,      # Heavy traffic
            'Tuesday': 8,
            'Wednesday': 8,
            'Thursday': 8,
            'Friday': 12,      # Heaviest traffic
            'Saturday': -5,    # Lighter traffic
            'Sunday': -10      # Lightest traffic
        }
    
    def calculate(self, base_time, weather_condition, day_name):
        """
        Calculate adjusted commute time
        
        Args:
            base_time: Current commute time in minutes
            weather_condition: Weather condition (Rain, Clear, etc.)
            day_name: Day of the week (Monday, Tuesday, etc.)
        
        Returns:
            Dictionary with prediction details
        """
        print("\n Calculating adjusted commute time...")
        
        adjusted_time = base_time
        adjustments_list = []
        
        # Add weather delay
        weather_delay = self.weather_delays.get(weather_condition, 0)
        if weather_delay > 0:
            adjusted_time += weather_delay
            adjustments_list.append(f"Weather ({weather_condition}): +{weather_delay} min")
            print(f"   Adding {weather_delay} minutes for {weather_condition}")
        
        # Add day of week delay
        day_delay = self.day_delays.get(day_name, 0)
        adjusted_time += day_delay
        if day_delay > 0:
            adjustments_list.append(f"Day ({day_name}): +{day_delay} min")
            print(f"   Adding {day_delay} minutes for {day_name} traffic")
        elif day_delay < 0:
            adjustments_list.append(f"Day ({day_name}): {day_delay} min")
            print(f"   Subtracting {abs(day_delay)} minutes (lighter traffic)")
        
        # Calculate departure time (assuming you want to arrive by 8:00 AM)
        from datetime import datetime, timedelta
        arrival_time = datetime.strptime("08:00", "%H:%M")
        departure_time = arrival_time - timedelta(minutes=adjusted_time)
        
        result = {
            'base_time': base_time,
            'adjusted_time': adjusted_time,
            'total_adjustment': adjusted_time - base_time,
            'adjustments': adjustments_list,
            'recommended_departure': departure_time.strftime("%H:%M")
        }
        
        return result

# Save predictions to CSV file

class DataLogger:
    """Save commute predictions to a CSV file"""
    
    def __init__(self, filename='commute_history.csv'):
        self.filename = filename
        self.create_file_if_needed()
    
    def create_file_if_needed(self):
        """Create CSV file with headers if it doesn't exist"""
        if not os.path.exists(self.filename):
            with open(self.filename, 'w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow([
                    'Date', 'Day', 'Time', 'Weather', 'Temperature', 
                    'Base Time (min)', 'Adjusted Time (min)', 'Adjustment', 
                    'Recommended Departure'
                ])
            print(f" Created new log file: {self.filename}")
    
    def save_prediction(self, prediction_data):
        """Save a prediction to the CSV file"""
        with open(self.filename, 'a', newline='') as file:
            writer = csv.writer(file)
            writer.writerow([
                prediction_data['date'],
                prediction_data['day'],
                prediction_data['time'],
                prediction_data['weather'],
                prediction_data['temperature'],
                prediction_data['base_time'],
                prediction_data['adjusted_time'],
                prediction_data['adjustment'],
                prediction_data['departure']
            ])
        print(f" Prediction saved to {self.filename}")


# Put it all together

def main():
    """Main function that runs the commute predictor"""
    
    print("="*70)
    print(" NAIROBI COMMUTE TIME PREDICTOR")
    print("   Roysambu → Garden Estate")
    print("="*70)
    
    # Load configuration
    config = load_config()
    if not config:
        return
    
    # Get current date and time
    now = datetime.now()
    current_date = now.strftime("%Y-%m-%d")
    current_time = now.strftime("%H:%M")
    current_day = now.strftime("%A")
    
    print(f"\n Date: {current_date} ({current_day})")
    print(f" Time: {current_time}")
    
    # Check weather
    weather_checker = WeatherChecker(
        api_key=config['OPENWEATHER_API_KEY'],
        lat=config['ORIGIN_LAT'],
        lon=config['ORIGIN_LON']
    )
    weather = weather_checker.get_current_weather()
    
    if not weather:
        print("\n Could not get weather data. Using default values.")
        weather = {'condition': 'Clear', 'temperature': 20, 'description': 'unknown'}
    
    # Check traffic
    traffic_checker = TrafficChecker(
        api_key=config['GOOGLE_MAPS_API_KEY'],
        mode=config.get('MODE', 'Public Transport')
    )
    traffic = traffic_checker.get_commute_time(
        origin=config['ORIGIN'],
        destination=config['DESTINATION']
    )
    
    if not traffic:
        print("\n Could not get traffic data. Cannot make prediction.")
        return
    
    # Calculate prediction
    predictor = CommutePrediction()
    prediction = predictor.calculate(
        base_time=traffic['duration_minutes'],
        weather_condition=weather['condition'],
        day_name=current_day
    )
    
    # Display results
    print("\n" + "="*70)
    print(" PREDICTION RESULTS")
    print("="*70)
    print(f"\n   Base Travel Time: {prediction['base_time']:.0f} minutes")
    
    if prediction['adjustments']:
        print("\n   Adjustments Applied:")
        for adjustment in prediction['adjustments']:
            print(f"      • {adjustment}")
    
    print("\n" + "-"*70)
    print(f"     PREDICTED COMMUTE TIME: {prediction['adjusted_time']:.0f} MINUTES")
    print(f"    RECOMMENDED DEPARTURE: {prediction['recommended_departure']}")
    print("="*70 + "\n")
    
    # Save to file
    logger = DataLogger()
    logger.save_prediction({
        'date': current_date,
        'day': current_day,
        'time': current_time,
        'weather': weather['condition'],
        'temperature': weather['temperature'],
        'base_time': f"{prediction['base_time']:.0f}",
        'adjusted_time': f"{prediction['adjusted_time']:.0f}",
        'adjustment': f"{prediction['total_adjustment']:.0f}",
        'departure': prediction['recommended_departure']
    })
    
    print("\n Prediction complete! Check commute_history.csv for saved data.\n")

# RUN THE PROGRAM

if __name__ == "__main__":
    main()