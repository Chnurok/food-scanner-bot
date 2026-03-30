#!/usr/bin/env python3
"""Food Analyzer Bot — анализ состава продуктов"""

import logging, json, os, base64, httpx
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (Application, CommandHandler, CallbackQueryHandler,
                           MessageHandler, filters, ContextTypes, ConversationHandler)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
ADMIN_ID  = 250504825
ANTHROPIC_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
PROFILES_FILE = os.environ.get("PROFILES_FILE", "./profiles.json")

# ConversationHandler states
ASK_NAME, ASK_AGE, ASK_GOALS, ASK_ALLERGIES, ASK_CONDITIONS = range(5)

GOALS = ["🥗 Похудение", "💪 Набор массы", "❤️ Просто здоровье", "🩺 Диабет/сахар", "🫀 Давление", "🏃 Спорт"]

def load_profiles():
    if os.path.exists(PROFILES_FILE):
        with open(PROFILES_FILE) as f: return json.load(f)
    return {}

def save_profiles(p):
    os.makedirs(os.path.dirname(PROFILES_FILE), exist_ok=True)
    with open(PROFILES_FILE, "w") as f: json.dump(p, f, indent=2, ensure_ascii=False)

def get_profile(user_id):
    return load_profiles().get(str(user_id))

def save_profile(user_id, profile):
    p = load_profiles()
    p[str(user_id)] = profile
    save_profiles(p)

async def claude_analyze(prompt: str, image_data: bytes = None, mime: str = "image/jpeg") -> str:
    content = []
    if image_data:
        content.append({
            "type": "image",
            "source": {
                "type": "base64",
                "media_type": mime,
                "data": base64.b64encode(image_data).decode()
            }
        })
    content.append({"type": "text", "text": prompt})

    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": ANTHROPIC_KEY,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json"
            },
            json={
                "model": "claude-opus-4-5",
                "max_tokens": 1024,
                "messages": [{"role": "user", "content": content}]
            }
        )
        r.raise_for_status()
        return r.json()["content"][0]["text"]

# ── /start ─────────────────────────────────────────────────────────

async def start(update, context):
    profile = get_profile(update.effective_user.id)
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("📸 Анализ по фото", callback_data="mode_photo"),
         InlineKeyboardButton("✍️ По названию", callback_data="mode_text")],
        [InlineKeyboardButton("👤 Мой профиль здоровья", callback_data="my_profile")],
    ])
    name = f", {profile['name']}" if profile and profile.get('name') else ""
    await update.message.reply_text(
        f"🔍 *Анализатор продуктов*{name}\n\n"
        "Отправь фото этикетки или напиши название продукта — "
        "разберу состав, найду вредные добавки и скажу можно ли есть.\n\n"
        "Просто пришли фото 📸 или напиши название продукта.",
        parse_mode="Markdown",
        reply_markup=kb
    )

# ── Анализ фото ────────────────────────────────────────────────────

async def handle_photo(update, context):
    msg = await update.message.reply_text("🔍 Анализирую состав...")
    photo = update.message.photo[-1]
    file = await photo.get_file()
    data = await file.download_as_bytearray()

    profile = get_profile(update.effective_user.id)
    profile_text = _profile_to_text(profile)

    prompt = f"""Ты эксперт по составу продуктов питания. Проанализируй этикетку на фото.

{profile_text}

Дай анализ в формате:
🏷 **Продукт:** [название если видно]

📋 **Состав:** краткий список ингредиентов

⚠️ **Вредные добавки:** список E-кодов и других вредных веществ с объяснением

✅ **Полезное:** что хорошего в составе (если есть)

{'👤 **Лично для тебя:** оценка с учётом профиля здоровья пользователя' if profile else ''}

🎯 **Итог:** [✅ Можно есть / ⚠️ Осторожно / ❌ Лучше избегать] — одна фраза почему

Отвечай коротко и по делу. Если состав не виден на фото — попроси прислать этикетку крупнее."""

    try:
        result = await claude_analyze(prompt, bytes(data))
        await msg.edit_text(result, parse_mode="Markdown")
    except Exception as e:
        logger.error(f"Claude error: {e}")
        await msg.edit_text("❌ Не удалось проанализировать. Попробуй прислать этикетку крупнее.")

# ── Анализ текста ──────────────────────────────────────────────────

async def handle_text_message(update, context):
    text = update.message.text
    if text.startswith("/"):
        return

    msg = await update.message.reply_text("🔍 Ищу информацию о продукте...")
    profile = get_profile(update.effective_user.id)
    profile_text = _profile_to_text(profile)

    prompt = f"""Ты эксперт по составу продуктов питания.

Пользователь написал: "{text}"

{profile_text}

Если это название продукта — проанализируй его типичный состав.
Если это список ингредиентов — разбери их.

Формат ответа:
🏷 **Продукт:** [название]

📋 **Типичный состав:** основные ингредиенты

⚠️ **На что обратить внимание:** вредные добавки, консерванты, красители

✅ **Плюсы:** если есть что-то полезное

{'👤 **Лично для тебя:** оценка с учётом профиля' if profile else ''}

🎯 **Итог:** [✅ Можно есть / ⚠️ Осторожно / ❌ Лучше избегать] — почему

Отвечай коротко. Если не понял что за продукт — уточни."""

    try:
        result = await claude_analyze(prompt)
        await msg.edit_text(result, parse_mode="Markdown")
    except Exception as e:
        logger.error(f"Claude error: {e}")
        await msg.edit_text("❌ Ошибка анализа. Попробуй ещё раз.")

