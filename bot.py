import json
import os
import telebot
from telebot import types

# ================= الإعدادات الأساسية =================
BOT_TOKEN = "9132250968:AAFYfvmXUlbVrqM_9rBevl3B-S6D_5dI3yk"
OWNER_USERNAME = "xsxh5"
OWNER_ID = 8517660272
PRODUCTS_FILE = "products.json"
USERS_FILE = "users.json"
REFERRAL_REWARD = 0.001
TRANSFER_FEE = 0.03
MIN_TRANSFER = 0.01
MAX_TRANSFER = 1000.00
# ======================================================

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")
bot_username = "Captain_number_2_BOT"
user_states = {}


def load_json(filepath, default_data):
  if not os.path.exists(filepath):
    with open(filepath, "w", encoding="utf-8") as f:
      json.dump(default_data, f, ensure_ascii=False, indent=2)
  with open(filepath, "r", encoding="utf-8") as f:
    return json.load(f)


def save_json(filepath, data):
  with open(filepath, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)


def load_products():
  return load_json(PRODUCTS_FILE, [])


def save_products(data):
  save_json(PRODUCTS_FILE, data)


def load_users():
  return load_json(USERS_FILE, {})


def save_users(data):
  save_json(USERS_FILE, data)


def format_balance(val):
  return f"{float(val):.4f}".rstrip("0").rstrip(".") if float(val) else "0"


def is_owner(user_id):
  return user_id == OWNER_ID


def get_or_create_user(tg_user, referrer_id=None):
  users = load_users()
  uid_str = str(tg_user.id)
  is_new = uid_str not in users

  if is_new:
    users[uid_str] = {
        "id": tg_user.id,
        "name": tg_user.first_name or "مستخدم",
        "username": tg_user.username or "",
        "balance": 0.0,
        "referrals_count": 0,
        "purchases_count": 0,
    }
    if referrer_id and str(referrer_id) != uid_str:
      ref_str = str(referrer_id)
      if ref_str in users:
        users[ref_str]["balance"] = round(
            float(users[ref_str].get("balance", 0.0)) + REFERRAL_REWARD, 6
        )
        users[ref_str]["referrals_count"] = (
            int(users[ref_str].get("referrals_count", 0)) + 1
        )
        save_users(users)
        try:
          bot.send_message(
              int(referrer_id),
              "🎉 <b>إحالة جديدة ناجحة!</b>\n"
              f"انضم صديقك <b>{tg_user.first_name}</b> عبر رابطك.\n"
              f"💎 تمت إضافة <b>+{REFERRAL_REWARD}$</b> إلى رصيدك.",
          )
        except Exception:
          pass
      else:
        save_users(users)
    else:
      save_users(users)
  else:
    users[uid_str]["name"] = tg_user.first_name or users[uid_str].get(
        "name", "مستخدم"
    )
    users[uid_str]["username"] = tg_user.username or ""
    save_users(users)

  return users[uid_str], is_new


def start_message_text(user, bal_str):
  return (
      "👋🏻 <b>أهلاً بك في بوت الأرقام والحسابات</b>\n\n"
      "🌍 أرقام من مختلف الدول والخدمات\n"
      "⚡ توفير سريع وموثوق\n"
      f"🆔 <b>أيديك:</b> <code>{user.id}</code>\n"
      f"💰 <b>رصيدك:</b> <code>{bal_str}$</code>\n\n"
      f"💳 لشحن رصيدك تواصل مع: @{OWNER_USERNAME}\n\n"
      "🤍 نتمنى لك تجربة سلسة وآمنة"
  )


def main_inline_keyboard(user_id):
  kb = types.InlineKeyboardMarkup(row_width=2)
  kb.add(types.InlineKeyboardButton("📱 شراء رقم 📱", callback_data="menu_buy"))
  kb.add(
      types.InlineKeyboardButton(
          "⚡ شحن تلقائي ⚡", callback_data="menu_auto_topup"
      ),
      types.InlineKeyboardButton(
          "💸 تحويل رصيد", callback_data="menu_transfer"
      ),
  )
  kb.add(
      types.InlineKeyboardButton(
          "🔗 إحالة صديق (+0.001$)", callback_data="menu_ref"
      ),
      types.InlineKeyboardButton(
          "💰 وكلاء الشحن", callback_data="menu_agents"
      ),
  )
  if is_owner(user_id):
    kb.add(
        types.InlineKeyboardButton(
            "👑 لوحة المالك", callback_data="owner_panel"
        )
    )
  return kb


