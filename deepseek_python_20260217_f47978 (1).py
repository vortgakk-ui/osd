import telebot
from telebot import types
import random
import time
import json
import os
from threading import Timer
from datetime import datetime, timedelta

# Токен бота
TOKEN = '8019174987:AAFd_qG434htnd94mnCOZfd2ejD0hgTGUJk'
bot = telebot.TeleBot(TOKEN)

# Владелец и канал
OWNER_USERNAME = '@kyniks'
CHANNEL_USERNAME = '@werdoxz_wiinere'

# Файлы для хранения данных
DATA_FILE = 'bot_data.json'
USERNAME_CACHE_FILE = 'username_cache.json'
PROMO_FILE = 'promocodes.json'
MARKET_FILE = 'market_data.json'
BUSINESS_FILE = 'business_data.json'
CLAN_FILE = 'clan_data.json'
STARS_FILE = 'stars_data.json'

# Максимальная ставка
MAX_BET = 1000000
GAME_TIMEOUT = 300
ADMIN_PASSWORD = '18472843'

# Банковские параметры
BANK_INTEREST_RATE = 0.001
BANK_INTEREST_INTERVAL = 24 * 60 * 60

users = {}
username_cache = {}
game_timers = {}
crash_update_timers = {}
admin_users = set()
promocodes = {}
used_promocodes = {}

# ====================== СИСТЕМА ЗВЕЗД ======================
stars_data = {
    'users': {},  # {user_id: {'stars': 0, 'transactions': []}}
    'rates': {
        'star_to_credits': 1000,  # 1 звезда = 1000 кредитов
        'credits_to_star': 1000    # 1000 кредитов = 1 звезда
    }
}

# ====================== СИСТЕМА КЛАНОВ ======================
clans = {}  # {clan_name: {'owner': user_id, 'members': [], 'level': 1, 'exp': 0, 'balance': 0, 'wins': 0}}

CLAN_LEVELS = {
    1: {'exp_needed': 1000, 'max_members': 5, 'bonus': 1.05},
    2: {'exp_needed': 5000, 'max_members': 10, 'bonus': 1.10},
    3: {'exp_needed': 15000, 'max_members': 15, 'bonus': 1.15},
    4: {'exp_needed': 30000, 'max_members': 20, 'bonus': 1.20},
    5: {'exp_needed': 50000, 'max_members': 25, 'bonus': 1.30}
}

# ====================== СИСТЕМА БИЗНЕСОВ ======================
businesses = {}  # {user_id: {'businesses': [], 'last_collect': {}, 'levels': {}}}

BUSINESSES_DATA = {
    'lime': {
        'name': '🍋 Ларёк с лимонадом',
        'price': 5000,
        'income': 500,
        'cooldown': 3600,  # 1 час
        'max_level': 10,
        'upgrade_price': 3000,
        'image': '🏪'
    },
    'kiosk': {
        'name': '📰 Газетный киоск',
        'price': 15000,
        'income': 2000,
        'cooldown': 7200,  # 2 часа
        'max_level': 10,
        'upgrade_price': 8000,
        'image': '🏬'
    },
    'cafe': {
        'name': '☕ Кафе',
        'price': 50000,
        'income': 8000,
        'cooldown': 14400,  # 4 часа
        'max_level': 10,
        'upgrade_price': 25000,
        'image': '🏨'
    },
    'shop': {
        'name': '🛒 Магазин',
        'price': 150000,
        'income': 30000,
        'cooldown': 28800,  # 8 часов
        'max_level': 10,
        'upgrade_price': 75000,
        'image': '🏪'
    },
    'restaurant': {
        'name': '🍽️ Ресторан',
        'price': 500000,
        'income': 120000,
        'cooldown': 43200,  # 12 часов
        'max_level': 10,
        'upgrade_price': 250000,
        'image': '🍷'
    },
    'hotel': {
        'name': '🏨 Отель',
        'price': 1000000,
        'income': 300000,
        'cooldown': 86400,  # 24 часа
        'max_level': 10,
        'upgrade_price': 500000,
        'image': '🏰'
    }
}

# ====================== ДАННЫЕ МАРКЕТА ======================
BEAVERS_DATA = {
    'las': {
        'name': 'bober las',
        'price': 125000,
        'total': 100,
        'sold': 0,
        'rarity': 'Обычный',
        'description': 'Простой, но стильный бобёр. Любит собирать монетки.',
        'bonus': '+5% к доходу от рефералов'
    },
    'tuntun': {
        'name': 'bober tuntun',
        'price': 300000,
        'total': 75,
        'sold': 0,
        'rarity': 'Редкий',
        'description': 'Музыкальный бобёр. По ночам поёт серенады.',
        'bonus': '+10% к выигрышу в слотах'
    },
    'lotlot': {
        'name': 'boberlotlot',
        'price': 500000,
        'total': 50,
        'sold': 0,
        'rarity': 'Эпический',
        'description': 'Бобёр-путешественник. Побывал во всех казино мира.',
        'bonus': '+15% к шансу в русской рулетке'
    },
    'kredi': {
        'name': 'bober kredi',
        'price': 750000,
        'total': 35,
        'sold': 0,
        'rarity': 'Легендарный',
        'description': 'Банкир среди бобров. Умеет приумножать капитал.',
        'bonus': '+20% к банковским процентам'
    },
    'vanddos': {
        'name': 'bober vanddos',
        'price': 1000000,
        'total': 15,
        'sold': 0,
        'rarity': 'Мифический',
        'description': 'Древний бобёр-маг. Исполняет желания удачливых.',
        'bonus': '+25% к максимальной ставке и +30% к множителю краша'
    }
}

# Коэффициенты для игр
TOWER_MULTIPLIERS = {
    1: 1.3,
    2: 2.1,
    3: 3.7,
    4: 4.55,
    5: 5.4
}

BLACKJACK_MULTIPLIER = 1.87
SLOTS_SYMBOLS = ['🍒', '🍋', '🍊', '🍇', '7️⃣', 'BAR']
SLOTS_PAYOUTS = {
    ('BAR', 'BAR', 'BAR'): 10,
    ('7️⃣', '7️⃣', '7️⃣'): 7,
    ('🍇', '🍇', '🍇'): 5,
    ('🍊', '🍊', '🍊'): 3,
    ('🍋', '🍋', '🍋'): 2,
    ('🍒', '🍒', '🍒'): 1.5
}

# Данные для рулетки
ROULETTE_NUMBERS = list(range(0, 37))
RED_NUMBERS = [1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36]
BLACK_NUMBERS = [2, 4, 6, 8, 10, 11, 13, 15, 17, 20, 22, 24, 26, 28, 29, 31, 33, 35]

ROULETTE_MULTIPLIERS = {
    'straight': 36,
    'red': 2,
    'black': 2,
    'color': 2,
    'even': 2,
    'odd': 2,
    '1-18': 2,
    '19-36': 2,
    'dozen': 3
}

# ====================== НОВЫЕ ИГРЫ ======================
# Мины
MINES_FIELD_SIZE = 5
MINES_MULTIPLIERS = {
    1: {1: 1.2, 2: 1.5, 3: 2.0, 4: 2.8, 5: 4.0},
    2: {1: 1.3, 2: 1.8, 3: 2.5, 4: 3.8, 5: 6.0},
    3: {1: 1.4, 2: 2.1, 3: 3.2, 4: 5.0, 5: 8.5},
    4: {1: 1.6, 2: 2.5, 3: 4.0, 4: 6.5, 5: 12.0},
    5: {1: 1.8, 2: 3.0, 3: 5.0, 4: 8.5, 5: 16.0}
}

# Плинко
PLINKO_MULTIPLIERS = {
    'easy': [1.2, 1.5, 2.0, 1.8, 1.3],
    'medium': [1.5, 2.0, 3.0, 2.5, 1.8],
    'hard': [2.0, 3.0, 5.0, 4.0, 2.5]
}

# Кено
KENO_NUMBERS = list(range(1, 41))
KENO_PAYOUTS = {
    1: 2.5,
    2: 5,
    3: 15,
    4: 50,
    5: 200
}

# ====================== ФУНКЦИИ ЗАГРУЗКИ/СОХРАНЕНИЯ ======================
def load_data():
    global users, username_cache, promocodes, used_promocodes, stars_data, clans, businesses
    
    # Загрузка пользователей
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            users = json.load(f)
            users = {str(k): v for k, v in users.items()}
            for uid in users:
                if 'banned' not in users[uid]:
                    users[uid]['banned'] = False
                if 'bank' not in users[uid]:
                    users[uid]['bank'] = {'balance': 0, 'last_interest': time.time(), 'history': []}
                if 'beavers' not in users[uid]:
                    users[uid]['beavers'] = {}
                if 'used_promos' not in users[uid]:
                    users[uid]['used_promos'] = []
                if 'clan' not in users[uid]:
                    users[uid]['clan'] = None
                if 'stars' not in users[uid]:
                    users[uid]['stars'] = 0
                if 'total_wins' not in users[uid]:
                    users[uid]['total_wins'] = 0
                if 'total_losses' not in users[uid]:
                    users[uid]['total_losses'] = 0
                if 'total_bets' not in users[uid]:
                    users[uid]['total_bets'] = 0
    
    # Загрузка кэша юзернеймов
    if os.path.exists(USERNAME_CACHE_FILE):
        with open(USERNAME_CACHE_FILE, 'r', encoding='utf-8') as f:
            username_cache = json.load(f)
    
    # Загрузка промокодов
    if os.path.exists(PROMO_FILE):
        with open(PROMO_FILE, 'r', encoding='utf-8') as f:
            promocodes = json.load(f)
    
    # Загрузка данных маркета
    if os.path.exists(MARKET_FILE):
        with open(MARKET_FILE, 'r', encoding='utf-8') as f:
            market_data = json.load(f)
            for beaver_id, data in market_data.get('beavers_sold', {}).items():
                if beaver_id in BEAVERS_DATA:
                    BEAVERS_DATA[beaver_id]['sold'] = data
    
    # Загрузка звезд
    if os.path.exists(STARS_FILE):
        with open(STARS_FILE, 'r', encoding='utf-8') as f:
            stars_data = json.load(f)
    
    # Загрузка кланов
    if os.path.exists(CLAN_FILE):
        with open(CLAN_FILE, 'r', encoding='utf-8') as f:
            clans = json.load(f)
    
    # Загрузка бизнесов
    if os.path.exists(BUSINESS_FILE):
        with open(BUSINESS_FILE, 'r', encoding='utf-8') as f:
            businesses = json.load(f)

def save_data():
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(users, f, ensure_ascii=False, indent=2)
    with open(USERNAME_CACHE_FILE, 'w', encoding='utf-8') as f:
        json.dump(username_cache, f, ensure_ascii=False, indent=2)
    with open(PROMO_FILE, 'w', encoding='utf-8') as f:
        json.dump(promocodes, f, ensure_ascii=False, indent=2)
    with open(STARS_FILE, 'w', encoding='utf-8') as f:
        json.dump(stars_data, f, ensure_ascii=False, indent=2)
    with open(CLAN_FILE, 'w', encoding='utf-8') as f:
        json.dump(clans, f, ensure_ascii=False, indent=2)
    with open(BUSINESS_FILE, 'w', encoding='utf-8') as f:
        json.dump(businesses, f, ensure_ascii=False, indent=2)
    
    market_data = {
        'beavers_sold': {bid: BEAVERS_DATA[bid]['sold'] for bid in BEAVERS_DATA}
    }
    with open(MARKET_FILE, 'w', encoding='utf-8') as f:
        json.dump(market_data, f, ensure_ascii=False, indent=2)

# ====================== ОСНОВНЫЕ ФУНКЦИИ ======================
def get_user(user_id):
    user_id = str(user_id)
    if user_id not in users:
        users[user_id] = {
            'balance': 1000,
            'game': None,
            'referrals': 0,
            'referrer': None,
            'banned': False,
            'bank': {'balance': 0, 'last_interest': time.time(), 'history': []},
            'beavers': {},
            'used_promos': [],
            'clan': None,
            'stars': 0,
            'total_wins': 0,
            'total_losses': 0,
            'total_bets': 0
        }
        save_data()
    return users[user_id]

def is_banned(user_id):
    user = get_user(user_id)
    return user.get('banned', False)

def is_admin(user_id):
    return str(user_id) in admin_users

def update_username_cache(user_id, username):
    if username:
        username_cache[username.lower()] = str(user_id)
        save_data()

def set_game_timer(user_id):
    user_id = str(user_id)
    if user_id in game_timers:
        game_timers[user_id].cancel()
    timer = Timer(GAME_TIMEOUT, game_timeout, [user_id])
    timer.daemon = True
    game_timers[user_id] = timer
    timer.start()

def game_timeout(user_id):
    try:
        user_id = str(user_id)
        if user_id in crash_update_timers:
            crash_update_timers[user_id].cancel()
            del crash_update_timers[user_id]
        if user_id in users and users[user_id]['game'] is not None:
            game = users[user_id]['game']
            chat_id = game.get('chat_id', int(user_id))
            if 'bet' in game:
                users[user_id]['balance'] += game['bet']
            users[user_id]['game'] = None
            save_data()
            bot.send_message(chat_id, 
                           "⏰ Время игры истекло. Ставка возвращена.",
                           reply_markup=main_menu_keyboard())
    except Exception as e:
        print(f"Ошибка при таймауте игры: {e}")

def clear_game(user_id):
    user_id = str(user_id)
    if user_id in game_timers:
        game_timers[user_id].cancel()
        del game_timers[user_id]
    if user_id in crash_update_timers:
        crash_update_timers[user_id].cancel()
        del crash_update_timers[user_id]
    if user_id in users:
        users[user_id]['game'] = None
    save_data()

