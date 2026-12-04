# =====================================================================
# f5_consulta_entradas.py
# 5:  CONSULTA DE ENTRADAS  (dueña: Rachel)
# ---------------------------------------------------------------------
# Por cada categoría muestra cuántas entradas se obtuvieron en total y
# cuántos clientes DISTINTOS las obtuvieron.
#
# Aquí solo está la LÓGICA. La parte web está en app.py (ruta "/consulta").
#
# ENTRADAS:  ninguna (lee de MongoDB).
# SALIDAS:   lista de filas {categoria, totalEntradas, clientesDistintos}.
# RESTRICCIONES:
#   - Un cliente con varias entradas de una misma categoría cuenta UNA sola
#     vez como cliente, pero todas sus entradas suman al total.
#   - Se listan también las categorías del catálogo que no tienen entradas (con 0).
#   - Usa los campos "categoria" y "nombreClienteMinusc" de cada documento de
#     "entradas" (los guarda f4_obtener_entrada.py).
# =====================================================================

from conexionesBD import coleccionEventos, coleccionEntradas


def contarPorCategoria(entradas=coleccionEntradas, eventos=coleccionEventos):
    """
    QUÉ HACE:
        Calcula, con una agregación de MongoDB, las entradas y los clientes
        distintos de cada categoría.
    ENTRADAS:
        entradas -> colección "entradas" (por defecto la de conexionesBD.py).
        eventos  -> colección "eventos"  (por defecto la de conexionesBD.py).
    SALIDAS:
        Lista ordenada por categoría, p. ej.
        [{"categoria": "Deportes", "totalEntradas": 3, "clientesDistintos": 2}, ...]
    RESTRICCIONES:
        Ver el encabezado del archivo.
    """
    # Agregación en dos pasos (pipeline):
    pipeline = [
        # Paso 1: agrupar por (categoría, cliente) y contar cuántas entradas tiene
        # cada cliente en esa categoría. Se usa "nombreClienteMinusc" (el nombre en minúscula
        # que guarda F4), así "Ana" y "ana" cuentan como la misma persona.
        {"$group": {
            "_id": {"categoria": "$categoria", "cliente": "$nombreClienteMinusc"},
            "entradas": {"$sum": 1},
        }},
        # Paso 2: agrupar por categoría. Sumamos las entradas y, como cada grupo
        # del paso 1 es UN cliente, contar los grupos = clientes distintos.
        {"$group": {
            "_id": "$_id.categoria",
            "totalEntradas": {"$sum": "$entradas"},
            "clientesDistintos": {"$sum": 1},
        }},
    ]
    resumen = {doc["_id"]: doc for doc in entradas.aggregate(pipeline)}

    # Categorías del catálogo (aunque no tengan entradas) + las que aparezcan en entradas.
    categorias = set(eventos.distinct("categoria")) | set(resumen)

    return [
        {
            "categoria": cat,
            "totalEntradas": resumen.get(cat, {}).get("totalEntradas", 0),
            "clientesDistintos": resumen.get(cat, {}).get("clientesDistintos", 0),
        }
        for cat in sorted(categorias)
    ]