@bot.message_handler(commands=["start"])
def handle_start(message):
  parts = message.text.split()
  ref_id = None
  if len(parts) > 1 and parts[1].startswith("ref_"):
    raw = parts[1].replace("ref_", "").strip()
    if raw.isdigit():
      ref_id = int(raw)

  user_data, _ = get_or_create_user(message.from_user, referrer_id=ref_id)
  bal_str = format_balance(user_data["balance"])
  bot.send_message(
      message.chat.id,
      start_message_text(message.from_user, bal_str),
      reply_markup=main_inline_keyboard(message.from_user.id),
  )


@bot.callback_query_handler(func=lambda c: c.data == "back_main")
def back_main(call):
  user_data, _ = get_or_create_user(call.from_user)
  bal_str = format_balance(user_data["balance"])
  bot.edit_message_text(
      chat_id=call.message.chat.id,
      message_id=call.message.message_id,
      text=start_message_text(call.from_user, bal_str),
      reply_markup=main_inline_keyboard(call.from_user.id),
  )


@bot.callback_query_handler(func=lambda c: c.data == "menu_buy")
def menu_buy(call):
  text = (
      "🛒 <b>اختر نوع الأرقام للشراء:</b>\n"
      "- أرقام جديدة سليمة: أرقام حديثة الإنشاء.\n"
      "- أرقام سبام: أرقام مخصصة حسب التوفر.\n"
      "- أرقام قديمة: أرقام تم إنشاؤها في سنوات سابقة.\n"
      "- احتيالي او مزيف: أرقام وفئات مميزة مختارة."
  )
  kb = types.InlineKeyboardMarkup(row_width=1)
  kb.add(
      types.InlineKeyboardButton(
          "أرقام جديدة سليمة 🆕", callback_data="cat_new"
      ),
      types.InlineKeyboardButton("أرقام سبام 🚫", callback_data="cat_spam"),
      types.InlineKeyboardButton("أرقام قديمة ♻️", callback_data="cat_old"),
      types.InlineKeyboardButton(
          "احتيالي او مزيف 🎭", callback_data="cat_special"
      ),
      types.InlineKeyboardButton("رجوع ↩️", callback_data="back_main"),
  )
  bot.edit_message_text(
      chat_id=call.message.chat.id,
      message_id=call.message.message_id,
      text=text,
      reply_markup=kb,
  )


@bot.callback_query_handler(func=lambda c: c.data.startswith("cat_"))
def show_category(call):
  cat = call.data.replace("cat_", "")
  products = [p for p in load_products() if p.get("category", "new") == cat]
  if not products:
    bot.answer_callback_query(
        call.id, "لا توجد سلع متوفرة في هذا القسم حالياً.", show_alert=True
    )
    return

  kb = types.InlineKeyboardMarkup(row_width=1)
  for item in products:
    label = f"{item['name']} [{item['stock']}] ({item['price']}$)"
    kb.add(
        types.InlineKeyboardButton(label, callback_data=f"item_{item['id']}")
    )
  kb.add(types.InlineKeyboardButton("رجوع ↩️", callback_data="menu_buy"))

  bot.edit_message_text(
      chat_id=call.message.chat.id,
      message_id=call.message.message_id,
      text="🌍 <b>اختر السلعة المطلوبة:</b>",
      reply_markup=kb,
  )


@bot.callback_query_handler(func=lambda c: c.data.startswith("item_"))
def item_detail(call):
  item_id = int(call.data.split("_")[1])
  products = load_products()
  item = next((p for p in products if p["id"] == item_id), None)
  if not item:
    bot.answer_callback_query(call.id, "السلعة غير موجودة.")
    return

  users = load_users()
  bal = float(users.get(str(call.from_user.id), {}).get("balance", 0.0))

  text = (
      f"📦 <b>{item['name']}</b>\n"
      f"📝 الوصف: {item['description']}\n"
      f"💵 السعر: <code>{item['price']}$</code>\n"
      f"📊 المتوفر: <code>{item['stock']}</code>\n"
      f"💳 رصيدك: <code>{format_balance(bal)}$</code>"
  )
  kb = types.InlineKeyboardMarkup(row_width=1)
  if item["stock"] > 0:
    kb.add(
        types.InlineKeyboardButton(
            f"✅ تأكيد الشراء ({item['price']}$)",
            callback_data=f"confirmbuy_{item['id']}",
        )
    )
  kb.add(types.InlineKeyboardButton("رجوع ↩️", callback_data="menu_buy"))

  bot.edit_message_text(
      chat_id=call.message.chat.id,
      message_id=call.message.message_id,
      text=text,
      reply_markup=kb,
  )


