# =====================================================================
# app.py
# ---------------------------------------------------------------------
# Este es el archivo PRINCIPAL. Es el que se ejecuta para encender la
# aplicacion web. Su trabajo es:
#   1. Crear la aplicacion Flask (el "servidor web").
#   2. Definir las "rutas": que pagina se muestra en cada direccion
#      (por ejemplo, /carga muestra la pantalla de carga inicial).
#   3. Encender el servidor para poder abrir la app en el navegador.
#
# La pagina principal es la F3 (preventas abiertas). Las otras 4 por
# ahora muestran una pagina "pendiente". Cada dueno reemplaza su ruta:
#   F1 y F2 -> Paz   |   F4 -> Angel   |   F3 y F5 -> Rachel
#
# ENTRADAS:  las peticiones que hace el navegador (cuando alguien
#            entra a una direccion o envia un formulario).
# SALIDAS:   paginas HTML que se muestran en el navegador.
# RESTRICCIONES:
#   - Se ejecuta con:  python app.py
#   - La app queda en http://localhost:5000 (solo en esta compu).
#   - Mongo y Redis deben estar encendidos para que las funcionalidades
#     puedan leer o guardar datos.
#   - Solo se permiten las 5 funcionalidades del enunciado: no agregar
#     rutas ni pantallas extra.
# =====================================================================

# Importamos de Flask:
#   - Flask: la clase que crea la aplicacion web.
#   - render_template: funcion que toma un archivo HTML de la carpeta
#     "templates", le rellena los datos y lo envia al navegador.
#   - request: trae lo que el usuario envio en un formulario (archivos, textos).
#   - redirect y url_for: mandan al navegador a otra pagina.
#   - flash: guarda un mensaje (de exito o error) para mostrarlo en la pagina.
from flask import Flask, render_template, request, redirect, url_for, flash

# Importamos nuestra funcion de conexionesBD.py que revisa si Mongo y Redis responden.
# os nos deja leer variables del sistema (se usa al final, al encender la app).
import os

from conexionesBD import probarConexiones

# Funcion que vacia Mongo y Redis (al iniciar y al cerrar el programa).
from limpiezaBD import limpiarBases

# Importamos la logica de cada funcionalidad (cada una vive en su propio archivo).
from cargaInicialF1 import guardarEventos                            # F1 (Paz)
from abrirPreventaF2 import traerCatalogo, crearPreventa  # F2 (Paz)
from preventasAbiertasF3 import buscarPreventasAbiertas   # F3 (Rachel)
from consultaEntradasF5 import contarPorCategoria      # F5 (Rachel)
from obtenerEntradaF4 import  listarPreventas , obtenerEntrada  # F4 (Angel)
# Nota: la logica de F2 se llama crearPreventa() y la ruta paginaAbrirPreventa(),
# asi no se confunden: las rutas de app.py empiezan con "pagina".


# Creamos la aplicacion web. __name__ le dice a Flask donde esta este
# archivo, para que encuentre las carpetas "templates" y "static".
app = Flask(__name__)

# Clave secreta que Flask necesita para mostrar mensajes temporales
# (por ejemplo "Datos cargados correctamente" o un mensaje de error).
# Para un proyecto del curso basta con cualquier texto.
app.secret_key = "proyecto1-bd-avanzadas"


# ---------------------------------------------------------------------
# PREVENTAS VIGENTES
# Lee las preventas abiertas con la logica de F3 (Redis + Mongo).
# La usan la pagina principal y la pagina de obtener entrada.
# ---------------------------------------------------------------------
def traerPreventasVigentes():
    """
    QUE HACE:
        Devuelve la lista de preventas vigentes (la misma de F3).
    ENTRADAS:
        Ninguna.
    SALIDAS:
        Lista de diccionarios (id, nombre, categoria, disponibles,
        minutos, tiempoTexto...). Si Redis o Mongo no responden,
        devuelve [] para que la pagina no se rompa.
    RESTRICCIONES:
        Redis y Mongo deben estar encendidos.
    """
    try:
        return buscarPreventasAbiertas()
    except Exception as error:
        print("No se pudieron leer las preventas:", error)
        return []


# ---------------------------------------------------------------------
# RUTAS DE LAS 5 FUNCIONALIDADES
# La PaGINA PRINCIPAL ("/") es la F3: las preventas abiertas, que es
# lo primero que ve el cliente. Las de administracion (F1, F2, F5) se
# abren desde el pie de pagina.
# Las que dicen "pendiente" las reemplaza su dueno con la logica real.
# ---------------------------------------------------------------------