def main_menu_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add(
        types.KeyboardButton('🏰 Башня'),
        types.KeyboardButton('💣 Мины'),
        types.KeyboardButton('📌 Плинко'),
        types.KeyboardButton('🎯 Кено'),
        types.KeyboardButton('⚫️⚪️ Фишки'),
        types.KeyboardButton('🏀 Мячик'),
        types.KeyboardButton('🎲 X2/X3/X5'),
        types.KeyboardButton('🔫 Русская рулетка'),
        types.KeyboardButton('🃏 Очко (21)'),
        types.KeyboardButton('🚀 Краш'),
        types.KeyboardButton('🎰 Слоты'),
        types.KeyboardButton('🎲 Кости'),
        types.KeyboardButton('🎰 РУЛЕТКА'),
        types.KeyboardButton('💰 Баланс'),
        types.KeyboardButton('👥 Рефералы'),
        types.KeyboardButton('🏆 Топ'),
        types.KeyboardButton('🏦 Банк'),
        types.KeyboardButton('🦫 Маркет'),
        types.KeyboardButton('💼 Бизнес'),
        types.KeyboardButton('👥 Клан'),
        types.KeyboardButton('⭐ Донат'),
        types.KeyboardButton('❓ Помощь')
    )
    return markup

# ====================== СИСТЕМА ЗВЕЗД ======================
@bot.message_handler(commands=['donate'])
def donate_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        return
    
    args = message.text.split()
    if len(args) != 3:
        bot.send_message(message.chat.id, 
                        "❌ Использование: /donate количество @username\n"
                        "Пример: /donate 5 @kyniks")
        return
    
    try:
        stars = int(args[1])
        target_username = args[2].replace('@', '').lower()
        
        if stars <= 0:
            bot.send_message(message.chat.id, "❌ Количество звёзд должно быть положительным")
            return
        
        if target_username != 'kyniks':
            bot.send_message(message.chat.id, "❌ Звёзды можно отправлять только владельцу @kyniks")
            return
        
        owner_id = username_cache.get('kyniks')
        if not owner_id:
            bot.send_message(message.chat.id, "❌ Владелец ещё не активировал бота")
            return
        
        if owner_id not in stars_data['users']:
            stars_data['users'][owner_id] = {'stars': 0, 'transactions': []}
        
        stars_data['users'][owner_id]['stars'] += stars
        stars_data['users'][owner_id]['transactions'].append({
            'type': 'donate',
            'from': user_id,
            'amount': stars,
            'time': time.time()
        })
        
        user = get_user(user_id)
        bonus = stars * stars_data['rates']['star_to_credits']
        user['balance'] += bonus
        
        save_data()
        
        bot.send_message(message.chat.id, 
                        f"✅ Спасибо за донат!\n"
                        f"⭐ Отправлено {stars} звёзд @kyniks\n"
                        f"💰 Бонус: +{bonus} кредитов")
        
        try:
            bot.send_message(int(owner_id), 
                           f"⭐ Вам отправлено {stars} звёзд от @{message.from_user.username}\n"
                           f"💰 Баланс звёзд: {stars_data['users'][owner_id]['stars']}")
        except:
            pass
            
    except ValueError:
        bot.send_message(message.chat.id, "❌ Количество звёзд должно быть числом")

@bot.message_handler(commands=['stars'])
def stars_command(message):
    user_id = str(message.from_user.id)
    
    if user_id in stars_data['users']:
        stars = stars_data['users'][user_id]['stars']
    else:
        stars = 0
    
    rate = stars_data['rates']['star_to_credits']
    
    bot.send_message(message.chat.id, 
                    f"⭐ Твой баланс звёзд: {stars}\n"
                    f"💱 Курс: 1 ⭐ = {rate} кредитов\n\n"
                    f"Чтобы отправить звёзды: /donate количество @kyniks")

# ====================== СИСТЕМА КЛАНОВ ======================
def get_clan_bonus(user_id):
    user = get_user(user_id)
    clan_name = user.get('clan')
    if not clan_name or clan_name not in clans:
        return 1.0
    
    clan = clans[clan_name]
    level = clan.get('level', 1)
    return CLAN_LEVELS[level]['bonus']

def add_clan_exp(clan_name, exp):
    if clan_name in clans:
        clan = clans[clan_name]
        clan['exp'] += exp
        
        # Проверка на повышение уровня
        while clan['level'] < 5 and clan['exp'] >= CLAN_LEVELS[clan['level'] + 1]['exp_needed']:
            clan['level'] += 1

@bot.message_handler(commands=['clan'])
def clan_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        return
    
    args = message.text.split()
    user = get_user(user_id)
    
    if len(args) == 1:
        show_clan_menu(message.chat.id, user_id)
    elif args[1] == 'create' and len(args) >= 3:
        create_clan(message, user_id, ' '.join(args[2:]))
    elif args[1] == 'join' and len(args) == 3:
        join_clan(message, user_id, args[2])
    elif args[1] == 'leave':
        leave_clan(message, user_id)
    elif args[1] == 'info' and len(args) == 3:
        show_clan_info(message.chat.id, args[2])

def show_clan_menu(chat_id, user_id):
    user = get_user(user_id)
    clan_name = user.get('clan')
    
    text = "👥 **Клановая система**\n\n"
    
    if clan_name and clan_name in clans:
        clan = clans[clan_name]
        level_info = CLAN_LEVELS[clan['level']]
        text += f"Твой клан: **{clan_name}**\n"
        text += f"Уровень: {clan['level']} (макс. {level_info['max_members']} чел)\n"
        text += f"Опыт: {clan['exp']}/{level_info['exp_needed']}\n"
        text += f"Казна: {clan.get('balance', 0)}💰\n"
        text += f"Побед в войнах: {clan.get('wins', 0)}\n"
        text += f"Бонус клана: +{int((level_info['bonus']-1)*100)}% к выигрышам\n\n"
        text += "Участники:\n"
        
        for member_id in clan['members']:
            try:
                member = bot.get_chat(int(member_id))
                name = member.first_name
                if member.username:
                    name = f"@{member.username}"
                owner_tag = "👑" if member_id == clan['owner'] else ""
                text += f"{owner_tag} {name}\n"
            except:
                text += f"{owner_tag} ID {member_id}\n"
        
        markup = types.InlineKeyboardMarkup(row_width=2)
        markup.add(
            types.InlineKeyboardButton("📊 Статистика", callback_data="clan_stats"),
            types.InlineKeyboardButton("💰 Казна", callback_data="clan_treasury"),
            types.InlineKeyboardButton("🚪 Покинуть", callback_data="clan_leave")
        )
    else:
        text += "Ты не состоишь в клане.\n\n"
        text += "**Команды:**\n"
        text += "/clan create [название] - создать клан\n"
        text += "/clan join [название] - вступить в клан\n"
        text += "/clan info [название] - информация о клане\n\n"
        
        if clans:
            text += "🏆 **Топ кланов:**\n"
            sorted_clans = sorted(clans.items(), key=lambda x: x[1]['exp'], reverse=True)[:5]
            for i, (name, data) in enumerate(sorted_clans, 1):
                text += f"{i}. {name} (ур.{data['level']}) - {data['exp']} опыта\n"
        
        markup = None
    
    bot.send_message(chat_id, text, reply_markup=markup, parse_mode='Markdown')

def create_clan(message, user_id, clan_name):
    user = get_user(user_id)
    
    if user.get('clan'):
        bot.send_message(message.chat.id, "❌ Ты уже состоишь в клане")
        return
    
    if clan_name in clans:
        bot.send_message(message.chat.id, "❌ Клан с таким названием уже существует")
        return
    
    if len(clan_name) > 20:
        bot.send_message(message.chat.id, "❌ Название клана не должно превышать 20 символов")
        return
    
    if user['balance'] < 50000:
        bot.send_message(message.chat.id, "❌ Для создания клана нужно 50,000 кредитов")
        return
    
    user['balance'] -= 50000
    clans[clan_name] = {
        'owner': user_id,
        'members': [user_id],
        'level': 1,
        'exp': 0,
        'balance': 0,
        'wins': 0
    }
    user['clan'] = clan_name
    
    save_data()
    bot.send_message(message.chat.id, f"✅ Клан **{clan_name}** успешно создан!", parse_mode='Markdown')

def join_clan(message, user_id, clan_name):
    user = get_user(user_id)
    
    if user.get('clan'):
        bot.send_message(message.chat.id, "❌ Ты уже состоишь в клане")
        return
    
    if clan_name not in clans:
        bot.send_message(message.chat.id, "❌ Клан не найден")
        return
    
    clan = clans[clan_name]
    max_members = CLAN_LEVELS[clan['level']]['max_members']
    
    if len(clan['members']) >= max_members:
        bot.send_message(message.chat.id, "❌ В клане нет мест")
        return
    
    clan['members'].append(user_id)
    user['clan'] = clan_name
    
    save_data()
    bot.send_message(message.chat.id, f"✅ Ты вступил в клан **{clan_name}**!", parse_mode='Markdown')
    
    try:
        owner_id = int(clan['owner'])
        bot.send_message(owner_id, f"👥 Новый участник в клане: @{message.from_user.username}")
    except:
        pass

def leave_clan(message, user_id):
    user = get_user(user_id)
    clan_name = user.get('clan')
    
    if not clan_name or clan_name not in clans:
        bot.send_message(message.chat.id, "❌ Ты не состоишь в клане")
        return
    
    clan = clans[clan_name]
    
    if clan['owner'] == user_id:
        if len(clan['members']) > 1:
            bot.send_message(message.chat.id, "❌ Передай права владельца перед уходом")
            return
        else:
            del clans[clan_name]
            bot.send_message(message.chat.id, f"Клан **{clan_name}** распущен", parse_mode='Markdown')
    else:
        clan['members'].remove(user_id)
        bot.send_message(message.chat.id, f"✅ Ты покинул клан **{clan_name}**", parse_mode='Markdown')
    
    user['clan'] = None
    save_data()

def show_clan_info(chat_id, clan_name):
    if not clan_name or clan_name not in clans:
        bot.send_message(chat_id, "❌ Клан не найден")
        return
    
    clan = clans[clan_name]
    level_info = CLAN_LEVELS[clan['level']]
    
    text = f"🏰 **Клан {clan_name}**\n\n"
    text += f"Владелец: "
    
    try:
        owner = bot.get_chat(int(clan['owner']))
        text += f"@{owner.username}" if owner.username else f"ID {clan['owner']}"
    except:
        text += f"ID {clan['owner']}"
    
    text += f"\nУровень: {clan['level']}\n"
    text += f"Опыт: {clan['exp']}/{level_info['exp_needed']}\n"
    text += f"Участников: {len(clan['members'])}/{level_info['max_members']}\n"
    text += f"Казна: {clan.get('balance', 0)}💰\n"
    text += f"Побед в войнах: {clan.get('wins', 0)}\n"
    text += f"Бонус: +{int((level_info['bonus']-1)*100)}% к выигрышам\n\n"
    
    text += "**Участники:**\n"
    for member_id in clan['members']:
        try:
            member = bot.get_chat(int(member_id))
            name = f"@{member.username}" if member.username else member.first_name
            text += f"• {name}\n"
        except:
            text += f"• ID {member_id}\n"
    
    bot.send_message(chat_id, text, parse_mode='Markdown')

# ====================== СИСТЕМА БИЗНЕСОВ ======================
def get_user_businesses(user_id):
    if user_id not in businesses:
        businesses[user_id] = {
            'businesses': [], 
            'last_collect': {},
            'levels': {}
        }
    return businesses[user_id]

@bot.message_handler(commands=['business'])
def business_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        return
    
    args = message.text.split()
    
    if len(args) == 1:
        show_business_menu(message.chat.id, user_id)
    elif args[1] == 'buy' and len(args) == 3:
        buy_business(message, user_id, args[2])
    elif args[1] == 'upgrade' and len(args) == 3:
        upgrade_business(message, user_id, args[2])
    elif args[1] == 'collect':
        collect_business(message, user_id)

def show_business_menu(chat_id, user_id):
    user = get_user(user_id)
    user_biz = get_user_businesses(user_id)
    
    text = "💼 **Система бизнесов**\n\n"
    text += f"💰 Твой баланс: {user['balance']} кредитов\n\n"
    
    if user_biz['businesses']:
        text += "**Твои бизнесы:**\n"
        now = time.time()
        
        for biz_id in user_biz['businesses']:
            if biz_id in BUSINESSES_DATA:
                biz_data = BUSINESSES_DATA[biz_id]
                last_collect = user_biz['last_collect'].get(biz_id, 0)
                time_left = max(0, last_collect + biz_data['cooldown'] - now)
                level = user_biz['levels'].get(biz_id, 1)
                income = biz_data['income'] * level
                
                if time_left > 0:
                    status = f"⏳ {format_time(time_left)}"
                else:
                    status = "✅ Готов к сбору"
                
                text += f"{biz_data['image']} **{biz_data['name']}** ур.{level}\n"
                text += f"└ Доход: {income}💰 | {status}\n"
        
        text += "\n**Команды:**\n"
        text += "/business collect - собрать доход\n"
        text += "/business upgrade [id] - улучшить бизнес\n"
    else:
        text += "У тебя нет бизнесов. Купи свой первый бизнес:\n\n"
        
        for biz_id, data in BUSINESSES_DATA.items():
            text += f"{data['image']} **{data['name']}**\n"
            text += f"└ Цена: {data['price']}💰 | Доход: {data['income']}💰\n"
            text += f"└ Время: {format_time(data['cooldown'])}\n\n"
        
        text += "Купить: /business buy [id]\n"
        text += "ID: lime, kiosk, cafe, shop, restaurant, hotel"
    
    bot.send_message(chat_id, text, parse_mode='Markdown')

