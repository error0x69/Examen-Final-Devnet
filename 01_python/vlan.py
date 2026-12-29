from datetime import datetime

def clasificar(numero):
    if 1 <= numero <= 1005:
        return "Rango normal de VLAN"
    if 1006 <= numero <= 4094:
        return "Rango extendido de VLAN"
    return "No corresponde a una VLAN válida"

if __name__ == "__main__":
    print(datetime.now().strftime("%d-%m-%Y %H:%M:%S"))
    try:
        numero = int(input("Ingrese el número de VLAN: "))
        print("VLAN {}: {}".format(numero, clasificar(numero)))
    except ValueError:
        print("Debe ingresar un número entero.")
