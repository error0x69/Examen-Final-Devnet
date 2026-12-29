import os
from getpass import getpass
from datetime import datetime
import requests

def api(endpoint, params, key):
    r = requests.get("https://graphhopper.com/api/1/"+endpoint,
                     params=dict(params, key=key), timeout=25)
    if not r.ok:
        raise ValueError("Error HTTP "+str(r.status_code))
    return r.json()

def ciudad(nombre, pais, key):
    hits = api("geocode", {"q":nombre+", "+pais,"locale":"es","limit":5},key)["hits"]
    for h in hits:
        if h.get("countrycode","").upper()=={"Chile":"CL","Argentina":"AR"}[pais]:
            return "{lat},{lng}".format(**h["point"])
    raise ValueError("Ciudad no encontrada en "+pais)

def mostrar(ruta):
    km = ruta["distance"]/1000
    horas, minutos = divmod(round(ruta["time"]/60000),60)
    print("Distancia: {:.2f} km / {:.2f} millas".format(km,km/1.609344))
    print("Duración: {} h {} min".format(horas,minutos))
    print("Narrativa del viaje:")
    for paso in ruta["instructions"]:
        print(paso["text"], "- {:.2f} km".format(paso["distance"]/1000))

def main():
    salir="v"
    pais="Argentina"
    key=os.getenv("GRAPHHOPPER_KEY") or getpass("Clave API GraphHopper: ")
    while True:
        print(datetime.now().strftime("%d-%m-%Y %H:%M:%S"))
        print("Escribe",salir,"para salir")
        origen=input("Ciudad de Origen (Chile): ").strip()
        if origen.lower()==salir: break
        destino=input("Ciudad de Destino ("+pais+"): ").strip()
        if destino.lower()==salir: break
        modo=input("1 Auto / 2 Bicicleta / 3 A pie: ").strip()
        if modo.lower()==salir: break
        if modo not in ("1","2","3") or not origen or not destino:
            print("Datos inválidos"); continue
        try:
            a=ciudad(origen,"Chile",key)
            b=ciudad(destino,pais,key)
            perfil={"1":"car","2":"bike","3":"foot"}[modo]
            ruta=api("route",{"point":[a,b],"profile":perfil,"locale":"es","instructions":"true"},key)["paths"][0]
            print("Ruta:",origen,"(Chile) a",destino,"(Argentina) |",perfil)
            mostrar(ruta)
        except requests.RequestException:
            print("No se pudo conectar con GraphHopper.")
        except (ValueError,KeyError,IndexError) as e:
            print("No se pudo calcular la ruta:",e)
    print("Programa finalizado")

if __name__=="__main__":
    main()