def buy_business(message, user_id, biz_id):
    if biz_id not in BUSINESSES_DATA:
        bot.send_message(message.chat.id, "❌ Бизнес не найден")
        return
    
    user = get_user(user_id)
    user_biz = get_user_businesses(user_id)
    
    if biz_id in user_biz['businesses']:
        bot.send_message(message.chat.id, "❌ У тебя уже есть этот бизнес")
        return
    
    biz_data = BUSINESSES_DATA[biz_id]
    
    if user['balance'] < biz_data['price']:
        bot.send_message(message.chat.id, f"❌ Недостаточно средств. Нужно {biz_data['price']}💰")
        return
    
    user['balance'] -= biz_data['price']
    user_biz['businesses'].append(biz_id)
    user_biz['last_collect'][biz_id] = time.time()
    user_biz['levels'][biz_id] = 1
    
    save_data()
    
    bot.send_message(message.chat.id, 
                    f"✅ Ты купил {biz_data['image']} **{biz_data['name']}**!\n"
                    f"Доход можно собирать раз в {format_time(biz_data['cooldown'])}",
                    parse_mode='Markdown')

def upgrade_business(message, user_id, biz_id):
    user = get_user(user_id)
    user_biz = get_user_businesses(user_id)
    
    if biz_id not in user_biz['businesses']:
        bot.send_message(message.chat.id, "❌ У тебя нет этого бизнеса")
        return
    
    biz_data = BUSINESSES_DATA[biz_id]
    current_level = user_biz['levels'].get(biz_id, 1)
    
    if current_level >= biz_data['max_level']:
        bot.send_message(message.chat.id, "❌ Бизнес уже максимального уровня")
        return
    
    upgrade_cost = biz_data['upgrade_price'] * current_level
    
    if user['balance'] < upgrade_cost:
        bot.send_message(message.chat.id, f"❌ Недостаточно средств. Нужно {upgrade_cost}💰")
        return
    
    user['balance'] -= upgrade_cost
    user_biz['levels'][biz_id] = current_level + 1
    
    save_data()
    
    bot.send_message(message.chat.id, 
                    f"✅ Бизнес улучшен до {current_level + 1} уровня!\n"
                    f"Новый доход: {biz_data['income'] * (current_level + 1)}💰")

def collect_business(message, user_id):
    user = get_user(user_id)
    user_biz = get_user_businesses(user_id)
    
    if not user_biz['businesses']:
        bot.send_message(message.chat.id, "❌ У тебя нет бизнесов")
        return
    
    now = time.time()
    total_income = 0
    collected = []
    
    clan_bonus = get_clan_bonus(user_id)
    
    for biz_id in user_biz['businesses']:
        if biz_id in BUSINESSES_DATA:
            biz_data = BUSINESSES_DATA[biz_id]
            last_collect = user_biz['last_collect'].get(biz_id, 0)
            
            if now - last_collect >= biz_data['cooldown']:
                level = user_biz['levels'].get(biz_id, 1)
                income = biz_data['income'] * level
                income = int(income * clan_bonus)
                
                total_income += income
                user_biz['last_collect'][biz_id] = now
                collected.append(f"{biz_data['image']} +{income}💰")
    
    if total_income > 0:
        user['balance'] += total_income
        save_data()
        
        # Добавляем опыт клану
        clan_name = user.get('clan')
        if clan_name and clan_name in clans:
            add_clan_exp(clan_name, total_income // 100)
        
        bonus_text = f" (+{int((clan_bonus-1)*100)}% бонус клана)" if clan_bonus > 1 else ""
        
        bot.send_message(message.chat.id, 
                        f"✅ Собрано:\n" + "\n".join(collected) + 
                        f"\n\n💰 Всего: +{total_income} кредитов{bonus_text}")
    else:
        bot.send_message(message.chat.id, "❌ Нет готовых к сбору бизнесов")

# ====================== НОВЫЕ ИГРЫ ======================
# Мины
def start_mines_game(message, bet):
    user_id = str(message.from_user.id)
    user = get_user(user_id)
    
    bonuses = get_beaver_bonuses(user_id)
    effective_max_bet = MAX_BET * (1 + bonuses['max_bet_bonus'] / 100)
    
    if bet > user['balance']:
        bot.send_message(message.chat.id, f"❌ Недостаточно средств. Твой баланс: {user['balance']}.")
        return
    if bet > effective_max_bet:
        bot.send_message(message.chat.id, f"❌ Максимальная ставка с твоими бобрами: {int(effective_max_bet)}")
        return
    
    user['balance'] -= bet
    user['game'] = {
        'type': 'mines',
        'bet': bet,
        'chat_id': message.chat.id,
        'stage': 'choosing_mines_count'
    }
    save_data()
    set_game_timer(user_id)
    
    markup = types.InlineKeyboardMarkup(row_width=3)
    for i in range(1, 6):
        markup.add(types.InlineKeyboardButton(f"{i} 💣 мин", callback_data=f"mines_count_{i}"))
    
    bot.send_message(message.chat.id, 
                    f"💰 Ставка: {bet} кредитов\n"
                    f"💣 Выбери количество мин (1-5):", 
                    reply_markup=markup)

def show_mines_field(chat_id, game):
    opened = game.get('opened', [])
    mines = game.get('mines', [])
    
    markup = types.InlineKeyboardMarkup(row_width=5)
    buttons = []
    
    for i in range(25):
        cell_num = i + 1
        if cell_num in opened:
            if cell_num in mines:
                emoji = '💣'
            else:
                emoji = '✅'
        else:
            emoji = '📦'
        
        buttons.append(types.InlineKeyboardButton(emoji, callback_data=f"mines_cell_{cell_num}"))
    
    for i in range(0, 25, 5):
        markup.add(*buttons[i:i+5])
    
    mines_count = len(mines)
    opened_count = len(opened)
    current_mult = MINES_MULTIPLIERS[mines_count].get(opened_count, 1)
    if opened_count > 5:
        current_mult = MINES_MULTIPLIERS[mines_count][5] * (1.2 ** (opened_count - 5))
    
    current_win = int(game['bet'] * current_mult)
    
    markup.add(types.InlineKeyboardButton(f"✅ Забрать {current_win}💰", callback_data="mines_take"))
    
    bot.send_message(chat_id, 
                    f"💣 Мины!\n"
                    f"Мин: {mines_count}\n"
                    f"Открыто: {opened_count}/{25 - mines_count}\n"
                    f"Текущий множитель: x{current_mult:.2f}\n"
                    f"Потенциальный выигрыш: {current_win}💰",
                    reply_markup=markup)

# Плинко
def start_plinko_game(message, bet):
    user_id = str(message.from_user.id)
    user = get_user(user_id)
    
    bonuses = get_beaver_bonuses(user_id)
    effective_max_bet = MAX_BET * (1 + bonuses['max_bet_bonus'] / 100)
    
    if bet > user['balance']:
        bot.send_message(message.chat.id, f"❌ Недостаточно средств. Твой баланс: {user['balance']}.")
        return
    if bet > effective_max_bet:
        bot.send_message(message.chat.id, f"❌ Максимальная ставка с твоими бобрами: {int(effective_max_bet)}")
        return
    
    user['balance'] -= bet
    user['game'] = {
        'type': 'plinko',
        'bet': bet,
        'chat_id': message.chat.id,
        'stage': 'choosing_plinko_risk'
    }
    save_data()
    set_game_timer(user_id)
    
    markup = types.InlineKeyboardMarkup(row_width=3)
    markup.add(
        types.InlineKeyboardButton("🟢 Easy", callback_data="plinko_easy"),
        types.InlineKeyboardButton("🟡 Medium", callback_data="plinko_medium"),
        types.InlineKeyboardButton("🔴 Hard", callback_data="plinko_hard")
    )
    
    bot.send_message(message.chat.id, 
                    f"💰 Ставка: {bet} кредитов\n"
                    f"📌 Выбери уровень риска:", 
                    reply_markup=markup)

def play_plinko(risk_level):
    multipliers = PLINKO_MULTIPLIERS[risk_level]
    position = random.randint(0, 4)
    return multipliers[position]

# Кено
def start_keno_game(message, bet):
    user_id = str(message.from_user.id)
    user = get_user(user_id)
    
    bonuses = get_beaver_bonuses(user_id)
    effective_max_bet = MAX_BET * (1 + bonuses['max_bet_bonus'] / 100)
    
    if bet > user['balance']:
        bot.send_message(message.chat.id, f"❌ Недостаточно средств. Твой баланс: {user['balance']}.")
        return
    if bet > effective_max_bet:
        bot.send_message(message.chat.id, f"❌ Максимальная ставка с твоими бобрами: {int(effective_max_bet)}")
        return
    
    user['balance'] -= bet
    user['game'] = {
        'type': 'keno',
        'bet': bet,
        'chat_id': message.chat.id,
        'stage': 'choosing_keno_numbers',
        'chosen_numbers': []
    }
    save_data()
    set_game_timer(user_id)
    
    show_keno_selection(message.chat.id, user['game'])

def show_keno_selection(chat_id, game):
    markup = types.InlineKeyboardMarkup(row_width=5)
    chosen = game.get('chosen_numbers', [])
    
    buttons = []
    for num in KENO_NUMBERS:
        if num in chosen:
            buttons.append(types.InlineKeyboardButton(f"✅{num}", callback_data=f"keno_unselect_{num}"))
        else:
            buttons.append(types.InlineKeyboardButton(str(num), callback_data=f"keno_select_{num}"))
    
    for i in range(0, 40, 5):
        markup.add(*buttons[i:i+5])
    
    markup.add(types.InlineKeyboardButton(f"🎯 Играть ({len(chosen)}/5 чисел)", callback_data="keno_play"))
    
    bot.send_message(chat_id, 
                    f"🎯 Кено!\n"
                    f"Выбери до 5 чисел (1-40):\n"
                    f"Выбрано: {len(chosen)}/5", 
                    reply_markup=markup)

def play_keno(chosen_numbers):
    drawn = random.sample(KENO_NUMBERS, 20)
    matches = len(set(chosen_numbers) & set(drawn))
    
    if matches in KENO_PAYOUTS:
        multiplier = KENO_PAYOUTS[matches]
    else:
        multiplier = 0
    
    return matches, drawn, multiplier

# ====================== БАНКОВСКАЯ СИСТЕМА ======================
def apply_bank_interest(user_id):
    user = get_user(user_id)
    bank = user.get('bank', {'balance': 0, 'last_interest': time.time(), 'history': []})
    now = time.time()
    
    if now - bank['last_interest'] >= BANK_INTEREST_INTERVAL and bank['balance'] > 0:
        bonuses = get_beaver_bonuses(user_id)
        bank_bonus = 1 + bonuses['bank_interest_bonus'] / 100
        
        interest = int(bank['balance'] * BANK_INTEREST_RATE * bank_bonus)
        if interest > 0:
            bank['balance'] += interest
            timestamp = time.strftime("%d.%m %H:%M")
            bank['history'].insert(0, f"💹 Проценты +{interest} (с бонусом {int((bank_bonus-1)*100)}%) — {timestamp}")
            bank['history'] = bank['history'][:10]
        bank['last_interest'] = now
        user['bank'] = bank
        save_data()

def show_bank_menu(chat_id, user_id):
    user = get_user(user_id)
    bank = user.get('bank', {'balance': 0})
    
    bonuses = get_beaver_bonuses(user_id)
    bank_bonus = bonuses['bank_interest_bonus']
    
    text = (f"🏦 **Банк**\n\n"
            f"💰 Основной баланс: {user['balance']} кредитов\n"
            f"🏦 На депозите: {bank['balance']} кредитов\n"
            f"📈 Процентная ставка: {BANK_INTEREST_RATE*100}% в 24ч")
    
    if bank_bonus > 0:
        text += f" (+{bank_bonus}% от бобров)\n"
    else:
        text += "\n"
    
    text += f"\nВыбери действие:"
    
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("💰 Баланс", callback_data="bank_balance"),
        types.InlineKeyboardButton("📥 Положить", callback_data="bank_deposit"),
        types.InlineKeyboardButton("📤 Снять", callback_data="bank_withdraw"),
        types.InlineKeyboardButton("📜 История", callback_data="bank_history"),
        types.InlineKeyboardButton("🚪 Выход", callback_data="bank_exit")
    )
    bot.send_message(chat_id, text, reply_markup=markup, parse_mode='Markdown')

def add_bank_history(user_id, operation):
    user = get_user(user_id)
    bank = user.get('bank', {'balance': 0, 'history': []})
    timestamp = time.strftime("%d.%m %H:%M")
    bank['history'].insert(0, f"{operation} — {timestamp}")
    bank['history'] = bank['history'][:10]
    user['bank'] = bank
    save_data()

# ====================== МАРКЕТ БОБРОВ ======================
def show_market_menu(chat_id, user_id):
    user = get_user(user_id)
    
    text = "🦫 **Магазин коллекционных бобров**\n\n"
    text += "Каждый бобёр даёт уникальные бонусы:\n\n"
    
    for beaver_id, data in BEAVERS_DATA.items():
        available = data['total'] - data['sold']
        emoji = "✅" if available > 0 else "❌"
        text += f"{emoji} **{data['name']}**\n"
        text += f"└ Цена: {data['price']} кредитов\n"
        text += f"└ Редкость: {data['rarity']}\n"
        text += f"└ Бонус: {data['bonus']}\n"
        text += f"└ Осталось: {available} шт.\n\n"
    
    text += f"\n💰 Твой баланс: {user['balance']} кредитов\n"
    text += f"🦫 Твои бобры: {sum(user.get('beavers', {}).values())} шт.\n\n"
    text += "Выбери бобра для покупки:"
    
    markup = types.InlineKeyboardMarkup(row_width=2)
    for beaver_id, data in BEAVERS_DATA.items():
        available = data['total'] - data['sold']
        if available > 0:
            btn_text = f"{data['name']} - {data['price']}💰"
            markup.add(types.InlineKeyboardButton(btn_text, callback_data=f"market_buy_{beaver_id}"))
    
    markup.add(types.InlineKeyboardButton("📊 Моя коллекция", callback_data="market_collection"))
    markup.add(types.InlineKeyboardButton("🚪 Выход", callback_data="market_exit"))
    
    bot.send_message(chat_id, text, reply_markup=markup, parse_mode='Markdown')