# F3 - Preventas abiertas = PaGINA PRINCIPAL (duena: Rachel)
@app.route("/")                      # "/" es la direccion principal: http://localhost:5000/
def paginaPreventas():
    """
    QUe HACE (F3):
        Muestra la pagina principal con las preventas vigentes.
    ENTRADAS:
        Ninguna (el usuario solo entra a http://localhost:5000/).
    SALIDAS:
        La pagina paginaPreventas.html con una lista "preventas"; cada preventa
        trae: id, nombre, categoria, disponibles y minutos.
    RESTRICCIONES:
        - Las entradas disponibles y el tiempo restante DEBEN leerse de
          Redis (lo exige el enunciado).
        - El nombre y la categoria se leen de MongoDB.
        - Si Redis o Mongo estan apagados, se muestra la lista vacia.
    """
    # La lista sale de preventasAbiertasF3.py (Redis + Mongo).
    preventas = traerPreventasVigentes()
    # Mostramos paginaPreventas.html y le pasamos la lista de preventas.
    return render_template("paginaPreventas.html", preventas=preventas)


# F1 - Carga inicial de datos (duena: Paz)
# methods=["GET", "POST"]:
#   GET  -> cuando la persona ENTRA a la pagina (se muestra el formulario).
#   POST -> cuando la persona ENViA el formulario (se procesa el archivo).
@app.route("/carga", methods=["GET", "POST"])
def paginaCarga():
    """
    QUE HACE (F1):
        Muestra el formulario para escoger el archivo JSON y, al enviarlo,
        carga los eventos en MongoDB.
    ENTRADAS:
        GET:  ninguna.
        POST: el archivo enviado en el campo "archivo" del formulario.
    SALIDAS:
        GET:  la pagina paginaCarga.html.
        POST: vuelve a /carga con un mensaje de exito o de error.
    RESTRICCIONES:
        - Solo se aceptan archivos con extension .json.
        - La validacion del contenido la hace cargaInicialF1.py.
    """
    # Si la persona envio el formulario...
    if request.method == "POST":
        # request.files trae los archivos enviados; "archivo" es el nombre del campo en el HTML.
        archivo = request.files.get("archivo")

        # Si no escogio ningún archivo, avisamos.
        if archivo is None or archivo.filename == "":
            flash("Debe seleccionar un archivo JSON.", "error")
        # Si el nombre no termina en .json, avisamos.
        elif not archivo.filename.lower().endswith(".json"):
            flash("El archivo debe tener extension .json.", "error")
        else:
            try:
                # archivo.read() lee todo el contenido del archivo (en bytes)
                # y guardarEventos() lo valida y lo guarda en MongoDB.
                cantidad = guardarEventos(archivo.read())
                # Si todo salio bien, mensaje verde de exito.
                flash(f"Carga completada: se guardaron {cantidad} eventos en MongoDB.", "exito")
            except ValueError as error:
                # Si el archivo tenia un problema, mostramos el mensaje en rojo.
                flash(str(error), "error")

        # redirect: volvemos a cargar la pagina con GET. Asi, si la persona
        # refresca (F5), el archivo no se vuelve a enviar por accidente.
        return redirect(url_for("paginaCarga"))

    # Si solo entro a la pagina (GET), mostramos el formulario.
    return render_template("paginaCarga.html")


# F2 - Abrir una preventa (duena: Paz)
@app.route("/abrir-preventa", methods=["GET", "POST"])
def paginaAbrirPreventa():
    """
    QUe HACE (F2):
        Muestra el catalogo para escoger un evento y el formulario de
        cantidad y duracion; al enviarlo, abre la preventa en Redis.
    ENTRADAS:
        GET:  ninguna.
        POST: los campos del formulario "evento", "cantidad" y "minutos".
    SALIDAS:
        GET:  la pagina paginaAbrirPreventa.html con la lista "catalogo".
        POST: vuelve a /abrir-preventa con un mensaje de exito o de error.
    RESTRICCIONES:
        - Las validaciones las hace abrirPreventaF2.py.
        - Si el catalogo esta vacio, la pagina pide hacer primero la carga (F1).
    """
    # Si la persona envio el formulario...
    if request.method == "POST":
        try:
            # request.form trae los textos del formulario, por el nombre de cada campo.
            datos = crearPreventa(
                request.form.get("evento"),     # id del evento escogido
                request.form.get("cantidad"),   # cantidad de entradas
                request.form.get("minutos"),    # duracion en minutos
            )
            # Mensaje verde con el resumen de la preventa abierta.
            flash(
                f"Preventa abierta: {datos['nombre']} ({datos['categoria']}) con "
                f"{datos['cantidad']} entradas durante {datos['minutos']} minutos.",
                "exito",
            )
        except ValueError as error:
            # Si algo no cumple las reglas, mostramos el error en rojo.
            flash(str(error), "error")

        # Volvemos a la misma pagina con GET (igual que en F1).
        return redirect(url_for("paginaAbrirPreventa"))

    # Si solo entro a la pagina (GET), traemos el catalogo de Mongo y lo mostramos.
    catalogo = traerCatalogo()
    return render_template("paginaAbrirPreventa.html", catalogo=catalogo)


