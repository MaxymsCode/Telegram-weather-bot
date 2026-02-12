from telebot import TeleBot, types
from PIL import Image, ImageFont, ImageDraw
import requests
#from datetime import datetime

bot = TeleBot('TELEGRAM_API_HERE')
API = "openweathermap.org_API_HERE"

src_dir = './icons/'

weather_states = {
    'clear':'Ясно',
    'clouds':'Хмарно',
    'drizzle':'Дощ',
    'rain':'Дощ',
    'thunderstorm':'Гроза',
    'snow':'Сніг',
    'mist':'Туман',
    'fog':'Туман',
    'haze':'Туман',
    'smoke':'Смог',
    'fog':'Туман',
    }

def weather_today(message):
    city = message.text.strip().lower()
    req = requests.get(f'https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API}&units=metric')
    if req.status_code == 200:
        weather_data = req.json()
        temp = str(weather_data['main']['temp']) + ' °C'
        feels_like = str(weather_data['main']['feels_like']) + ' °C'
        if str(weather_data['weather'][0]['main']).strip().lower() in weather_states:
            state = weather_states[str(weather_data['weather'][0]['main']).strip().lower()]
        else:
            state = str(weather_data['weather'][0]['main'])

        icon = Image.open(src_dir + weather_data['weather'][0]['icon'] + '@2x.png')
        icon = icon.resize((200,200))
        canvas = Image.new('RGBA', (200, 200), 'white')
        canvas.paste(icon, (30,-30), icon)
        report = ImageDraw.Draw(canvas)
        report.text((0,30), state, (0,0,0), font=ImageFont.truetype('Comic Sans MS.ttf', 36))
        report.text((0,100), temp, (0,0,0), font=ImageFont.truetype('Comic Sans MS.ttf', 36))
        report.text((0,138), 'Відчувається як', (0,0,0), font=ImageFont.truetype('Comic Sans MS.ttf', 18))
        report.text((0,155), feels_like, (0,0,0), font=ImageFont.truetype('Comic Sans MS.ttf', 24))

        # для архівування викликаних звітів
        #filename = str(datetime.now()).replace(' ', '-').replace(':', '-')
        #canvas.save(f'./committed/{filename}.png', format='png')

        bot.reply_to(message, f"Погода сьогодні у місті {city.capitalize()}:")
        bot.send_photo(message.chat.id, canvas)
        return True
    else:
        bot.send_message(message.chat.id, text="Шо ти дурню пишеш? Нема такого міста.")
        return False

def forecast(message):
    city = message.text.strip().lower()
    req = requests.get(f'https://api.openweathermap.org/data/2.5/forecast?q={city}&appid={API}&units=metric')
    if req.status_code == 200:
        weather_data = req.json()
        weather_by_day = {}
        last_date = ''
        for i in weather_data['list']:
            if i["dt_txt"][5:10] != last_date:
                last_date = i["dt_txt"][5:10]
                weather_by_day[last_date] = {}
            weather_by_day[last_date][i["dt_txt"][11:13]] = [i['main']['temp'],
                                                             i['weather'][0]['main'],
                                                             i['weather'][0]['icon']]
        canvas = Image.new('RGBA', (1100, 800), 'white')
        y = 0
        for i in weather_by_day:
            x = 70
            report = ImageDraw.Draw(canvas)
            report.text((0,y+40), i.replace('-', '.'), (0,0,0), font=ImageFont.truetype('Comic Sans MS.ttf', 24))
            for j in weather_by_day[i]:
                icon = Image.open(src_dir + weather_by_day[i][j][2] + '@2x.png')
                icon = icon.resize((100,100))
                canvas.paste(icon, (x,y), icon)
                report.text((x+30,y), j+':00', (0,0,0), font=ImageFont.truetype('Comic Sans MS.ttf', 16))
                report.text((x+5,y+65), str(weather_by_day[i][j][0]) + ' °C', (0,0,0), font=ImageFont.truetype('Comic Sans MS.ttf', 16))
                if str(weather_by_day[i][j][1]).strip().lower() in weather_states:
                    state = weather_states[str(weather_by_day[i][j][1]).strip().lower()]
                else:
                    state = str(weather_by_day[i][j][1])
                report.text((x+20,y+80), state, (0,0,0), font=ImageFont.truetype('Comic Sans MS.ttf', 24))
                x += 130
            y += 130
        bot.send_photo(message.chat.id, canvas)
        return True
    else:
        bot.send_message(message.chat.id, text="Шо ти дурню пишеш? Нема такого міста.")
        return False

@bot.message_handler(commands=['start'])
def greet(message):
    inkb = types.InlineKeyboardMarkup()
    inkb.add(types.InlineKeyboardButton('Погода сьогодні', callback_data='current'))
    inkb.add(types.InlineKeyboardButton('Прогноз на п\'ять днів', callback_data='5dayforecast'))
    bot.send_message(message.chat.id, 
                     f'Здоров, {message.from_user.first_name.lower()}, я погоднік, я показую погоду',
                     reply_markup=inkb)

@bot.callback_query_handler(func=lambda callback: True)
def tell_weather(callback):
    if callback.data == 'current':
        bot.send_message(callback.message.chat.id, 'Добренько, щоб взнати погоду, введи назву міста, яке тебе цікавить.')
        bot.register_next_step_handler(callback.message, tell_current)
    if callback.data == '5dayforecast':
        bot.send_message(callback.message.chat.id, 'Добренько, щоб взнати прогноз, введи назву міста, яке тебе цікавить.')
        bot.register_next_step_handler(callback.message, get_forecast)

@bot.message_handler(content_types='text')
def react_to_text(message):
    inkb = types.InlineKeyboardMarkup()
    inkb.add(types.InlineKeyboardButton('Погода сьогодні', callback_data='current'))
    inkb.add(types.InlineKeyboardButton('Прогноз на п\'ять днів', callback_data='5dayforecast'))
    bot.reply_to(message, 'Не зрозумів, що ти від мене хочеш? Спершу обери дію, потім вказуй місто.', reply_markup=inkb)

@bot.message_handler(content_types=['audio', 'document', 'animation', 'photo', 'sticker', 'video', 'voice'])
def react_to_any(message):
    inkb = types.InlineKeyboardMarkup()
    inkb.add(types.InlineKeyboardButton('Погода сьогодні', callback_data='current'))
    inkb.add(types.InlineKeyboardButton('Прогноз на п\'ять днів', callback_data='5dayforecast'))
    bot.send_animation(message.chat.id, animation=types.InputFile('./cool.mp4'), reply_markup=inkb)

def tell_current(message):
    if weather_today(message):
        ans = 'Що далі?'
    else:
        ans = 'Давай заново.'
    inkb = types.InlineKeyboardMarkup()
    inkb.add(types.InlineKeyboardButton('Інше місто', callback_data='current'))
    inkb.add(types.InlineKeyboardButton('Прогноз на п\'ять днів', callback_data='5dayforecast'))
    bot.send_message(message.chat.id, 
                     ans,
                     reply_markup=inkb)
    
def get_forecast(message):
    if forecast(message):
        ans = 'Що далі?'
    else:
        ans = 'Давай заново.'
    inkb = types.InlineKeyboardMarkup()
    inkb.add(types.InlineKeyboardButton('Погода сьогодні', callback_data='current'))
    inkb.add(types.InlineKeyboardButton('Інше місто', callback_data='5dayforecast'))
    bot.send_message(message.chat.id, 
                     ans,
                     reply_markup=inkb)

if __name__ == "__main__":
    bot.infinity_polling()
