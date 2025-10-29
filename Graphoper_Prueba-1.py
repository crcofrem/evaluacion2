import requests
import urllib.parse

route_url = "https://graphhopper.com/api/1/route?"
key = "bdeb4150-7703-426d-a03d-631a8428de46"   

def geocoding(location, key):
    while location == "":
        location = input("Enter the location again: ")
    if location.lower() in ["q", "quit", "s", "salir"]:
        return None, None, None, None  # señal para salir
    geocode_url = "https://graphhopper.com/api/1/geocode?" 
    url = geocode_url + urllib.parse.urlencode({"q":location, "limit": "1", "key":key})

    replydata = requests.get(url)
    json_data = replydata.json()
    json_status = replydata.status_code
    
    if json_status == 200 and len(json_data["hits"]) != 0:
        lat = json_data["hits"][0]["point"]["lat"]
        lng = json_data["hits"][0]["point"]["lng"]
        name = json_data["hits"][0]["name"]
        value = json_data["hits"][0]["osm_value"]
        
        country = json_data["hits"][0].get("country", "")
        state = json_data["hits"][0].get("state", "")
        
        if len(state) != 0 and len(country) != 0:
            new_loc = f"{name}, {state}, {country}"
        elif len(country) != 0:
            new_loc = f"{name}, {country}"
        else:
            new_loc = name
        
        print(f"Geocoding API URL para {new_loc} (Tipo de ubicación: {value})\n{url}")
    else:
        lat = "null"
        lng = "null"
        new_loc = location
        if json_status != 200:
            print(f"Estado de la API de geocodificación: {json_status}\nMensaje de error: {json_data['message']}")
    return json_status, lat, lng, new_loc

while True:
    print("\n+++++++++++++++++++++++++++++++++++++++++++++")
    print("Perfiles de vehículo disponibles en Graphhopper:")
    print("+++++++++++++++++++++++++++++++++++++++++++++")
    print("car, bike, foot")
    print("+++++++++++++++++++++++++++++++++++++++++++++")
    profile = ["car", "bike", "foot"]
    vehicle = input("Ingrese un perfil de vehículo (o 's'/'salir' para salir): ")
    
    if vehicle.lower() in ["q", "quit", "s", "salir"]:
        print("Saliendo del programa...")
        break
    elif vehicle not in profile:
        print("No se ingresó un perfil válido. Se usará el perfil 'car'.")
        vehicle = "car"

    loc1 = input("Ubicación de inicio: ")
    if loc1.lower() in ["q", "quit", "s", "salir"]:
        print("Saliendo del programa...")
        break
    orig = geocoding(loc1, key)
    if orig[0] is None:  
        print("Saliendo del programa...")
        break
    print(orig)
    
    loc2 = input("Destino: ")
    if loc2.lower() in ["q", "quit", "s", "salir"]:
        print("Saliendo del programa...")
        break
    dest = geocoding(loc2, key)
    if dest[0] is None:
        print("Saliendo del programa...")
        break
    
    print("=================================================")
    if orig[0] == 200 and dest[0] == 200:
        op = "&point=" + str(orig[1]) + "%2C" + str(orig[2])
        dp = "&point=" + str(dest[1]) + "%2C" + str(dest[2])
        
        paths_url = route_url + urllib.parse.urlencode({"key": key, "vehicle": vehicle, "locale": "es"}) + op + dp
        
        response = requests.get(paths_url)
        paths_status = response.status_code
        paths_data = response.json()

        print(f"Estado de la API de rutas: {paths_status}\nURL de la API de rutas:\n{paths_url}")
        print("=================================================")
        print(f"Indicaciones desde {orig[3]} hasta {dest[3]} usando {vehicle}")
        print("=================================================")

        if paths_status == 200:
            distance_km = paths_data["paths"][0]["distance"] / 1000
            distance_mi = distance_km / 1.61
            time_s = paths_data["paths"][0]["time"] / 1000
            hr = int(time_s // 3600)
            min = int((time_s % 3600) // 60)
            sec = int(time_s % 60)

            print(f"Distancia recorrida: {distance_mi:.2f} millas / {distance_km:.2f} km")
            print(f"Duración del viaje: {hr:02d}:{min:02d}:{sec:02d}")
            print("=================================================")
            
            print("Instrucciones paso a paso:")
            for each in paths_data["paths"][0]["instructions"]:
                path = each["text"]
                distance = each["distance"] / 1000
                print(f"- {path} ({distance:.2f} km / {distance / 1.61:.2f} millas)")
            
            print("=============================================")
        else:
            print(f"Mensaje de error: {paths_data['message']}")
            print("*************************************************")
