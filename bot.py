from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from dotenv import load_dotenv
import os
import random
from ml_model import analizar_texto

load_dotenv()
TOKEN = os.getenv("TELEGRAM_TOKEN")





# DATOS

verdades = {
    "normal": [
        "¿Cuál es tu comida favorita?🍕🍔🍟🌭",
        "¿Te gusta alguien?😏",
        "¿Cuál es tu mayor miedo?",
        "¿Qué te hace feliz?🤔"
    ],
    "extremo": [
        "¿A quién del grupo besarías sin pensarlo mucho?😈",
        "¿Has sido infiel?😡",
        "¿Qué secreto guardas?",
        "¿Qué es lo más ilegal que has hecho?"
    ]
}

retos = {
    "normal": [
        "Haz 5 sentadillas",
        "Di un chiste malo",
        "Haz una cara graciosa😯😜",
        "Habla como venezolano por 1 minuto"
    ],
    "extremo": [
        "Tómate un shot sin hacer cara",
        "Llama a alguien y dile 'te extraño'",
        "Baila 1 minuto🐛",
        "Envía un mensaje incómodo 😳"
    ]
}






# ESTADO

usuarios = {}
puntaje = {}





# INICIO

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id

    usuarios[user_id] = {
        "estado": "nombre"
    }

    await update.message.reply_text(
        "Bienvenido a Verdad o Reto.\n¿Cómo quieres que te llame?🫡"
    )






# LÓGICA PRINCIPAL

async def responder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = update.message.text.lower()
    user_id = update.message.from_user.id

    if user_id not in usuarios:
        return

    estado = usuarios[user_id]["estado"]

    # -------- NOMBRE --------
    if estado == "nombre":
        usuarios[user_id]["nombre"] = texto
        usuarios[user_id]["estado"] = "menu"

        await update.message.reply_text(
            f"{texto}, bienvenido.\n¿Verdad o reto?😶‍🌫️"
        )
        return

    # -------- MENU --------
    if estado == "menu":
        if texto not in ["verdad", "reto"]:
            await update.message.reply_text("Escribe 'verdad' o 'reto'😡")
            return

        usuarios[user_id]["tipo"] = texto
        usuarios[user_id]["estado"] = "categoria"

        await update.message.reply_text("¿Normal o extremo?")
        return

    # -------- CATEGORIA --------
    if estado == "categoria":
        if texto not in ["normal", "extremo"]:
            await update.message.reply_text("Escribe 'normal' o 'extremo'😡")
            return

        tipo = usuarios[user_id]["tipo"]
        categoria = texto

        usuarios[user_id]["categoria"] = categoria
        usuarios[user_id]["estado"] = "respuesta"

        if tipo == "verdad":
            contenido = random.choice(verdades[categoria])
            await update.message.reply_text(
                f"VERDAD:\n{contenido}\n\nResponde la pregunta:"
            )
        else:
            contenido = random.choice(retos[categoria])
            await update.message.reply_text(
                f"RETO:\n{contenido}\n\n¿Lo cumpliste? (si / no)"
            )

        return

    # -------- RESPUESTA --------
    if estado == "respuesta":

        tipo = usuarios[user_id]["tipo"]
        categoria = usuarios[user_id]["categoria"]

        puntos = 5 if categoria == "normal" else 15

        if user_id not in puntaje:
            puntaje[user_id] = 0

        resultado = analizar_texto(texto)
        emocion = resultado["emocion"].lower()




        
        #  VERDAD
        
        if tipo == "verdad":

            puntaje[user_id] += puntos

            if "joy" in emocion:
                comentario = "Se nota que disfrutaste contando eso..."
            elif "sad" in emocion:
                comentario = "Uy… eso sonó más profundo de lo esperado."
            elif "anger" in emocion:
                comentario = "Eso tiene un toque de rabia… interesante."
            elif "love" in emocion:
                comentario = "Mmm… eso sonó bastante coqueto."
            else:
                comentario = "Curiosa respuesta.😶"

            mensaje = f"""
Respuesta registrada.🥶

{comentario}

+{puntos} puntos
Total: {puntaje[user_id]}

Análisis:

Emoción: {resultado['emocion']}
Confianza: {resultado['emocion_score']}

Toxicidad: {resultado['toxicidad']}
Confianza: {resultado['toxicidad_score']}

¿Verdad o reto?😈
"""

            await update.message.reply_text(mensaje)

            usuarios[user_id]["estado"] = "menu"
            return

        


        #  RETO
        
        if tipo == "reto":

            if texto == "si":
                puntaje[user_id] += puntos
                mensaje_puntos = f"+{puntos} puntos\nTotal: {puntaje[user_id]}"

            elif texto == "no":
                puntaje[user_id] -= puntos

                if puntaje[user_id] <= 0:
                    puntaje[user_id] = 0
                    mensaje_puntos = "No cumpliste. Puntaje en 0.🤣🤣🤣"
                else:
                    mensaje_puntos = f"-{puntos} puntos\nTotal: {puntaje[user_id]}"

            else:
                await update.message.reply_text("Responde 'si' o 'no'😡")
                return

            mensaje = f"""
Resultado:🥶

{mensaje_puntos}

Análisis:

Emoción: {resultado['emocion']}
Confianza: {resultado['emocion_score']}

Toxicidad: {resultado['toxicidad']}
Confianza: {resultado['toxicidad_score']}

¿Verdad o reto?😈
"""

            await update.message.reply_text(mensaje)

            usuarios[user_id]["estado"] = "menu"
            return




# BOT

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, responder))

print("Bot corriendo...")
app.run_polling()