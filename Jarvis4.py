import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from datetime import datetime

# ============================================
# CREDENCIALES
# ============================================
TELEGRAM_BOT_TOKEN = "8363868269:AAFiX9d089UOFEtCoEh4kWR3qJ2DUUinlNo"
UNSPLASH_API_KEY = "l_7k1916kJaQhibnXtxfIx0MSMEevF76vrvuSPR74Xw"

# ============================================
# FUNCIONES PARA WIKIPEDIA Y UNSPLASH
# ============================================

def obtener_info_wikipedia(query):
    """Obtener información de Wikipedia"""
    try:
        response = requests.get(
            "https://en.wikipedia.org/w/api.php",
            params={
                "action": "query",
                "format": "json",
                "srsearch": query,
                "list": "search",
                "srlimit": 1
            },
            timeout=5
        )
        
        if response.json()["query"]["search"]:
            titulo = response.json()["query"]["search"][0]["title"]
            
            # Obtener página completa con imagen
            wiki_full = requests.get(
                "https://en.wikipedia.org/w/api.php",
                params={
                    "action": "query",
                    "format": "json",
                    "titles": titulo,
                    "prop": "extracts|pageimages",
                    "pithumbsize": 500,
                    "explaintext": True
                },
                timeout=5
            )
            
            page = list(wiki_full.json()["query"]["pages"].values())[0]
            biografia = page.get("extract", "Sin información")[:700]
            imagen = page.get("thumbnail", {}).get("source")
            
            return {
                "titulo": titulo,
                "biografia": biografia,
                "imagen": imagen,
                "url": f"https://en.wikipedia.org/wiki/{titulo.replace(' ', '_')}"
            }
    except Exception as e:
        print(f"Error Wikipedia: {e}")
    
    return None


def obtener_imagen_unsplash(query):
    """Obtener imagen de Unsplash"""
    try:
        response = requests.get(
            "https://api.unsplash.com/search/photos",
            params={
                "query": query,
                "client_id": UNSPLASH_API_KEY,
                "per_page": 1
            },
            timeout=5
        )
        
        if response.json()["results"]:
            return response.json()["results"][0]["urls"]["regular"]
    except Exception as e:
        print(f"Error Unsplash: {e}")
    
    return None


# ============================================
# COMANDOS DEL BOT
# ============================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Comando /start"""
    user = update.effective_user
    msg = f"""
¡Qué onda {user.first_name}! 👋

Soy Jarvis AI una ia creada por @MathyProo y estoy aqui para asistirte en diversos temas 🚀

Simplemente escribe cualquier tema y te enviaré:
✅ Información directa
✅ Imagen relacionada
✅ Enlace para leer más

¡Pruebame escribiendo algo! 💬
"""
    await update.message.reply_text(msg, parse_mode='Markdown')


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Manejar cualquier mensaje de texto"""
    query = update.message.text
    
    await update.message.chat.send_action("typing")
    
    # Buscar en Wikipedia
    info = obtener_info_wikipedia(query)
    
    if not info:
        await update.message.reply_text(f"❌ No encontré información sobre '{query}'\n\nIntenta con otro tema 🔍")
        return
    
    # Si no hay imagen en Wikipedia, buscar en Unsplash
    imagen = info["imagen"]
    if not imagen:
        imagen = obtener_imagen_unsplash(query)
    
    # Enviar con imagen
    if imagen:
        caption = f"""📚 <b>{info['titulo']}</b>

{info['biografia']}...

<a href='{info['url']}'>Leer más en Wikipedia</a>"""
        
        try:
            await update.message.reply_photo(
                photo=imagen,
                caption=caption,
                parse_mode="HTML"
            )
        except Exception as e:
            print(f"Error enviando imagen: {e}")
            # Si falla la imagen, enviar solo texto
            await update.message.reply_text(caption, parse_mode="HTML")
    else:
        caption = f"""📚 <b>{info['titulo']}</b>

{info['biografia']}...

<a href='{info['url']}'>Leer más en Wikipedia</a>"""
        await update.message.reply_text(caption, parse_mode="HTML")


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Manejar errores"""
    print(f"Error: {context.error}")


def main():
    """Iniciar bot"""
    print("🤖 Iniciando bot Jarvis AI...")
    print("✅ Wikipedia API configurada")
    print("✅ Unsplash API configurada")

    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    # Comando start
    app.add_handler(CommandHandler("start", start))

    # Cualquier mensaje de texto
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Manejo de errores
    app.add_error_handler(error_handler)

    print("✅ Bot listo! Búscalo en Telegram")
    app.run_polling()


if __name__ == "__main__":
    main()
