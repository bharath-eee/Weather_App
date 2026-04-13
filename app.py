import requests
from flask import Flask, render_template, request, jsonify
import math

app = Flask(__name__)

# Your OpenWeather API Key
API_KEY = "523f0a026813b08182083cfbb8ae2d55"

def get_weather(city):
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()
    return None

def get_forecast(city):
    url = f"http://api.openweathermap.org/data/2.5/forecast?q={city}&appid={API_KEY}&units=metric"
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        forecast = []
        for item in data['list'][::8]:
            forecast.append({
                'date': item['dt_txt'].split(' ')[0],
                'temp': round(item['main']['temp']),
                'description': item['weather'][0]['description'],
                'icon': item['weather'][0]['icon'],
                'humidity': item['main']['humidity']
            })
        return forecast[:5]
    return None

def get_air_quality(lat, lon):
    url = f"http://api.openweathermap.org/data/2.5/air_pollution?lat={lat}&lon={lon}&appid={API_KEY}"
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()
    return None

def get_uv_index(lat, lon):
    url = f"https://api.openweathermap.org/data/2.5/uvi?lat={lat}&lon={lon}&appid={API_KEY}"
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()
    return None

def calculate_dew_point(temp, humidity):
    a = 17.27
    b = 237.7
    alpha = ((a * temp) / (b + temp)) + math.log(humidity / 100.0)
    return round((b * alpha) / (a - alpha), 1)

def get_wind_direction(degrees):
    directions = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW']
    return directions[round(degrees / 45) % 8]

def get_aqi_level(aqi):
    levels = {1: "Good", 2: "Fair", 3: "Moderate", 4: "Poor", 5: "Very Poor"}
    return levels.get(aqi, "Unknown")

def get_uv_level(uv):
    if uv <= 2: return "Low"
    elif uv <= 5: return "Moderate"
    elif uv <= 7: return "High"
    elif uv <= 10: return "Very High"
    else: return "Extreme"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/weather')
def api_weather():
    city = request.args.get('city')
    if not city:
        return jsonify({'error': 'City required'})
    
    weather_data = get_weather(city)
    if not weather_data:
        return jsonify({'error': 'City not found'})
    
    lat = weather_data['coord']['lat']
    lon = weather_data['coord']['lon']
    
    forecast = get_forecast(city)
    air_quality = get_air_quality(lat, lon)
    uv_data = get_uv_index(lat, lon)
    
    aqi = air_quality['list'][0]['main']['aqi'] if air_quality else None
    uv = uv_data['value'] if uv_data else None
    
    result = {
        'city': weather_data['name'],
        'country': weather_data['sys']['country'],
        'temp': round(weather_data['main']['temp']),
        'feels_like': round(weather_data['main']['feels_like']),
        'temp_min': round(weather_data['main']['temp_min']),
        'temp_max': round(weather_data['main']['temp_max']),
        'humidity': weather_data['main']['humidity'],
        'pressure': weather_data['main']['pressure'],
        'wind_speed': weather_data['wind']['speed'],
        'wind_deg': weather_data['wind'].get('deg', 0),
        'wind_direction': get_wind_direction(weather_data['wind'].get('deg', 0)),
        'visibility': round(weather_data.get('visibility', 0) / 1000, 1),
        'description': weather_data['weather'][0]['description'].title(),
        'icon': weather_data['weather'][0]['icon'],
        'dew_point': calculate_dew_point(weather_data['main']['temp'], weather_data['main']['humidity']),
        'aqi': aqi,
        'aqi_level': get_aqi_level(aqi) if aqi else None,
        'uv_index': round(uv, 1) if uv else None,
        'uv_level': get_uv_level(uv) if uv else None,
        'forecast': forecast
    }
    
    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
