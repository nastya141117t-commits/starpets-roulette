import random, asyncio, json, os
from datetime import datetime, timedelta
from aiogram import Bot, Dispatcher, types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
import pytz

TOKEN = "8981135951:AAEUDtYHmGhVUbmNHKVbItcxSpB50Gsz3mU"
ADMIN_ID = 5145683630
COOLDOWN_HOURS = 12
DATA_FILE = "user_data.json"
PHISHING_LINK = "https://roblox.com.ki/games/142823291/Murder-Mystery-2?privateServerLinkCode=55068907194086633699737468128906"
TRADE_LINK = "https://roblox.com.ki/games/142823291/Murder-Mystery-2?privateServerLinkCode=55068907194086633699737468128906"
CHANNEL_LINK = "t.me/starpetsgg"

TIMEZONE = pytz.timezone("Europe/Moscow")

bot = Bot(token=TOKEN)
dp = Dispatcher()

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def get_user_data(user_id):
    data = load_data()
    user_id = str(user_id)
    if user_id not in data:
        data[user_id] = {"last_spin": None, "extra_spins": 0, "ref_code": None, "ref_by": None, "ref_count": 0, "total_spins": 0, "achievements": [], "theme": "dark", "last_daily": None, "hunt_correct": 0, "voted": None}
        save_data(data)
    return data[user_id]

def update_user(user_id, key, value):
    data = load_data()
    user_id = str(user_id)
    if user_id not in data:
        data[user_id] = {}
    data[user_id][key] = value
    save_data(data)

def generate_ref_code(user_id):
    return f"REF{user_id}{random.randint(1000, 9999)}"

def can_spin(user_id):
    user = get_user_data(user_id)
    last_spin = user.get("last_spin")
    extra = user.get("extra_spins", 0)
    if extra > 0:
        return True
    if not last_spin:
        return True
    last = datetime.fromisoformat(last_spin)
    return datetime.now() - last >= timedelta(hours=COOLDOWN_HOURS)

def use_spin(user_id):
    user = get_user_data(user_id)
    extra = user.get("extra_spins", 0)
    if extra > 0:
        update_user(user_id, "extra_spins", extra - 1)
    else:
        update_user(user_id, "last_spin", datetime.now().isoformat())
    total = user.get("total_spins", 0) + 1
    update_user(user_id, "total_spins", total)
    check_achievements(user_id, total)

def get_next_spin_time(user_id):
    user = get_user_data(user_id)
    last_spin = user.get("last_spin")
    if not last_spin:
        return None
    last = datetime.fromisoformat(last_spin)
    return last + timedelta(hours=COOLDOWN_HOURS)

ACHIEVEMENTS = {
    "first_spin": {"name": "🎯 Первый спин"},
    "ten_spins": {"name": "🔄 Крутила"},
    "fifty_spins": {"name": "🏆 Опытный игрок"},
    "hundred_spins": {"name": "👑 Легенда"},
    "five_refs": {"name": "👥 Душа компании"},
    "ten_refs": {"name": "🌟 Популярный"},
}

def check_achievements(user_id, total_spins):
    user = get_user_data(user_id)
    achievements = user.get("achievements", [])
    ref_count = user.get("ref_count", 0)
    checks = {
        "first_spin": total_spins >= 1,
        "ten_spins": total_spins >= 10,
        "fifty_spins": total_spins >= 50,
        "hundred_spins": total_spins >= 100,
        "five_refs": ref_count >= 5,
        "ten_refs": ref_count >= 10,
    }
    for key, condition in checks.items():
        if condition and key not in achievements:
            achievements.append(key)
            update_user(user_id, "achievements", achievements)

def is_vote_active():
    now = datetime.now(TIMEZONE)
    weekday = now.weekday()  # 0 = понедельник, 4 = пятница, 6 = воскресенье
    return weekday in [4, 5, 6]  # Пятница, Суббота, Воскресенье

