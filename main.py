from fastapi import FastAPI
import redis
from dotenv import load_dotenv
import os
load_dotenv()

app = FastAPI(title="Black Friday Sale")

# ⚠️ Твой URL от Upstash
REDIS_URL = os.getenv("REDIS_URL")
db = None 

@app.on_event("startup")
def startup_event():
    global db
    db = redis.from_url(REDIS_URL, decode_responses=True)
    db.ping()
    print("✅ Магазин подключен к Redis!")

# Ручка для админа: завозим товар на склад
@app.post("/admin/reset")
def reset_stock():
    # Ставим ровно 5 айфонов
    db.set("iphone_stock", 5)
    return {"message": "📦 На склад завезли 5 iPhone!"}

# Ручка для покупателей: битва за товар
@app.post("/buy")
def buy_item():
    # REDIS: DECR (Decrement)
    # Эта команда атомарно уменьшает число на 1 и возвращает новый остаток.
    # Никаких Race Conditions. Никто не сможет вклиниться в этот процесс.
    current_stock = db.decr("iphone_stock")
    
    if current_stock >= 0:
        return {
            "status": "✅ УСПЕХ", 
            "message": f"Вы успели купить! На складе осталось: {current_stock}"
        }
    else:
        # Если число ушло в минус, значит товар кончился
        return {
            "status": "❌ ПРОВАЛ", 
            "message": "Sold Out! Вы не успели."
        }