def _profile_to_text(profile):
    if not profile:
        return ""
    parts = [f"Профиль пользователя:"]
    if profile.get("name"): parts.append(f"- Имя: {profile['name']}")
    if profile.get("age"): parts.append(f"- Возраст: {profile['age']}")
    if profile.get("goals"): parts.append(f"- Цели: {', '.join(profile['goals'])}")
    if profile.get("allergies"): parts.append(f"- Аллергии: {profile['allergies']}")
    if profile.get("conditions"): parts.append(f"- Состояние здоровья: {profile['conditions']}")
    return "\n".join(parts)

# ── Профиль ────────────────────────────────────────────────────────

async def button_handler(update, context):
    q = update.callback_query
    await q.answer()

    if q.data == "my_profile":
        profile = get_profile(update.effective_user.id)
        if profile:
            text = f"👤 *Твой профиль:*\n\n"
            if profile.get("name"): text += f"Имя: {profile['name']}\n"
            if profile.get("age"): text += f"Возраст: {profile['age']}\n"
            if profile.get("goals"): text += f"Цели: {', '.join(profile['goals'])}\n"
            if profile.get("allergies"): text += f"Аллергии: {profile['allergies']}\n"
            if profile.get("conditions"): text += f"Здоровье: {profile['conditions']}\n"
            kb = InlineKeyboardMarkup([[
                InlineKeyboardButton("✏️ Изменить профиль", callback_data="setup_profile")
            ]])
            await q.message.reply_text(text, parse_mode="Markdown", reply_markup=kb)
        else:
            kb = InlineKeyboardMarkup([[
                InlineKeyboardButton("✅ Создать профиль", callback_data="setup_profile")
            ]])
            await q.message.reply_text(
                "👤 *Профиль не заполнен*\n\n"
                "Заполни профиль — и бот будет учитывать твоё здоровье при анализе продуктов.\n"
                "Аллергии, диабет, цели питания — всё учтёт.",
                parse_mode="Markdown",
                reply_markup=kb
            )

    elif q.data == "setup_profile":
        context.user_data["new_profile"] = {}
        await q.message.reply_text(
            "👤 *Создаём профиль здоровья*\n\nКак тебя зовут? (или напиши 'пропустить')",
            parse_mode="Markdown"
        )
        return ASK_NAME

    elif q.data == "mode_photo":
        await q.message.reply_text("📸 Пришли фото этикетки — разберу состав.")
    elif q.data == "mode_text":
        await q.message.reply_text("✍️ Напиши название продукта или список ингредиентов.")

    return ConversationHandler.END

async def ask_name(update, context):
    text = update.message.text
    if text.lower() != "пропустить":
        context.user_data["new_profile"]["name"] = text
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton(g, callback_data=f"goal_{g}")] for g in GOALS
    ] + [[InlineKeyboardButton("➡️ Пропустить", callback_data="goal_skip")]])
    await update.message.reply_text(
        "🎯 Выбери цель питания (можно несколько — нажимай по очереди):",
        reply_markup=kb
    )
    context.user_data["new_profile"]["goals"] = []
    return ASK_GOALS

async def goal_callback(update, context):
    q = update.callback_query
    await q.answer()
    if q.data == "goal_skip":
        await q.message.reply_text("🥜 Есть аллергии? (глютен, лактоза, орехи... или напиши 'нет')")
        return ASK_ALLERGIES
    goal = q.data.replace("goal_", "")
    goals = context.user_data["new_profile"].get("goals", [])
    if goal not in goals:
        goals.append(goal)
        context.user_data["new_profile"]["goals"] = goals
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton(g + (" ✓" if g in goals else ""), callback_data=f"goal_{g}")] for g in GOALS
    ] + [[InlineKeyboardButton("✅ Готово", callback_data="goal_skip")]])
    await q.message.edit_reply_markup(reply_markup=kb)
    return ASK_GOALS

async def ask_allergies(update, context):
    text = update.message.text
    if text.lower() not in ["нет", "no", "-"]:
        context.user_data["new_profile"]["allergies"] = text
    await update.message.reply_text(
        "🏥 Есть особенности здоровья? (диабет, давление, почки... или напиши 'нет')"
    )
    return ASK_CONDITIONS

async def ask_conditions(update, context):
    text = update.message.text
    if text.lower() not in ["нет", "no", "-"]:
        context.user_data["new_profile"]["conditions"] = text
    profile = context.user_data.get("new_profile", {})
    save_profile(update.effective_user.id, profile)
    await update.message.reply_text(
        "✅ *Профиль сохранён!*\n\n"
        "Теперь присылай фото этикетки или название продукта — "
        "буду учитывать твоё здоровье при анализе. 🔍",
        parse_mode="Markdown"
    )
    return ConversationHandler.END

def main():
    app = Application.builder().token(BOT_TOKEN).build()

    conv = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(button_handler, pattern="^(my_profile|setup_profile|mode_.+)$"),
        ],
        states={
            ASK_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_name)],
            ASK_GOALS: [CallbackQueryHandler(goal_callback, pattern="^goal_")],
            ASK_ALLERGIES: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_allergies)],
            ASK_CONDITIONS: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_conditions)],
        },
        fallbacks=[CommandHandler("start", start)],
        allow_reentry=True,
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(conv)
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message))

    logger.info("🔍 Food Bot запущен")
    app.run_polling()

if __name__ == "__main__":
    main()