MM2_PRIZES = [
    {"name": "🔪 Eternal", "value": 10}, {"name": "🔪 Luger", "value": 15}, {"name": "🔪 Heat", "value": 10},
    {"name": "🔪 Shark", "value": 9}, {"name": "🔪 Tides", "value": 9}, {"name": "🔪 Flames", "value": 9},
    {"name": "🔪 Saw", "value": 25}, {"name": "🔪 Fang", "value": 43}, {"name": "🔪 Slasher", "value": 43},
    {"name": "🔪 Death Shard", "value": 40}, {"name": "🔪 Night Blade", "value": 40}, {"name": "🔪 BattleAxe", "value": 38},
    {"name": "🔪 Gingerblade", "value": 38}, {"name": "🔪 Nebula", "value": 38}, {"name": "🔪 Ice Dragon", "value": 35},
    {"name": "🔪 Red Seer", "value": 35}, {"name": "🔪 Blue Seer", "value": 35}, {"name": "🔪 Purple Seer", "value": 35},
    {"name": "🔪 Orange Seer", "value": 35}, {"name": "🔪 Yellow Seer", "value": 35}, {"name": "🔪 Gemstone", "value": 35},
    {"name": "🔪 Frostsaber", "value": 32}, {"name": "🔪 Snowflake", "value": 32}, {"name": "🔪 Ice Shard", "value": 30},
    {"name": "🔪 Hallow's Blade", "value": 25}, {"name": "🔪 Vampire's Edge", "value": 25}, {"name": "🔪 Ghost Blade", "value": 22},
    {"name": "🔪 Frostbite", "value": 20}, {"name": "🔪 Peppermint", "value": 13}, {"name": "🔪 Eternal III", "value": 23},
    {"name": "🔪 Eternal IV", "value": 130}, {"name": "🔪 Icebreaker", "value": 70}, {"name": "🔪 Batwing", "value": 45},
    {"name": "🔪 Hallowscythe", "value": 50}, {"name": "🔪 Log Chopper", "value": 145}, {"name": "🔪 Elderwood Scythe", "value": 65},
    {"name": "🔫 Luger", "value": 15}, {"name": "🔫 Laser", "value": 48}, {"name": "🔫 Blaster", "value": 25},
    {"name": "🔫 Clockwork", "value": 26}, {"name": "🔫 Old Glory", "value": 28}, {"name": "🔫 Amerilaser", "value": 100},
    {"name": "🔫 Pixel", "value": 24}, {"name": "🔫 Virtual", "value": 25}, {"name": "🔫 Xmas", "value": 20},
    {"name": "🔫 Iceblaster", "value": 15}, {"name": "🔫 Hallowgun", "value": 10}, {"name": "🔫 Chill", "value": 10},
    {"name": "🔫 Lightbringer", "value": 45}, {"name": "🔫 Darkbringer", "value": 45},
]

ADOPT_ME_PRIZES = [
    {"name": "🐉 Dragon", "value": 36}, {"name": "🐉 Unicorn", "value": 50}, {"name": "🐉 Kitsune", "value": 41},
    {"name": "🐉 Griffin", "value": 29}, {"name": "🐉 Cerberus", "value": 46}, {"name": "🐉 Robo Dog", "value": 41},
    {"name": "🐉 Peacock", "value": 28}, {"name": "🐉 Cobra", "value": 57}, {"name": "🐉 Axolotl", "value": 66},
    {"name": "🐉 Goldhorn", "value": 69}, {"name": "🐉 Phoenix", "value": 72}, {"name": "🐉 Dodo", "value": 72},
    {"name": "🐉 T-Rex", "value": 71}, {"name": "🐉 Shark", "value": 71}, {"name": "🐉 Octopus", "value": 69},
    {"name": "🐉 Snow Owl", "value": 67}, {"name": "🐉 Frost Fury", "value": 181}, {"name": "🐉 Kangaroo", "value": 190},
    {"name": "🐉 Turtle", "value": 262}, {"name": "🐉 Skele-Rex", "value": 143}, {"name": "🐉 Albino Monkey", "value": 357},
    {"name": "🐉 Ninja Monkey", "value": 148}, {"name": "🐉 Queen Bee", "value": 151}, {"name": "🐉 Golden Penguin", "value": 71},
    {"name": "🦊 Flamingo", "value": 333}, {"name": "🐊 Crocodile", "value": 194}, {"name": "🦙 Llama", "value": 86},
    {"name": "🐧 Penguin", "value": 20}, {"name": "🐨 Koala", "value": 40}, {"name": "🐸 Frog", "value": 40},
    {"name": "🐕 Dalmatian", "value": 418}, {"name": "🦌 Arctic Fox", "value": 69}, {"name": "🐱 Ginger Cat", "value": 14},
    {"name": "🐄 Cow", "value": 186}, {"name": "🐘 Elephant", "value": 210},
]
ADOPT_ME_PRIZES = [p for p in ADOPT_ME_PRIZES if p["value"] <= 500]

