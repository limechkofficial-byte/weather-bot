import requests
import telebot
import random

API_KEY = "9185ef26e72e2c45969edcc9776ab85f"
bot = telebot.TeleBot('8534425758:AAFDYmdH7lRS4qNSSb89ofT-1hzRsuyhZvE')

CITIES = ["Москва", "Санкт-Петербург", "Лондон", "Нью-Йорк", "Вашингтон", "Париж", "Токио", "Берлин", "Рим"]

def main_keyboard():
    keyboard = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(telebot.types.KeyboardButton("Популярные города"))
    return keyboard

def cities_keyboard():
    keyboard = telebot.types.ReplyKeyboardMarkup(row_width=2)
    buttons = []
    for city in CITIES:
        buttons.append(telebot.types.KeyboardButton(city))
    keyboard.add(*buttons)
    return keyboard

def show_weather_text(city):
    url = f"https://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric",
        "lang": "ru"
    }
    strips = ""
    try:
        response = requests.get(url, params=params)
        data = response.json()
        if data["cod"] == 200:
            temp = data["main"]["temp"]
            feels_like = data["main"]["feels_like"]
            description = data["weather"][0]["description"]
            humidity = data["main"]["humidity"]
            wind = data["wind"]["speed"]

            strips += f"\nВ {city}:\n"
            strips += f"{description.capitalize()}, {temp}°C\n"
            strips += f"Ощущается как {feels_like}°C\n"
            strips += f"Влажность: {humidity}% | Ветер: {wind} м/с\n"
            strips += "\nСоветы:\n"
            if feels_like < -10:
                strips += "→ Одевайся максимально тепло (пуховик, шапка, шарф)\n"
            elif feels_like < 0:
                strips += " Тёплая куртка, шапка, шарф\n"
            elif feels_like < 10:
                strips += " Демисизонная куртка или худи\n"
            elif feels_like < 18:
                strips += " Лёгкая куртка\n"
            else:
                strips += " Можно в футболке\n"
            if "дождь" in description or "снег" in description or "ливень" in description or "гроза" in description:
                strips += " Обязательно бери зонт!\n"
            else:
                strips += " Зонт не нужен\n"
            if feels_like < -15 or feels_like > 35 or "гроза" in description or wind > 15:
                strips += " Лучше сегодня не гулять долго\n"
            else:
                strips += " Можно нормально погулять\n"
            strips += "=" * 40
            return strips
        else:
            return ("Ошибка: " + data.get("message", "Неизвестная ошибка"))
    except Exception as e:
        return (f"Не удалось получить данные. Проверь ключ или интернет. Ошибка: {e}")


def show_forecast_text(city):
    url = "https://api.openweathermap.org/data/2.5/forecast"
    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric",
        "lang": "ru",
        "cnt": 40
    }
    try:
        response = requests.get(url, params=params)
        data = response.json()
        if data["cod"] == "200":
            result = f"\nПрогноз на 5 дней для {city}:\n" + "=" * 40 + "\n"
            seen_dates = []
            for item in data["list"]:
                date = item["dt_txt"].split(" ")[0]
                time = item["dt_txt"].split(" ")[1]
                if date not in seen_dates and time == "12:00:00":
                    seen_dates.append(date)
                    temp = item["main"]["temp"]
                    description = item["weather"][0]["description"]
                    result += f"{date}: {description.capitalize()}, {temp}°C\n"
            return result
        else:
            return "Ошибка: " + data.get("message", "Неизвестная ошибка")
    except Exception as e:
        return f"Не удалось получить прогноз. Ошибка: {e}"


@bot.message_handler(commands=['start'])
def send_welcome(message):
    welcome_text = (
        "Привет, я погодный советчик\n\n"
        "Напиши название любого города, а я расскажу о погоде и дам советы"
    )
    bot.reply_to(message, welcome_text, reply_markup=main_keyboard())


@bot.message_handler(commands=['help'])
def help_command(message):
    help_text = ("*Справка*\n\n"
                 " *Как пользоваться ботом:*\n"
                 "• Нажми на кнопку с названием города - текущая погода\n"
                 "• Напиши название города - текущая погода\n"
                 "• Напиши 'прогноз Москва' - прогноз на 5 дней\n"
                 "• Напиши '5 дней Москва' - прогноз на 5 дней\n\n"
                 "*Доступные города на кнопках:*\n"
                 "Москва, Санкт-Петербург, Лондон, Нью-Йорк, Париж, Токио, Берлин, Рим\n\n"
                 "*Команды:*\n"
                 "/start - начать заново\n"
                 "/help - показать эту справку\n\n"
                 "*Выход:*\n"
                 "Напиши 'выход' - бот попрощается")
    bot.reply_to(message, help_text, parse_mode='Markdown')


@bot.message_handler(func=lambda message: message.text == "🎲 Случайный город")
def handle_random(message):
    city = random.choice(CITIES)
    bot.send_chat_action(message.chat.id, 'typing')
    weather = show_weather_text(city)
    bot.reply_to(message, f"🎲 *Случайный город: {city}*\n\n{weather}", parse_mode='Markdown')


@bot.message_handler(func=lambda message: message.text in CITIES)
def handle_city_button(message):
    city = message.text
    bot.send_chat_action(message.chat.id, 'typing')
    weather = show_weather_text(city)
    bot.send_message(message.chat.id, weather, parse_mode='Markdown', reply_markup=cities_keyboard())


@bot.message_handler(func=lambda message: message.text.lower() == "выход")
def handle_exit(message):
    bot.reply_to(message, "До свидания")


@bot.message_handler(
    func=lambda message: message.text.lower().startswith("прогноз") or message.text.lower().startswith("5 дней"))
def handle_forecast(message):
    text = message.text.lower()
    if text.startswith("прогноз"):
        city = text.replace("прогноз", "").strip()
    else:
        city = text.replace("5 дней", "").strip()
    if not city:
        bot.reply_to(message, "❓ Укажи город. Пример: прогноз Москва")
        return
    bot.send_chat_action(message.chat.id, 'typing')
    forecast = show_forecast_text(city)  
    bot.send_message(message.chat.id, forecast, reply_markup=cities_keyboard())


# catch-all — должен быть последним
@bot.message_handler(func=lambda message: True)
def handle_manual_city(message):
    city = message.text.strip()
    if not city:
        bot.reply_to(message, "❓ Напиши город для прогноза. Пример: прогноз Москва")
        return
    bot.send_chat_action(message.chat.id, 'typing')
    weather = show_weather_text(city)
    bot.send_message(message.chat.id, weather, parse_mode='Markdown', reply_markup=cities_keyboard())


bot.polling()