# =====================================================================
# limpiezaBD.py
# ---------------------------------------------------------------------
# Deja MongoDB y Redis vacíos, para que el proyecto empiece siempre
# desde cero.
#
# Se usa de DOS formas:
#   1. AUTOMÁTICA: app.py llama a limpiarBases() al INICIAR el
#      proyecto ("python app.py") y al CERRARLO (Ctrl+C en la terminal).
#   2. MANUAL: desde la terminal con "python limpiezaBD.py" (pide
#      confirmación antes de borrar).
#
# IMPORTANTE: no tiene botón en la app, porque el enunciado dice que
# NO se permiten funcionalidades diferentes a las solicitadas.
#
# ENTRADAS:  ninguna (modo manual: la respuesta "s" o "n" en la terminal).
# SALIDAS:   mensajes en la terminal indicando qué se borró.
# RESTRICCIONES:
#   - Mongo y Redis deben estar encendidos.
#   - Lo borrado NO se puede recuperar.
# =====================================================================

# Importamos las conexiones que ya están configuradas en conexionesBD.py
from conexionesBD import coleccionEventos, coleccionEntradas, conexionRedis


def limpiarBases():
    """
    QUÉ HACE:
        Borra las colecciones de eventos y entradas de MongoDB (con sus
        índices) y todas las preventas de Redis.
    ENTRADAS:
        Ninguna.
    SALIDAS:
        No devuelve nada. Imprime en la terminal cuánto se borró.
    RESTRICCIONES:
        - No pide confirmación: quien la llama decide cuándo usarla.
        - Si Mongo o Redis están apagados, avisa en la terminal y NO
          detiene la app (así se ve el ✘ de probarConexiones()).
    """
    try:
        # --- Limpiar MongoDB ---
        # count_documents({}) cuenta cuántos documentos hay (el {} vacío
        # significa "sin filtro", o sea: todos), para mostrarlo al final.
        eventosBorrados = coleccionEventos.count_documents({})
        entradasBorradas = coleccionEntradas.count_documents({})
        # drop() borra la colección COMPLETA: documentos e índices.
        # Usamos drop() y no delete_many({}) porque delete_many deja los
        # índices viejos, y un índice viejo puede chocar con los nuevos.
        # Las colecciones y sus índices se vuelven a crear solos al usarlas.
        coleccionEventos.drop()
        coleccionEntradas.drop()
        # Mostramos cuántos documentos se borraron de cada colección.
        print(f"Mongo: {eventosBorrados} eventos y {entradasBorradas} entradas borrados")
    except Exception as error:
        # Si Mongo no responde, avisamos y seguimos.
        print("No se pudo limpiar MongoDB:", error)

    try:
        # --- Limpiar Redis ---
        # flushdb() borra todas las llaves de Redis (las preventas abiertas).
        conexionRedis.flushdb()
        # Confirmamos en la terminal.
        print("Redis: todas las preventas borradas")
    except Exception as error:
        # Si Redis no responde, avisamos y seguimos.
        print("No se pudo limpiar Redis:", error)


# ---------------------------------------------------------------------
# MODO MANUAL: este bloque solo se ejecuta con "python limpiezaBD.py".
# Cuando app.py importa este archivo, este bloque NO se ejecuta.
# ---------------------------------------------------------------------
if __name__ == "__main__":
    # Pedimos confirmación para no borrar todo por accidente.
    respuesta = input("¿Seguro que querés borrar TODOS los datos de Mongo y Redis? (s/n): ")
    # .strip() quita espacios sobrantes y .lower() pasa a minúscula.
    if respuesta.strip().lower() == "s":
        limpiarBases()
    else:
        # Si la persona no escribió "s", no se borra nada.
        print("Cancelado: no se borró nada.")
