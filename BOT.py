import asyncio
import logging
import aiosqlite
import random
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from aiogram.filters import CommandStart
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from config import BOT_TOKEN, ADMIN_ID

DB_NAME = "game.db"
logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

TEAM_MAP = {
    "Hack_Master": 1,
    "TermuxForce": 2,
    "LenH@ck_Ultra": 3,
    "DMA_AI": 4
}
TEAM_NAMES = {1:"Hack_Master",2:"TermuxForce",3:"LenH@ck_Ultra",4:"DMA_AI"}

# ========== СОСТОЯНИЯ ==========
class Reg(StatesGroup):
    name = State()
    surname = State()
    code = State()

class AdminStates(StatesGroup):
    choose_team_code = State()
    edit_code = State()
    choose_team_points = State()
    add_points = State()
    choose_team_remove = State()
    remove_points = State()
    task_question = State()
    task_true_answer = State()
    task_points = State()
    confirm_task = State()
    use_virus_choose = State()
    use_spy_choose = State()

class ShopStates(StatesGroup):
    buy = State()
    use_virus_choose = State()
    use_spy_choose = State()

# ========== КЛАВИАТУРЫ ==========
def user_menu():
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="🧑‍🤝‍🧑 Менинг жамоам")],
        [KeyboardButton(text="🛒 Дўкон")],
        [KeyboardButton(text="🔄 Янгилаш")],
    ], resize_keyboard=True)

def admin_menu():
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="🔑 Кодни янгилаш")],
        [KeyboardButton(text="➕ Бал қўшиш"), KeyboardButton(text="➖ Бал айириш")],
        [KeyboardButton(text="📊 Жамоалар статистикаси"), KeyboardButton(text="📝 Задания яратиш")],
        [KeyboardButton(text="📬 Задания йўллаш")],
        [KeyboardButton(text="📃 Логлар")],
    ], resize_keyboard=True)

def teams_menu():
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="Hack_Master"), KeyboardButton(text="TermuxForce"),
         KeyboardButton(text="LenH@ck_Ultra"), KeyboardButton(text="DMA_AI")],
        [KeyboardButton(text="⬅️ Орқага")]
    ], resize_keyboard=True)

def shop_menu():
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="🛡️ Антивирус (10 балл)")],
        [KeyboardButton(text="💥 Вирус (15 балл)")],
        [KeyboardButton(text="🎲 CODE (15 балл)")],
        [KeyboardButton(text="🕵️‍♂️ Шпион (10 балл)")],
        [KeyboardButton(text="⬅️ Орқага")]
    ], resize_keyboard=True)

def task_confirm_menu():
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="Йўллаш")],
        [KeyboardButton(text="⬅️ Орқага")]
    ], resize_keyboard=True)