def show_collection(chat_id, user_id):
    user = get_user(user_id)
    beavers = user.get('beavers', {})
    
    if not beavers:
        bot.send_message(chat_id, "🦫 У тебя пока нет бобров. Купи их в маркете!")
        return
    
    text = "📊 **Твоя коллекция бобров:**\n\n"
    
    for beaver_id, count in beavers.items():
        if count > 0 and beaver_id in BEAVERS_DATA:
            data = BEAVERS_DATA[beaver_id]
            text += f"🦫 **{data['name']}** — {count} шт.\n"
            text += f"└ Редкость: {data['rarity']}\n"
            text += f"└ Бонус: {data['bonus']}\n\n"
    
    bonuses = get_beaver_bonuses(user_id)
    text += "**Твои бонусы:**\n"
    if bonuses['referral_bonus'] > 0:
        text += f"└ Рефералы: +{bonuses['referral_bonus']}%\n"
    if bonuses['slots_bonus'] > 0:
        text += f"└ Слоты: +{bonuses['slots_bonus']}%\n"
    if bonuses['roulette_bonus'] > 0:
        text += f"└ Русская рулетка: +{bonuses['roulette_bonus']}%\n"
    if bonuses['bank_interest_bonus'] > 0:
        text += f"└ Банк: +{bonuses['bank_interest_bonus']}%\n"
    if bonuses['max_bet_bonus'] > 0:
        text += f"└ Макс. ставка: +{bonuses['max_bet_bonus']}%\n"
    if bonuses['crash_mult_bonus'] > 0:
        text += f"└ Краш: +{bonuses['crash_mult_bonus']}%\n"
    
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("◀️ Назад в маркет", callback_data="market_back"))
    
    bot.send_message(chat_id, text, reply_markup=markup, parse_mode='Markdown')

def buy_beaver(user_id, beaver_id):
    user = get_user(user_id)
    
    if beaver_id not in BEAVERS_DATA:
        return False, "❌ Такого бобра не существует."
    
    beaver = BEAVERS_DATA[beaver_id]
    available = beaver['total'] - beaver['sold']
    
    if available <= 0:
        return False, f"❌ {beaver['name']} закончились!"
    
    if user['balance'] < beaver['price']:
        return False, f"❌ Недостаточно средств. Нужно: {beaver['price']} кредитов."
    
    user['balance'] -= beaver['price']
    beaver['sold'] += 1
    
    if 'beavers' not in user:
        user['beavers'] = {}
    user['beavers'][beaver_id] = user['beavers'].get(beaver_id, 0) + 1
    
    save_data()
    
    return True, f"✅ Ты купил {beaver['name']} за {beaver['price']} кредитов!"

# ====================== ФУНКЦИИ ДЛЯ СТАРЫХ ИГР ======================
def get_card():
    values = list(range(2, 10)) + [10]*4 + [11]
    return random.choice(values)

def calc_hand(hand):
    return sum(hand)

def hand_to_str(hand):
    cards = []
    for card in hand:
        if card == 11:
            cards.append('Т')
        elif card == 10:
            cards.append('10')
        else:
            cards.append(str(card))
    return ' + '.join(cards)

def get_beaver_bonuses(user_id):
    user = get_user(user_id)
    beavers = user.get('beavers', {})
    bonuses = {
        'referral_bonus': 0,
        'slots_bonus': 0,
        'roulette_bonus': 0,
        'bank_interest_bonus': 0,
        'max_bet_bonus': 0,
        'crash_mult_bonus': 0
    }
    for beaver_id, count in beavers.items():
        if count > 0 and beaver_id in BEAVERS_DATA:
            if beaver_id == 'las':
                bonuses['referral_bonus'] += 5 * count
            elif beaver_id == 'tuntun':
                bonuses['slots_bonus'] += 10 * count
            elif beaver_id == 'lotlot':
                bonuses['roulette_bonus'] += 15 * count
            elif beaver_id == 'kredi':
                bonuses['bank_interest_bonus'] += 20 * count
            elif beaver_id == 'vanddos':
                bonuses['max_bet_bonus'] += 25 * count
                bonuses['crash_mult_bonus'] += 30 * count
    return bonuses

def show_ref_info(user_id, chat_id):
    bot_info = bot.get_me()
    ref_link = f"https://t.me/{bot_info.username}?start={user_id}"
    
    bonuses = get_beaver_bonuses(user_id)
    referral_bonus = bonuses['referral_bonus']
    
    text = f"👥 Твоя реферальная ссылка:\n{ref_link}\n\n"
    text += f"📊 Приглашено друзей: {users[user_id]['referrals']}\n"
    text += f"🎁 За каждого друга ты получаешь 3000 кредитов"
    
    if referral_bonus > 0:
        text += f" + {referral_bonus}% бонус от бобров"
    
    bot.send_message(chat_id, text)

def show_top(chat_id):
    sorted_users = sorted(
        [(str(k), v) for k, v in users.items()], 
        key=lambda x: x[1]['balance'], 
        reverse=True
    )[:10]
    if not sorted_users:
        bot.send_message(chat_id, "Пока нет пользователей в топе.")
        return
    text = "🏆 ТОП 10 ПО БАЛАНСУ:\n\n"
    for i, (uid, data) in enumerate(sorted_users, 1):
        try:
            user = bot.get_chat(int(uid))
            name = user.first_name
            if user.username:
                name = f"@{user.username}"
                update_username_cache(int(uid), user.username)
        except:
            name = f"ID {uid}"
        beavers_count = sum(data.get('beavers', {}).values())
        text += f"{i}. 👤 {name} — 💰 {data['balance']} кредитов (🦫 {beavers_count})\n"
    bot.send_message(chat_id, text)

def start_game_by_command(user_id, chat_id, game_type, bet, **kwargs):
    user = get_user(user_id)
    bonuses = get_beaver_bonuses(user_id)
    effective_max_bet = MAX_BET * (1 + bonuses['max_bet_bonus'] / 100)
    
    if bet <= 0:
        bot.send_message(chat_id, "❌ Ставка должна быть положительной.")
        return False
    if bet > user['balance']:
        bot.send_message(chat_id, f"❌ Недостаточно средств. Твой баланс: {user['balance']}.")
        return False
    if bet > effective_max_bet:
        bot.send_message(chat_id, f"❌ Максимальная ставка с твоими бобрами: {int(effective_max_bet)}")
        return False

    user['balance'] -= bet
    user['game'] = {
        'type': game_type,
        'bet': bet,
        'chat_id': chat_id,
        'stage': 'playing'
    }
    save_data()
    set_game_timer(user_id)

    if game_type == 'tower':
        mines = kwargs.get('mines')
        if mines is None:
            mines = 1
        cells = list(range(1, 6))
        random.shuffle(cells)
        mine_positions = set(cells[:mines])
        safe_positions = set(cells[mines:])
        user['game']['mines'] = list(mine_positions)
        user['game']['safe'] = list(safe_positions)
        user['game']['opened'] = []
        user['game']['steps'] = 0
        user['game']['stage'] = 'playing_tower'
        save_data()
        show_tower_field(chat_id, user['game'])
        return True
    
    elif game_type == 'color':
        color = kwargs.get('color')
        result = random.choice(['black', 'white'])
        if color == result:
            win = bet * 2
            user['balance'] += win
            result_text = f"🎉 Выпало {'⚫️ чёрное' if result == 'black' else '⚪️ белое'}! Ты угадал!\n💰 Ты выиграл {win} кредитов!"
        else:
            result_text = f"❌ Выпало {'⚫️ чёрное' if result == 'black' else '⚪️ белое'}. Ты проиграл {bet} кредитов."
        bot.send_message(chat_id, f"{result_text}\n💰 Новый баланс: {user['balance']}")
        clear_game(user_id)
        return True
    
    elif game_type == 'ball':
        if random.random() < 0.5:
            win = int(bet * 2.2)
            user['balance'] += win
            result_text = f"🏀 Мяч попал! Ты выиграл {win} кредитов (x2.2)!"
        else:
            result_text = f"❌ Мяч не попал. Ты проиграл {bet} кредитов."
        bot.send_message(chat_id, f"{result_text}\n💰 Новый баланс: {user['balance']}")
        clear_game(user_id)
        return True
    
    elif game_type == 'random_x':
        mult = kwargs.get('mult', 2)
        chances = {2:50, 3:30, 5:20}
        chance = chances.get(mult, 50)
        if random.randint(1, 100) <= chance:
            win = bet * mult
            user['balance'] += win
            result_text = f"🎉 Удача! x{mult} сработало!\n💰 Ты выиграл {win} кредитов!"
        else:
            result_text = f"❌ Не повезло. Ты проиграл {bet} кредитов."
        bot.send_message(chat_id, f"{result_text}\n💰 Новый баланс: {user['balance']}")
        clear_game(user_id)
        return True
    
    elif game_type == 'russian_roulette':
        survival_chance = 5/6
        if random.random() < survival_chance:
            win = int(bet * 2.135)
            user['balance'] += win
            result_text = f"😌 Щелчок... Ты выжил!\n💰 Ты выиграл {win} кредитов (x2.135)!"
        else:
            result_text = f"💥 Бах! Тебе не повезло...\nТы проиграл {bet} кредитов."
        bot.send_message(chat_id, f"{result_text}\n💰 Новый баланс: {user['balance']}")
        clear_game(user_id)
        return True
    
    elif game_type == 'blackjack':
        player_hand = [get_card(), get_card()]
        dealer_hand = [get_card(), get_card()]
        user['game']['player_hand'] = player_hand
        user['game']['dealer_hand'] = dealer_hand
        user['game']['stage'] = 'playing_21'
        save_data()
        
        player_sum = calc_hand(player_hand)
        dealer_visible = dealer_hand[0]
        markup = types.InlineKeyboardMarkup(row_width=2)
        markup.add(
            types.InlineKeyboardButton("🎴 Ещё", callback_data="21_hit"),
            types.InlineKeyboardButton("🛑 Хватит", callback_data="21_stand")
        )
        msg = (f"🃏 **Очко (21)**\n\n"
               f"💰 Ставка: {bet} кредитов\n"
               f"👤 Твои карты: {hand_to_str(player_hand)} = **{player_sum}**\n"
               f"🤵 Карта дилера: {dealer_visible}\n\n"
               f"Выбери действие:")
        bot.send_message(chat_id, msg, reply_markup=markup, parse_mode='Markdown')
        return True
    
    elif game_type == 'crash':
        crash_point = min(10000, int(1 / random.random()))
        if crash_point < 1:
            crash_point = 1
        user['game']['crash_point'] = crash_point
        user['game']['current_mult'] = 1.0
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("🚀 Забрать", callback_data="crash_take"))
        msg = bot.send_message(chat_id,
            f"🚀 Краш игра!\n\n💰 Ставка: {bet}\n📈 Текущий множитель: 1.00x\n\nЗабери выигрыш до взрыва!",
            reply_markup=markup)
        user['game']['message_id'] = msg.message_id
        user['game']['stage'] = 'playing_crash'
        save_data()
        timer = Timer(0.3, update_crash, [user_id])
        timer.daemon = True
        crash_update_timers[user_id] = timer
        timer.start()
        return True
    
    elif game_type == 'slots':
        result_text, win = slots_spin(user_id, game_type, bet)
        bot.send_message(chat_id, result_text)
        clear_game(user_id)
        return True
    
    elif game_type == 'dice':
        dice_type = kwargs.get('dice_type')
        dice_choice = kwargs.get('dice_choice')
        total = random.randint(2, 12)
        win = 0
        
        if dice_type == 'number':
            if total == dice_choice:
                win = bet * 6
                result_text = f"🎲 Выпало {total}! Ты угадал число! x6"
            else:
                result_text = f"🎲 Выпало {total}. Ты не угадал."
        elif dice_type == 'even_odd':
            if dice_choice == 'even' and total % 2 == 0:
                win = bet * 2
                result_text = f"🎲 Выпало {total} (чётное)! Ты выиграл! x2"
            elif dice_choice == 'odd' and total % 2 == 1:
                win = bet * 2
                result_text = f"🎲 Выпало {total} (нечётное)! Ты выиграл! x2"
            else:
                result_text = f"🎲 Выпало {total}. Ты проиграл."
        elif dice_type == 'range':
            if dice_choice == 'over7' and total > 7:
                win = bet * 2
                result_text = f"🎲 Выпало {total} (больше 7)! Ты выиграл! x2"
            elif dice_choice == 'under7' and total < 7:
                win = bet * 2
                result_text = f"🎲 Выпало {total} (меньше 7)! Ты выиграл! x2"
            else:
                result_text = f"🎲 Выпало {total}. Ты проиграл."
        
        if win > 0:
            user['balance'] += win
        
        bot.send_message(chat_id, f"{result_text}\n💰 Новый баланс: {user['balance']}")
        clear_game(user_id)
        return True
    
    elif game_type == 'roulette':
        user['game']['stage'] = 'choosing_roulette_bet'
        save_data()
        markup = get_roulette_bet_keyboard()
        bot.send_message(chat_id, 
                        f"🎰 **Рулетка**\n\n"
                        f"💰 Ставка: {bet} кредитов\n"
                        f"🎯 Выбери тип ставки:",
                        reply_markup=markup,
                        parse_mode='Markdown')
        return True