@bot.callback_query_handler(func=lambda c: c.data.startswith("confirmbuy_"))
def confirm_buy(call):
  item_id = int(call.data.split("_")[1])
  products = load_products()
  users = load_users()
  uid_str = str(call.from_user.id)

  idx = next((i for i, p in enumerate(products) if p["id"] == item_id), None)
  if idx is None:
    bot.answer_callback_query(call.id, "السلعة غير متوفرة.")
    return

  item = products[idx]
  price = float(item["price"])
  bal = float(users.get(uid_str, {}).get("balance", 0.0))

  if item["stock"] <= 0:
    bot.answer_callback_query(call.id, "نفدت الكمية.", show_alert=True)
    return
  if bal < price:
    bot.answer_callback_query(
        call.id, "رصيدك غير كافٍ لإتمام الشراء.", show_alert=True
    )
    return

  users[uid_str]["balance"] = round(bal - price, 6)
  users[uid_str]["purchases_count"] = (
      int(users[uid_str].get("purchases_count", 0)) + 1
  )
  products[idx]["stock"] = int(item["stock"]) - 1

  save_users(users)
  save_products(products)

  buyer_tag = (
      f"@{call.from_user.username}"
      if call.from_user.username
      else f"ID:{call.from_user.id}"
  )

  bot.edit_message_text(
      chat_id=call.message.chat.id,
      message_id=call.message.message_id,
      text=(
          "✅ <b>تم الشراء بنجاح!</b>\n"
          f"📦 السلعة: {item['name']}\n"
          f"💵 المخصوم: <code>{price}$</code>\n"
          f"💳 رصيدك المتبقي: <code>{format_balance(users[uid_str]['balance'])}$</code>\n"
          f"تواصل مع @{OWNER_USERNAME} لاستلام التفاصيل."
      ),
  )

  try:
    bot.send_message(
        OWNER_ID,
        "📢 <b>عملية شراء جديدة من البوت</b>\n"
        f"• السلعة: {item['name']}\n"
        f"• السعر: {price} $\n"
        f"• العميل: {call.from_user.first_name} ({buyer_tag})\n"
        f"• ID العميل: <code>{call.from_user.id}</code>\n"
        f"• المتبقي في المخزون: {products[idx]['stock']}",
    )
  except Exception:
    pass


@bot.callback_query_handler(func=lambda c: c.data == "menu_auto_topup")
def menu_auto_topup(call):
  text = (
      "⚡ <b>الشحن التلقائي</b>\n"
      "اختر طريقة الشحن أو تواصل مباشرة مع المالك لشحن رصيدك:"
  )
  kb = types.InlineKeyboardMarkup(row_width=1)
  kb.add(
      types.InlineKeyboardButton(
          "💎 شحن Binance", url=f"https://t.me/{OWNER_USERNAME}"
      ),
      types.InlineKeyboardButton(
          "🪙 شحن عبر TON", url=f"https://t.me/{OWNER_USERNAME}"
      ),
      types.InlineKeyboardButton(
          "⭐ شحن عبر النجوم", url=f"https://t.me/{OWNER_USERNAME}"
      ),
      types.InlineKeyboardButton("رجوع ↩️", callback_data="back_main"),
  )
  bot.edit_message_text(
      chat_id=call.message.chat.id,
      message_id=call.message.message_id,
      text=text,
      reply_markup=kb,
  )


@bot.callback_query_handler(func=lambda c: c.data == "menu_agents")
def menu_agents(call):
  text = (
      "• لشحن رصيدك في البوت تواصل مع الوكلاء أو المالك مباشرة:\n"
      f"• المالك / الوكيل الرئيسي: @{OWNER_USERNAME}"
  )
  kb = types.InlineKeyboardMarkup(row_width=1)
  kb.add(
      types.InlineKeyboardButton(
          f"مراسلة @{OWNER_USERNAME}", url=f"https://t.me/{OWNER_USERNAME}"
      ),
      types.InlineKeyboardButton("رجوع ↩️", callback_data="back_main"),
  )
  bot.edit_message_text(
      chat_id=call.message.chat.id,
      message_id=call.message.message_id,
      text=text,
      reply_markup=kb,
  )


