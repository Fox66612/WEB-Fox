from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import re

TOKEN = '8140538008:AAHhVUBe3YT1IuAAy33GYfNm7zChhw5xyYY'

# Укажите ID группы, куда отправлять этикетки
GROUP_CHAT_ID = '-3440337710' 

# Состояния пользователя
USER_STATE = {}

def extract_field(text, patterns):
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        if match:
            return match.group(1).strip()
    return "Не указано"

def extract_label_data(text):
    data = {}

    # Наименование
    data['name'] = extract_field(text, [
        r'Наименование[:\s]*([^\n]+)',
        r'(?:^|\n)([А-ЯЁ][^.\n]*крыло[^.\n]*бройлера[^.\n]*)',
        r'(?:^|\n)([А-ЯЁ][^.\n]*[^\n]{10,60})\nТУ',
    ])

    # ТУ
    data['tu'] = extract_field(text, [r'ТУ[:\s]*([^\n]+)'])

    # Состав
    data['desc'] = extract_field(text, [
        r'Состав[:\s]*([^\n]+)',
        r'Полуфабрикат из мяса.*?Состав:\s*([^\n]+)',
        r'Состав:\s*(.+?)(?:\nПищевая|Пищевая и энергетическая|Срок|Хранение|$)',
    ])

    # Пищевая ценность
    data['nutrition'] = extract_field(text, [
        r'Пищевая и энергетическая ценность.*?([^\n]+)',
        r'Пищевая ценность[:\s]*([^\n]+)',
        r'(белок.*?жир.*?ккал.*?кДж)',
    ])

    # Срок годности
    data['shelf_life'] = extract_field(text, [
        r'Срок годности[:\s]*([^\n]+)',
        r'не более \d+ суток',
        r'Срок годности.*?(?:при темпер\.|при температ\. хранения).*?не более \d+ суток',
    ])

    # Условия хранения
    data['storage_conditions'] = extract_field(text, [
        r'(хранения.*?до \d+ °С.*?не более \d+ суток)',
        r'(при температуре.*?от \d+ °С до \d+ °С.*?)',
        r'(при темпер\. хранения от \d+ °С до \d+ °С.*?не более \d+ суток)',
    ])

    # Температурный режим
    data['temperature'] = extract_field(text, [
        r'(Охлажденный продукт)',
        r'(температура.*?хранения.*?не более \d+ суток)',
    ])

    # ГМ
    data['gm'] = extract_field(text, [
        r'ГМ[:\s]*([^\n]+)',
        r'ГМ:\s*([^\n]+)',
        r'Лоток.*?\(ГФ\)',
    ])

    # ВН.ШК
    data['barcode'] = extract_field(text, [
        r'ВН\.ШК[:\s]*([^\n]+)',
        r'(?:ВН\.ШК:|ШК:)\s*([A-Z0-9]+)',
        r'[A-Z0-9]{4,10}',
    ])

    # Артикул склада
    data['warehouse_code'] = extract_field(text, [
        r'Артик склада[:\s]*([^\n]+)',
        r'АРТИК СКЛАДА[:\s]*([^\n]+)',
        r'[А-Я]{2}-\d+',
    ])

    # Заказ / розница
    data['order'] = extract_field(text, [
        r'Зак\s*№\d+.*',
        r'Розница.*',
    ])

    return data

def format_label(data):
    return (
        f"{data['name']}\n"
        f"{data['tu']}\n\n"
        f"{data['desc']}\n"
        f"Пищевая и энергетическая ценность в 100 г продукта (средние значения): {data['nutrition']}.\n"
        f"Срок годности {data['shelf_life']}. {data['storage_conditions']}. {data['temperature']}.\n\n"
        f"ГМ: {data['gm']}\n"
        f"ВН.ШК: {data['barcode']}   АРТИК СКЛАДА: {data['warehouse_code']}\n"
        f"{data['order']}"
    )

# Команда /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[KeyboardButton("📝 Создать этикетку")]]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True)
    await update.message.reply_text(
        "Привет! Нажми кнопку, чтобы начать создание этикетки.",
        reply_markup=reply_markup
    )

# Обработка нажатия кнопки
async def handle_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    print(f"Получено сообщение: {update.message.text}")
    user_id = update.effective_user.id
    USER_STATE[user_id] = 'waiting_for_text'
    await update.message.reply_text(
        "Отправь мне текст с информацией о товаре (например, копипасту этикетки):"
    )

# Обработка текста после нажатия кнопки
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_text = update.message.text

    # Проверяем, ждём ли мы текст от этого пользователя
    if USER_STATE.get(user_id) == 'waiting_for_text':
        try:
            data = extract_label_data(user_text)
            formatted_label = format_label(data)

            # Отправляем в группу
            await context.bot.send_message(chat_id=GROUP_CHAT_ID, text="✅ Новая этикетка:\n\n" + formatted_label)

            # Отвечаем пользователю
            await update.message.reply_text("✅ Этикетка отправлена в группу.")

        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка при обработке: {e}")
        finally:
            # Сбрасываем состояние
            USER_STATE.pop(user_id, None)
    else:
        # Игнорируем, если пользователь не нажимал кнопку
        pass

def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    # Обрабатываем нажатие кнопки
    app.add_handler(MessageHandler(filters.Text(["📝 Создать этикетку"]), handle_button))

    print("Бот запущен...")
    app.run_polling()

if __name__ == '__main__':
    main()