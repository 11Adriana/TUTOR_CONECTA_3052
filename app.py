from flask import Flask, render_template, request, redirect, url_for, session, flash
from functools import wraps
from datetime import date, datetime
import json
import os
import shutil

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static")
)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "tutorconecta_clave_segura_2026")

DB_FILE = os.path.join(BASE_DIR, "base_datos_tutorconecta.json")

usuarios_iniciales = {
    "jessi@correo.com": {"password": "123", "nombre": "Jessi", "tipo": "Administrativo", "materia": None, "hijos": [], "grupo": "Admin"},
    "ana@correo.com": {"password": "123", "nombre": "Ana", "tipo": "Administrativo", "materia": None, "hijos": [], "grupo": "Admin"},
    "zenaido@correo.com": {"password": "123", "nombre": "Zenaido", "tipo": "Administrativo", "materia": None, "hijos": [], "grupo": "Admin"},

    "josem@correo.com": {"password": "123", "nombre": "Prof. Jose M", "tipo": "Docente", "materia": "Geografia (GEO)", "hijos": [], "grupo": "305"},
    "fab@correo.com": {"password": "123", "nombre": "Prof. Fab", "tipo": "Docente", "materia": "Historia (HIS)", "hijos": [], "grupo": "305"},
    "rox@correo.com": {"password": "123", "nombre": "Profa. Rox", "tipo": "Docente", "materia": "Espanol (ESP)", "hijos": [], "grupo": "305"},
    "kas@correo.com": {"password": "123", "nombre": "Profa. Kas", "tipo": "Docente", "materia": "Ciencias (CIE)", "hijos": [], "grupo": "305"},
    "celene@correo.com": {"password": "123", "nombre": "Profa. Celene", "tipo": "Docente", "materia": "Matematicas (MAT)", "hijos": [], "grupo": "305"},
    "anayeli@correo.com": {"password": "123", "nombre": "Profa. Anayeli", "tipo": "Docente", "materia": "Artes (ART)", "hijos": [], "grupo": "305"},
    "ninive@correo.com": {"password": "123", "nombre": "Profa. Ninive", "tipo": "Docente", "materia": "Ingles (ING)", "hijos": [], "grupo": "305"},
    "justino@correo.com": {"password": "123", "nombre": "Prof. Justino", "tipo": "Docente", "materia": "Computacion (Comp)", "hijos": [], "grupo": "305"},
    "gilberto@correo.com": {"password": "123", "nombre": "Prof. Gilberto", "tipo": "Docente", "materia": "PEC", "hijos": [], "grupo": "305"},
    "josue@correo.com": {"password": "123", "nombre": "Prof. Josue", "tipo": "Docente", "materia": "Formacion Civica y Etica (FCE)", "hijos": [], "grupo": "305"},

    "maria@correo.com": {"password": "123", "nombre": "Maria Perez", "tipo": "Alumno", "materia": None, "hijos": ["Maria Perez"], "grupo": "305"},
    "paola@correo.com": {"password": "123", "nombre": "Paola Salgado", "tipo": "Alumno", "materia": None, "hijos": ["Paola Salgado"], "grupo": "302"}
}

materias_oficiales = [
    "Espanol (ESP)", "Matematicas (MAT)", "Ciencias (CIE)", "Historia (HIS)",
    "Ingles (ING)", "Geografia (GEO)", "Artes (ART)", "Computacion (Comp)",
    "PEC", "Formacion Civica y Etica (FCE)", "Educacion Fisica (EFI)"
]

grupos_disponibles = ["301", "302", "303", "304", "305"]

calificaciones_iniciales = {
    "Maria Perez": [{"materia": mat, "p1": 9.0, "p2": 8.5, "p3": 9.0, "promedio": 8.8, "observacion": "Buen desempeno."} for mat in materias_oficiales],
    "Paola Salgado": [{"materia": mat, "p1": 8.0, "p2": 8.0, "p3": 8.5, "promedio": 8.2, "observacion": "Regular."} for mat in materias_oficiales]
}


def crear_boleta_vacia():
    return [
        {"materia": mat, "p1": None, "p2": None, "p3": None, "promedio": 0.0, "observacion": ""}
        for mat in materias_oficiales
    ]


def siguiente_id(lista):
    return max((item.get("id", 0) for item in lista), default=0) + 1