@bot.callback_query_handler(func=lambda c: c.data == "menu_ref")
def menu_ref(call):
  user_data, _ = get_or_create_user(call.from_user)
  link = f"https://t.me/{bot_username}?start=ref_{call.from_user.id}"
  text = (
      "🔗 <b>إحالة الأصدقاء</b>\n"
      f"💎 مكافأة كل إحالة جديدة: <code>+{REFERRAL_REWARD}$</code>\n"
      f"👥 إحالاتك: {user_data.get('referrals_count', 0)}\n\n"
      f"<code>{link}</code>"
  )
  kb = types.InlineKeyboardMarkup(row_width=1)
  kb.add(
      types.InlineKeyboardButton(
          "📤 مشاركة الرابط",
          url=f"https://t.me/share/url?url={link}&text=انضم إلى البوت:",
      ),
      types.InlineKeyboardButton("رجوع ↩️", callback_data="back_main"),
  )
  bot.edit_message_text(
      chat_id=call.message.chat.id,
      message_id=call.message.message_id,
      text=text,
      reply_markup=kb,
  )


@bot.callback_query_handler(func=lambda c: c.data == "menu_transfer")
def menu_transfer(call):
  user_states[call.from_user.id] = {"step": "tr_uid"}
  text = (
      "💸 <b>تحويل الرصيد</b>\n"
      "━━━━━━━━━━━━━━━━━━━━\n"
      "📌 أرسل ID المستخدم الذي تريد التحويل له:\n"
      "(مثال: 123456789)\n"
      "━━━━━━━━━━━━━━━━━━━━\n"
      f"💸 العمولة: {TRANSFER_FEE}$\n"
      f"📉 الحد الأدنى: {MIN_TRANSFER}$\n"
      f"📈 الحد الأقصى: {MAX_TRANSFER:.2f}$\n"
      "❌ للإلغاء، أرسل: إلغاء أو اضغط الزر أدناه:"
  )
  kb = types.InlineKeyboardMarkup()
  kb.add(
      types.InlineKeyboardButton("❌ إلغاء ورجوع", callback_data="cancel_tr")
  )
  bot.edit_message_text(
      chat_id=call.message.chat.id,
      message_id=call.message.message_id,
      text=text,
      reply_markup=kb,
  )


@bot.callback_query_handler(func=lambda c: c.data == "cancel_tr")
def cancel_tr(call):
  user_states.pop(call.from_user.id, None)
  back_main(call)


@bot.callback_query_handler(func=lambda c: c.data == "owner_panel")
def owner_panel(call):
  if not is_owner(call.from_user.id):
    return
  users = load_users()
  products = load_products()
  text = (
      "👑 <b>لوحة المالك</b>\n"
      f"• المستخدمون: {len(users)}\n"
      f"• السلع: {len(products)}"
  )
  kb = types.InlineKeyboardMarkup(row_width=2)
  kb.add(
      types.InlineKeyboardButton("➕ إضافة سلعة", callback_data="own_addprod"),
      types.InlineKeyboardButton("💵 شحن رصيد", callback_data="own_addbal"),
      types.InlineKeyboardButton("رجوع ↩️", callback_data="back_main"),
  )
  bot.edit_message_text(
      chat_id=call.message.chat.id,
      message_id=call.message.message_id,
      text=text,
      reply_markup=kb,
  )


@bot.callback_query_handler(func=lambda c: c.data == "own_addbal")
def own_addbal(call):
  if not is_owner(call.from_user.id):
    return
  user_states[call.from_user.id] = {"step": "own_bal_uid"}
  bot.send_message(call.message.chat.id, "أرسل ID المستخدم لشحن رصيده:")


@bot.callback_query_handler(func=lambda c: c.data == "own_addprod")
def own_addprod(call):
  if not is_owner(call.from_user.id):
    return
  user_states[call.from_user.id] = {"step": "own_p_cat"}
  bot.send_message(
      call.message.chat.id,
      "أرسل التصنيف: <code>new</code> أو <code>spam</code> أو"
      " <code>old</code> أو <code>special</code>",
  )