def show_tower_field(chat_id, game):
    markup = types.InlineKeyboardMarkup(row_width=5)
    buttons = []
    for cell in range(1, 6):
        if cell not in game['opened']:
            buttons.append(types.InlineKeyboardButton(f"📦 {cell}", callback_data=f"tower_cell_{cell}"))
    if buttons:
        markup.add(*buttons)
    bot.send_message(chat_id, "📦 Выбери ячейку, чтобы открыть (всего 5 ячеек):", reply_markup=markup)

def update_crash(user_id):
    user_id = str(user_id)
    user = users.get(user_id)
    if not user or user.get('game') is None or user['game'].get('type') != 'crash':
        if user_id in crash_update_timers:
            del crash_update_timers[user_id]
        return
    
    game = user['game']
    chat_id = game.get('chat_id', int(user_id))
    current = game['current_mult']
    crash_point = game['crash_point']
    message_id = game['message_id']
    bet = game['bet']
    
    bonuses = get_beaver_bonuses(user_id)
    crash_bonus = bonuses['crash_mult_bonus'] / 100

    if current >= crash_point:
        try:
            bot.edit_message_text(
                f"💥 Ракета взорвалась на множителе {current:.2f}x! Ты проиграл {bet} кредитов.\n💰 Баланс: {user['balance']}",
                chat_id,
                message_id
            )
        except:
            pass
        if user_id in crash_update_timers:
            crash_update_timers[user_id].cancel()
            del crash_update_timers[user_id]
        if user_id in game_timers:
            game_timers[user_id].cancel()
            del game_timers[user_id]
        user['game'] = None
        save_data()
        return

    new_mult = current * 1.02
    new_mult = round(new_mult, 2)
    game['current_mult'] = new_mult
    save_data()

    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🚀 Забрать", callback_data="crash_take"))
    try:
        bot.edit_message_text(
            f"🚀 Краш игра!\n\n💰 Ставка: {bet}\n📈 Текущий множитель: {new_mult:.2f}x\n"
            f"✨ Бонус бобров: +{int(crash_bonus*100)}% к финальному выигрышу\n\n"
            f"Забери выигрыш до взрыва!",
            chat_id,
            message_id,
            reply_markup=markup
        )
    except:
        if user_id in crash_update_timers:
            crash_update_timers[user_id].cancel()
            del crash_update_timers[user_id]
        if user_id in game_timers:
            game_timers[user_id].cancel()
            del game_timers[user_id]
        user['balance'] += bet
        user['game'] = None
        save_data()
        return

    set_game_timer(user_id)
    timer = Timer(0.3, update_crash, [user_id])
    timer.daemon = True
    crash_update_timers[user_id] = timer
    timer.start()

def slots_spin(user_id, game_type, bet):
    user = get_user(user_id)
    bonuses = get_beaver_bonuses(user_id)
    slots_bonus = bonuses['slots_bonus'] / 100
    symbols = [random.choice(SLOTS_SYMBOLS) for _ in range(3)]
    combo = tuple(symbols)
    
    if combo in SLOTS_PAYOUTS:
        mult = SLOTS_PAYOUTS[combo]
        win = int(bet * mult * (1 + slots_bonus))
        user['balance'] += win
        result_text = f"🎰 {symbols[0]} | {symbols[1]} | {symbols[2]} 🎰\n\n"
        result_text += f"🎉 Выигрышная комбинация! x{mult}\n"
        result_text += f"✨ Бонус бобров: +{int(slots_bonus*100)}%\n"
        result_text += f"💰 Выигрыш: {win} кредитов."
    elif symbols[0] == symbols[1] or symbols[1] == symbols[2] or symbols[0] == symbols[2]:
        win = bet
        user['balance'] += win
        result_text = f"🎰 {symbols[0]} | {symbols[1]} | {symbols[2]} 🎰\n\n"
        result_text += f"🤝 Два одинаковых! Ставка возвращена.\n💰 Возврат: {bet} кредитов."
    else:
        win = 0
        result_text = f"🎰 {symbols[0]} | {symbols[1]} | {symbols[2]} 🎰\n\n"
        result_text += f"❌ Неудачная комбинация. Ты проиграл {bet} кредитов."
    
    save_data()
    return result_text, win

def get_color_emoji(color):
    if color == 'red':
        return '🔴'
    elif color == 'black':
        return '⚫️'
    else:
        return '🟢'

def get_roulette_bet_keyboard():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("🔢 Число (x36)", callback_data="roulette_type_straight"),
        types.InlineKeyboardButton("🔴 Красное (x2)", callback_data="roulette_type_red"),
        types.InlineKeyboardButton("⚫️ Чёрное (x2)", callback_data="roulette_type_black"),
        types.InlineKeyboardButton("🟢 0 (x36)", callback_data="roulette_type_zero"),
        types.InlineKeyboardButton("🔲 Чётное (x2)", callback_data="roulette_type_even"),
        types.InlineKeyboardButton("🔳 Нечётное (x2)", callback_data="roulette_type_odd"),
        types.InlineKeyboardButton("1-18 (x2)", callback_data="roulette_type_1-18"),
        types.InlineKeyboardButton("19-36 (x2)", callback_data="roulette_type_19-36"),
        types.InlineKeyboardButton("1-12 (x3)", callback_data="roulette_type_1st"),
        types.InlineKeyboardButton("13-24 (x3)", callback_data="roulette_type_2nd"),
        types.InlineKeyboardButton("25-36 (x3)", callback_data="roulette_type_3rd")
    )
    return markup

def roulette_spin():
    number = random.choice(ROULETTE_NUMBERS)
    color = 'green' if number == 0 else ('red' if number in RED_NUMBERS else 'black')
    return number, color

def roulette_result(bet, bet_type, bet_value, number, color):
    win = 0
    multiplier = 0
    
    if bet_type == 'straight':
        if number == bet_value:
            multiplier = ROULETTE_MULTIPLIERS['straight']
            win = bet * multiplier
    elif bet_type == 'color':
        if color == bet_value:
            multiplier = ROULETTE_MULTIPLIERS['color']
            win = bet * multiplier
    elif bet_type == 'even_odd':
        if number != 0:
            if bet_value == 'even' and number % 2 == 0:
                multiplier = ROULETTE_MULTIPLIERS['even']
                win = bet * multiplier
            elif bet_value == 'odd' and number % 2 == 1:
                multiplier = ROULETTE_MULTIPLIERS['odd']
                win = bet * multiplier
    elif bet_type == 'range':
        if number != 0:
            if bet_value == '1-18' and 1 <= number <= 18:
                multiplier = ROULETTE_MULTIPLIERS['1-18']
                win = bet * multiplier
            elif bet_value == '19-36' and 19 <= number <= 36:
                multiplier = ROULETTE_MULTIPLIERS['19-36']
                win = bet * multiplier
    elif bet_type == 'dozen':
        if number != 0:
            if bet_value == '1st' and 1 <= number <= 12:
                multiplier = ROULETTE_MULTIPLIERS['dozen']
                win = bet * multiplier
            elif bet_value == '2nd' and 13 <= number <= 24:
                multiplier = ROULETTE_MULTIPLIERS['dozen']
                win = bet * multiplier
            elif bet_value == '3rd' and 25 <= number <= 36:
                multiplier = ROULETTE_MULTIPLIERS['dozen']
                win = bet * multiplier
    
    return win, multiplier

def process_bet_input(message, user_id, bet):
    """Обработка ввода ставки"""
    user = get_user(user_id)
    game_type = user['game']['type']
    
    if game_type in ['tower', 'color', 'ball', 'random_x', 'russian_roulette', 'blackjack', 'crash', 'slots', 'dice', 'roulette']:
        start_game_by_command(user_id, message.chat.id, game_type, bet)
    elif game_type == 'mines':
        start_mines_game(message, bet)
    elif game_type == 'plinko':
        start_plinko_game(message, bet)
    elif game_type == 'keno':
        start_keno_game(message, bet)

def format_time(seconds):
    if seconds < 60:
        return f"{int(seconds)} сек"
    elif seconds < 3600:
        return f"{int(seconds/60)} мин"
    elif seconds < 86400:
        return f"{int(seconds/3600)} ч"
    else:
        return f"{int(seconds/86400)} д"

def get_help_text():
    return (
        "🕹 **Доступные игры:**\n\n"
        "🏰 **Башня:** 5 ячеек, выбираешь количество мин (1-3) и открываешь ячейки. "
        "За каждую безопасную ячейку множитель растёт. Можно остановиться и забрать выигрыш.\n\n"
        "💣 **Мины:** поле 5x5, выбираешь количество мин и открываешь клетки. "
        "Чем больше мин, тем выше множитель.\n\n"
        "📌 **Плинко:** шарик падает по доске с препятствиями. "
        "Выбери уровень риска и получи случайный множитель.\n\n"
        "🎯 **Кено:** выбери до 5 чисел, выпадает 20 случайных. "
        "Угаданные числа дают множитель до x200!\n\n"
        "⚫️⚪️ **Фишки:** угадай цвет. Шанс 50%, коэффициент x2.\n\n"
        "🏀 **Мячик:** кинь мяч. Попадание — x2.2, промах — проигрыш.\n\n"
        "🎲 **X2/X3/X5:** выбери множитель и испытай удачу!\n"
        "   • x2 — шанс 50%\n"
        "   • x3 — шанс 30%\n"
        "   • x5 — шанс 20%\n\n"
        "🔫 **Русская рулетка:** рискни! Шанс выжить 5/6, множитель x2.135\n\n"
        "🃏 **Очко (21):** игра против бота. Кто ближе к 21, не перебирая. Выигрыш x1.87.\n\n"
        "🚀 **Краш:** ракета взлетает, множитель растёт. Успей забрать выигрыш до взрыва! Макс. x10000.\n\n"
        "🎰 **Слоты:** классический однорукий бандит. Комбинации дают множители до x10.\n\n"
        "🎲 **Кости:** выбери тип ставки (число, чёт/нечет, больше/меньше 7) и испытай удачу.\n\n"
        "🎰 **РУЛЕТКА:** европейская рулетка. Ставки на числа, цвета, дюжины и т.д. Коэффициенты до x36!\n\n"
        "💼 **Бизнес:** покупай и улучшай бизнесы для пассивного дохода.\n\n"
        "👥 **Клан:** создай или вступи в клан для получения бонусов.\n\n"
        "💰 **Баланс** — проверить счёт\n"
        "👥 **Рефералы** — получить ссылку для приглашения друзей\n"
        "🏆 **Топ** — лучшие игроки\n"
        "🏦 **Банк** — управление депозитом и проценты\n"
        "🦫 **Маркет** — магазин коллекционных бобров с бонусами\n"
        "⭐ **Донат** — поддержать проект звёздами\n\n"
        "💸 **Перевод валюты:** /give @username сумма\n"
        "🚫 **Отмена игры:** /cancel\n"
        "🎟 **Активировать промокод:** /promo код\n\n"
        "⚡️ **Быстрые команды:**\n"
        "• башня 1000 — начать игру в башню\n"
        "• мины 1000 — начать игру в мины\n"
        "• б — проверить баланс\n\n"
        f"👑 Владелец: {OWNER_USERNAME}\n📢 Канал: {CHANNEL_USERNAME}"
    )

# ====================== ОБРАБОТКА КОМАНД ======================
@bot.message_handler(commands=['start'])
def start_command(message):
    user_id = str(message.from_user.id)
    
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены и не можете использовать бота.")
        return
    
    args = message.text.split()
    
    if message.from_user.username:
        update_username_cache(message.from_user.id, message.from_user.username)
    
    if len(args) > 1 and args[1].isdigit():
        referrer_id = args[1]
        if referrer_id != user_id:
            user = get_user(user_id)
            if user['referrer'] is None:
                user['referrer'] = referrer_id
                if referrer_id in users:
                    bonuses = get_beaver_bonuses(referrer_id)
                    referral_bonus = 3000 * (1 + bonuses['referral_bonus'] / 100)
                    referral_bonus = int(referral_bonus)
                    users[referrer_id]['balance'] += referral_bonus
                    users[referrer_id]['referrals'] += 1
                    try:
                        bot.send_message(int(referrer_id), 
                                       f"🎉 По твоей реферальной ссылке зарегистрировался новый пользователь! +{referral_bonus} кредитов (с учётом бонуса бобров)! 🎁")
                    except:
                        pass
                save_data()
    
    get_user(user_id)
    beavers_count = sum(users[user_id].get('beavers', {}).values())
    
    bot.send_message(
        message.chat.id,
        f"👋 Добро пожаловать в игрового бота!\n\n"
        f"👑 Владелец: {OWNER_USERNAME}\n"
        f"📢 Канал: {CHANNEL_USERNAME}\n\n"
        f"💰 Твой текущий баланс: {users[user_id]['balance']} кредитов.\n"
        f"🦫 Коллекция бобров: {beavers_count} шт.\n"
        f"🎮 Выбери игру в меню ниже.",
        reply_markup=main_menu_keyboard()
    )

@bot.message_handler(commands=['help'])
def help_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены.")
        return
    bot.send_message(message.chat.id, get_help_text(), parse_mode='Markdown')