# F4 - Obtener una entrada (dueno: Angel)
@app.route("/obtener-entrada", methods=["GET", "POST"])       # direccion: http://localhost:5000/obtener-entrada
def paginaObtenerEntrada():
    """
    QUE HACE (F4):
        Muestra el formulario donde el cliente escribe su nombre y escoge
        una preventa abierta; al enviarlo, le entrega una entrada.
    ENTRADAS:
        GET:  opcionalmente "cliente" en la direccion (para dejar el nombre escrito).
        POST: los campos del formulario "cliente" y "evento".
    SALIDAS:
        GET:  la pagina paginaObtenerEntrada.html con la lista "preventas"
              (id, nombre y categoria) y el nombre del "cliente".
        POST: vuelve a /obtener-entrada con un mensaje de exito (con el
              codigo de la entrada) o de error.
    RESTRICCIONES:
        - Las validaciones (preventa vencida, cliente que ya tiene entrada,
          sin entradas disponibles) las hace obtenerEntradaF4.py.
        - Descuenta una entrada en Redis y guarda la entrada en MongoDB.
    """
    # Si la persona envio el formulario...
    if request.method == "POST":
        cliente = request.form.get("cliente", "")
        try:
            # Intentamos entregar la entrada (descuenta en Redis y guarda en Mongo).
            datos = obtenerEntrada(cliente, request.form.get("evento"))
            # Mensaje verde con el codigo y las entradas que le quedan a la preventa.
            flash(
                f"Entrada obtenida: {datos['cliente']} recibio el codigo {datos['codigo']} "
                f"para {datos['nombre']} ({datos['categoria']}). "
                f"A la preventa le quedan {datos['disponibles']} entradas disponibles.",
                "exito",
            )
        except ValueError as error:
            # Preventa vencida, cliente repetido, sin entradas, etc.: mensaje en rojo.
            flash(str(error), "error")

        # Volvemos con GET (igual que en F1 y F2), dejando el nombre escrito.
        return redirect(url_for("paginaObtenerEntrada", cliente=cliente.strip()))

    # Si solo entro a la pagina (GET), traemos las preventas abiertas y la mostramos.
    # Usamos la lista de F3 porque trae ademas las entradas disponibles y el tiempo
    # restante, que se muestran en la tabla de la pagina. Sigue incluyendo id, nombre y categoria.
    preventas = traerPreventasVigentes()
    return render_template(
        "paginaObtenerEntrada.html",
        preventas=preventas,
        cliente=request.args.get("cliente", ""),
    )

# F5 - Consultar entradas por categoria (duena: Rachel)
@app.route("/consulta")              # direccion: http://localhost:5000/consulta
def paginaConsulta():
    """
    QUE HACE (F5):
        Muestra, por categoria, el total de entradas obtenidas y la
        cantidad de clientes distintos que las obtuvieron.
    ENTRADAS:
        Ninguna.
    SALIDAS:
        La pagina paginaConsulta.html con la lista "filas"; cada fila trae:
        categoria, totalEntradas y clientesDistintos.
    RESTRICCIONES:
        - Un cliente con varias entradas en la misma categoria cuenta una sola vez.
        - Los resultados se ven en la interfaz, nunca en JSON.
        - Si Mongo esta apagado, se muestra un mensaje de error en vez de romper la pagina.
    """
    try:
        # La logica (agregacion de MongoDB) esta en consultaEntradasF5.py.
        filas = contarPorCategoria()
    except Exception as error:
        flash(f"No se pudo consultar las entradas: {error}", "error")
        filas = []
    return render_template("paginaConsulta.html", filas=filas)


# ---------------------------------------------------------------------
# ENCENDER LA APLICACIoN
# Este bloque solo se ejecuta cuando corremos "python app.py".
# ---------------------------------------------------------------------
if __name__ == "__main__":
    # Antes de encender, revisamos en la terminal si Mongo y Redis responden.
    probarConexiones()

    # ¿Este es el proceso PRINCIPAL o un reinicio automatico del modo debug?
    # En modo debug, al guardar un archivo la app se reinicia sola y vuelve a
    # ejecutar este bloque. Flask marca esos reinicios poniendo la variable
    # WERKZEUG_RUN_MAIN en "true". Solo limpiamos en el proceso principal,
    # para NO borrar la base cada vez que se guarda un archivo.
    esProcesoPrincipal = os.environ.get("WERKZEUG_RUN_MAIN") != "true"

    # LIMPIEZA AL INICIAR: por si la vez anterior el programa no se cerro bien
    # (por ejemplo, si se cerro VS Code o la terminal con la X).
    if esProcesoPrincipal:
        limpiarBases()

    try:
        # Encendemos el servidor web. La app se queda corriendo aqui
        # hasta que se cierre con Ctrl+C en la terminal.
        # debug=True hace dos cosas utiles mientras programamos:
        #   - Si cambiamos el codigo y guardamos, la app se reinicia sola.
        #   - Si hay un error, lo muestra con detalle en el navegador.
        app.run(debug=True)
    finally:
        # LIMPIEZA AL CERRAR: "finally" se ejecuta SIEMPRE que app.run()
        # termina, por ejemplo al presionar Ctrl+C en la terminal de VS Code.
        # OJO: no se ejecuta si el programa se mata a la fuerza (cerrar la
        # terminal con la X o apagar la compu); para eso esta la limpieza al iniciar.
        if esProcesoPrincipal:
            print("\nCerrando el programa...")
            limpiarBases()