def asegurar_ids(lista):
    usados = {item.get("id") for item in lista if isinstance(item.get("id"), int)}
    next_id = max(usados, default=0) + 1
    for item in lista:
        if not isinstance(item.get("id"), int):
            item["id"] = next_id
            next_id += 1


def cargar_datos():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                u = data.get("usuarios", usuarios_iniciales)
                c = data.get("calificaciones", calificaciones_iniciales)
                a = data.get("asistencias", [])
                m = data.get("mensajes", {})
                fort = data.get("fortalezas", {})
                av = data.get("avisos", [])
                t = data.get("tareas", [])
                cal = data.get("calendario", [])
                rep = data.get("reportes", [])
                for col in (a, av, t, cal, rep):
                    asegurar_ids(col)
                return u, c, a, m, fort, av, t, cal, rep
        except Exception as e:
            print(f"[AVISO] Error leyendo {DB_FILE}: {e}")
            shutil.copy(DB_FILE, f"{DB_FILE}.bak")
    return (
        dict(usuarios_iniciales),
        dict(calificaciones_iniciales),
        [], {}, {}, [], [], [], []
    )


def guardar_datos():
    data = {
        "usuarios": usuarios_db,
        "calificaciones": calificaciones_db,
        "asistencias": asistencias_db,
        "mensajes": mensajes_motivacion,
        "fortalezas": fortalezas_guardadas,
        "avisos": avisos_db,
        "tareas": tareas_db,
        "calendario": calendario_db,
        "reportes": reportes_db
    }
    tmp_file = f"{DB_FILE}.tmp"
    with open(tmp_file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    os.replace(tmp_file, DB_FILE)


(
    usuarios_db,
    calificaciones_db,
    asistencias_db,
    mensajes_motivacion,
    fortalezas_guardadas,
    avisos_db,
    tareas_db,
    calendario_db,
    reportes_db
) = cargar_datos()


def obtener_usuario_sesion():
    correo = session.get("correo")
    if not correo or correo not in usuarios_db:
        return None, None
    return correo, usuarios_db[correo]


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        _, usr = obtener_usuario_sesion()
        if not usr:
            flash("Por favor inicia sesión para continuar.", "error")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


def roles_required(*roles_permitidos):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            _, usr = obtener_usuario_sesion()
            if not usr or usr["tipo"] not in roles_permitidos:
                flash("No tienes permisos para acceder a esa sección.", "error")
                return redirect(url_for("bienvenida"))
            return f(*args, **kwargs)
        return decorated
    return decorator


def obtener_grupo_alumno(nombre_alumno):
    if not nombre_alumno:
        return "Sin grupo"
    for _, datos in usuarios_db.items():
        if datos["tipo"] == "Alumno" and datos["nombre"].strip().lower() == nombre_alumno.strip().lower():
            return datos.get("grupo", "305")
    return "Sin grupo"


def obtener_alumnos_completos(grupo_filtro=None):
    alumnos_map = {}
    for _, datos in usuarios_db.items():
        if datos["tipo"] == "Alumno":
            nombre = datos["nombre"].strip()
            if nombre not in calificaciones_db:
                calificaciones_db[nombre] = crear_boleta_vacia()
            alumnos_map[nombre] = datos.get("grupo", "305")
    for nombre in calificaciones_db.keys():
        if nombre not in alumnos_map:
            alumnos_map[nombre] = obtener_grupo_alumno(nombre)

    return [
        {"nombre": nom, "grupo": grp}
        for nom, grp in sorted(alumnos_map.items(), key=lambda x: (x[1], x[0]))
        if not grupo_filtro or grupo_filtro == "Todos" or grp == grupo_filtro
    ]


def calcular_promedio(item):
    vals = []
    for k in ("p1", "p2", "p3"):
        v = item.get(k)
        if v is not None and v != "":
            vals.append(float(v))
    return round(sum(vals) / len(vals), 1) if vals else 0.0


def obtener_hijo_activo(usr):
    tipo = usr["tipo"]
    if tipo == "Alumno":
        return usr["nombre"], [usr["nombre"]]
    if tipo == "Padre de familia":
        hijos = usr.get("hijos", [])
        solicitado = request.args.get("hijo") or session.get("hijo_actual")
        if solicitado and solicitado in hijos:
            session["hijo_actual"] = solicitado
            return solicitado, hijos
        elegido = hijos[0] if hijos else ""
        session["hijo_actual"] = elegido
        return elegido, hijos
    alumnos = [a["nombre"] for a in obtener_alumnos_completos()]
    solicitado = request.args.get("alumno_sel") or request.args.get("hijo") or session.get("alumno_sel")
    if solicitado and solicitado in alumnos:
        session["alumno_sel"] = solicitado
        return solicitado, []
    primero = alumnos[0] if alumnos else ""
    session["alumno_sel"] = primero
    return primero, []


def filtrar_reportes_usuario(usr, hijo_actual):
    tipo = usr["tipo"]
    if tipo == "Alumno":
        return [r for r in reportes_db if r["alumno"] == usr["nombre"]]
    if tipo == "Padre de familia":
        hijos = usr.get("hijos", [])
        return [r for r in reportes_db if r["alumno"] in hijos and (not hijo_actual or r["alumno"] == hijo_actual)]
    return list(reportes_db)


def validar_fecha_escolar(fecha_str):
    hoy = date.today().isoformat()
    if not fecha_str:
        return "Debes seleccionar una fecha."
    if fecha_str < hoy:
        return "Ese día ya pasó. Registra una fecha actual o futura."
    try:
        dia_semana = datetime.strptime(fecha_str, "%Y-%m-%d").weekday()
    except ValueError:
        return "Formato de fecha inválido."
    if dia_semana >= 5:
        return "No se pueden registrar eventos en sábado o domingo (días no escolares)."
    return None


@app.context_processor
def inject_globals():
    correo, usr = obtener_usuario_sesion()
    if not usr:
        return {"fecha_hoy": date.today().isoformat(), "grupos_disponibles": grupos_disponibles}
    hijo_actual, hijos_disp = obtener_hijo_activo(usr)
    reportes_visibles = filtrar_reportes_usuario(usr, hijo_actual)
    return {
        "usuario": usr["nombre"],
        "correo_actual": correo,
        "tipo": usr["tipo"],
        "materia": usr.get("materia") or "",
        "hijo": hijo_actual,
        "hijos_disponibles": hijos_disp,
        "total_notif": len(avisos_db) + len(reportes_visibles),
        "fecha_hoy": date.today().isoformat(),
        "grupos_disponibles": grupos_disponibles
    }


@app.route("/")
def login():
    if "correo" in session and session["correo"] in usuarios_db:
        return redirect(url_for("bienvenida"))
    return render_template("login.html")


@app.route("/autenticar", methods=["POST"])
def autenticar():
    correo = request.form.get("usuario", "").strip().lower()
    password = request.form.get("password", "")

    if correo in usuarios_db and usuarios_db[correo]["password"] == password:
        usr = usuarios_db[correo]
        session.clear()
        session["correo"] = correo
        if usr["tipo"] == "Padre de familia" and usr.get("hijos"):
            session["hijo_actual"] = usr["hijos"][0]

        if usr["tipo"] == "Docente":
            return redirect(url_for("calificaciones"))
        return redirect(url_for("bienvenida"))

    flash("Correo o contraseña incorrectos. Inténtalo de nuevo.", "error")
    return redirect(url_for("login"))


@app.route("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada correctamente.", "success")
    return redirect(url_for("login"))


@app.route("/registro", methods=["GET", "POST"])
def registro():
    _, usr = obtener_usuario_sesion()
    if usr and usr["tipo"] == "Administrativo":
        return redirect(url_for("usuarios"))
    flash("Solo el personal administrativo puede crear nuevas cuentas.", "error")
    if usr:
        return redirect(url_for("bienvenida"))
    return redirect(url_for("login"))


@app.route("/recuperar")
def recuperar():
    return render_template("recuperar.html")


@app.route("/bienvenida")
@login_required
def bienvenida():
    _, usr = obtener_usuario_sesion()
    hijo_actual, _ = obtener_hijo_activo(usr)
    if usr["tipo"] == "Alumno":
        grupo_actual = obtener_grupo_alumno(usr["nombre"])
    elif usr["tipo"] == "Padre de familia":
        grupo_actual = obtener_grupo_alumno(hijo_actual)
    else:
        grupo_actual = usr.get("grupo", "Admin")
    return render_template("bienvenida.html", grupo=grupo_actual)


@app.route("/socioemocional", methods=["GET", "POST"])
@login_required
@roles_required("Padre de familia")
def socioemocional():
    _, usr = obtener_usuario_sesion()
    hijo_actual, _ = obtener_hijo_activo(usr)

    if request.method == "POST":
        f1 = request.form.get("f1", "").strip()
        f2 = request.form.get("f2", "").strip()
        f3 = request.form.get("f3", "").strip()
        if f1 and f2 and f3 and hijo_actual:
            fortalezas_guardadas[hijo_actual] = [f1, f2, f3]
            guardar_datos()
            flash("Fortalezas socioemocionales y compromiso guardados.", "success")
        return redirect(url_for("calificaciones", hijo=hijo_actual))

    fortalezas = fortalezas_guardadas.get(hijo_actual, [])
    return render_template("socioemocional.html", fortalezas=fortalezas)


@app.route("/calificaciones", methods=["GET", "POST"])
@login_required
def calificaciones():
    _, usr = obtener_usuario_sesion()
    tipo = usr["tipo"]
    hijo_actual, _ = obtener_hijo_activo(usr)

    if request.method == "POST":
        if tipo in ("Docente", "Administrativo") and request.form.get("accion") == "guardar_todos":
            materia_obj = usr["materia"] if tipo == "Docente" else request.form.get("materia_obj")
            grupo_filtro = request.form.get("grupo_filtro", "Todos")
            total_filas = int(request.form.get("total_filas", 0))

            if not materia_obj:
                flash("No se especificó la materia a calificar.", "error")
                return redirect(url_for("calificaciones"))

            for i in range(total_filas):
                alu = request.form.get(f"alumno_{i}", "").strip()
                if not alu:
                    continue
                if alu not in calificaciones_db:
                    calificaciones_db[alu] = crear_boleta_vacia()

                target = next((m for m in calificaciones_db[alu] if m["materia"] == materia_obj), None)
                if not target:
                    target = {"materia": materia_obj, "p1": None, "p2": None, "p3": None, "promedio": 0.0, "observacion": ""}
                    calificaciones_db[alu].append(target)

                for p_key in ("p1", "p2", "p3"):
                    raw_val = request.form.get(f"{p_key}_{i}", "").strip()
                    if raw_val == "":
                        target[p_key] = None
                    else:
                        try:
                            nota = round(float(raw_val), 1)
                            if 0.0 <= nota <= 10.0:
                                target[p_key] = nota
                        except ValueError:
                            pass

                obs = request.form.get(f"obs_{i}", "").strip()
                target["observacion"] = obs
                target["promedio"] = calcular_promedio(target)

            guardar_datos()
            flash(f"Calificaciones de {materia_obj} actualizadas para todos los alumnos.", "success")
            return redirect(url_for("calificaciones", grupo=grupo_filtro, materia_sel=materia_obj))

        elif tipo == "Padre de familia":
            mensaje = request.form.get("mensaje_motivacion", "").strip()
            hijo_destino = request.form.get("hijo_destino", hijo_actual).strip()
            if hijo_destino in usr.get("hijos", []) and mensaje:
                mensajes_motivacion[hijo_destino] = mensaje
                guardar_datos()
                flash(f"Mensaje de motivación enviado a {hijo_destino}.", "success")
            return redirect(url_for("calificaciones", hijo=hijo_destino))

    grupo_filtro = request.args.get("grupo", "Todos")
    materia_sel = usr["materia"] if tipo == "Docente" else request.args.get("materia_sel", materias_oficiales[0])
    alumnos_info = obtener_alumnos_completos(grupo_filtro if tipo in ("Docente", "Administrativo") else None)

    filas_materia = []
    if tipo in ("Docente", "Administrativo"):
        for alu_info in alumnos_info:
            nom = alu_info["nombre"]
            boleta = calificaciones_db.get(nom, [])
            reg = next((m for m in boleta if m["materia"] == materia_sel), None)
            if not reg:
                reg = {"materia": materia_sel, "p1": None, "p2": None, "p3": None, "promedio": 0.0, "observacion": ""}
            filas_materia.append({
                "alumno": nom,
                "grupo": alu_info["grupo"],
                "p1": reg.get("p1"),
                "p2": reg.get("p2"),
                "p3": reg.get("p3"),
                "promedio": reg.get("promedio", 0.0),
                "observacion": reg.get("observacion", "")
            })

    lista_calificaciones = calificaciones_db.get(hijo_actual, [])
    msg_actual = mensajes_motivacion.get(hijo_actual, "")
    fortalezas = fortalezas_guardadas.get(hijo_actual, [])
    grupo_alumno = obtener_grupo_alumno(hijo_actual)

    return render_template(
        "calificaciones.html",
        grupo_alumno=grupo_alumno,
        grupo_filtro=grupo_filtro,
        materia_sel=materia_sel,
        materias_oficiales=materias_oficiales,
        filas_materia=filas_materia,
        calificaciones=lista_calificaciones,
        mensaje=msg_actual,
        fortalezas=fortalezas,
        alumnos_lista=[a["nombre"] for a in obtener_alumnos_completos()]
    )


@app.route("/asistencia", methods=["GET", "POST"])
@login_required
def asistencia():
    _, usr = obtener_usuario_sesion()
    tipo = usr["tipo"]
    hijo_actual, _ = obtener_hijo_activo(usr)

    if request.method == "POST" and tipo in ("Administrativo", "Docente"):
        accion = request.form.get("accion", "crear")
        if accion == "eliminar":
            asist_id = int(request.form.get("asist_id", 0))
            asistencias_db[:] = [a for a in asistencias_db if a.get("id") != asist_id]
            guardar_datos()
            flash("Registro de asistencia eliminado.", "success")
            return redirect(url_for("asistencia", hijo=hijo_actual))

        hijo_sel = request.form.get("alumno_sel", "").strip()
        fecha_sel = request.form.get("fecha_sel", "").strip()
        estado_sel = request.form.get("estado_sel", "").strip()

        if hijo_sel and fecha_sel and estado_sel:
            existente = next((a for a in asistencias_db if a["alumno"] == hijo_sel and a["fecha"] == fecha_sel), None)
            if existente:
                existente["estado"] = estado_sel
                flash(f"Asistencia de {hijo_sel} del {fecha_sel} actualizada a {estado_sel}.", "success")
            else:
                asistencias_db.append({
                    "id": siguiente_id(asistencias_db),
                    "alumno": hijo_sel,
                    "fecha": fecha_sel,
                    "estado": estado_sel
                })
                flash(f"Asistencia registrada para {hijo_sel}.", "success")
            guardar_datos()
            return redirect(url_for("asistencia", hijo=hijo_sel))

    historial = sorted(
        [a for a in asistencias_db if a["alumno"] == hijo_actual],
        key=lambda x: x["fecha"],
        reverse=True
    ) if hijo_actual else []

    return render_template(
        "asistencia.html",
        grupo_alumno=obtener_grupo_alumno(hijo_actual),
        asistencias=historial,
        alumnos_lista=[a["nombre"] for a in obtener_alumnos_completos()]
    )


@app.route("/avisos", methods=["GET", "POST"])
@login_required
def avisos():
    _, usr = obtener_usuario_sesion()
    if request.method == "POST" and usr["tipo"] == "Administrativo":
        accion = request.form.get("accion")
        if accion == "crear":
            titulo = request.form.get("titulo", "").strip()
            contenido = request.form.get("contenido", "").strip()
            fecha_evento = request.form.get("fecha_evento", "").strip()
            if fecha_evento:
                error_fecha = validar_fecha_escolar(fecha_evento)
                if error_fecha:
                    flash(error_fecha, "error")
                    return redirect(url_for("avisos"))
            if titulo and contenido:
                avisos_db.append({
                    "id": siguiente_id(avisos_db),
                    "titulo": titulo,
                    "contenido": contenido,
                    "emisor": usr["nombre"]
                })
                if fecha_evento:
                    calendario_db.append({
                        "id": siguiente_id(calendario_db),
                        "evento": titulo,
                        "fecha": fecha_evento,
                        "estado": "Pendiente"
                    })
                guardar_datos()
                flash("Aviso publicado correctamente.", "success")
        elif accion == "eliminar":
            aviso_id = int(request.form.get("aviso_id", 0))
            avisos_db[:] = [a for a in avisos_db if a.get("id") != aviso_id]
            guardar_datos()
            flash("Aviso eliminado.", "success")
        return redirect(url_for("avisos"))

    busqueda = request.args.get("q", "").strip().lower()
    avisos_filtrados = [
        a for a in reversed(avisos_db)
        if not busqueda or busqueda in a["titulo"].lower() or busqueda in a["contenido"].lower()
    ]
    return render_template("avisos.html", avisos=avisos_filtrados, busqueda=request.args.get("q", ""))


@app.route("/tareas", methods=["GET", "POST"])
@login_required
def tareas():
    _, usr = obtener_usuario_sesion()
    tipo = usr["tipo"]
    hijo_actual, _ = obtener_hijo_activo(usr)
    hoy = date.today().isoformat()

    if request.method == "POST" and tipo in ("Docente", "Administrativo"):
        accion = request.form.get("accion")
        if accion == "crear":
            titulo = request.form.get("titulo", "").strip()
            fecha_entrega = request.form.get("fecha_entrega", "").strip()
            destinatario = request.form.get("destinatario", "Grupo General")
            grupo_destino = request.form.get("grupo_destino", "Todos")
            estado = request.form.get("estado", "Por entregar")

            if not fecha_entrega or fecha_entrega < hoy:
                flash("No se pueden asignar tareas con fecha de entrega pasada (en destiempo).", "error")
                return redirect(url_for("tareas"))

            if titulo:
                tareas_db.append({
                    "id": siguiente_id(tareas_db),
                    "materia": usr["materia"] if usr["materia"] else "General",
                    "titulo": titulo,
                    "fecha_entrega": fecha_entrega,
                    "destinatario": destinatario,
                    "grupo_destino": grupo_destino if destinatario == "Grupo General" else obtener_grupo_alumno(destinatario),
                    "estado": estado
                })
                guardar_datos()
                flash("Tarea asignada correctamente.", "success")

        elif accion == "actualizar":
            tarea_id = int(request.form.get("tarea_id", 0))
            nuevo_estado = request.form.get("nuevo_estado")
            for t in tareas_db:
                if t.get("id") == tarea_id:
                    t["estado"] = nuevo_estado
                    break
            guardar_datos()
            flash("Estado de tarea actualizado.", "success")

        elif accion == "eliminar":
            tarea_id = int(request.form.get("tarea_id", 0))
            tareas_db[:] = [t for t in tareas_db if t.get("id") != tarea_id]
            guardar_datos()
            flash("Tarea eliminada.", "success")

        return redirect(url_for("tareas"))

    if tipo in ("Alumno", "Padre de familia"):
        grupo_alu = obtener_grupo_alumno(hijo_actual)
        tareas_filtradas = [
            t for t in tareas_db
            if t.get("destinatario") == hijo_actual or (
                t.get("destinatario") == "Grupo General" and
                t.get("grupo_destino", "Todos") in ("Todos", grupo_alu, "")
            )
        ]
    else:
        tareas_filtradas = list(reversed(tareas_db))

    return render_template(
        "tareas.html",
        tareas=tareas_filtradas,
        alumnos_lista=[a["nombre"] for a in obtener_alumnos_completos()]
    )


@app.route("/calendario", methods=["GET", "POST"])
@login_required
def calendario():
    _, usr = obtener_usuario_sesion()
    tipo = usr["tipo"]

    if request.method == "POST" and tipo in ("Administrativo", "Docente"):
        accion = request.form.get("accion")
        if accion == "crear":
            evento = request.form.get("evento", "").strip()
            fecha = request.form.get("fecha", "").strip()
            estado = request.form.get("estado", "Pendiente")

            error_fecha = validar_fecha_escolar(fecha)
            if error_fecha:
                flash(error_fecha, "error")
                return redirect(url_for("calendario"))

            if evento:
                calendario_db.append({
                    "id": siguiente_id(calendario_db),
                    "evento": evento,
                    "fecha": fecha,
                    "estado": estado
                })
                guardar_datos()
                flash("Evento agregado al calendario.", "success")
        elif accion == "eliminar":
            evento_id = int(request.form.get("evento_id", 0))
            calendario_db[:] = [e for e in calendario_db if e.get("id") != evento_id]
            guardar_datos()
            flash("Evento eliminado del calendario.", "success")
        return redirect(url_for("calendario"))

    eventos_ordenados = sorted(calendario_db, key=lambda x: x["fecha"])
    dias_con_eventos = [item["fecha"] for item in calendario_db]
    return render_template("calendario.html", calendario=eventos_ordenados, dias_con_eventos=dias_con_eventos)


@app.route("/reportes", methods=["GET", "POST"])
@login_required
def reportes():
    _, usr = obtener_usuario_sesion()
    tipo = usr["tipo"]
    hijo_actual, _ = obtener_hijo_activo(usr)

    if request.method == "POST":
        accion = request.form.get("accion", "crear")
        if accion == "crear" and tipo in ("Docente", "Administrativo"):
            alumno_sel = request.form.get("alumno_sel", "").strip()
            motivo = request.form.get("motivo", "").strip()
            fecha = request.form.get("fecha", "").strip()
            if alumno_sel and motivo and fecha:
                reportes_db.append({
                    "id": siguiente_id(reportes_db),
                    "alumno": alumno_sel,
                    "docente": usr["nombre"],
                    "materia": usr["materia"] if usr["materia"] else "General",
                    "motivo": motivo,
                    "compromiso": "Pendiente de compromiso del tutor.",
                    "fecha": fecha
                })
                guardar_datos()
                flash("Reporte de conducta registrado.", "success")

        elif accion == "compromiso" and tipo == "Padre de familia":
            reporte_id = int(request.form.get("reporte_id", 0))
            compromiso_tutor = request.form.get("compromiso", "").strip()
            hijos = usr.get("hijos", [])
            for rep in reportes_db:
                if rep.get("id") == reporte_id and rep["alumno"] in hijos:
                    if compromiso_tutor:
                        rep["compromiso"] = compromiso_tutor
                        guardar_datos()
                        flash("Tu compromiso ha sido guardado correctamente.", "success")
                    break

        return redirect(url_for("reportes", hijo=hijo_actual))

    lista_reportes = list(reversed(filtrar_reportes_usuario(usr, hijo_actual)))
    return render_template(
        "reportes.html",
        reportes=lista_reportes,
        alumnos_lista=[a["nombre"] for a in obtener_alumnos_completos()]
    )


@app.route("/usuarios", methods=["GET", "POST"])
@login_required
@roles_required("Administrativo")
def usuarios():
    correo_actual, _ = obtener_usuario_sesion()

    if request.method == "POST":
        accion = request.form.get("accion")

        if accion == "crear_usuario":
            n_nombre = request.form.get("nuevo_nombre", "").strip()
            n_correo = request.form.get("nuevo_correo", "").strip().lower()
            n_pass = request.form.get("nuevo_pass", "").strip()
            n_tipo = request.form.get("nuevo_tipo", "Alumno")
            n_grupo = request.form.get("nuevo_grupo", "305").strip()
            n_materia = request.form.get("nuevo_materia", "")

            if not n_nombre or not n_correo or len(n_pass) < 3:
                flash("Completa todos los campos (contraseña mínimo 3 caracteres).", "error")
                return redirect(url_for("usuarios"))

            if n_correo in usuarios_db:
                flash(f"Error: El correo '{n_correo}' ya está registrado. Usa uno diferente.", "error")
                return redirect(url_for("usuarios"))

            hijos_asociados = []
            grupo_final = "Admin"

            if n_tipo == "Padre de familia":
                cantidad = int(request.form.get("num_hijos", 1))
                for i in range(1, cantidad + 1):
                    h_nombre = request.form.get(f"hijo_{i}", "").strip()
                    h_grupo = request.form.get(f"grupo_hijo_{i}", "305").strip()
                    if h_nombre:
                        hijos_asociados.append(h_nombre)
                        if h_nombre not in calificaciones_db:
                            calificaciones_db[h_nombre] = crear_boleta_vacia()
                        h_correo = f"{h_nombre.lower().replace(' ', '')}@correo.com"
                        if h_correo not in usuarios_db:
                            usuarios_db[h_correo] = {
                                "password": "123",
                                "nombre": h_nombre,
                                "tipo": "Alumno",
                                "materia": None,
                                "hijos": [h_nombre],
                                "grupo": h_grupo
                            }
                if not hijos_asociados:
                    flash("Debes registrar al menos el nombre de un hijo(a) para el tutor.", "error")
                    return redirect(url_for("usuarios"))
                grupo_final = "Multi"

            elif n_tipo == "Alumno":
                hijos_asociados = [n_nombre]
                grupo_final = n_grupo
                if n_nombre not in calificaciones_db:
                    calificaciones_db[n_nombre] = crear_boleta_vacia()

            usuarios_db[n_correo] = {
                "password": n_pass,
                "nombre": n_nombre,
                "tipo": n_tipo,
                "materia": n_materia if n_tipo == "Docente" else None,
                "hijos": hijos_asociados,
                "grupo": grupo_final
            }
            guardar_datos()
            flash(f"Usuario '{n_nombre}' ({n_tipo}) creado correctamente.", "success")

        elif accion == "editar":
            correo_editar = request.form.get("correo_editar", "").strip().lower()
            nuevo_nombre = request.form.get("nuevo_nombre", "").strip()
            nuevo_tipo = request.form.get("nuevo_tipo", "").strip()
            nuevo_grupo = request.form.get("nuevo_grupo", "305").strip()
            nueva_materia = request.form.get("nueva_materia", "").strip()
            nueva_pass = request.form.get("nueva_pass", "").strip()

            if correo_editar in usuarios_db and nuevo_nombre:
                nombre_anterior = usuarios_db[correo_editar]["nombre"]
                usuarios_db[correo_editar]["nombre"] = nuevo_nombre
                usuarios_db[correo_editar]["tipo"] = nuevo_tipo
                usuarios_db[correo_editar]["grupo"] = nuevo_grupo
                usuarios_db[correo_editar]["materia"] = nueva_materia if nuevo_tipo == "Docente" else None
                if nueva_pass:
                    usuarios_db[correo_editar]["password"] = nueva_pass

                if nombre_anterior != nuevo_nombre:
                    if nombre_anterior in calificaciones_db:
                        calificaciones_db[nuevo_nombre] = calificaciones_db.pop(nombre_anterior)
                    if nombre_anterior in mensajes_motivacion:
                        mensajes_motivacion[nuevo_nombre] = mensajes_motivacion.pop(nombre_anterior)
                    if nombre_anterior in fortalezas_guardadas:
                        fortalezas_guardadas[nuevo_nombre] = fortalezas_guardadas.pop(nombre_anterior)
                    for a in asistencias_db:
                        if a["alumno"] == nombre_anterior:
                            a["alumno"] = nuevo_nombre
                    for r in reportes_db:
                        if r["alumno"] == nombre_anterior:
                            r["alumno"] = nuevo_nombre
                    for t in tareas_db:
                        if t.get("destinatario") == nombre_anterior:
                            t["destinatario"] = nuevo_nombre
                    for _, u_data in usuarios_db.items():
                        if nombre_anterior in u_data.get("hijos", []):
                            u_data["hijos"] = [nuevo_nombre if h == nombre_anterior else h for h in u_data["hijos"]]

                if nuevo_tipo == "Alumno" and nuevo_nombre not in calificaciones_db:
                    calificaciones_db[nuevo_nombre] = crear_boleta_vacia()

                guardar_datos()
                flash("Usuario actualizado correctamente.", "success")

        elif accion == "eliminar":
            correo_eliminar = request.form.get("correo_eliminar", "").strip().lower()
            if correo_eliminar == correo_actual:
                flash("No puedes eliminar tu propia cuenta mientras tienes sesión iniciada.", "error")
            elif correo_eliminar in usuarios_db:
                usuarios_db.pop(correo_eliminar)
                guardar_datos()
                flash("Usuario eliminado correctamente.", "success")

        return redirect(url_for("usuarios"))

    return render_template("usuarios.html", usuarios_db=usuarios_db, materias_oficiales=materias_oficiales)


@app.route("/notificaciones")
@login_required
def notificaciones():
    _, usr = obtener_usuario_sesion()
    hijo_actual, _ = obtener_hijo_activo(usr)
    reportes_visibles = filtrar_reportes_usuario(usr, hijo_actual)

    notifs = []
    for av in reversed(avisos_db):
        notifs.append({"tipo": "Aviso Escolar", "mensaje": f"{av['titulo']}: {av['contenido']}"})
    for rep in reversed(reportes_visibles):
        notifs.append({
            "tipo": "Incidencia / Reporte",
            "mensaje": f"Reporte de {rep['alumno']} en {rep.get('materia', 'General')} ({rep['fecha']}): {rep['motivo']}"
        })

    return render_template("notificaciones.html", notificaciones=notifs)


@app.route("/respaldo")
@login_required
@roles_required("Administrativo")
def respaldo():
    data = {
        "usuarios": usuarios_db,
        "calificaciones": calificaciones_db,
        "asistencias": asistencias_db,
        "mensajes": mensajes_motivacion,
        "fortalezas": fortalezas_guardadas,
        "reportes": reportes_db,
        "avisos": avisos_db,
        "tareas": tareas_db,
        "calendario": calendario_db
    }
    return json.dumps(data, ensure_ascii=False, indent=4), 200, {
        "Content-Type": "application/json; charset=utf-8",
        "Content-Disposition": "attachment; filename=respaldo_tutorconecta.json"
    }


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)