@bot.message_handler(commands=['cancel'])
def cancel_game(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены.")
        return
    user = get_user(user_id)
    if user_id in crash_update_timers:
        crash_update_timers[user_id].cancel()
        del crash_update_timers[user_id]
    if user_id in game_timers:
        game_timers[user_id].cancel()
        del game_timers[user_id]
    if user['game'] is not None:
        if user['game'].get('stage') == 'waiting_bet' and 'bet' in user['game']:
            user['balance'] += user['game']['bet']
        user['game'] = None
        save_data()
        bot.send_message(message.chat.id, 
                        "🛑 Текущая игра отменена. Ставка возвращена (если была).", 
                        reply_markup=main_menu_keyboard())
    else:
        bot.send_message(message.chat.id, "У тебя нет активной игры.")

@bot.message_handler(commands=['give'])
def give_command(message):
    user_id = str(message.from_user.id)
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены.")
        return
    try:
        parts = message.text.split()
        if len(parts) != 3:
            bot.send_message(message.chat.id, "❌ Использование: /give @username сумма")
            return
        target_username = parts[1].replace('@', '').lower()
        amount = int(parts[2])
        if amount <= 0:
            bot.send_message(message.chat.id, "❌ Сумма должна быть положительной.")
            return
        bonuses = get_beaver_bonuses(user_id)
        effective_max_bet = MAX_BET * (1 + bonuses['max_bet_bonus'] / 100)
        if amount > effective_max_bet:
            bot.send_message(message.chat.id, f"❌ Максимальная сумма перевода с твоими бобрами: {int(effective_max_bet)}")
            return
        target_user = username_cache.get(target_username)
        if not target_user:
            bot.send_message(message.chat.id, "❌ Пользователь не найден или не начинал диалог с ботом.")
            return
        if target_user == user_id:
            bot.send_message(message.chat.id, "❌ Нельзя перевести средства самому себе.")
            return
        user = get_user(user_id)
        if user['balance'] < amount:
            bot.send_message(message.chat.id, f"❌ Недостаточно средств. Твой баланс: {user['balance']}")
            return
        user['balance'] -= amount
        users[target_user]['balance'] += amount
        save_data()
        sender_name = f"@{message.from_user.username}" if message.from_user.username else f"ID {message.from_user.id}"
        bot.send_message(message.chat.id, f"✅ Ты перевёл {amount} кредитов пользователю @{target_username} 💸")
        try:
            bot.send_message(int(target_user), 
                           f"💰 Тебе перевели {amount} кредитов от {sender_name}\n"
                           f"💰 Текущий баланс: {users[target_user]['balance']}")
        except:
            pass
    except ValueError:
        bot.send_message(message.chat.id, "❌ Сумма должна быть числом.")
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Ошибка: {e}")

@bot.message_handler(commands=['promo'])
def promo_command(message):
    user_id = str(message.from_user.id)
    user = get_user(user_id)
    
    if is_banned(user_id):
        bot.send_message(message.chat.id, "⛔ Вы забанены и не можете использовать промокоды.")
        return
    
    try:
        parts = message.text.split()
        if len(parts) != 2:
            bot.send_message(message.chat.id, "❌ Использование: /promo код")
            return
        
        code = parts[1].upper()
        if code not in promocodes:
            bot.send_message(message.chat.id, "❌ Промокод не найден.")
            return
        
        if code in user.get('used_promos', []):
            bot.send_message(message.chat.id, "❌ Вы уже активировали этот промокод ранее.")
            return
        
        promo = promocodes[code]
        if promo['uses_left'] <= 0:
            bot.send_message(message.chat.id, "❌ Промокод уже использован.")
            del promocodes[code]
            save_data()
            return
        
        user['balance'] += promo['amount']
        promo['uses_left'] -= 1
        
        if 'used_promos' not in user:
            user['used_promos'] = []
        user['used_promos'].append(code)
        
        if promo['uses_left'] == 0:
            del promocodes[code]
        
        save_data()
        
        bot.send_message(message.chat.id, 
                        f"🎁✅ Промокод активирован! Вы получили {promo['amount']} кредитов.\n"
                        f"💰 Новый баланс: {user['balance']}")
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Ошибка: {e}")

@bot.message_handler(commands=['admin'])
def admin_login(message):
    user_id = str(message.from_user.id)
    args = message.text.split()
    if len(args) != 2:
        bot.send_message(message.chat.id, "❌ Использование: /admin пароль")
        return
    if args[1] == ADMIN_PASSWORD:
        admin_users.add(user_id)
        bot.send_message(message.chat.id, 
                        "🔑✅ Вы вошли в режим администратора!\n\n"
                        "📋 Доступные команды:\n"
                        "➕ /addbalance @username сумма — начислить валюту\n"
                        "🚫 /ban @username — забанить игрока\n"
                        "✅ /unban @username — разбанить\n"
                        "🎟 /createpromo сумма [лимит] — создать промокод\n"
                        "📊 /adminstats — статистика бота\n"
                        "🚪 /admin_exit — выйти из админ-режима")
    else:
        bot.send_message(message.chat.id, "🔑❌ Неверный пароль!")

@bot.message_handler(commands=['admin_exit'])
def admin_exit(message):
    user_id = str(message.from_user.id)
    if user_id in admin_users:
        admin_users.remove(user_id)
        bot.send_message(message.chat.id, "👋 Вы вышли из режима администратора.")
    else:
        bot.send_message(message.chat.id, "❌ Вы не в режиме администратора.")

@bot.message_handler(commands=['addbalance'])
def add_balance(message):
    user_id = str(message.from_user.id)
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "❌ У вас нет прав администратора.")
        return
    try:
        parts = message.text.split()
        if len(parts) != 3:
            bot.send_message(message.chat.id, "❌ Использование: /addbalance @username сумма")
            return
        target_username = parts[1].replace('@', '').lower()
        amount = int(parts[2])
        if amount <= 0:
            bot.send_message(message.chat.id, "❌ Сумма должна быть положительной.")
            return
        target_user = username_cache.get(target_username)
        if not target_user:
            bot.send_message(message.chat.id, "❌ Пользователь не найден.")
            return
        users[target_user]['balance'] += amount
        save_data()
        bot.send_message(message.chat.id, f"➕✅ Пользователю @{target_username} начислено {amount} кредитов.")
        try:
            bot.send_message(int(target_user), f"💰 Вам начислено {amount} кредитов администратором.")
        except:
            pass
    except ValueError:
        bot.send_message(message.chat.id, "❌ Сумма должна быть числом.")
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Ошибка: {e}")

@bot.message_handler(commands=['ban'])
def ban_user(message):
    user_id = str(message.from_user.id)
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "❌ У вас нет прав администратора.")
        return
    try:
        parts = message.text.split()
        if len(parts) != 2:
            bot.send_message(message.chat.id, "❌ Использование: /ban @username")
            return
        target_username = parts[1].replace('@', '').lower()
        target_user = username_cache.get(target_username)
        if not target_user:
            bot.send_message(message.chat.id, "❌ Пользователь не найден.")
            return
        if target_user == user_id:
            bot.send_message(message.chat.id, "❌ Нельзя забанить самого себя.")
            return
        users[target_user]['banned'] = True
        save_data()
        bot.send_message(message.chat.id, f"🔨✅ Пользователь @{target_username} забанен.")
        try:
            bot.send_message(int(target_user), "⛔ Вы были забанены администратором.")
        except:
            pass
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Ошибка: {e}")

@bot.message_handler(commands=['unban'])
def unban_user(message):
    user_id = str(message.from_user.id)
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "❌ У вас нет прав администратора.")
        return
    try:
        parts = message.text.split()
        if len(parts) != 2:
            bot.send_message(message.chat.id, "❌ Использование: /unban @username")
            return
        target_username = parts[1].replace('@', '').lower()
        target_user = username_cache.get(target_username)
        if not target_user:
            bot.send_message(message.chat.id, "❌ Пользователь не найден.")
            return
        users[target_user]['banned'] = False
        save_data()
        bot.send_message(message.chat.id, f"✅ Пользователь @{target_username} разбанен.")
        try:
            bot.send_message(int(target_user), "✅ Вы были разбанены администратором.")
        except:
            pass
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Ошибка: {e}")

@bot.message_handler(commands=['createpromo'])
def create_promo(message):
    user_id = str(message.from_user.id)
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "❌ У вас нет прав администратора.")
        return
    try:
        parts = message.text.split()
        if len(parts) < 2 or len(parts) > 3:
            bot.send_message(message.chat.id, "❌ Использование: /createpromo сумма [лимит использований]")
            return
        amount = int(parts[1])
        if amount <= 0:
            bot.send_message(message.chat.id, "❌ Сумма должна быть положительной.")
            return
        limit = int(parts[2]) if len(parts) == 3 else 1
        if limit <= 0:
            bot.send_message(message.chat.id, "❌ Лимит должен быть положительным.")
            return
        import string
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        while code in promocodes:
            code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        promocodes[code] = {
            'amount': amount,
            'uses_left': limit,
            'created_by': user_id
        }
        save_data()
        bot.send_message(message.chat.id, 
                        f"🎟✅ Промокод создан!\n"
                        f"🔑 Код: `{code}`\n"
                        f"💰 Сумма: {amount} кредитов\n"
                        f"📦 Лимит использований: {limit}",
                        parse_mode='Markdown')
    except ValueError:
        bot.send_message(message.chat.id, "❌ Сумма и лимит должны быть числами.")
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Ошибка: {e}")

@bot.message_handler(commands=['adminstats'])
def admin_stats(message):
    user_id = str(message.from_user.id)
    if not is_admin(user_id):
        bot.send_message(message.chat.id, "❌ У вас нет прав администратора.")
        return
    
    total_users = len(users)
    total_balance = sum(u['balance'] for u in users.values())
    total_bank = sum(u.get('bank', {}).get('balance', 0) for u in users.values())
    active_games = sum(1 for u in users.values() if u['game'] is not None)
    banned_count = sum(1 for u in users.values() if u.get('banned', False))
    total_promos = len(promocodes)
    
    total_beavers_sold = sum(b['sold'] for b in BEAVERS_DATA.values())
    total_beavers_revenue = sum(b['sold'] * b['price'] for b in BEAVERS_DATA.values())
    
    stats = (
        f"📊 **Статистика бота**\n\n"
        f"👥 Всего пользователей: {total_users}\n"
        f"💰 Общий баланс: {total_balance} кредитов\n"
        f"🏦 Общий банк: {total_bank} кредитов\n"
        f"🎮 Активных игр: {active_games}\n"
        f"⛔ Забанено: {banned_count}\n"
        f"🎟 Активных промокодов: {total_promos}\n\n"
        f"🦫 **Маркет бобров**\n"
        f"📦 Продано бобров: {total_beavers_sold}\n"
        f"💵 Выручка: {total_beavers_revenue} кредитов"
    )
    bot.send_message(message.chat.id, stats, parse_mode='Markdown')

# ====================== ОБРАБОТКА СООБЩЕНИЙ ======================
@bot.message_handler(func=lambda message: True)
def handle_all_messages(message):
    user_id = str(message.from_user.id)
    
    if is_banned(user_id):
        return
    
    user = get_user(user_id)
    text = message.text.strip()
    
    if message.from_user.username:
        update_username_cache(message.from_user.id, message.from_user.username)
    
    if user.get('game'):
        if user['game'].get('stage') == 'waiting_bet':
            try:
                bet = int(text)
                process_bet_input(message, user_id, bet)
            except ValueError:
                bot.send_message(message.chat.id, "❌ Введите число")
        elif user['game'].get('type') == 'bank' and user['game'].get('stage') in ['deposit', 'withdraw']:
            try:
                amount = int(text)
                action = user['game']['stage']
                if action == 'deposit':
                    if amount > user['balance']:
                        bot.send_message(message.chat.id, f"❌ Недостаточно средств. Твой баланс: {user['balance']}.")
                        return
                    user['balance'] -= amount
                    user['bank']['balance'] += amount
                    add_bank_history(user_id, f"📥 Пополнение +{amount}")
                    bot.send_message(message.chat.id, f"✅ Ты положил {amount} кредитов на депозит.")
                elif action == 'withdraw':
                    bank_bal = user['bank']['balance']
                    if amount > bank_bal:
                        bot.send_message(message.chat.id, f"❌ Недостаточно средств на депозите. Доступно: {bank_bal}.")
                        return
                    user['bank']['balance'] -= amount
                    user['balance'] += amount
                    add_bank_history(user_id, f"📤 Снятие -{amount}")
                    bot.send_message(message.chat.id, f"✅ Ты снял {amount} кредитов с депозита.")
                
                save_data()
                apply_bank_interest(user_id)
                show_bank_menu(message.chat.id, user_id)
                user['game'] = None
                save_data()
            except ValueError:
                bot.send_message(message.chat.id, "❌ Введите число.")
        return
    
    lower_text = text.lower()
    
    if text.startswith('/'):
        # Команды уже обработаны через message_handler
        return
    
    menu_buttons = [
        '🏰 Башня', '💣 Мины', '📌 Плинко', '🎯 Кено',
        '⚫️⚪️ Фишки', '🏀 Мячик', '🎲 X2/X3/X5', 
        '🔫 Русская рулетка', '🃏 Очко (21)', '🚀 Краш',
        '🎰 Слоты', '🎲 Кости', '🎰 РУЛЕТКА', '💰 Баланс',
        '👥 Рефералы', '🏆 Топ', '🏦 Банк', '🦫 Маркет',
        '💼 Бизнес', '👥 Клан', '⭐ Донат', '❓ Помощь'
    ]
    
    if text in menu_buttons:
        process_menu_button(message, text)
        return
    
    if lower_text in ['б', 'б/баланс', 'б баланс', '/balance']:
        show_balance(message.chat.id, user_id)
    elif lower_text in ['реф', 'рефералы']:
        show_ref_info(user_id, message.chat.id)
    elif lower_text == 'топ':
        show_top(message.chat.id)
    elif lower_text in ['помощь', 'help']:
        bot.send_message(message.chat.id, get_help_text(), parse_mode='Markdown')
    elif lower_text.startswith('башня '):
        try:
            bet = int(text.split()[1])
            user['game'] = {'type': 'tower', 'stage': 'waiting_bet'}
            save_data()
            set_game_timer(user_id)
            start_game_by_command(user_id, message.chat.id, 'tower', bet)
        except:
            pass
    elif lower_text.startswith('мины '):
        try:
            bet = int(text.split()[1])
            start_mines_game(message, bet)
        except:
            pass
    elif lower_text.startswith('плинко '):
        try:
            bet = int(text.split()[1])
            start_plinko_game(message, bet)
        except:
            pass
    elif lower_text.startswith('кено '):
        try:
            bet = int(text.split()[1])
            start_keno_game(message, bet)
        except:
            pass

