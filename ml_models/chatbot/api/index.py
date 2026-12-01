import os
import telebot
from flask import Flask, request

# El token se lee de las variables de entorno de Vercel
TOKEN = os.environ["TOKEN"]
bot = telebot.TeleBot(TOKEN, threaded=False)
app = Flask(__name__)

DATOS_DEPORTES = {
    "futbol": "El Mundial de Fútbol es el evento deportivo más visto del planeta: la final de 2022 la vieron cerca de 1.500 millones de personas.",
    "baloncesto": "El baloncesto fue inventado en 1891 por James Naismith, quien usó cestas de duraznos como aros.",
    "tenis": "El sistema de puntuación del tenis (15, 30, 40) tiene origen medieval, y la palabra 'love' para el cero podría venir del francés 'l'oeuf' (el huevo).",
    "ciclismo": "El Tour de Francia se disputa desde 1903 y recorre más de 3.000 km en unas tres semanas.",
    "beisbol": "Una pelota de béisbol profesional tiene exactamente 108 costuras rojas.",
    "natacion": "Michael Phelps ganó 23 medallas de oro olímpicas, el mayor número de la historia.",
    "atletismo": "Usain Bolt tiene el récord de los 100 metros planos: 9.58 segundos, marcado en 2009.",
    "voleibol": "El voleibol se inventó en 1895 como una alternativa más suave que el baloncesto.",
    "golf": "Una pelota de golf tiene entre 300 y 500 hoyuelos que le ayudan a volar más lejos.",
    "boxeo": "Los guantes de boxeo se hicieron obligatorios a finales del siglo XIX con las reglas del Marqués de Queensberry.",
}

ALIAS = {
    "futbol": "futbol", "fútbol": "futbol", "soccer": "futbol", "balompie": "futbol",
    "baloncesto": "baloncesto", "basquet": "baloncesto", "basket": "baloncesto",
    "basketball": "baloncesto", "basquetbol": "baloncesto",
    "tenis": "tenis",
    "ciclismo": "ciclismo", "bicicleta": "ciclismo",
    "beisbol": "beisbol", "béisbol": "beisbol", "baseball": "beisbol",
    "natacion": "natacion", "natación": "natacion",
    "atletismo": "atletismo", "correr": "atletismo",
    "voleibol": "voleibol", "voley": "voleibol", "volleyball": "voleibol",
    "golf": "golf",
    "boxeo": "boxeo", "box": "boxeo",
}


@bot.message_handler(commands=["start", "help"])
def enviar_bienvenida(message):
    nombre = message.from_user.first_name
    bot.reply_to(
        message,
        f"¡Hola, {nombre}! 👋 Soy un bot deportivo.\n\n"
        "¿Cuál es tu deporte favorito? ⚽🏀🎾\n"
        "Escríbelo y te contaré un dato curioso."
    )


@bot.message_handler(func=lambda message: True)
def responder_deporte(message):
    texto = message.text.strip().lower()
    clave = ALIAS.get(texto)

    if clave:
        bot.reply_to(message, f"¡Buena elección! 🏆 Dato curioso:\n\n{DATOS_DEPORTES[clave]}")
    else:
        disponibles = ", ".join(sorted(DATOS_DEPORTES.keys()))
        bot.reply_to(
            message,
            "Mmm, todavía no conozco datos de ese deporte 🤔\n\n"
            f"Prueba con alguno de estos: {disponibles}"
        )


@app.route("/api/webhook", methods=["POST"])
def webhook():
    update = telebot.types.Update.de_json(request.get_data().decode("utf-8"))
    bot.process_new_updates([update])
    return "ok", 200


@app.route("/")
def home():
    return "Bot activo ✅"