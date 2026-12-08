import requests

# Delhi ke coordinates (aap kisi bhi city ke lat/lon daal sakte hain)
url = "https://api.open-meteo.com/v1/forecast"
params = {
    "latitude": 28.6139,
    "longitude": 77.2090,
    "current_weather": True
}

response = requests.get(url, params=params)

if response.status_code == 200:
    data = response.json()
    weather = data["current_weather"]
    print(f"Temperature: {weather['temperature']}°C")
    print(f"Wind Speed: {weather['windspeed']} km/h")
else:
    print("Error:", response.status_code)