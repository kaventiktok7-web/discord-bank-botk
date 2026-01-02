print("Bot starting...")
import discord
from discord import app_commands
from discord.ext import commands
import json
import os
import random
import time

TOKEN = os.environ.get("DISCORD_TOKEN")
DATA_FILE = "data.json"

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)
tree = bot.tree

# =======================
# قاعدة البيانات
# =======================
if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, "w") as f:
        json.dump({}, f)

def load():
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def get_user(data, user_id):
    uid = str(user_id)
    if uid not in data:
        data[uid] = {
            "money": 0,
            "salary": 0,
            "daily": 0,
            "transfer": 0,
            "rob": 0,
            "robbed": 0
        }
    return data[uid]

# =======================
# تشغيل البوت
# =======================
@bot.event
async def on_ready():
    await tree.sync()
    print("Bot is online")

# =======================
# /راتب
# =======================
@tree.command(name="راتب")
async def salary(interaction: discord.Interaction):
    data = load()
    user = get_user(data, interaction.user.id)
    now = time.time()

    if now - user["salary"] < 7200:
        await interaction.response.send_message("لازم تنتظر ساعتين قبل استخدام الراتب مرة ثانية", ephemeral=True)
        return

    amount = random.randint(20, 45)
    user["money"] += amount
    user["salary"] = now
    save(data)

    await interaction.response.send_message(f"استلمت راتبك: {amount} K")

# =======================
# /يوميتي
# =======================
@tree.command(name="يوميتي")
async def daily(interaction: discord.Interaction):
    data = load()
    user = get_user(data, interaction.user.id)
    now = time.time()

    if now - user["daily"] < 86400:
        await interaction.response.send_message("اليومية تُستخدم مرة كل 24 ساعة", ephemeral=True)
        return

    user["money"] += 85
    user["daily"] = now
    save(data)

    await interaction.response.send_message("استلمت يوميتك: 85 K")

# =======================
# /تحويل
# =======================
@tree.command(name="تحويل")
@app_commands.describe(member="الشخص", amount="المبلغ")
async def transfer(interaction: discord.Interaction, member: discord.Member, amount: int):
    if amount <= 0:
        await interaction.response.send_message("المبلغ غير صحيح", ephemeral=True)
        return

    data = load()
    sender = get_user(data, interaction.user.id)
    receiver = get_user(data, member.id)
    now = time.time()

    if now - sender["transfer"] < 3600:
        await interaction.response.send_message("التحويل متاح مرة كل ساعة", ephemeral=True)
        return

    if sender["money"] < amount:
        await interaction.response.send_message("رصيدك لا يكفي", ephemeral=True)
        return

    sender["money"] -= amount
    receiver["money"] += amount
    sender["transfer"] = now
    save(data)

    await interaction.response.send_message(f"تم تحويل {amount} K إلى {member.mention}")

# =======================
# /توب
# =======================
@tree.command(name="توب")
async def top(interaction: discord.Interaction):
    data = load()
    sorted_users = sorted(data.items(), key=lambda x: x[1]["money"], reverse=True)[:10]

    msg = "أغنى 10 أشخاص:\n"
    for i, (uid, info) in enumerate(sorted_users, start=1):
        user = await bot.fetch_user(int(uid))
        msg += f"{i}- {user.name}: {info['money']} K\n"

    await interaction.response.send_message(msg)

# =======================
# /نهب
# =======================
@tree.command(name="نهب")
@app_commands.describe(member="الشخص المراد نهبه")
async def rob(interaction: discord.Interaction, member: discord.Member):
    if member.id == interaction.user.id:
        await interaction.response.send_message("ما تكدر تسرق نفسك", ephemeral=True)
        return

    data = load()
    robber = get_user(data, interaction.user.id)
    victim = get_user(data, member.id)
    now = time.time()

    if now - robber["rob"] < 28800:
        await interaction.response.send_message("النهب متاح كل 8 ساعات", ephemeral=True)
        return

    if now - victim["robbed"] < 28800:
        await interaction.response.send_message("هذا الشخص تم نهبه مؤخرًا", ephemeral=True)
        return

    success = random.choice([True, False])

    if success:
        stolen = random.randint(10, 40)
        stolen = min(stolen, victim["money"])
        victim["money"] -= stolen
        robber["money"] += stolen
        victim["robbed"] = now
        result = f"نجحت السرقة وسرقت {stolen} K من {member.mention}"
    else:
        loss = random.randint(10, 40)
        loss = min(loss, robber["money"])
        robber["money"] -= loss
        result = f"فشلت السرقة وخسرت {loss} K"

    robber["rob"] = now
    save(data)

    await interaction.response.send_message(result)

# =======================
# /اوامر
# =======================
@tree.command(name="اوامر")
async def commands_list(interaction: discord.Interaction):
    await interaction.response.send_message(
        "/راتب\n"
        "/يوميتي\n"
        "/تحويل\n"
        "/توب\n"
        "/نهب\n"
        "/اوامر"
    )

bot.run (MTQ1NjU3OTU4ODk4NDY3MjMxNg.GGhXi_.5n_Bi9dtpcyTr4qpMKq3aeqKmTWhW8UuZI9bNE)