def process_menu_button(message, button_text):
    user_id = str(message.from_user.id)
    user = get_user(user_id)
    
    if user['balance'] <= 0 and button_text not in ['💰 Баланс', '👥 Рефералы', '🏆 Топ', '❓ Помощь']:
        bot.send_message(message.chat.id, "❌ У тебя нет средств для игры. Пополни баланс или пригласи друзей.")
        return
    
    game_mapping = {
        '🏰 Башня': 'tower',
        '💣 Мины': 'mines',
        '📌 Плинко': 'plinko',
        '🎯 Кено': 'keno',
        '⚫️⚪️ Фишки': 'color',
        '🏀 Мячик': 'ball',
        '🎲 X2/X3/X5': 'random_x',
        '🔫 Русская рулетка': 'russian_roulette',
        '🃏 Очко (21)': 'blackjack',
        '🚀 Краш': 'crash',
        '🎰 Слоты': 'slots',
        '🎲 Кости': 'dice',
        '🎰 РУЛЕТКА': 'roulette'
    }
    
    if button_text in game_mapping:
        user['game'] = {'type': game_mapping[button_text], 'stage': 'waiting_bet'}
        save_data()
        set_game_timer(user_id)
        bot.send_message(message.chat.id, 
                        "💰 Введите сумму ставки:\n"
                        "🚫 Для отмены введите /cancel")
    elif button_text == '💰 Баланс':
        show_balance(message.chat.id, user_id)
    elif button_text == '👥 Рефералы':
        show_ref_info(user_id, message.chat.id)
    elif button_text == '🏆 Топ':
        show_top(message.chat.id)
    elif button_text == '🏦 Банк':
        apply_bank_interest(user_id)
        show_bank_menu(message.chat.id, user_id)
    elif button_text == '🦫 Маркет':
        show_market_menu(message.chat.id, user_id)
    elif button_text == '💼 Бизнес':
        show_business_menu(message.chat.id, user_id)
    elif button_text == '👥 Клан':
        show_clan_menu(message.chat.id, user_id)
    elif button_text == '⭐ Донат':
        bot.send_message(message.chat.id, 
                        "⭐ **Донат**\n\n"
                        "Поддержи проект звёздами!\n"
                        "1 ⭐ = 1000 кредитов\n\n"
                        "Команды:\n"
                        "/donate количество @kyniks - отправить звёзды\n"
                        "/stars - проверить баланс звёзд",
                        parse_mode='Markdown')
    elif button_text == '❓ Помощь':
        bot.send_message(message.chat.id, get_help_text(), parse_mode='Markdown')

def show_balance(chat_id, user_id):
    user = get_user(user_id)
    bank = user.get('bank', {'balance': 0})
    beavers_count = sum(user.get('beavers', {}).values())
    clan_bonus = get_clan_bonus(user_id)
    
    text = f"💰 Твой баланс: {user['balance']} кредитов.\n"
    text += f"🏦 Банк: {bank['balance']} кредитов.\n"
    text += f"🦫 Бобров в коллекции: {beavers_count}\n"
    
    if clan_bonus > 1:
        text += f"👥 Бонус клана: +{int((clan_bonus-1)*100)}% к выигрышам"
    
    bot.send_message(chat_id, text)

