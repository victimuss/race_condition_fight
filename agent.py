import asyncio
import aiohttp
import time

API_RESET_URL = "http://127.0.0.1:8000/admin/reset"
API_BUY_URL = "http://127.0.0.1:8000/buy"
TOTAL_BUYERS = 100

async def buy_iphone(session, buyer_id):
    """Один покупатель пытается купить телефон"""
    try:
        async with session.post(API_BUY_URL) as response:
            result = await response.json()
            return buyer_id, result
    except Exception as e:
        return buyer_id, {"status": "❌ ОШИБКА", "message": str(e)}

async def main():
    print("🔄 Подготовка к Черной Пятнице...")
    
    # 1. Завозим 5 айфонов на склад (обычный синхронный запрос для подготовки)
    async with aiohttp.ClientSession() as session:
        async with session.post(API_RESET_URL) as resp:
            print(await resp.json())
        
        print(f"\n🏃‍♂️ Открываем двери! {TOTAL_BUYERS} человек ломятся в магазин одновременно!\n")
        time.sleep(1) # Театральная пауза
        
        # 2. Формируем толпу (создаем список из 100 задач)
        tasks = []
        for i in range(1, TOTAL_BUYERS + 1):
            tasks.append(buy_iphone(session, i))
            
        # 3. ВЫСТРЕЛ ИЗ СТАРТОВОГО ПИСТОЛЕТА!
        # asyncio.gather запускает все 100 запросов практически в одну миллисекунду
        results = await asyncio.gather(*tasks)
        
        # 4. Подводим итоги битвы
        success_count = 0
        fail_count = 0
        
        print("-" * 40)
        for buyer_id, res in results:
            if res.get("status") == "✅ УСПЕХ":
                print(f"😎 Покупатель #{buyer_id} вырвал iPhone! ({res['message']})")
                success_count += 1
            else:
                fail_count += 1
                
        print("-" * 40)
        print("📊 ИТОГИ ЧЕРНОЙ ПЯТНИЦЫ:")
        print(f"Счастливых обладателей: {success_count} (Ожидалось ровно 5)")
        print(f"Ушли ни с чем: {fail_count} (Ожидалось {TOTAL_BUYERS - 5})")
        
        if success_count == 5:
            print("\n🏆 ИДЕАЛЬНО! Race Condition побежден. Магазин спасен!")
        else:
            print("\n🚨 КАТАСТРОФА! Произошел Race Condition.")

# Запускаем асинхронный код
if __name__ == "__main__":
    asyncio.run(main())