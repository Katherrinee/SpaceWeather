import requests
import json

def explore_noaa_api():
    base_url = "https://services.swpc.noaa.gov/json"
    
    # Проверим основные endpoints
    endpoints = [
        "/sunspot_report.json",
        "/solar_regions.json", 
        "/solar_probabilities.json",
        "/f107_cm_flux.json"
    ]
    
    for endpoint in endpoints:
        url = base_url + endpoint
        try:
            response = requests.get(url)
            print(f"\n=== {endpoint} ===")
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"Data type: {type(data)}")
                
                if isinstance(data, list):
                    print(f"Records: {len(data)}")
                    if data:
                        print("First item keys:", list(data[0].keys()))
                elif isinstance(data, dict):
                    print("Top keys:", list(data.keys()))
                    
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    explore_noaa_api()