from pymongo import MongoClient
import re
import os

# ==================================
# CONEXION A MONGODB
# ==================================

try:
    cliente = MongoClient("mongodb://localhost:27017/")
    db = cliente["eventos_db"]

    eventos = db["eventos"]
    invitados = db["invitados"]

    print("Conexion exitosa")

except Exception as e:
    print("Error al conectar")
    print(e)

# Función para limpiar la pantalla de la terminal
def limpiar_pantalla():
    os.system('cls' if os.name == 'nt' else 'clear')

# ==================================
# LISTAR EVENTOS (OPCION 1)
# ==================================

def listar_eventos():
    limpiar_pantalla()
    datos = eventos.find(
        {},
        {
            "_id": 0,
            "codigo": 1,
            "nombre": 1,
            "fecha": 1,
            "lugar": 1,
            "categoria": 1
        }
    )

    print("\n===== EVENTOS =====")
    encontrado = False

    for dato in datos:
        encontrado = True
        print("\n--------------------")
        print("Codigo:", dato.get("codigo", "N/A"))
        print("Nombre:", dato.get("nombre", "N/A"))
        print("Fecha:", dato.get("fecha", "N/A"))
        print("Lugar:", dato.get("lugar", "N/A"))
        print("Categoria:", dato.get("categoria", "N/A"))

    if not encontrado:
        print("No se encontraron eventos registrados.")

    print("\n--------------------")
    input("\nPresione Enter para volver al menu...")

# ==================================
# BUSCAR INVITADOS CON REGEX (OPCION 2)
# ==================================

def buscar_invitados():
    limpiar_pantalla()
    texto = input("Ingrese nombre o parte del nombre: ").strip()

    if not texto:
        print("\n[ERROR] No ha ingresado ningún texto para buscar.")
        print("\n--------------------")
        input("\nPresione Enter para volver al menu...")
        return

    datos = invitados.find(
        {
            "nombre": {
                "$regex": texto,
                "$options": "i"
            }
        },
        {
            "_id": 0
        }
    )

    print("\n===== INVITADOS =====")
    encontrado = False

    for dato in datos:
        encontrado = True
        print("\n--------------------")
        print("Nombre:", dato.get("nombre", "N/A"))
        print("Correo:", dato.get("correo", "N/A"))
        print("Empresa:", dato.get("empresa", "N/A"))

    if not encontrado:
        print("No se encontraron invitados con ese nombre.")

    print("\n--------------------")
    input("\nPresione Enter para volver al menu...")

# ==================================
# INVITADOS ACTIVOS (OPCION 3)
# ==================================

def invitados_activos():
    limpiar_pantalla()
    datos = invitados.find(
        {
            "estado": "activo"
        },
        {
            "_id": 0
        }
    )

    print("\n===== INVITADOS ACTIVOS =====")
    encontrado = False

    for dato in datos:
        encontrado = True
        print("\n--------------------")
        print("Nombre:", dato.get("nombre", "N/A"))
        print("Empresa:", dato.get("empresa", "N/A"))

    if not encontrado:
        print("No hay invitados activos en el sistema.")

    print("\n--------------------")
    input("\nPresione Enter para volver al menu...")

# ==================================
# BUSCAR CONFIRMADOS POR EVENTO (OPCION 4)
# ==================================

def invitado_confirmado():
    limpiar_pantalla()
    nombre_evento = input("Ingrese nombre o parte del nombre del evento: ").strip()

    if not nombre_evento:
        print("\n[ERROR] No ha ingresado ningún nombre de evento.")
        print("\n--------------------")
        input("\nPresione Enter para volver al menu...")
        return

    pipeline = [
        {
            "$match": {
                "nombre": {
                    "$regex": nombre_evento,
                    "$options": "i"
                }
            }
        },
        {
            "$lookup": {
                "from": "invitados",
                "localField": "invitados.rut",
                "foreignField": "rut",
                "as": "datos_completos"
            }
        },
        {
            "$unwind": "$invitados"
        },
        {
            "$match": {
                "invitados.estado": "confirmado"
            }
        },
        {
            "$unwind": "$datos_completos"
        },
        {
            "$match": {
                "$expr": { "$eq": ["$invitados.rut", "$$ROOT.datos_completos.rut"] }
            }
        },
        {
            "$project": {
                "_id": 0,
                "evento": "$nombre",
                "nombre_invitado": "$datos_completos.nombre"
            }
        }
    ]

    datos = eventos.aggregate(pipeline)

    print("\n===== INVITADOS CONFIRMADOS AL EVENTO =====")
    encontrado = False

    for dato in datos:
        encontrado = True
        print(f"• Evento: {dato['evento']} -> Invitado: {dato['nombre_invitado']}")

    if not encontrado:
        print("No se encontraron eventos coincidentes o no existen invitados confirmados para este.")

    print("\n--------------------")
    input("\nPresione Enter para volver al menu...")

# ==================================
# BUSCAR EVENTO POR CODIGO (OPCION 5)
# ==================================