@bot.message_handler(func=lambda m: m.from_user.id in user_states)
def states_handler(message):
  uid = message.from_user.id
  st = user_states[uid]
  txt = message.text.strip()

  if txt == "إلغاء":
    user_states.pop(uid, None)
    bot.send_message(
        message.chat.id,
        "تم الإلغاء.",
        reply_markup=main_inline_keyboard(uid),
    )
    return

  step = st["step"]
  if step == "tr_uid":
    if not txt.isdigit() or txt == str(uid):
      bot.send_message(message.chat.id, "⚠️ أرسل ID صحيحاً لمستخدم آخر.")
      return
    users = load_users()
    if txt not in users:
      bot.send_message(message.chat.id, "⚠️ المستخدم غير مسجل في البوت.")
      return
    st["to_uid"] = txt
    st["step"] = "tr_amt"
    bot.send_message(message.chat.id, "أرسل المبلغ المراد تحويله:")

  elif step == "tr_amt":
    try:
      amt = float(txt)
      total_deduct = round(amt + TRANSFER_FEE, 6)
      users = load_users()
      sender_bal = float(users[str(uid)].get("balance", 0.0))
      if amt < MIN_TRANSFER or amt > MAX_TRANSFER:
        bot.send_message(
            message.chat.id,
            f"⚠️ المبلغ يجب أن يكون بين {MIN_TRANSFER}$ و"
            f" {MAX_TRANSFER:.2f}$.",
        )
        return
      if sender_bal < total_deduct:
        bot.send_message(
            message.chat.id,
            f"⚠️ رصيدك غير كافٍ (المطلوب مع العمولة: {total_deduct}$).",
        )
        return

      to_uid = st["to_uid"]
      users[str(uid)]["balance"] = round(sender_bal - total_deduct, 6)
      users[to_uid]["balance"] = round(
          float(users[to_uid].get("balance", 0.0)) + amt, 6
      )
      save_users(users)
      user_states.pop(uid, None)

      bot.send_message(
          message.chat.id,
          f"✅ تم تحويل <code>{amt}$</code> إلى <code>{to_uid}</code>"
          f" (العمولة: {TRANSFER_FEE}$).",
      )
      try:
        bot.send_message(
            int(to_uid),
            f"💸 وصلك تحويل رصيد بقيمة <code>+{amt}$</code> من ID:"
            f" <code>{uid}</code>.",
        )
      except Exception:
        pass
    except ValueError:
      bot.send_message(message.chat.id, "⚠️ أرسل رقماً صحيحاً.")

  elif is_owner(uid) and step == "own_bal_uid":
    if not txt.isdigit():
      bot.send_message(message.chat.id, "⚠️ أرسل ID رقمياً.")
      return
    users = load_users()
    if txt not in users:
      bot.send_message(message.chat.id, "⚠️ المستخدم غير موجود.")
      return
    st["target"] = txt
    st["step"] = "own_bal_amt"
    bot.send_message(message.chat.id, "أرسل المبلغ المراد إضافته:")

  elif is_owner(uid) and step == "own_bal_amt":
    try:
      amt = float(txt)
      users = load_users()
      t = st["target"]
      users[t]["balance"] = round(float(users[t].get("balance", 0.0)) + amt, 6)
      save_users(users)
      user_states.pop(uid, None)
      bot.send_message(message.chat.id, f"✅ تمت إضافة {amt}$ إلى {t}.")
    except ValueError:
      bot.send_message(message.chat.id, "⚠️ أرسل رقماً صحيحاً.")

  elif is_owner(uid) and step == "own_p_cat":
    if txt not in ["new", "spam", "old", "special"]:
      bot.send_message(
          message.chat.id, "اختر: new أو spam أو old أو special"
      )
      return
    st["cat"] = txt
    st["step"] = "own_p_name"
    bot.send_message(message.chat.id, "أرسل اسم السلعة:")

  elif is_owner(uid) and step == "own_p_name":
    st["name"] = txt
    st["step"] = "own_p_price"
    bot.send_message(message.chat.id, "أرسل السعر:")

  elif is_owner(uid) and step == "own_p_price":
    try:
      st["price"] = float(txt)
      st["step"] = "own_p_stock"
      bot.send_message(message.chat.id, "أرسل الكمية:")
    except ValueError:
      bot.send_message(message.chat.id, "⚠️ رقم غير صحيح.")

  elif is_owner(uid) and step == "own_p_stock":
    try:
      st["stock"] = int(txt)
      st["step"] = "own_p_desc"
      bot.send_message(message.chat.id, "أرسل الوصف:")
    except ValueError:
      bot.send_message(message.chat.id, "⚠️ عدد غير صحيح.")

  elif is_owner(uid) and step == "own_p_desc":
    products = load_products()
    nid = max([p["id"] for p in products], default=0) + 1
    products.append({
        "id": nid,
        "category": st["cat"],
        "name": st["name"],
        "price": st["price"],
        "stock": st["stock"],
        "description": txt,
    })
    save_products(products)
    user_states.pop(uid, None)
    bot.send_message(message.chat.id, "✅ تمت إضافة السلعة بنجاح.")


print("البوت يعمل الآن...")
bot.infinity_polling(skip_pending=True)