# ========== ИНИЦИАЛИЗАЦИЯ БД ==========
async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tg_id INTEGER UNIQUE,
            name TEXT,
            surname TEXT,
            team INTEGER)""")
        await db.execute("""CREATE TABLE IF NOT EXISTS codes (
            team INTEGER PRIMARY KEY,
            code TEXT)""")
        await db.execute("""CREATE TABLE IF NOT EXISTS teams (
            id INTEGER PRIMARY KEY,
            name TEXT,
            points INTEGER DEFAULT 0)""")
        await db.execute("INSERT OR IGNORE INTO teams VALUES (1, 'Hack_Master', 0)")
        await db.execute("INSERT OR IGNORE INTO teams VALUES (2, 'TermuxForce', 0)")
        await db.execute("INSERT OR IGNORE INTO teams VALUES (3, 'LenH@ck_Ultra', 0)")
        await db.execute("INSERT OR IGNORE INTO teams VALUES (4, 'DMA_AI', 0)")
        await db.execute("INSERT OR IGNORE INTO codes VALUES (1, 'Hack_MasterRED123')")
        await db.execute("INSERT OR IGNORE INTO codes VALUES (2, 'BLUETermuxForce456')")
        await db.execute("INSERT OR IGNORE INTO codes VALUES (3, 'GREEN789LenH@ck_Ultra')")
        await db.execute("INSERT OR IGNORE INTO codes VALUES (4, 'DMA_AI')")
        await db.execute("""CREATE TABLE IF NOT EXISTS antivirus (
            team INTEGER PRIMARY KEY,
            count INTEGER DEFAULT 0)""")
        await db.execute("INSERT OR IGNORE INTO antivirus VALUES (1,0)")
        await db.execute("INSERT OR IGNORE INTO antivirus VALUES (2,0)")
        await db.execute("INSERT OR IGNORE INTO antivirus VALUES (3,0)")
        await db.execute("INSERT OR IGNORE INTO antivirus VALUES (4,0)")
        await db.execute("""CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            action TEXT,
            details TEXT,
            created TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""")
        await db.execute("""CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT,
            answer TEXT,
            points INTEGER,
            sent INTEGER DEFAULT 0
        )""")
        await db.execute("""CREATE TABLE IF NOT EXISTS answers (
            task_id INTEGER,
            team INTEGER,
            user_id INTEGER,
            answer TEXT,
            is_correct INTEGER,
            PRIMARY KEY (task_id,team)
        )""")
        await db.commit()

# ========== НАЗАД ==========
@dp.message(F.text == "⬅️ Орқага")
async def back_handler(message: Message, state: FSMContext):
    await state.clear()
    if message.from_user.id == ADMIN_ID:
        await message.answer("👑 Админ панел", reply_markup=admin_menu())
    else:
        await message.answer("Асосий меню", reply_markup=user_menu())

# ========== START и РЕГИСТРАЦИЯ ==========
@dp.message(CommandStart())
async def start(message: Message, state: FSMContext):
    if message.from_user.id == ADMIN_ID:
        await message.answer("👑 Админ панел", reply_markup=admin_menu())
        return
    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute("SELECT id FROM users WHERE tg_id=?", (message.from_user.id,))
        user = await cur.fetchone()
    if user:
        await message.answer("Хуш келибсиз!", reply_markup=user_menu())
    else:
        await state.set_state(Reg.name)
        await message.answer("Исмингизни киритинг:")

@dp.message(Reg.name)
async def reg_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(Reg.surname)
    await message.answer("Фамилия:")

@dp.message(Reg.surname)
async def reg_surname(message: Message, state: FSMContext):
    await state.update_data(surname=message.text)
    await state.set_state(Reg.code)
    await message.answer("Жамоа коди:")

@dp.message(Reg.code)
async def reg_code(message: Message, state: FSMContext):
    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute("SELECT team FROM codes WHERE code=?", (message.text,))
        code = await cur.fetchone()
        if not code:
            await message.answer("❌ Нотўғри код")
            return
        data = await state.get_data()
        await db.execute("INSERT OR IGNORE INTO users (tg_id,name,surname,team) VALUES (?,?,?,?)",
                         (message.from_user.id, data['name'], data['surname'], code[0]))
        await db.commit()
    await state.clear()
    await message.answer("✅ Рўйхатдан ўтдингиз!", reply_markup=user_menu())

# ========== ИГРОКИ и МАГАЗИН ==========
@dp.message(F.text == "🧑‍🤝‍🧑 Менинг жамоам")
async def my_team(message: Message):
    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute("""SELECT teams.name, teams.points FROM users
        JOIN teams ON users.team=teams.id WHERE users.tg_id=?""", (message.from_user.id,))
        team = await cur.fetchone()
        cur = await db.execute("SELECT COUNT(*) FROM users WHERE team=(SELECT team FROM users WHERE tg_id=?)",
                               (message.from_user.id,))
        count = await cur.fetchone()
    await message.answer(f"{team[0]}\n👥 {count[0]}\n🏆 {team[1]}")

@dp.message(F.text == "🛒 Дўкон")
async def shop(message: Message, state: FSMContext):
    await state.set_state(ShopStates.buy)
    await message.answer("Товарни танланг:", reply_markup=shop_menu())

@dp.message(ShopStates.buy)
async def shop_buy(message: Message, state: FSMContext):
    user_id = message.from_user.id
    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute("SELECT team FROM users WHERE tg_id=?", (user_id,))
        user_team = await cur.fetchone()
        if not user_team:
            await message.answer("Аввал рўйхатдан ўтинг.")
            await state.clear()
            return
        user_team = user_team[0]
        cur = await db.execute("SELECT points FROM teams WHERE id=?", (user_team,))
        pts = (await cur.fetchone())[0]
        if message.text.startswith("🛡️"):
            if pts < 10:
                await message.answer("Етарли балл йўқ.")
                return
            await db.execute("UPDATE teams SET points=points-10 WHERE id=?", (user_team,))
            await db.execute("UPDATE antivirus SET count=count+1 WHERE team=?", (user_team,))
            await db.execute("INSERT INTO logs(action,details) VALUES (?,?)", ("купить-антивирус",f"{TEAM_NAMES[user_team]} - {user_id}"))
            await db.commit()
            await message.answer("Антивирус харид қилинди. Келгуси вирусдан ҳимоя қилади!")
        elif message.text.startswith("💥"):
            if pts < 15:
                await message.answer("Етарли балл йўқ.")
                return
            await state.set_state(ShopStates.use_virus_choose)
            await state.update_data(team=user_team)
            await message.answer("Қайси жамоага вирус ишлатамиз?", reply_markup=teams_menu())
        elif message.text.startswith("🎲"):
            if pts < 15:
                await message.answer("Етарли балл йўқ.")
                return
            delta = random.choice([30, -15])
            await db.execute("UPDATE teams SET points=points-15 WHERE id=?", (user_team,))
            await db.execute("UPDATE teams SET points=points+? WHERE id=?", (delta, user_team))
            await db.execute("INSERT INTO logs(action,details) VALUES (?,?)", ("купить-code",f"{TEAM_NAMES[user_team]} - {user_id}, натижа: {delta:+d}"))
            await db.commit()
            if delta > 0:
                await message.answer("Олқиш! 🎰 Сизга +30 балл чиқди!")
            else:
                await message.answer("Афсус! 🎰 Сиз -15 балл йўқотдингиз!")
        elif message.text.startswith("🕵️"):
            if pts < 10:
                await message.answer("Етарли балл йўқ.")
                return
            await state.set_state(ShopStates.use_spy_choose)
            await state.update_data(team=user_team)
            await message.answer("Қайси жамоани кузатамиз?", reply_markup=teams_menu())
        else:
            await message.answer("Менюдан танланг.")

@dp.message(ShopStates.use_virus_choose)
async def shop_virus_choose(message: Message, state: FSMContext):
    if message.text not in TEAM_MAP:
        await message.answer("Кнопкани босинг.")
        return
    data = await state.get_data()
    from_team = data['team']
    to_team = TEAM_MAP[message.text]
    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute("SELECT points FROM teams WHERE id=?", (from_team,))
        pts = (await cur.fetchone())[0]
        if pts < 15:
            await message.answer("Етарли балл йўқ.")
            await state.clear()
            return
        if from_team == to_team:
            await message.answer("Ўз жамоангизга вирус ишлатиб бўлмайди!")
            return
        await db.execute("UPDATE teams SET points=points-15 WHERE id=?", (from_team,))
        cur = await db.execute("SELECT count FROM antivirus WHERE team=?", (to_team,))
        shield = (await cur.fetchone())[0]
        if shield > 0:
            await db.execute("UPDATE antivirus SET count=count-1 WHERE team=?", (to_team,))
            await db.execute("INSERT INTO logs(action,details) VALUES (?,?)",
                ("вирус-отбит-антивирусом", f"{TEAM_NAMES[from_team]}({from_team}) → {TEAM_NAMES[to_team]}({to_team})"))
            await db.commit()
            await message.answer("Ушбу жамоада антивирус бор эди! Вирусни қайтарди.")
        else:
            cur = await db.execute("SELECT points FROM teams WHERE id=?", (to_team,))
            tpts = (await cur.fetchone())[0]
            newpts = max(0, tpts-15)
            await db.execute("UPDATE teams SET points=? WHERE id=?", (newpts, to_team))
            await db.execute("INSERT INTO logs(action,details) VALUES (?,?)",
                ("вирус-успешно", f"{TEAM_NAMES[from_team]}({from_team}) → {TEAM_NAMES[to_team]}({to_team}), -15 балл"))
            await db.commit()
            await message.answer(f"{TEAM_NAMES[to_team]} жамоасидан -15 балл олиб ташланди!")
    await state.clear()

@dp.message(ShopStates.use_spy_choose)
async def shop_spy_choose(message: Message, state: FSMContext):
    if message.text not in TEAM_MAP:
        await message.answer("Кнопкани босинг.")
        return
    data = await state.get_data()
    from_team = data['team']
    to_team = TEAM_MAP[message.text]
    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute("SELECT points FROM teams WHERE id=?", (from_team,))
        pts = (await cur.fetchone())[0]
        if pts < 10:
            await message.answer("Етарли балл йўқ.")
            await state.clear()
            return
        if from_team == to_team:
            await message.answer("Ўз жамоангизни кузатиб бўлмайди!")
            return
        await db.execute("UPDATE teams SET points=points-10 WHERE id=?", (from_team,))
        cur = await db.execute("SELECT points FROM teams WHERE id=?", (to_team,))
        enemy_pts = (await cur.fetchone())[0]
        await db.execute("INSERT INTO logs(action,details) VALUES (?,?)", ("шпион",f"{TEAM_NAMES[from_team]}({from_team}) шпион → {TEAM_NAMES[to_team]}({to_team})"))
        await db.commit()
        await message.answer(f"{TEAM_NAMES[to_team]} жамоасида {enemy_pts} балл бор!")
    await state.clear()

@dp.message(F.text == "🔄 Янгилаш")
async def refresh_points(message: Message):
    return await my_team(message)

# ========== АДМИН ФУНКЦИИ ==========
@dp.message(F.from_user.id == ADMIN_ID, F.text == "🔑 Кодни янгилаш")
async def admin_choose_team_code(message: Message, state: FSMContext):
    await state.set_state(AdminStates.choose_team_code)
    await message.answer("Жамоани танланг:", reply_markup=teams_menu())

@dp.message(AdminStates.choose_team_code)
async def admin_edit_code(message: Message, state: FSMContext):
    if message.text not in TEAM_MAP:
        await message.answer("Кнопкани босинг.")
        return
    team_id = TEAM_MAP[message.text]
    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute("SELECT code FROM codes WHERE team=?", (team_id,))
        old_code = (await cur.fetchone())[0]
    await state.update_data(team=team_id)
    await state.set_state(AdminStates.edit_code)
    await message.answer(f"🔐 Эски код: {old_code}\nЯнги кодни киритинг:")

@dp.message(AdminStates.edit_code)
async def save_new_code(message: Message, state: FSMContext):
    data = await state.get_data()
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("UPDATE codes SET code=? WHERE team=?", (message.text, data['team']))
        await db.execute("INSERT INTO logs(action,details) VALUES (?,?)",
                         ("админ-код", f"{TEAM_NAMES[data['team']]}(id={data['team']}), new_code={message.text}"))
        await db.commit()
    await state.clear()
    await message.answer("✅ Код янгиланди", reply_markup=admin_menu())

@dp.message(F.from_user.id == ADMIN_ID, F.text == "➕ Бал қўшиш")
async def admin_points_team(message: Message, state: FSMContext):
    await state.set_state(AdminStates.choose_team_points)
    await message.answer("Жамоани танланг:", reply_markup=teams_menu())

@dp.message(AdminStates.choose_team_points)
async def admin_points_amount(message: Message, state: FSMContext):
    if message.text not in TEAM_MAP:
        await message.answer("Кнопкани босинг.")
        return
    await state.update_data(team=TEAM_MAP[message.text])
    await state.set_state(AdminStates.add_points)
    await message.answer("Нечта бал?")

@dp.message(AdminStates.add_points)
async def save_points(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("Фақат рақам!")
        return
    data = await state.get_data()
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("UPDATE teams SET points=points+? WHERE id=?", (int(message.text), data['team']))
        await db.execute("INSERT INTO logs(action,details) VALUES (?,?)", ("админ+балл",
            f"{TEAM_NAMES[data['team']]}(id={data['team']}) +{message.text}"))
        await db.commit()
    await state.clear()
    await message.answer("✅ Бал қўшилди", reply_markup=admin_menu())

@dp.message(F.from_user.id == ADMIN_ID, F.text == "➖ Бал айириш")
async def admin_remove_team(message: Message, state: FSMContext):
    await state.set_state(AdminStates.choose_team_remove)
    await message.answer("Қайси жамоадан айирамиз?", reply_markup=teams_menu())

@dp.message(AdminStates.choose_team_remove)
async def admin_remove_amount(message: Message, state: FSMContext):
    if message.text not in TEAM_MAP:
        await message.answer("Кнопкани босинг.")
        return
    await state.update_data(team=TEAM_MAP[message.text])
    await state.set_state(AdminStates.remove_points)
    await message.answer("Нечта бал айирамиз?")

@dp.message(AdminStates.remove_points)
async def save_removed_points(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("Фақат рақам!")
        return
    amount = int(message.text)
    data = await state.get_data()
    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute("SELECT points FROM teams WHERE id=?", (data['team'],))
        current = (await cur.fetchone())[0]
        new_points = max(0, current - amount)
        await db.execute("UPDATE teams SET points=? WHERE id=?", (new_points, data['team']))
        await db.execute("INSERT INTO logs(action,details) VALUES (?,?)", ("админ-айириш",
            f"{TEAM_NAMES[data['team']]}(id={data['team']}) -{amount} => {new_points}"))
        await db.commit()
    await state.clear()
    await message.answer(f"➖ Янги ҳисоб: {new_points}", reply_markup=admin_menu())

@dp.message(F.from_user.id == ADMIN_ID, F.text == "📊 Жамоалар статистикаси")
async def stats(message: Message):
    async with aiosqlite.connect(DB_NAME) as db:
        text = "📊 Статистика:\n\n"
        async with db.execute("SELECT id,name,points FROM teams ORDER BY points DESC") as cur:
            async for team_id, name, pts in cur:
                cur2 = await db.execute("SELECT COUNT(*) FROM users WHERE team=?", (team_id,))
                cnt = (await cur2.fetchone())[0]
                cur3 = await db.execute("SELECT count FROM antivirus WHERE team=?", (team_id,))
                shield = (await cur3.fetchone())[0]
                text += f"{name} — 👥{cnt} | 🛡️{shield} | 🏆{pts}\n"
    await message.answer(text)

@dp.message(F.from_user.id == ADMIN_ID, F.text == "📃 Логлар")
async def admin_logs(message: Message):
    async with aiosqlite.connect(DB_NAME) as db:
        text = "📋 Логлар (охирги 15):\n\n"
        async with db.execute("SELECT action,details,created FROM logs ORDER BY id DESC LIMIT 15") as cur:
            async for action, details, dt in cur:
                text += f"[{dt}]\n{action}: {details}\n\n"
    await message.answer(text)

# ========= Задания: создание БЕЗ рассылки =========
@dp.message(F.from_user.id == ADMIN_ID, F.text == "📝 Задания яратиш")
async def admin_make_task(message: Message, state: FSMContext):
    await state.set_state(AdminStates.task_question)
    await message.answer("Задания матнини киритинг:", reply_markup=ReplyKeyboardRemove())

@dp.message(AdminStates.task_question)
async def admin_task_question(message: Message, state: FSMContext):
    await state.update_data(question=message.text)
    await state.set_state(AdminStates.task_true_answer)
    await message.answer("Тўғри жавобни киритинг:")

@dp.message(AdminStates.task_true_answer)
async def admin_task_answer(message: Message, state: FSMContext):
    await state.update_data(answer=message.text.strip().lower())
    await state.set_state(AdminStates.task_points)
    await message.answer("Неўча балл берилади? (Фақат рақам)")

@dp.message(AdminStates.task_points)
async def admin_task_points(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("Фақат рақам!")
        return
    await state.update_data(points=int(message.text))
    data = await state.get_data()
    await state.set_state(AdminStates.confirm_task)
    await message.answer(
        f"Задания:\n{data['question']}\n\nТўғри жавоб: {data['answer']}\nБалл: {data['points']}\n\nЙўллаш учун 'Йўллаш' деб ёзинг ёки '⬅️ Орқага' тугмасини босинг.",
        reply_markup=task_confirm_menu())

@dp.message(AdminStates.confirm_task)
async def admin_confirm_task(message: Message, state: FSMContext):
    if message.text.lower() != "йўллаш":
        await message.answer("Кнопкани босинг ёки 'Йўллаш' деб ёзинг.")
        return
    data = await state.get_data()
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT INTO tasks(question,answer,points,sent) VALUES (?,?,?,0)",
            (data['question'], data['answer'], data['points'])
        )
        await db.commit()
    await state.clear()
    await message.answer("Задания сақланди! Эндиликда '📬 Задания йўллаш' менюси орқали юборишингиз мумкин.", reply_markup=admin_menu())

# ========= МЕНЮ для отложенной отправки =========
@dp.message(F.from_user.id == ADMIN_ID, F.text == "📬 Задания йўллаш")
async def send_buffered_tasks(message: Message, state: FSMContext):
    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute("SELECT id, question FROM tasks WHERE sent=0")
        tasks = await cur.fetchall()
    if not tasks:
        await message.answer("Отложенных заданий нет!")
        return
    markup = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=f"Задание №{tid}: {q[:35]}...")] for tid, q in tasks]+[[KeyboardButton(text="⬅️ Орқага")]],
        resize_keyboard=True
    )
    await state.set_state("choose_task_to_send")
    await state.update_data(task_map={f"Задание №{tid}: {q[:35]}...": tid for tid, q in tasks})
    await message.answer("Қандай задание йўллашни хоҳлайсиз?", reply_markup=markup)

from aiogram.filters import StateFilter

@dp.message(StateFilter("choose_task_to_send"))
async def admin_confirm_send_buffered(message: Message, state: FSMContext):
    ...

    data = await state.get_data()
    if message.text == "⬅️ Орқага":
        await state.clear()
        await message.answer("Меню", reply_markup=admin_menu())
        return
    if message.text not in data['task_map']:
        await message.answer("Кнопкани босинг.")
        return
    task_id = data['task_map'][message.text]
    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute("SELECT question FROM tasks WHERE id=?", (task_id,))
        row = await cur.fetchone()
        question = row[0]
        async with db.execute("SELECT tg_id FROM users") as cur2:
            async for (uid,) in cur2:
                try:
                    await bot.send_message(uid, f"📝 ЯНГИ ЗАДАНИЕ!\n\n{question}\nЖавобингизни ёзинг!")
                except Exception:
                    continue
        await db.execute("UPDATE tasks SET sent=1 WHERE id=?", (task_id,))
        await db.execute("DELETE FROM answers WHERE task_id=?", (task_id,))
        await db.execute("INSERT INTO logs(action,details) VALUES (?,?)", ("админ-задание-рассылка", f"task_id={task_id}"))
        await db.commit()
    await state.clear()
    await message.answer("Задание йўлланди!", reply_markup=admin_menu())

# ========= Ответы на задания =========
@dp.message()
async def user_answer(message: Message):
    if message.text.startswith(("/", "🧑‍🤝‍", "🛒", "🔄", "👑", "📝", "📊", "📃", "📬", "Йўллаш", "⬅️")):
        return
    user_id = message.from_user.id
    async with aiosqlite.connect(DB_NAME) as db:
        # Последняя активная (ОТПРАВЛЕННАЯ!) задача
        cur = await db.execute("SELECT id,answer,points FROM tasks WHERE sent=1 ORDER BY id DESC LIMIT 1")
        task = await cur.fetchone()
        if not task:
            return
        task_id, true_ans, pts = task
        cur = await db.execute("SELECT team,name FROM users WHERE tg_id=?", (user_id,))
        user_team = await cur.fetchone()
        if not user_team:
            return
        team, name = user_team
        cur = await db.execute("SELECT user_id FROM answers WHERE team=? AND task_id=?", (team, task_id))
        already = await cur.fetchone()
        if already:
            await message.answer("Ушбу жамоа бу саволга аллақачон жавоб берган.")
            return
        ans_text = message.text.strip().lower()
        is_correct = int(ans_text == true_ans)
        await db.execute("INSERT INTO answers(task_id,team,user_id,answer,is_correct) VALUES (?,?,?,?,?)",
                         (task_id, team, user_id, ans_text, is_correct))
        await db.commit()
        if is_correct:
            await db.execute("UPDATE teams SET points=points+? WHERE id=?", (pts, team))
            await db.execute("INSERT INTO logs(action,details) VALUES (?,?)", ("команда-ответ-верно",
                f"{TEAM_NAMES[team]}({team}) user={user_id}, task_id={task_id}, answer={ans_text}, +{pts} балл"))
            await db.commit()
            await message.answer(f"Жавоб тўғри! Жамоангизга +{pts} балл қўшилди.")
        else:
            await db.execute("INSERT INTO logs(action,details) VALUES (?,?)", ("команда-ответ-неверно",
                f"{TEAM_NAMES[team]}({team}) user={user_id}, task_id={task_id}, answer={ans_text}"))
            await db.commit()
            await message.answer("Жавоб нотўғри.")

# ========== ЗАПУСК ==========
async def main():
    await init_db()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