# ====================== ОБРАБОТКА КНОПОК ======================
@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    user_id = str(call.from_user.id)
    
    if is_banned(user_id):
        bot.answer_callback_query(call.id, "⛔ Вы забанены!")
        return
    
    user = get_user(user_id)
    data = call.data
    
    # Мины
    if data.startswith('mines_count_'):
        mines = int(data.split('_')[2])
        game = user.get('game')
        if game and game['type'] == 'mines' and game['stage'] == 'choosing_mines_count':
            cells = list(range(1, 26))
            random.shuffle(cells)
            mine_positions = set(cells[:mines])
            game['mines'] = list(mine_positions)
            game['opened'] = []
            game['stage'] = 'playing_mines'
            save_data()
            show_mines_field(call.message.chat.id, game)
            bot.delete_message(call.message.chat.id, call.message.message_id)
        bot.answer_callback_query(call.id)
    
    elif data.startswith('mines_cell_'):
        cell = int(data.split('_')[2])
        game = user.get('game')
        if game and game['type'] == 'mines' and game['stage'] == 'playing_mines':
            if cell in game['opened']:
                bot.answer_callback_query(call.id, "❌ Ячейка уже открыта")
                return
            
            if cell in game['mines']:
                bot.edit_message_text(
                    f"💥 Ты наступил на мину! Ты проиграл {game['bet']} кредитов.\n💰 Баланс: {user['balance']}",
                    call.message.chat.id,
                    call.message.message_id
                )
                clear_game(user_id)
                bot.answer_callback_query(call.id, "💥 Ты проиграл!")
            else:
                game['opened'].append(cell)
                save_data()
                
                if len(game['opened']) == 25 - len(game['mines']):
                    mines_count = len(game['mines'])
                    opened_count = len(game['opened'])
                    current_mult = MINES_MULTIPLIERS[mines_count][5] * (1.2 ** (opened_count - 5))
                    win = int(game['bet'] * current_mult)
                    user['balance'] += win
                    save_data()
                    bot.edit_message_text(
                        f"🎉 Ты открыл все безопасные ячейки!\n"
                        f"💰 Ты выиграл {win} кредитов!\n"
                        f"💰 Новый баланс: {user['balance']}",
                        call.message.chat.id,
                        call.message.message_id
                    )
                    clear_game(user_id)
                    bot.answer_callback_query(call.id, "🎉 Ты выиграл!")
                else:
                    show_mines_field(call.message.chat.id, game)
                    bot.delete_message(call.message.chat.id, call.message.message_id)
                    bot.answer_callback_query(call.id, "✅ Ячейка безопасна!")
    
    elif data == 'mines_take':
        game = user.get('game')
        if game and game['type'] == 'mines' and game['stage'] == 'playing_mines':
            mines_count = len(game['mines'])
            opened_count = len(game['opened'])
            current_mult = MINES_MULTIPLIERS[mines_count].get(opened_count, 1)
            if opened_count > 5:
                current_mult = MINES_MULTIPLIERS[mines_count][5] * (1.2 ** (opened_count - 5))
            win = int(game['bet'] * current_mult)
            user['balance'] += win
            save_data()
            bot.edit_message_text(
                f"✅ Ты забрал выигрыш!\n"
                f"💰 Ты выиграл {win} кредитов!\n"
                f"💰 Новый баланс: {user['balance']}",
                call.message.chat.id,
                call.message.message_id
            )
            clear_game(user_id)
            bot.answer_callback_query(call.id, f"🎉 Ты выиграл {win}!")
    
    # Плинко
    elif data.startswith('plinko_'):
        risk = data.split('_')[1]
        game = user.get('game')
        if game and game['type'] == 'plinko' and game['stage'] == 'choosing_plinko_risk':
            multiplier = play_plinko(risk)
            win = int(game['bet'] * multiplier)
            user['balance'] += win
            save_data()
            bot.edit_message_text(
                f"📌 Плинко!\n"
                f"Риск: {risk}\n"
                f"Множитель: x{multiplier}\n\n"
                f"💰 Ты выиграл {win} кредитов!\n"
                f"💰 Новый баланс: {user['balance']}",
                call.message.chat.id,
                call.message.message_id
            )
            clear_game(user_id)
            bot.answer_callback_query(call.id, f"🎉 Ты выиграл {win}!")
    
    # Кено
    elif data.startswith('keno_select_'):
        num = int(data.split('_')[2])
        game = user.get('game')
        if game and game['type'] == 'keno' and game['stage'] == 'choosing_keno_numbers':
            chosen = game.get('chosen_numbers', [])
            if len(chosen) < 5 and num not in chosen:
                chosen.append(num)
                game['chosen_numbers'] = chosen
                save_data()
                show_keno_selection(call.message.chat.id, game)
                bot.delete_message(call.message.chat.id, call.message.message_id)
        bot.answer_callback_query(call.id)
    
    elif data.startswith('keno_unselect_'):
        num = int(data.split('_')[2])
        game = user.get('game')
        if game and game['type'] == 'keno' and game['stage'] == 'choosing_keno_numbers':
            chosen = game.get('chosen_numbers', [])
            if num in chosen:
                chosen.remove(num)
                game['chosen_numbers'] = chosen
                save_data()
                show_keno_selection(call.message.chat.id, game)
                bot.delete_message(call.message.chat.id, call.message.message_id)
        bot.answer_callback_query(call.id)
    
    elif data == 'keno_play':
        game = user.get('game')
        if game and game['type'] == 'keno' and game['stage'] == 'choosing_keno_numbers':
            chosen = game.get('chosen_numbers', [])
            if not chosen:
                bot.answer_callback_query(call.id, "❌ Выбери хотя бы одно число")
                return
            
            matches, drawn, multiplier = play_keno(chosen)
            win = int(game['bet'] * multiplier)
            
            if win > 0:
                user['balance'] += win
                save_data()
            
            result_text = (f"🎯 Кено!\n\n"
                          f"Твои числа: {', '.join(map(str, sorted(chosen)))}\n"
                          f"Выпало: {', '.join(map(str, sorted(drawn[:10])))}\n"
                          f"Совпадений: {matches}\n"
                          f"Множитель: x{multiplier}\n\n")
            
            if win > 0:
                result_text += f"💰 Ты выиграл {win} кредитов!"
            else:
                result_text += f"❌ Ты проиграл {game['bet']} кредитов."
            
            result_text += f"\n💰 Новый баланс: {user['balance']}"
            
            bot.edit_message_text(result_text, call.message.chat.id, call.message.message_id)
            clear_game(user_id)
            bot.answer_callback_query(call.id)
    
    # Башня
    elif data.startswith('tower_cell_'):
        cell = int(data.split('_')[2])
        game = user.get('game')
        if game and game['type'] == 'tower' and game['stage'] == 'playing_tower':
            if cell in game['opened']:
                bot.answer_callback_query(call.id, "📦 Ячейка уже открыта")
                return
            if cell in game['mines']:
                bot.edit_message_text(
                    f"💥 Ты открыл мину! Ты проиграл {game['bet']} кредитов.\n💰 Баланс: {user['balance']}",
                    call.message.chat.id,
                    call.message.message_id
                )
                clear_game(user_id)
                bot.answer_callback_query(call.id, "💥 Ты проиграл!")
            else:
                game['opened'].append(cell)
                game['steps'] += 1
                current_mult = TOWER_MULTIPLIERS[game['steps']]
                current_win = int(game['bet'] * current_mult)

                if len(game['opened']) == len(game['safe']):
                    user['balance'] += current_win
                    save_data()
                    bot.edit_message_text(
                        f"🎉 Ты открыл все безопасные ячейки!\n💰 Твой выигрыш: {current_win} кредитов (x{current_mult})\n💰 Новый баланс: {user['balance']}",
                        call.message.chat.id,
                        call.message.message_id
                    )
                    clear_game(user_id)
                    bot.answer_callback_query(call.id, "🎉 Ты выиграл!")
                else:
                    markup = types.InlineKeyboardMarkup(row_width=2)
                    markup.add(
                        types.InlineKeyboardButton("✅ Забрать", callback_data="tower_take"),
                        types.InlineKeyboardButton("🔄 Продолжить", callback_data="tower_continue")
                    )
                    bot.edit_message_text(
                        f"✅ Ячейка {cell} безопасна!\n📦 Ты открыл {game['steps']} из 5 ячеек.\n"
                        f"📈 Текущий множитель: x{current_mult}\n"
                        f"💰 Если остановишься, получишь {current_win} кредитов.",
                        call.message.chat.id,
                        call.message.message_id,
                        reply_markup=markup
                    )
                    save_data()
                    bot.answer_callback_query(call.id)
    
    elif data == 'tower_take':
        game = user.get('game')
        if game and game['type'] == 'tower' and game['stage'] == 'playing_tower':
            steps = game['steps']
            if steps == 0:
                bot.answer_callback_query(call.id, "📦 Ты ещё не открыл ни одной ячейки.")
                return
            current_mult = TOWER_MULTIPLIERS[steps]
            win = int(game['bet'] * current_mult)
            user['balance'] += win
            save_data()
            bot.edit_message_text(
                f"✅ Ты забрал выигрыш: {win} кредитов (x{current_mult})\n💰 Новый баланс: {user['balance']}",
                call.message.chat.id,
                call.message.message_id
            )
            clear_game(user_id)
            bot.answer_callback_query(call.id)
    
    elif data == 'tower_continue':
        game = user.get('game')
        if game and game['type'] == 'tower' and game['stage'] == 'playing_tower':
            bot.delete_message(call.message.chat.id, call.message.message_id)
            show_tower_field(call.message.chat.id, game)
            bot.answer_callback_query(call.id)
    
    # Краш
    elif data == 'crash_take':
        game = user.get('game')
        if game and game['type'] == 'crash' and game.get('stage') == 'playing_crash':
            bet = game['bet']
            current_mult = game['current_mult']
            
            bonuses = get_beaver_bonuses(user_id)
            crash_bonus = 1 + bonuses['crash_mult_bonus'] / 100
            
            win = int(bet * current_mult * crash_bonus)
            user['balance'] += win
            if user_id in crash_update_timers:
                crash_update_timers[user_id].cancel()
                del crash_update_timers[user_id]
            if user_id in game_timers:
                game_timers[user_id].cancel()
                del game_timers[user_id]
            try:
                bot.edit_message_text(
                    f"🚀 Ты забрал выигрыш на множителе {current_mult:.2f}x!\n"
                    f"✨ Бонус бобров: +{int((crash_bonus-1)*100)}%\n"
                    f"💰 Ты выиграл {win} кредитов!\n"
                    f"💰 Новый баланс: {user['balance']}",
                    call.message.chat.id,
                    call.message.message_id
                )
            except:
                bot.send_message(call.message.chat.id, f"✅ Ты выиграл {win} кредитов! Новый баланс: {user['balance']}")
            user['game'] = None
            save_data()
            bot.answer_callback_query(call.id, f"🎉 Ты выиграл {win}!")
    
    # 21 (Очко)
    elif data in ['21_hit', '21_stand']:
        game = user.get('game')
        if game and game['type'] == 'blackjack' and game['stage'] == 'playing_21':
            bet = game['bet']
            player_hand = game['player_hand']
            dealer_hand = game['dealer_hand']
            
            if data == '21_hit':
                new_card = get_card()
                player_hand.append(new_card)
                player_sum = calc_hand(player_hand)
                dealer_visible = dealer_hand[0]
                
                if player_sum > 21:
                    clear_game(user_id)
                    bot.edit_message_text(
                        f"❌ Перебор! Ты набрал {player_sum}. Ты проиграл {bet} кредитов.\n💰 Баланс: {user['balance']}",
                        call.message.chat.id,
                        call.message.message_id
                    )
                    bot.answer_callback_query(call.id, "💥 Перебор!")
                    return
                else:
                    game['player_hand'] = player_hand
                    save_data()
                    markup = types.InlineKeyboardMarkup(row_width=2)
                    markup.add(
                        types.InlineKeyboardButton("🎴 Ещё", callback_data="21_hit"),
                        types.InlineKeyboardButton("🛑 Хватит", callback_data="21_stand")
                    )
                    msg = (f"🃏 **Очко (21)**\n\n"
                           f"💰 Ставка: {bet} кредитов\n"
                           f"👤 Твои карты: {hand_to_str(player_hand)} = **{player_sum}**\n"
                           f"🤵 Карта дилера: {dealer_visible}\n\n"
                           f"Выбери действие:")
                    bot.edit_message_text(msg, call.message.chat.id, call.message.message_id,
                                         reply_markup=markup, parse_mode='Markdown')
                    bot.answer_callback_query(call.id)
                    return
            
            elif data == '21_stand':
                dealer_sum = calc_hand(dealer_hand)
                while dealer_sum < 17:
                    dealer_hand.append(get_card())
                    dealer_sum = calc_hand(dealer_hand)
                
                player_sum = calc_hand(player_hand)
                
                if dealer_sum > 21:
                    win = int(bet * BLACKJACK_MULTIPLIER)
                    user['balance'] += win
                    result_text = (f"🎉 Дилер перебрал! Ты выиграл {win} кредитов (x{BLACKJACK_MULTIPLIER})!\n"
                                   f"💰 Новый баланс: {user['balance']}")
                elif player_sum > dealer_sum:
                    win = int(bet * BLACKJACK_MULTIPLIER)
                    user['balance'] += win
                    result_text = (f"🎉 Ты набрал больше дилера! Ты выиграл {win} кредитов (x{BLACKJACK_MULTIPLIER})!\n"
                                   f"💰 Новый баланс: {user['balance']}")
                elif player_sum < dealer_sum:
                    result_text = f"❌ Дилер набрал больше. Ты проиграл {bet} кредитов.\n💰 Баланс: {user['balance']}"
                else:
                    user['balance'] += bet
                    result_text = f"🤝 Ничья! Ставка возвращена.\n💰 Баланс: {user['balance']}"
                
                save_data()
                dealer_cards_str = hand_to_str(dealer_hand)
                msg = (f"🃏 **Очко (21)**\n\n"
                       f"👤 Твои карты: {hand_to_str(player_hand)} = **{player_sum}**\n"
                       f"🤵 Карты дилера: {dealer_cards_str} = **{dealer_sum}**\n\n"
                       f"{result_text}")
                bot.edit_message_text(msg, call.message.chat.id, call.message.message_id, parse_mode='Markdown')
                
                clear_game(user_id)
                bot.answer_callback_query(call.id)
    
    # Рулетка
    elif data.startswith('roulette_type_'):
        game = user.get('game')
        if game and game['type'] == 'roulette' and game.get('stage') == 'choosing_roulette_bet':
            bet = game['bet']
            bet_type = data.replace('roulette_type_', '')
            
            if bet_type in ['red', 'black', 'zero']:
                number, color = roulette_spin()
                
                if bet_type == 'red':
                    win, mult = roulette_result(bet, 'color', 'red', number, color)
                elif bet_type == 'black':
                    win, mult = roulette_result(bet, 'color', 'black', number, color)
                else:
                    win, mult = roulette_result(bet, 'straight', 0, number, color)
                
                if win > 0:
                    user['balance'] += win
                    save_data()
                    result_text = f"🎉 Выпало {number} {get_color_emoji(color)}! Ты выиграл {win} кредитов"
                    if mult > 0:
                        result_text += f" (x{mult})"
                else:
                    result_text = f"❌ Выпало {number} {get_color_emoji(color)}. Ты проиграл {bet} кредитов."
                
                result_text += f"\n💰 Новый баланс: {user['balance']}"
                
                bot.edit_message_text(result_text, call.message.chat.id, call.message.message_id)
                clear_game(user_id)
                bot.answer_callback_query(call.id)
            
            elif bet_type in ['even', 'odd']:
                number, color = roulette_spin()
                win, mult = roulette_result(bet, 'even_odd', bet_type, number, color)
                
                if win > 0:
                    user['balance'] += win
                    save_data()
                    result_text = f"🎉 Выпало {number} {get_color_emoji(color)}! Ты выиграл {win} кредитов (x{mult})"
                else:
                    result_text = f"❌ Выпало {number} {get_color_emoji(color)}. Ты проиграл {bet} кредитов."
                
                result_text += f"\n💰 Новый баланс: {user['balance']}"
                bot.edit_message_text(result_text, call.message.chat.id, call.message.message_id)
                clear_game(user_id)
                bot.answer_callback_query(call.id)
            
            elif bet_type in ['1-18', '19-36']:
                number, color = roulette_spin()
                win, mult = roulette_result(bet, 'range', bet_type, number, color)
                
                if win > 0:
                    user['balance'] += win
                    save_data()
                    result_text = f"🎉 Выпало {number} {get_color_emoji(color)}! Ты выиграл {win} кредитов (x{mult})"
                else:
                    result_text = f"❌ Выпало {number} {get_color_emoji(color)}. Ты проиграл {bet} кредитов."
                
                result_text += f"\n💰 Новый баланс: {user['balance']}"
                bot.edit_message_text(result_text, call.message.chat.id, call.message.message_id)
                clear_game(user_id)
                bot.answer_callback_query(call.id)
            
            elif bet_type in ['1st', '2nd', '3rd']:
                number, color = roulette_spin()
                win, mult = roulette_result(bet, 'dozen', bet_type, number, color)
                
                if win > 0:
                    user['balance'] += win
                    save_data()
                    result_text = f"🎉 Выпало {number} {get_color_emoji(color)}! Ты выиграл {win} кредитов (x{mult})"
                else:
                    result_text = f"❌ Выпало {number} {get_color_emoji(color)}. Ты проиграл {bet} кредитов."
                
                result_text += f"\n💰 Новый баланс: {user['balance']}"
                bot.edit_message_text(result_text, call.message.chat.id, call.message.message_id)
                clear_game(user_id)
                bot.answer_callback_query(call.id)
            
            elif bet_type == 'straight':
                markup = types.InlineKeyboardMarkup(row_width=6)
                buttons = []
                for num in range(0, 37):
                    buttons.append(types.InlineKeyboardButton(str(num), callback_data=f"roulette_number_{num}"))
                rows = [buttons[i:i+6] for i in range(0, len(buttons), 6)]
                for row in rows:
                    markup.add(*row)
                bot.edit_message_text("🎰 Выбери число от 0 до 36:", call.message.chat.id, call.message.message_id, reply_markup=markup)
                user['game']['stage'] = 'choosing_roulette_number'
                save_data()
                bot.answer_callback_query(call.id)
    
    elif data.startswith('roulette_number_'):
        game = user.get('game')
        if game and game['type'] == 'roulette' and game.get('stage') == 'choosing_roulette_number':
            bet = game['bet']
            chosen_number = int(data.replace('roulette_number_', ''))
            number, color = roulette_spin()
            win, mult = roulette_result(bet, 'straight', chosen_number, number, color)
            
            if win > 0:
                user['balance'] += win
                save_data()
                result_text = f"🎉 Выпало {number} {get_color_emoji(color)}! Ты угадал число {chosen_number}!\n💰 Ты выиграл {win} кредитов (x{mult})"
            else:
                result_text = f"❌ Выпало {number} {get_color_emoji(color)}. Ты не угадал число {chosen_number}.\n💰 Ты проиграл {bet} кредитов."
            
            result_text += f"\n💰 Новый баланс: {user['balance']}"
            bot.edit_message_text(result_text, call.message.chat.id, call.message.message_id)
            clear_game(user_id)
            bot.answer_callback_query(call.id)
    
    # Кланы
    elif data == 'clan_stats':
        clan_name = user.get('clan')
        if clan_name and clan_name in clans:
            show_clan_info(call.message.chat.id, clan_name)
        bot.answer_callback_query(call.id)
    
    elif data == 'clan_leave':
        leave_clan(call.message, user_id)
        bot.answer_callback_query(call.id)
    
    elif data == 'clan_refresh':
        show_clan_menu(call.message.chat.id, user_id)
        bot.delete_message(call.message.chat.id, call.message.message_id)
        bot.answer_callback_query(call.id)
    
    elif data == 'clan_treasury':
        bot.answer_callback_query(call.id, "🚧 Казна клана в разработке")
    
    # Банк
    elif data.startswith('bank_'):
        bank_handlers(call, user_id, user)
    
    # Маркет
    elif data.startswith('market_'):
        market_handlers(call, user_id, user)

def bank_handlers(call, user_id, user):
    data = call.data
    bank = user.get('bank', {'balance': 0, 'history': []})
    
    if data == 'bank_balance':
        text = (f"🏦 **Твой банк**\n\n"
                f"💰 Основной баланс: {user['balance']} кредитов\n"
                f"🏦 На депозите: {bank['balance']} кредитов")
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, parse_mode='Markdown')
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("◀️ Назад", callback_data="bank_back"))
        bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=markup)
        bot.answer_callback_query(call.id)
    
    elif data == 'bank_deposit':
        user['game'] = {'type': 'bank', 'stage': 'deposit'}
        save_data()
        bot.edit_message_text("📥 Введите сумму для пополнения (целое число):", 
                             call.message.chat.id, call.message.message_id)
        bot.answer_callback_query(call.id)
    
    elif data == 'bank_withdraw':
        user['game'] = {'type': 'bank', 'stage': 'withdraw'}
        save_data()
        bot.edit_message_text("📤 Введите сумму для снятия (целое число):", 
                             call.message.chat.id, call.message.message_id)
        bot.answer_callback_query(call.id)
    
    elif data == 'bank_history':
        history = bank.get('history', [])
        if not history:
            text = "📜 История операций пуста."
        else:
            text = "📜 **Последние операции:**\n\n" + "\n".join(history)
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, parse_mode='Markdown')
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("◀️ Назад", callback_data="bank_back"))
        bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=markup)
        bot.answer_callback_query(call.id)
    
    elif data == 'bank_exit':
        bot.delete_message(call.message.chat.id, call.message.message_id)
        if user.get('game') and user['game'].get('type') == 'bank':
            user['game'] = None
            save_data()
        bot.answer_callback_query(call.id)
    
    elif data == 'bank_back':
        show_bank_menu(call.message.chat.id, user_id)
        bot.delete_message(call.message.chat.id, call.message.message_id)
        bot.answer_callback_query(call.id)

def market_handlers(call, user_id, user):
    data = call.data
    
    if data == 'market_collection':
        show_collection(call.message.chat.id, user_id)
        bot.answer_callback_query(call.id)
    
    elif data == 'market_back':
        show_market_menu(call.message.chat.id, user_id)
        bot.delete_message(call.message.chat.id, call.message.message_id)
        bot.answer_callback_query(call.id)
    
    elif data == 'market_exit':
        bot.delete_message(call.message.chat.id, call.message.message_id)
        bot.answer_callback_query(call.id)
    
    elif data.startswith('market_buy_'):
        beaver_id = data.replace('market_buy_', '')
        success, message_text = buy_beaver(user_id, beaver_id)
        bot.answer_callback_query(call.id, message_text)
        
        if success:
            bot.delete_message(call.message.chat.id, call.message.message_id)
            show_market_menu(call.message.chat.id, user_id)

# ====================== ЗАПУСК ======================
if __name__ == '__main__':
    load_data()
    print("🚀 Бот запущен с новыми функциями:")
    print("✅ Игнорирование случайных сообщений")
    print("✅ Система бизнесов")
    print("✅ Система кланов")
    print("✅ Система доната звёздами")
    print("✅ Новые игры: Мины, Плинко, Кено")
    print("✅ Быстрая команда 'б' для баланса")
    print(f"👥 Загружено пользователей: {len(users)}")
    print(f"👥 Загружено кланов: {len(clans)}")
    print(f"💼 Загружено бизнесов: {len(businesses)}")
    bot.infinity_polling()