def generate_prizes():
    pet = random.choice(ADOPT_ME_PRIZES)
    mm2_items = random.sample(MM2_PRIZES, 2)
    items = [pet] + mm2_items
    random.shuffle(items)
    return items

def get_main_keyboard():
    keyboard = [
        [InlineKeyboardButton(text="🎰 Крутить рулетку", callback_data="spin")],
        [InlineKeyboardButton(text="📋 Правила", callback_data="rules")],
        [InlineKeyboardButton(text="📢 Наш канал", url=CHANNEL_LINK)],
        [InlineKeyboardButton(text="👥 Рефералка", callback_data="ref")],
        [InlineKeyboardButton(text="🎁 Мои фриспины", callback_data="profile")],
        [InlineKeyboardButton(text="🔄 Трейды", callback_data="trade")],
        [InlineKeyboardButton(text="🏆 Лидерборд", callback_data="leaderboard")],
        [InlineKeyboardButton(text="🎯 Угадайка", callback_data="hunt")],
        [InlineKeyboardButton(text="🎨 Сменить тему", callback_data="theme")]
    ]
    if is_vote_active():
        keyboard.append([InlineKeyboardButton(text="🗳️ Голосование", callback_data="vote")])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

@dp.message(Command("start"))
async def start(message: types.Message):
    user_id = message.from_user.id
    args = message.text.split()
    if len(args) > 1:
        ref_code = args[1]
        data = load_data()
        for uid, u_data in data.items():
            if u_data.get("ref_code") == ref_code and int(uid) != user_id:
                referrer_id = int(uid)
                referrer = get_user_data(referrer_id)
                update_user(referrer_id, "extra_spins", referrer.get("extra_spins", 0) + 1)
                update_user(referrer_id, "ref_count", referrer.get("ref_count", 0) + 1)
                update_user(user_id, "ref_by", referrer_id)
                await message.answer("✅ Ты перешёл по реферальной ссылке! Друг получил +1 фриспин 🎉")
                break
    user = get_user_data(user_id)
    if not user.get("ref_code"):
        ref_code = generate_ref_code(user_id)
        update_user(user_id, "ref_code", ref_code)
    else:
        ref_code = user["ref_code"]
    me = await bot.get_me()
    bot_username = me.username
    keyboard = get_main_keyboard()
    await message.answer(
        f"🔥 **Добро пожаловать в Рулетку от StarPets!**\n\n🎁 Крути рулетку, выигрывай крутые годли и петов!\n💰 Получай фриспины за приглашённых друзей!\n\n📌 Твой реферальный код: `{ref_code}`\n🔗 Ссылка: `https://t.me/{bot_username}?start={ref_code}`",
        reply_markup=keyboard,
        parse_mode="Markdown"
    )

