import requests



def get_weather(location):

    url = f"https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/{location}?unitGroup=metric"

    params = {
        "include": "current,days",
        "contentType": "json"
    }

    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()
    
    data = response.json()
    current = data["currentConditions"]
    today = data["days"][0] 

    return {
        "location": data["resolvedAddress"],
        "temperature": current.get("temp"),
        "rain": current.get("precip") or 0,
        "snow": current.get("snow") or 0,
        "wind": current.get("windspeed"),
        "pressure": current.get("pressure"),
        "time": current.get("datetime"),
        "humidity": current.get("humidity"),
        "conditions": current.get("conditions", ""),
        "weather_icon": current.get("icon", ""),
        "thunderstorm": "thunder" in current.get("conditions", "").lower(),
        "feelslike": current["feelslike"],
        "tempmax": today["tempmax"],    
        "tempmin": today["tempmin"],
    }