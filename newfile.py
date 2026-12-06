import requests
import sqlite3
import random
import datetime
import time

# =========================
# GASTER PIRATESHIP
# =========================

BOT_NAME = "GASTER PIRATESHIP"
PANEL_NAME = "GASTER PANEL"

ADMIN_ID = "u0BhjlI07a83a70dcc72fbe2e73bbd02"

START_MONEY = 10000

print("GASTER PIRATESHIP")
print("GASTER PANEL")

# =========================
# DATABASE
# =========================

db = sqlite3.connect("gaster.db", check_same_thread=False)
cursor = db.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS players (
    user_id TEXT PRIMARY KEY,
    money INTEGER DEFAULT 10000,
    job TEXT DEFAULT 'بیکار',
    level INTEGER DEFAULT 1,
    vip INTEGER DEFAULT 0
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS daily_rewards (
    user_id TEXT PRIMARY KEY,
    last_date TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS banned_players (
    user_id TEXT PRIMARY KEY
)
""")

db.commit()

print("DATABASE READY!")

# =========================
# JOBS
# =========================

JOBS = {
    "هکر": 500,
    "دزد": 400,
    "بانکدار": 600,
    "جواهرفروش": 700,
    "سرمایه‌گذار": 800,
    "صاحب کازینو": 1000,
    "پلیس": 450,
    "کارآگاه": 550,
    "معدنچی": 350,
    "تاجر": 650,
    "برنامه‌نویس": 750,
    "گنج‌یاب": 900
}

print("12 JOBS LOADED!")

# =========================
# PLAYER SYSTEM
# =========================

def create_player(uid):
    cursor.execute(
        "INSERT OR IGNORE INTO players(user_id) VALUES(?)",
        (str(uid),)
    )
    db.commit()


def get_player(uid):
    create_player(uid)

    cursor.execute(
        "SELECT money, job, level, vip FROM players WHERE user_id=?",
        (str(uid),)
    )

    return cursor.fetchone()


def profile(uid):
    money, job, level, vip = get_player(uid)

    return (
        "🏴‍☠️ GASTER PROFILE\n"
        "━━━━━━━━━━━━━━\n"
        "🆔 ID: " + str(uid) + "\n"
        "💰 Money: " + str(money) + "$\n"
        "💼 Job: " + job + "\n"
        "⭐ Level: " + str(level) + "\n"
        "👑 VIP: " + ("فعال" if vip else "غیرفعال") + "\n"
        "━━━━━━━━━━━━━━"
    )


def balance(uid):
    money, job, level, vip = get_player(uid)
    return "💰 موجودی شما: " + str(money) + "$"


print("PROFILE SYSTEM READY!")

# =========================
# JOB SYSTEM
# =========================

def show_jobs():
    result = "💼 GASTER JOBS\n\n"

    for job, income in JOBS.items():
        result += job + " : " + str(income) + "$\n"

    return result


def choose_job(uid, job):
    if job not in JOBS:
        return "❌ این شغل وجود ندارد!"

    create_player(uid)

    cursor.execute(
        "UPDATE players SET job=? WHERE user_id=?",
        (job, str(uid))
    )

    db.commit()

    return "✅ شغل شما شد: " + job


def work(uid):
    money, job, level, vip = get_player(uid)

    if job == "بیکار":
        return "❌ اول یک شغل انتخاب کن!\n/jobs"

    income = JOBS[job] * level

    if vip:
        income = int(income * 1.5)

    cursor.execute(
        "UPDATE players SET money=money+? WHERE user_id=?",
        (income, str(uid))
    )

    db.commit()

    return "💰 درآمد شما: " + str(income) + "$"


print("JOB SYSTEM READY!")

# =========================
# UPGRADE SYSTEM
# =========================

def upgrade_job(uid):
    money, job, level, vip = get_player(uid)

    if job == "بیکار":
        return "❌ اول شغل انتخاب کن!"

    if level >= 10:
        return "⭐ شغل شما به سطح 10 رسیده!"

    price = level * 2000

    if money < price:
        return "❌ پول کافی نداری!\nهزینه: " + str(price)

    cursor.execute(
        "UPDATE players SET money=money-?, level=level+1 WHERE user_id=?",
        (price, str(uid))
    )

    db.commit()

    return "✅ ارتقا موفق!\nسطح جدید: " + str(level + 1)


print("JOB UPGRADE SYSTEM READY!")

# =========================
# CASINO
# =========================

def casino_guess(uid, bet, guess):
    money, job, level, vip = get_player(uid)

    if bet < 100:
        return "حداقل شرط 100 دلار است!"

    if bet > money:
        return "❌ پول کافی نداری!"

    if guess not in [1, 2, 3]:
        return "عدد باید 1، 2 یا 3 باشد!"

    result = random.randint(1, 3)

    cursor.execute(
        "UPDATE players SET money=money-? WHERE user_id=?",
        (bet, str(uid))
    )

    if guess == result:
        prize = bet * 3

        cursor.execute(
            "UPDATE players SET money=money+? WHERE user_id=?",
            (prize, str(uid))
        )

        db.commit()

        return (
            "🎉 برنده شدی!\n"
            "🎁 جایزه: " + str(prize) + "$\n"
            "🎲 عدد درست: " + str(result)
        )

    db.commit()

    return (
        "😢 باختی!\n"
        "🎲 عدد درست: " + str(result) + "\n"
        "💸 مبلغ باخت: " + str(bet) + "$"
    )


print("GASTER CASINO READY!")

# =========================
# DAILY REWARD
# =========================

def daily_reward(uid):
    create_player(uid)

    today = str(datetime.date.today())

    cursor.execute(
        "SELECT last_date FROM daily_rewards WHERE user_id=?",
        (str(uid),)
    )

    data = cursor.fetchone()

    if data and data[0] == today:
        return "❌ جایزه امروزت رو قبلاً گرفتی!"

    reward = 2000

    cursor.execute(
        "UPDATE players SET money=money+? WHERE user_id=?",
        (reward, str(uid))
    )

    cursor.execute(
        "INSERT OR REPLACE INTO daily_rewards VALUES (?,?)",
        (str(uid), today)
    )

    db.commit()

    return "🎁 جایزه روزانه: " + str(reward) + "$"


print("DAILY SYSTEM READY!")

# =========================
# LEADERBOARD
# =========================

def leaderboard():
    cursor.execute(
        "SELECT user_id, money FROM players ORDER BY money DESC LIMIT 10"
    )

    players = cursor.fetchall()

    result = "🏆 GASTER TOP PLAYERS\n\n"

    for i, player in enumerate(players, 1):
        result += (
            str(i) + ". " +
            str(player[0]) + " : " +
            str(player[1]) + "$\n"
        )

    return result


print("LEADERBOARD SYSTEM READY!")

# =========================
# ROBBERY
# =========================

def rob_player(uid, target, amount):
    create_player(uid)
    create_player(target)

    if str(uid) == str(target):
        return "❌ نمی‌توانی از خودت دزدی کنی!"

    if amount < 100:
        return "حداقل سرقت 100 دلار است!"

    money, job, level, vip = get_player(uid)

    if money < 100:
        return "برای سرقت حداقل 100 دلار لازم داری!"

    cursor.execute(
        "SELECT money FROM players WHERE user_id=?",
        (str(target),)
    )

    target_money = cursor.fetchone()[0]

    if target_money < amount:
        return "پول بازیکن کافی نیست!"

    if random.randint(1, 100) <= 50:
        cursor.execute(
            "UPDATE players SET money=money-? WHERE user_id=?",
            (amount, str(target))
        )

        cursor.execute(
            "UPDATE players SET money=money+? WHERE user_id=?",
            (amount, str(uid))
        )

        db.commit()

        return "🏴‍☠️ دزدی موفق شد!\n💰 مبلغ: " + str(amount) + "$"

    return "🚔 دزدی ناموفق بود!"


print("ROBBERY SYSTEM READY!")

# =========================
# MONEY TRANSFER
# =========================

def transfer_money(uid, target, amount):
    if str(uid) == str(target):
        return "نمی‌توانی به خودت پول بدهی!"

    if amount <= 0:
        return "مبلغ نامعتبر است!"

    money, job, level, vip = get_player(uid)
    create_player(target)

    if money < amount:
        return "پول کافی نداری!"

    cursor.execute(
        "UPDATE players SET money=money-? WHERE user_id=?",
        (amount, str(uid))
    )

    cursor.execute(
        "UPDATE players SET money=money+? WHERE user_id=?",
        (amount, str(target))
    )

    db.commit()

    return "✅ انتقال موفق!\n💰 مبلغ: " + str(amount) + "$"


# =========================
# ADMIN SYSTEM
# =========================

def is_admin(uid):
    return str(uid) == ADMIN_ID


def admin_panel():
    return (
        "👑 GASTER PANEL\n"
        "━━━━━━━━━━━━━━\n"
        "/addmoney شناسه مبلغ\n"
        "/removemoney شناسه مبلغ\n"
        "/givevip شناسه\n"
        "/removevip شناسه\n"
        "/ban شناسه\n"
        "/unban شناسه\n"
        "/stats\n"
        "━━━━━━━━━━━━━━"
    )


def admin_stats():
    cursor.execute("SELECT COUNT(*) FROM players")
    players = cursor.fetchone()[0]

    cursor.execute("SELECT SUM(money) FROM players")
    money = cursor.fetchone()[0] or 0

    cursor.execute("SELECT COUNT(*) FROM banned_players")
    banned = cursor.fetchone()[0]

    return (
        "📊 GASTER STATISTICS\n"
        "👥 Players: " + str(players) + "\n"
        "💰 Total Money: " + str(money) + "$\n"
        "🚫 Banned: " + str(banned)
    )


print("GASTER ADMIN PANEL READY!")

# =========================
# HELP
# =========================

HELP = (
    "🏴‍☠️ GASTER PIRATESHIP\n"
    "━━━━━━━━━━━━━━\n"
    "/profile - پروفایل\n"
    "/balance - موجودی\n"
    "/jobs - شغل‌ها\n"
    "/job نام_شغل - انتخاب شغل\n"
    "/work - کار کردن\n"
    "/upgrade - ارتقای شغل\n"
    "/bet مبلغ عدد - شرط‌بندی\n"
    "/daily - جایزه روزانه\n"
    "/top - رتبه‌بندی\n"
    "/rob شناسه مبلغ - دزدی\n"
    "/pay شناسه مبلغ - انتقال پول\n"
    "/myid - شناسه شما\n"
    "/admin - پنل مدیریت\n"
    "━━━━━━━━━━━━━━"
)

# =========================
# RUBIKA CONNECTOR
# =========================

print("GASTER RUBIKA CONNECTOR STARTING...")

TOKEN = input("Enter your Rubika bot token: ").strip()

API = "https://botapi.rubika.ir/v3/" + TOKEN + "/"

try:
    check = requests.post(
        API + "getMe",
        json={},
        timeout=20
    )

    result = check.json()

    if result.get("status") != "OK":
        print("TOKEN ERROR:", result)
        raise SystemExit

    print("GASTER BOT CONNECTED!")
    print("BOT NAME:", result["data"]["bot"]["username"])

except Exception as error:
    print("CONNECTION ERROR:", error)
    raise SystemExit


offset = None

print("GASTER PIRATESHIP IS ONLINE!")
print("WAITING FOR MESSAGES...")

# =========================
# MAIN LOOP
# =========================

while True:

    try:
        payload = {"limit": 10}

        if offset:
            payload["offset_id"] = offset

        response = requests.post(
            API + "getUpdates",
            json=payload,
            timeout=30
        )

        data = response.json()

        if data.get("status") != "OK":
            print("UPDATE ERROR:", data)
            time.sleep(3)
            continue

        updates = data.get("data", {}).get("updates", [])

        offset = data.get("data", {}).get("next_offset_id", offset)

        for update in updates:

            message = update.get("new_message", {})

            chat_id = (
                update.get("chat_id")
                or message.get("chat_id")
            )

            sender_id = message.get("sender_id", "")
            text = message.get("text", "").strip()

            if not chat_id or not sender_id or not text:
                continue

            uid = str(sender_id)

            print("MESSAGE:", text)

            cursor.execute(
                "SELECT user_id FROM banned_players WHERE user_id=?",
                (uid,)
            )

            if cursor.fetchone():
                answer = "🚫 حساب شما مسدود شده است!"

            else:
                parts = text.split()
                command = parts[0].lower()

                try:

                    if command == "/start":
                        create_player(uid)

                        answer = (
                            "🏴‍☠️ WELCOME TO GASTER PIRATESHIP!\n\n"
                            "🎮 بازی با موفقیت راه‌اندازی شد!\n"
                            "💰 اقتصاد مجازی فعال است.\n"
                            "برای شروع /help را بزن!"
                        )

                    elif command == "/help":
                        answer = HELP

                    elif command == "/myid":
                        answer = "🆔 ID: " + uid

                    elif command == "/profile":
                        answer = profile(uid)

                    elif command == "/balance":
                        answer = balance(uid)

                    elif command == "/jobs":
                        answer = show_jobs()

                    elif command == "/job":
                        if len(parts) < 2:
                            answer = "مثال:\n/job هکر"
                        else:
                            answer = choose_job(uid, " ".join(parts[1:]))

                    elif command == "/work":
                        answer = work(uid)

                    elif command == "/upgrade":
                        answer = upgrade_job(uid)

                    elif command == "/bet":
                        if len(parts) != 3:
                            answer = "مثال:\n/bet 1000 2"
                        else:
                            answer = casino_guess(
                                uid,
                                int(parts[1]),
                                int(parts[2])
                            )

                    elif command == "/daily":
                        answer = daily_reward(uid)

                    elif command == "/top":
                        answer = leaderboard()

                    elif command == "/rob":
                        if len(parts) != 3:
                            answer = "مثال:\n/rob شناسه مبلغ"
                        else:
                            answer = rob_player(
                                uid,
                                parts[1],
                                int(parts[2])
                            )

                    elif command == "/pay":
                        if len(parts) != 3:
                            answer = "مثال:\n/pay شناسه مبلغ"
                        else:
                            answer = transfer_money(
                                uid,
                                parts[1],
                                int(parts[2])
                            )

                    elif command == "/admin":

                        if is_admin(uid):
                            answer = admin_panel()
                        else:
                            answer = "⛔ دسترسی ندارید!"

                    elif command == "/addmoney":

                        if not is_admin(uid):
                            answer = "⛔ دسترسی ندارید!"

                        elif len(parts) != 3:
                            answer = "مثال:\n/addmoney شناسه مبلغ"

                        else:
                            target = parts[1]
                            amount = int(parts[2])

                            if amount <= 0:
                                answer = "مبلغ نامعتبر است!"
                            else:
                                create_player(target)

                                cursor.execute(
                                    "UPDATE players SET money=money+? WHERE user_id=?",
                                    (amount, target)
                                )

                                db.commit()
                                answer = "✅ پول اضافه شد!"

                    elif command == "/removemoney":

                        if not is_admin(uid):
                            answer = "⛔ دسترسی ندارید!"

                        elif len(parts) != 3:
                            answer = "مثال:\n/removemoney شناسه مبلغ"

                        else:
                            target = parts[1]
                            amount = int(parts[2])

                            if amount <= 0:
                                answer = "مبلغ نامعتبر است!"
                            else:
                                cursor.execute(
                                    "UPDATE players SET money=MAX(0,money-?) WHERE user_id=?",
                                    (amount, target)
                                )

                                db.commit()
                                answer = "✅ پول کم شد!"

                    elif command == "/givevip":

                        if not is_admin(uid):
                            answer = "⛔ دسترسی ندارید!"

                        elif len(parts) != 2:
                            answer = "شناسه بازیکن را وارد کن."

                        else:
                            create_player(parts[1])

                            cursor.execute(
                                "UPDATE players SET vip=1 WHERE user_id=?",
                                (parts[1],)
                            )

                            db.commit()
                            answer = "👑 VIP فعال شد!"

                    elif command == "/removevip":

                        if not is_admin(uid):
                            answer = "⛔ دسترسی ندارید!"

                        elif len(parts) != 2:
                            answer = "شناسه بازیکن را وارد کن."

                        else:
                            cursor.execute(
                                "UPDATE players SET vip=0 WHERE user_id=?",
                                (parts[1],)
                            )

                            db.commit()
                            answer = "VIP حذف شد!"

                    elif command == "/ban":

                        if not is_admin(uid):
                            answer = "⛔ دسترسی ندارید!"

                        elif len(parts) != 2:
                            answer = "مثال:\n/ban شناسه"

                        else:
                            cursor.execute(
                                "INSERT OR IGNORE INTO banned_players VALUES (?)",
                                (parts[1],)
                            )

                            db.commit()
                            answer = "🚫 بازیکن مسدود شد!"

                    elif command == "/unban":

                        if not is_admin(uid):
                            answer = "⛔ دسترسی ندارید!"

                        elif len(parts) != 2:
                            answer = "مثال:\n/unban شناسه"

                        else:
                            cursor.execute(
                                "DELETE FROM banned_players WHERE user_id=?",
                                (parts[1],)
                            )

                            db.commit()
                            answer = "✅ بازیکن آزاد شد!"

                    elif command == "/stats":

                        if is_admin(uid):
                            answer = admin_stats()
                        else:
                            answer = "⛔ دسترسی ندارید!"

                    else:
                        answer = "❌ دستور نامعتبر!\n/help"

                except ValueError:
                    answer = "❌ مبلغ یا عدد واردشده معتبر نیست!"

                except Exception as error:
                    print("COMMAND ERROR:", error)
                    answer = "❌ خطا در اجرای دستور!"

            sent = requests.post(
                API + "sendMessage",
                json={
                    "chat_id": chat_id,
                    "text": answer
                },
                timeout=20
            )

            print("SEND RESULT:", sent.text)



    except Exception as error:
        print("ERROR:", error)
        time.sleep(3)