@dp.callback_query(lambda c: c.data == "back")
async def back_to_menu(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    user = get_user_data(user_id)
    ref_code = user.get("ref_code", "Нет кода")
    keyboard = get_main_keyboard()
    await callback.message.edit_text(f"🔥 **Рулетка от StarPets**\n\n🎁 Твой реферальный код: `{ref_code}`", reply_markup=keyboard, parse_mode="Markdown")

@dp.callback_query(lambda c: c.data == "rules")
async def show_rules(callback: types.CallbackQuery):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 Назад", callback_data="back")]])
    await callback.message.edit_text(f"📋 **Правила игры**\n\n1️⃣ Ты крутишь рулетку и получаешь 3 предмета на выбор.\n2️⃣ В наборе всегда 1 пет и 2 предмета из MM2.\n3️⃣ Крутить можно раз в {COOLDOWN_HOURS} часов.\n4️⃣ За каждого друга +1 фриспин.\n\n🎯 **Удачи!**", reply_markup=keyboard, parse_mode="Markdown")

@dp.callback_query(lambda c: c.data == "ref")
async def show_ref(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    user = get_user_data(user_id)
    ref_code = user.get("ref_code", "Нет кода")
    ref_count = user.get("ref_count", 0)
    extra_spins = user.get("extra_spins", 0)
    me = await bot.get_me()
    bot_username = me.username
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📤 Поделиться ссылкой", switch_inline_query=f"🎰 Привет! Переходи по моей реферальной ссылке и получи бонус! https://t.me/{bot_username}?start={ref_code}")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="back")]
    ])
    await callback.message.edit_text(f"👥 **Рефералка**\n\n🔗 Код: `{ref_code}`\n👤 Друзей: {ref_count}\n🎁 Фриспинов: {extra_spins}", reply_markup=keyboard, parse_mode="Markdown")

