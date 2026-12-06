# Brayan Pedro Avendaño | Matrícula 2131120368 | Ingeniería en Software | Universidad Politécnica de Pachuca

from datetime import datetime
import os
import sqlite3
from zoneinfo import ZoneInfo
from flask import Flask, jsonify, render_template, request
import requests

app = Flask(__name__)
DB_NAME = "database.db"

# Lista fija de los 32 estados de México con su respectivo slug para la API
ESTADOS = [
    {"nombre": "Aguascalientes", "slug": "aguascalientes"},
    {"nombre": "Baja California", "slug": "baja-california"},
    {"nombre": "Baja California Sur", "slug": "baja-california-sur"},
    {"nombre": "Campeche", "slug": "campeche"},
    {"nombre": "Chiapas", "slug": "chiapas"},
    {"nombre": "Chihuahua", "slug": "chihuahua"},
    {"nombre": "Ciudad de México", "slug": "ciudad-de-mexico"},
    {"nombre": "Coahuila", "slug": "coahuila"},
    {"nombre": "Colima", "slug": "colima"},
    {"nombre": "Durango", "slug": "durango"},
    {"nombre": "Guanajuato", "slug": "guanajuato"},
    {"nombre": "Guerrero", "slug": "guerrero"},
    {"nombre": "Hidalgo", "slug": "hidalgo"},
    {"nombre": "Jalisco", "slug": "jalisco"},
    {"nombre": "Estado de México", "slug": "estado-de-mexico"},
    {"nombre": "Michoacán", "slug": "michoacan"},
    {"nombre": "Morelos", "slug": "morelos"},
    {"nombre": "Nayarit", "slug": "nayarit"},
    {"nombre": "Nuevo León", "slug": "nuevo-leon"},
    {"nombre": "Oaxaca", "slug": "oaxaca"},
    {"nombre": "Puebla", "slug": "puebla"},
    {"nombre": "Querétaro", "slug": "queretaro"},
    {"nombre": "Quintana Roo", "slug": "quintana-roo"},
    {"nombre": "San Luis Potosí", "slug": "san-luis-potosi"},
    {"nombre": "Sinaloa", "slug": "sinaloa"},
    {"nombre": "Sonora", "slug": "sonora"},
    {"nombre": "Tabasco", "slug": "tabasco"},
    {"nombre": "Tamaulipas", "slug": "tamaulipas"},
    {"nombre": "Tlaxcala", "slug": "tlaxcala"},
    {"nombre": "Veracruz", "slug": "veracruz"},
    {"nombre": "Yucatán", "slug": "yucatan"},
    {"nombre": "Zacatecas", "slug": "zacatecas"},
]


def init_db():
  """Inicializa la base de datos SQLite y la tabla de historial si no existen."""
  conn = sqlite3.connect(DB_NAME)
  cursor = conn.cursor()
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS historial (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            estado TEXT NOT NULL,
            municipio TEXT NOT NULL,
            localidad TEXT NOT NULL,
            codigo_postal TEXT NOT NULL,
            fecha_hora TEXT NOT NULL
        )
    """)
  conn.commit()
  conn.close()


init_db()


def obtener_historial():
  """Obtiene los últimos 20 registros del historial ordenados de más reciente a más antiguo."""
  conn = sqlite3.connect(DB_NAME)
  conn.row_factory = sqlite3.Row
  cursor = conn.cursor()
  cursor.execute(
      "SELECT * FROM historial ORDER BY id DESC LIMIT 20"
  )
  registros = [dict(row) for row in cursor.fetchall()]
  conn.close()
  return registros


@app.route("/")
def index():
  """Renderiza la página principal con los estados y el historial actual."""
  historial = obtener_historial()
  return render_template("index.html", estados=ESTADOS, historial=historial)


@app.route("/api/municipios/<slug>")
def proxy_municipios(slug):
  """Proxy Flask para obtener los municipios de un estado desde la API externa."""
  try:
    url = f"https://postali.app/api/v1/mx/estado/{slug}/municipios"
    response = requests.get(url, timeout=10)
    if response.status_code == 200:
      return jsonify(response.json())
    return (
        jsonify({"error": "No se pudieron obtener los municipios"}),
        response.status_code,
    )
  except Exception as e:
    return jsonify({"error": str(e)}), 500


@app.route("/api/localidades/<estado_slug>/<municipio_slug>")
def proxy_localidades(estado_slug, municipio_slug):
  """Proxy Flask para obtener las localidades/asentamientos de un municipio desde la API externa."""
  try:
    url = f"https://postali.app/api/v1/mx/municipio/{estado_slug}/{municipio_slug}"
    response = requests.get(url, timeout=10)
    if response.status_code == 200:
      return jsonify(response.json())
    return (
        jsonify({"error": "No se pudieron obtener las localidades"}),
        response.status_code,
    )
  except Exception as e:
    return jsonify({"error": str(e)}), 500


@app.route("/api/guardar", methods=["POST"])
def guardar_consulta():
  """Guarda una nueva consulta de selección en la base de datos SQLite."""
  try:
    data = request.json
    estado = data.get("estado")
    municipio = data.get("municipio")
    localidad = data.get("localidad")
    codigo_postal = data.get("codigo_postal")
    fecha_hora = datetime.now(ZoneInfo("America/Mexico_City")).strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    if not all([estado, municipio, localidad, codigo_postal]):
      return jsonify({"error": "Faltan datos obligatorios"}), 400

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        """
            INSERT INTO historial (estado, municipio, localidad, codigo_postal, fecha_hora)
            VALUES (?, ?, ?, ?, ?)
        """,
        (estado, municipio, localidad, codigo_postal, fecha_hora),
    )
    conn.commit()
    conn.close()

    # Retorna el historial actualizado y la fecha_hora generada
    historial_actualizado = obtener_historial()
    return jsonify({
        "success": True,
        "fecha_hora": fecha_hora,
        "historial": historial_actualizado,
    })
  except Exception as e:
    return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
  app.run(
      host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False
  )
