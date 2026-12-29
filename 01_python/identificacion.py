from getpass import getpass
from datetime import datetime

rut = getpass("Ingrese su RUT (no se almacena): ")
print(datetime.now().strftime("%d-%m-%Y %H:%M:%S"))
print("Nombre completo: Juan A. Guzmán Cárdenas")
print("RUT:", rut)
