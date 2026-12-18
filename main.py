import json
import os
import random
import telebot

# Ваши данные (ОБЯЗАТЕЛЬНО ЗАМЕНИТЕ)
TOKEN = '9289711295:AAHczBiz-hXoxa9Zc5dwLYBPFddzTV6eQIM'
ADMIN_ID = 2122254147  # Ваш числовой Telegram ID

bot = telebot.TeleBot(TOKEN)
DATA_FILE = 'participants.json'


def load_participants():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return {int(k): v for k, v in json.load(f).items()}
    return {}


def save_participants(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


participants = load_participants()


@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(
        message.chat.id,
        '🎅 Привет! Это бот для игры в Тайного Санту.\n\n'
        'Напиши одним сообщением свои **Имя, Фамилию и пожелания к подарку** '
        '(или чего точно не дарить), чтобы зарегистрироваться!',
        parse_mode='Markdown',
    )


@bot.message_handler(commands=['draw'])
def draw_names(message):
    if message.from_user.id != ADMIN_ID:
        bot.send_message(
            message.chat.id, '⛔ Запустить жеребьевку может только организатор.'
        )
        return

    if len(participants) < 3:
        bot.send_message(
            message.chat.id,
            f'Мало участников (сейчас {len(participants)}). Нужно минимум 3!',
        )
        return

    user_ids = list(participants.keys())
    random.shuffle(user_ids)

    for i in range(len(user_ids)):
        santa_id = user_ids[i]
        target_id = user_ids[(i + 1) % len(user_ids)]
        target_info = participants[target_id]

        try:
            bot.send_message(
                santa_id,
                f'🎄 **Жеребьевка состоялась!**\n\nТы даришь подарок этому человеку:\n👉 {target_info}',
                parse_mode='Markdown',
            )
        except Exception as e:
            bot.send_message(
                ADMIN_ID, f'Ошибка отправки пользователю {santa_id}: {e}'
            )

    bot.send_message(
        ADMIN_ID, '✅ Все участники получили своих подопечных!'
    )


@bot.message_handler(commands=['list'])
def get_list(message):
    if message.from_user.id == ADMIN_ID:
        names = '\n'.join([f'- {info}' for info in participants.values()])
        bot.send_message(
            ADMIN_ID,
            f'Участников ({len(participants)}):\n{names or "Пока никого"}',
        )


@bot.message_handler(content_types=['text'])
def register(message):
    if message.text.startswith('/'):
        return

    user_id = message.from_user.id
    username = (
        f'@{message.from_user.username}' if message.from_user.username else ''
    )
    info = f'{message.text} ({username})'

    participants[user_id] = info
    save_participants(participants)

    bot.send_message(
        message.chat.id,
        f'✅ Ты в игре! Твоя анкета сохранена:\n*{info}*\n\n'
        'Если захочешь изменить текст — просто отправь новое сообщение. Жди команду от организатора!',
        parse_mode='Markdown',
    )


print('Бот запущен...')
bot.infinity_polling(timeout=20, long_polling_timeout=20)