def buscar_evento_codigo():
    limpiar_pantalla()
    codigo = input("Ingrese codigo del evento: ").strip()

    if not codigo:
        print("\n[ERROR] No ha ingresado ningún código. La búsqueda no puede estar vacía.")
        print("\n--------------------")
        input("\nPresione Enter para volver al menu...")
        return

    dato = eventos.find_one(
        {
            "codigo": codigo
        },
        {
            "_id": 0
        }
    )

    if dato:
        print("\n===== EVENTO ENCONTRADO =====")
        print("Nombre:", dato.get("nombre", "N/A"))
        print("Fecha:", dato.get("fecha", "N/A"))
        print("Lugar:", dato.get("lugar", "N/A"))
    else:
        print(f"\n[AVISO] No se encontró ningún evento con el código: '{codigo}'")

    print("\n--------------------")
    input("\nPresione Enter para volver al menu...")

# ==================================
# BUSCAR POR DOMINIO DE CORREO (OPCION 6)
# ==================================

def validar_correo():
    limpiar_pantalla()
    dominio = input("Ingrese dominio de correo total o parcial (ej: gmail): ").strip()

    if not dominio:
        print("\n[ERROR] No ha ingresado ningún dominio.")
        print("\n--------------------")
        input("\nPresione Enter para volver al menu...")
        return

    datos = invitados.find(
        {
            "correo": {
                "$regex": dominio,
                "$options": "i"
            }
        },
        {
            "_id": 0
        }
    )

    print("\n===== COINCIDENCIAS POR DOMINIO DE CORREO =====")
    encontrado = False

    for dato in datos:
        encontrado = True
        print("\n--------------------")
        print("Nombre:", dato.get("nombre", "N/A"))
        print("Correo:", dato.get("correo", "N/A"))
        print("Empresa:", dato.get("empresa", "N/A"))

    if not encontrado:
        print("No se encontraron invitados con ese dominio de correo.")

    print("\n--------------------")
    input("\nPresione Enter para volver al menu...")

# ==================================
# LOOKUP + PIPELINE OPTIMIZADO (OPCION 7)
# ==================================

def eventos_invitados_lookup():
    limpiar_pantalla()
    pipeline = [
        {
            "$lookup": {
                "from": "invitados",
                "localField": "invitados.rut",
                "foreignField": "rut",
                "as": "datos_invitado"
            }
        },
        {
            "$unwind": "$invitados"
        },
        {
            "$unwind": "$datos_invitado"
        },
        {
            "$project": {
                "_id": 0,
                "evento": "$nombre",
                "nombre_invitado": "$datos_invitado.nombre",
                "empresa": "$datos_invitado.empresa",
                "estado_evento": "$invitados.estado"
            }
        }
    ]

    datos = eventos.aggregate(pipeline)

    print("\n===== EVENTOS E INVITADOS =====")
    encontrado = False

    for dato in datos:
        encontrado = True
        print("\n--------------------")
        print("Evento:", dato.get("evento", "N/A"))
        print("Invitado:", dato.get("nombre_invitado", "N/A"))
        print("Empresa:", dato.get("empresa", "N/A"))
        print("Estado:", dato.get("estado_evento", "N/A"))

    if not encontrado:
        print("No se encontraron registros que procesar.")

    print("\n--------------------")
    input("\nPresione Enter para volver al menu...")

# ==================================
# TOP 3 EVENTOS CON MAS CONFIRMADOS (OPCION 8)
# ==================================

def top_eventos():
    limpiar_pantalla()
    pipeline = [
        {
            "$unwind": "$invitados"
        },
        {
            "$match": {
                "invitados.estado": "confirmado"
            }
        },
        {
            "$group": {
                "_id": "$nombre",
                "total_confirmados": {
                    "$sum": 1
                }
            }
        },
        {
            "$sort": {
                "total_confirmados": -1
            }
        },
        {
            "$limit": 3
        }
    ]

    datos = eventos.aggregate(pipeline)

    print("\n===== TOP 3 EVENTOS =====")
    encontrado = False

    for dato in datos:
        encontrado = True
        print("\nEvento:", dato.get("_id", "N/A"))
        print("Confirmados:", dato.get("total_confirmados", 0))

    if not encontrado:
        print("No se registran eventos con invitaciones confirmadas.")

    print("\n--------------------")
    input("\nPresione Enter para volver al menu...")

# ==================================
# MENU PRINCIPAL
# ==================================

while True:
    limpiar_pantalla()
    print("\n================================")
    print("      GESTOR DE EVENTOS")
    print("================================")
    print("1. Listar eventos")
    print("2. Buscar invitados (Nombre)")
    print("3. Invitados activos")
    print("4. Buscar confirmados por Evento")
    print("5. Buscar evento por codigo")
    print("6. Buscar invitados por Dominio Correo")
    print("7. Eventos e invitados (Lookup)")
    print("8. Top 3 eventos confirmados")
    print("0. Salir")
    print("================================")

    opcion = input("Seleccione una opcion: ").strip()

    if opcion == "1":
        listar_eventos()

    elif opcion == "2":
        buscar_invitados()

    elif opcion == "3":
        invitados_activos()

    elif opcion == "4":
        invitado_confirmado()

    elif opcion == "5":
        buscar_evento_codigo()

    elif opcion == "6":
        validar_correo()

    elif opcion == "7":
        eventos_invitados_lookup()

    elif opcion == "8":
        top_eventos()

    elif opcion == "0":
        limpiar_pantalla()
        print("Programa finalizado correctamente.")
        break

    else:
        print("\nOpcion invalida")
        input("Presione Enter para continuar...")