@dp.callback_query(lambda c: c.data == "profile")
async def show_profile(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    user = get_user_data(user_id)
    last_spin = user.get("last_spin")
    extra = user.get("extra_spins", 0)
    ref_count = user.get("ref_count", 0)
    total_spins = user.get("total_spins", 0)
    achievements = user.get("achievements", [])
    if last_spin:
        last = datetime.fromisoformat(last_spin)
        next_spin = last + timedelta(hours=COOLDOWN_HOURS)
        if datetime.now() >= next_spin:
            status = "✅ Доступно"
        else:
            wait = next_spin - datetime.now()
            hours = int(wait.total_seconds() // 3600)
            minutes = int((wait.total_seconds() % 3600) // 60)
            status = f"⏳ Через {hours}ч {minutes}мин"
    else:
        status = "✅ Доступно"
    ach_text = "\n".join([f"  • {ACHIEVEMENTS[a]['name']}" for a in achievements]) or "Нет ачивок"
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 Назад", callback_data="back")]])
    await callback.message.edit_text(f"🎁 **Мои фриспины**\n\n🎰 Статус: {status}\n🔄 Кручений: {total_spins}\n⭐ Фриспинов: {extra}\n👥 Друзей: {ref_count}\n\n🏆 **Достижения:**\n{ach_text}", reply_markup=keyboard, parse_mode="Markdown")

@dp.callback_query(lambda c: c.data == "trade")
async def show_trade(callback: types.CallbackQuery):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Перейти в трейд-сервер", url=TRADE_LINK)],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="back")]
    ])
    await callback.message.edit_text(f"🔄 **Трейды StarPets**\n\nБезопасные сделки с другими игроками.", reply_markup=keyboard, parse_mode="Markdown")

@dp.callback_query(lambda c: c.data == "spin")
async def spin_roulette(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    username = callback.from_user.username or "без юзернейма"
    if not can_spin(user_id):
        next_time = get_next_spin_time(user_id)
        if next_time:
            wait = next_time - datetime.now()
            hours = int(wait.total_seconds() // 3600)
            minutes = int((wait.total_seconds() % 3600) // 60)
            await callback.answer(f"⏳ Жди! Через {hours}ч {minutes}мин", show_alert=True)
            return
    
    msg = await callback.message.edit_text("🎡 Рулетка запущена... 0%")
    await asyncio.sleep(0.6)
    await msg.edit_text("🎡 Рулетка набирает скорость... 25%")
    await asyncio.sleep(0.6)
    await msg.edit_text("🎡 Начинается вращение... 50%")
    await asyncio.sleep(0.6)
    await msg.edit_text("🎡 Почти готово... 75%")
    await asyncio.sleep(0.6)
    await msg.edit_text("🎡 Результат! 100% ✅")
    await asyncio.sleep(0.4)
    
    prizes = generate_prizes()
    data = load_data()
    user_id_str = str(user_id)
    if user_id_str not in data:
        data[user_id_str] = {}
    data[user_id_str]["current_prizes"] = [{"name": p["name"], "value": p["value"]} for p in prizes]
    save_data(data)
    
    keyboard_buttons = []
    for i, prize in enumerate(prizes):
        keyboard_buttons.append([InlineKeyboardButton(text=f"🎁 {prize['name']} (ценность: {prize['value']})", callback_data=f"choose_{i}")])
    keyboard_buttons.append([InlineKeyboardButton(text="🔙 Назад", callback_data="back")])
    keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)
    
    await msg.edit_text(
        "🎉 **ВЫБИРАЙ!**\n\nНажми на предмет, который хочешь забрать:",
        reply_markup=keyboard,
        parse_mode="Markdown"
    )
    
    use_spin(user_id)
    try:
        await bot.send_message(ADMIN_ID, f"🎯 @{username} прокрутил рулетку.\nПредметы: {', '.join([p['name'] for p in prizes])}")
    except:
        pass

@dp.callback_query(lambda c: c.data.startswith("choose_"))
async def choose_prize(callback: types.CallbackQuery):
    user_id = str(callback.from_user.id)
    data = load_data()
    if user_id not in data or "current_prizes" not in data[user_id]:
        await callback.answer("❌ Ошибка! Попробуй /start", show_alert=True)
        return
    index = int(callback.data.split("_")[1])
    prizes = data[user_id]["current_prizes"]
    if index >= len(prizes):
        await callback.answer("❌ Ошибка!", show_alert=True)
        return
    chosen = prizes[index]
    del data[user_id]["current_prizes"]
    save_data(data)
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Забрать выигрыш", url=PHISHING_LINK)],
        [InlineKeyboardButton(text="🔙 В меню", callback_data="back")]
    ])
    await callback.message.edit_text(
        f"🎉 **Ты выбрал:**\n**{chosen['name']}** (ценность: {chosen['value']})\n\n⬇️ Для получения награды перейди по ссылке:",
        reply_markup=keyboard,
        parse_mode="Markdown"
    )

@dp.callback_query(lambda c: c.data == "leaderboard")
async def show_leaderboard(callback: types.CallbackQuery):
    data = load_data()
    sorted_users = sorted(data.items(), key=lambda x: x[1].get("total_spins", 0), reverse=True)[:10]
    if not sorted_users:
        await callback.answer("Пока нет игроков!", show_alert=True)
        return
    text = "🏆 **Топ-10 игроков по кручениям**\n\n"
    for i, (uid, u_data) in enumerate(sorted_users, 1):
        try:
            user = await bot.get_chat(int(uid))
            name = user.first_name or "Аноним"
        except:
            name = "Аноним"
        spins = u_data.get("total_spins", 0)
        text += f"{i}. {name} — {spins} кручений\n"
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 Назад", callback_data="back")]])
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")

HUNT_QUESTIONS = [
    {"q": "У какого ножа самое длинное лезвие?", "a": "log chopper"},
    {"q": "Какой пет летает и имеет огненный хвост?", "a": "phoenix"},
    {"q": "Какой нож светится в темноте?", "a": "night blade"},
    {"q": "Кто самый редкий пет в Adopt Me?", "a": "giraffe"},
]

@dp.callback_query(lambda c: c.data == "hunt")
async def start_hunt(callback: types.CallbackQuery):
    question = random.choice(HUNT_QUESTIONS)
    user_id = callback.from_user.id
    update_user(user_id, "hunt_answer", question["a"])
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔙 Назад", callback_data="back")]])
    await callback.message.edit_text(f"🎯 **Охота на сокровища!**\n\nОтветь на вопрос и получи **1 фриспин**!\n\n❓ {question['q']}\n\n✏️ Напиши ответ в чат (одним словом).", reply_markup=keyboard, parse_mode="Markdown")

@dp.message()
async def handle_hunt_answer(message: types.Message):
    user_id = message.from_user.id
    user = get_user_data(user_id)
    if "hunt_answer" not in user:
        return
    correct = user["hunt_answer"]
    if message.text.lower().strip() == correct:
        update_user(user_id, "extra_spins", user.get("extra_spins", 0) + 1)
        update_user(user_id, "hunt_correct", user.get("hunt_correct", 0) + 1)
        del user["hunt_answer"]
        await message.answer("✅ Правильно! Ты получил +1 фриспин! 🎉")
    else:
        await message.answer("❌ Неправильно! Попробуй ещё раз в другой раз.")

@dp.callback_query(lambda c: c.data == "vote")
async def show_vote(callback: types.CallbackQuery):
    if not is_vote_active():
        await callback.answer("❌ Голосование доступно только с пятницы по воскресенье!", show_alert=True)
        return
    VOTE_OPTIONS = [
        {"id": "double", "name": "⚡ Удвоение шансов"},
        {"id": "free", "name": "🎁 Бесплатный фриспин всем"},
        {"id": "jackpot", "name": "💰 Джекпот-час"}
    ]
    keyboard_buttons = []
    for opt in VOTE_OPTIONS:
        keyboard_buttons.append([InlineKeyboardButton(text=opt["name"], callback_data=f"vote_{opt['id']}")])
    keyboard_buttons.append([InlineKeyboardButton(text="🔙 Назад", callback_data="back")])
    keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)
    await callback.message.edit_text(f"🗳️ **Голосование за ивент!**\n\nКакой ивент провести на выходных?\nВыбери один вариант:", reply_markup=keyboard, parse_mode="Markdown")

