import discord
from discord.ext import commands
from flask import Flask, render_template_string, request
import threading
import os

# --- 1. AYARLAR VE GÜVENLİK ---
# Token'ı Render'ın "Environment Variables" kısmından çekeceğiz
TOKEN = os.getenv("DISCORD_TOKEN") 

# --- 2. DISCORD BOTU ---
intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"🚀 Bot Yayında: {bot.user}")

# --- 3. WEB PANELİ (HTML & CSS) ---
app = Flask(__name__)

TASARIM = """
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <title>Mork1903 Kontrol Paneli</title>
    <style>
        body { background: #1a1b1e; color: white; font-family: 'Segoe UI', sans-serif; text-align: center; padding-top: 50px; }
        .card { background: #25262b; padding: 40px; border-radius: 20px; display: inline-block; border: 1px solid #5865f2; box-shadow: 0 10px 30px rgba(0,0,0,0.5); }
        h1 { color: #5865f2; margin-bottom: 20px; }
        input { padding: 15px; width: 300px; border-radius: 8px; border: 1px solid #373a40; background: #1a1b1e; color: white; margin-bottom: 20px; outline: none; }
        .btn { background: #5865f2; color: white; border: none; padding: 15px 30px; border-radius: 8px; cursor: pointer; font-size: 18px; font-weight: bold; transition: 0.3s; }
        .btn:hover { background: #4752c4; transform: scale(1.05); }
        .footer { margin-top: 30px; color: #868e96; font-size: 12px; }
    </style>
</head>
<body>
    <div class="card">
        <h1>📢 Global Mesaj Paneli</h1>
        <p>Aşağıdaki mesaj sunucudaki <b>TÜM</b> kanallara gönderilir.</p>
        <hr style="border: 0.5px solid #373a40; margin: 20px 0;">
        
        <form action="/gonder" method="post">
            <input type="text" name="mesaj_metni" placeholder="Duyuru mesajınızı buraya yazın..." required> <br>
            <button type="submit" class="btn">🚀 Tüm Kanallara Gönder</button>
        </form>
        
        <div class="footer">Mork1903 Edits Özel Bot Sistemi v1.2</div>
    </div>
</body>
</html>
"""

@app.route('/')
def ana_sayfa():
    return render_template_string(TASARIM)

@app.route('/gonder', methods=['POST'])
def mesaj_gonder():
    mesaj = request.form.get('mesaj_metni')
    
    if mesaj:
        # Botun olduğu tüm sunucuları ve kanalları tarayıp mesaj atar
        count = 0
        for guild in bot.guilds:
            for channel in guild.text_channels:
                if channel.permissions_for(guild.me).send_messages:
                    bot.loop.create_task(channel.send(f"📢 **Yönetimden Duyuru:** {mesaj}"))
                    count += 1
        
        return f"<h1>✅ Başarılı!</h1><p>Mesaj {count} adet kanala gönderiliyor.</p><a href='/' style='color:#5865f2;'>Geri Dön</a>"
    return "Mesaj boş olamaz!"

# --- 4. AYNI ANDA ÇALIŞTIRMA ---
def web_run():
    # Render'ın portunu otomatik ayarlar, yoksa 8080 kullanır
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

if __name__ == "__main__":
    # Web'i ayrı bir kolda başlat
    threading.Thread(target=web_run, daemon=True).start()
    # Botu ana kolda başlat
    if TOKEN:
        bot.run(TOKEN)
    else:
        print("❌ HATA: DISCORD_TOKEN bulunamadı! Render Environment Variables kısmını kontrol et.")