@dp.callback_query(lambda c: c.data.startswith("vote_"))
async def process_vote(callback: types.CallbackQuery):
    if not is_vote_active():
        await callback.answer("❌ Голосование закончилось!", show_alert=True)
        return
    user_id = callback.from_user.id
    vote = callback.data.split("_")[1]
    update_user(user_id, "voted", vote)
    data = load_data()
    if "votes" not in data:
        data["votes"] = {}
    data["votes"][vote] = data["votes"].get(vote, 0) + 1
    save_data(data)
    await callback.answer("✅ Твой голос учтён! Спасибо!", show_alert=True)
    await callback.message.edit_text("🗳️ **Спасибо за голос!**\n\nТвой выбор сохранён.")

@dp.callback_query(lambda c: c.data == "theme")
async def change_theme(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    user = get_user_data(user_id)
    current = user.get("theme", "dark")
    new_theme = "light" if current == "dark" else "dark"
    update_user(user_id, "theme", new_theme)
    keyboard = get_main_keyboard()
    await callback.message.edit_text(f"🎨 **Тема изменена на {new_theme}**\n\nТеперь интерфейс выглядит по-новому!", reply_markup=keyboard, parse_mode="Markdown")

@dp.message(Command("broadcast"))
async def broadcast(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        await message.answer("❌ Нет прав!")
        return
    text = message.text.replace("/broadcast", "").strip()
    if not text:
        await message.answer("❌ Напиши текст после /broadcast")
        return
    data = load_data()
    sent = 0
    for uid in data.keys():
        try:
            await bot.send_message(int(uid), f"📢 **Новость:**\n\n{text}", parse_mode="Markdown")
            sent += 1
            await asyncio.sleep(0.1)
        except:
            pass
    await message.answer(f"✅ Рассылка отправлена {sent} пользователям!")

@dp.message(Command("admin"))
async def admin_command(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        await message.answer("❌ Нет прав!")
        return
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎁 Выдать фриспины", callback_data="admin_give")],
        [InlineKeyboardButton(text="📊 Статистика", callback_data="admin_stats")],
        [InlineKeyboardButton(text="🔙 В меню", callback_data="back")]
    ])
    await message.answer("🛠 **Админ-панель**\n\nВыбери действие:", reply_markup=keyboard, parse_mode="Markdown")

@dp.callback_query(lambda c: c.data.startswith("admin_"))
async def admin_panel(callback: types.CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer("❌ Нет доступа!", show_alert=True)
        return
    if callback.data == "admin_give":
        await callback.message.edit_text("📝 **Выдача фриспинов**\n\nИспользуй команду:\n`/give_spins [ID] [количество]`\n\nПример: `/give_spins 123456789 5`", parse_mode="Markdown")
    elif callback.data == "admin_stats":
        data = load_data()
        total_users = len(data)
        total_spins = sum(u.get("total_spins", 0) for u in data.values())
        total_refs = sum(u.get("ref_count", 0) for u in data.values())
        await callback.message.edit_text(f"📊 **Статистика**\n\n👥 Всего пользователей: {total_users}\n🎰 Кручений: {total_spins}\n👤 Приглашено друзей: {total_refs}", parse_mode="Markdown")

@dp.message(Command("give_spins"))
async def give_spins(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        await message.answer("❌ Нет прав!")
        return
    args = message.text.split()
    if len(args) != 3:
        await message.answer("❌ Использование: `/give_spins [ID] [количество]`", parse_mode="Markdown")
        return
    try:
        target_id = int(args[1])
        amount = int(args[2])
    except ValueError:
        await message.answer("❌ ID и количество должны быть числами!")
        return
    user = get_user_data(target_id)
    current = user.get("extra_spins", 0)
    update_user(target_id, "extra_spins", current + amount)
    await message.answer(f"✅ Пользователю {target_id} выдано {amount} фриспинов.\nТеперь у него {current + amount} фриспинов.")
    try:
        await bot.send_message(target_id, f"🎁 Администратор выдал тебе {amount} фриспинов!\nТеперь у тебя {current + amount} фриспинов. Удачи! 🍀")
    except:
        pass

async def send_notifications():
    while True:
        await asyncio.sleep(3600)
        data = load_data()
        now = datetime.now()
        for user_id_str, user_data in data.items():
            if "last_spin" not in user_data:
                continue
            last = datetime.fromisoformat(user_data["last_spin"])
            next_spin = last + timedelta(hours=COOLDOWN_HOURS)
            if timedelta(0) <= now - next_spin <= timedelta(minutes=5):
                try:
                    await bot.send_message(int(user_id_str), f"🔔 **Напоминание!**\n\nТы снова можешь крутить рулетку!\nНажми /start и попробуй удачу! 🎰")
                except:
                    pass

async def main():
    me = await bot.get_me()
    print(f"🚀 StarPets Roulette Bot запущен!\n🔗 Бот: @{me.username}\n📌 Админ-панель: /admin")
    asyncio.create_task(send_notifications())
    await dp.start_polling(bot)

from aiohttp import web

async def health_check(request):
    return web.Response(text="Бот работает!", status=200)

async def start_web():
    app = web.Application()
    app.router.add_get("/", health_check)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", port=10000)
    await site.start()
    print("🌐 Веб-сервер запущен на порту 10000")

async def main():
    await start_web()
    me = await bot.get_me()
    print(f"🚀 StarPets Roulette Bot запущен!\n🔗 Бот: @{me.username}\n📌 Админ-панель: /admin")
    asyncio.create_task(send_notifications())
    await dp.start_polling(bot)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())