import logging
import random
import asyncio
import json
import os
import io
import threading
import urllib.parse
import urllib.request
from datetime import datetime
from flask import Flask
from telegram import Update, ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup, ChatPermissions
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, CallbackQueryHandler, filters

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# --- TẠO WEB SERVER BẰNG FLASK ĐỂ UPTIMEROBOT NHẬN DIỆN 200 OK ---
app = Flask(__name__)

@app.route('/')
def health_check():
    return "Bot is alive and running 24/7!", 200

def run_web_server():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

threading.Thread(target=run_web_server, daemon=True).start()

# --- QUẢN LÝ DỮ LIỆU BỀN VỮNG (LƯU RA FILE JSON) ---
DB_FILE = "database.json"

def load_data():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return {int(k): v for k, v in data.items()}
        except Exception as e:
            logging.error(f"Lỗi đọc database: {e}")
    return {}

def save_data():
    try:
        with open(DB_FILE, "w", encoding="utf-8") as f:
            json.dump(users_db, f, ensure_ascii=False, indent=4)
    except Exception as e:
        logging.error(f"Lỗi lưu database: {e}")

# --- DỮ LIỆU HỆ THỐNG ---
users_db = load_data()
giftcode_db = {}
pending_nap = {}
pending_rut = {}

# --- CẤU HÌNH TOKEN, ID NHÓM/KÊNH & ĐƯỜNG DẪN ---
TOKEN = "9211590100:AAE2WQPgs9F9ffejI4FuGgSAPO9WWd_6BKc"
ADMIN_IDS = [9271907778]
GROUP_CHAT_ID = -1005962638958
BACCARAT_GROUP_CHAT_ID = -1005729153039

# Kênh riêng tổng hợp lịch sử các phiên vừa qua
HISTORY_CHANNEL_ID = -1005673796866
HISTORY_CHANNEL_URL = "https://t.me/kk88lichsu"

BOT_URL = "https://t.me/kk88game_bot"
NAP_BOT_USERNAME = "kk88game_bot"
NAP_BOT_URL = f"https://t.me/{NAP_BOT_USERNAME}"
TAIXIU_ROOM_URL = "https://t.me/kk88chatgame"
BACCARAT_ROOM_URL = "https://t.me/kk88bacarat"

BANK_BIN = "970436"  # VIETCOMBANK
BANK_NAME = "VIETCOMBANK"
BANK_STK = "9327436960"
BANK_OWNER = "LUC TUAN HUNG"

# Biến toàn cục quản lý phiên Tài Xỉu
forced_dice_result = None
current_session = 200598
huvang_pool = 295000
session_bets = {"T": 0, "X": 0, "C": 0, "L": 0}
user_session_bets = {}
user_session_total_bet = {}
history_sessions = []
is_betting_open = False
lucky_number = 79
lucky_reward = 50000

# Biến toàn cục quản lý phiên Baccarat
current_bac_session = 78351
bac_session_bets = {"C": 0, "P": 0, "H": 0}
user_bac_session_bets = {}
history_bac_sessions = []
is_bac_betting_open = False

is_loop_running = False
is_bac_loop_running = False

def tao_link_qr(amount: int, noi_dung: str) -> str:
    add_info = urllib.parse.quote(noi_dung)
    account_name = urllib.parse.quote(BANK_OWNER)
    return f"https://img.vietqr.io/image/{BANK_BIN}-{BANK_STK}-compact2.png?amount={amount}&addInfo={add_info}&accountName={account_name}"

def _fetch_qr_bytes(qr_url: str) -> io.BytesIO:
    req = urllib.request.Request(qr_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=6) as resp:
        img_bytes = io.BytesIO(resp.read())
        img_bytes.name = "vietqr.png"
        return img_bytes

def get_user(user_id):
    today_str = datetime.now().strftime("%Y-%m-%d")
    if user_id not in users_db:
        users_db[user_id] = {
            "balance": 0,
            "total_bet": 0,
            "required_turnover": 0,
            "vip_points": 0,
            "vip_level": "Đồng 🥉",
            "is_newbie": True,
            "has_received_x2": False,
            "bank_info": None,
            "history_nap": [],
            "history_rut": [],
            "history_choi": [],
            "last_bet_date": "",
            "yesterday_bet": 0,
            "today_bet": 0,
            "last_claim_hoancuoc_date": ""
        }
        save_data()
    else:
        u = users_db[user_id]
        if "today_bet" not in u:
            u["today_bet"] = 0
        if "yesterday_bet" not in u:
            u["yesterday_bet"] = 0
        if "last_bet_date" not in u:
            u["last_bet_date"] = today_str
        if "last_claim_hoancuoc_date" not in u:
            u["last_claim_hoancuoc_date"] = ""

        if u["last_bet_date"] != today_str:
            u["yesterday_bet"] = u["today_bet"]
            u["today_bet"] = 0
            u["last_bet_date"] = today_str
            save_data()

    return users_db[user_id]

def update_vip(user_data):
    total = user_data["total_bet"]
    points = total // 100000
    user_data["vip_points"] = points

    if points >= 1000:
        user_data["vip_level"] = "Chiến Tướng 👑"
    elif points >= 500:
        user_data["vip_level"] = "Cao Thủ 🔥"
    elif points >= 200:
        user_data["vip_level"] = "Kim Cương 💎"
    elif points >= 100:
        user_data["vip_level"] = "Vàng ⭐"
    elif points >= 50:
        user_data["vip_level"] = "Bạc 🥈"
    else:
        user_data["vip_level"] = "Đồng 🥉"

def get_main_menu():
    keyboard = [
        ["📁 Danh sách game", "📄 Tài khoản"],
        ["💲 Nạp Tiền", "💳 Rút Tiền"],
        ["🌸 Chuyển Tiền", "🚀 Dua top"],
        ["🎁 Event", "🔍 Lệnh"]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def build_open_tx_message(session_id: int) -> str:
    return (
        f"🐸 **KK88 - TUNG XX 🎲**\n"
        f"🔥 Xin mời đặt cược phiên XX #{session_id} 🔥\n\n"
        f"💲 Min: `100` | Max mỗi bên: `3.000.000`\n\n"
        f"🎯 Cách chơi: Cửa cược số tiền (VD: `T 10k`, `T all`)\n"
        f"🔵 Tài: `T` | 🔴 Xỉu: `X` | ⚪ Chẵn: `C` | ⚫ Lẻ: `L`"
    )

def build_nap_bot_markup() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(f"💳 Nạp tiền tại @{NAP_BOT_USERNAME}", url=NAP_BOT_URL)]
    ])

def build_history_channel_markup() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📜 Xem kênh Lịch sử phiên", url=HISTORY_CHANNEL_URL)]
    ])

def build_session_result_markup() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("💳 Nạp tiền", url=NAP_BOT_URL),
            InlineKeyboardButton("📜 Lịch sử phiên", callback_data="lich_su_phien")
        ]
    ])

def format_channel_session_message(session_id: int, d1: int, d2: int, d3: int, tx_label: str, cl_label: str, time_str: str) -> str:
    tx_dot = "🔵" if tx_label == "TÀI" else "🔴"
    cl_dot = "⚪" if cl_label == "CHẴN" else "⚫"
    return (
        f"🎲 Kết quả phiên {session_id} 🎲\n"
        f"{d1} {d2} {d3} 👉 {tx_label} {cl_label} {tx_dot} {cl_dot}\n"
        f"🕒 {time_str}"
    )

async def publish_session_to_history_channel(application, session_id: int, d1: int, d2: int, d3: int, tx_label: str, cl_label: str):
    if not HISTORY_CHANNEL_ID:
        return
    now_str = datetime.now().strftime("%H:%M")
    channel_msg = format_channel_session_message(session_id, d1, d2, d3, tx_label, cl_label, now_str)
    try:
        await application.bot.send_message(chat_id=HISTORY_CHANNEL_ID, text=channel_msg)
    except Exception as e:
        logging.error(f"Lỗi gửi kết quả phiên #{session_id} lên kênh lịch sử: {e}")

async def _notify_admins_nap(context: ContextTypes.DEFAULT_TYPE, user_id: int, amount: int, magd: str):
    for admin_id in ADMIN_IDS:
        try:
            await context.bot.send_message(
                chat_id=admin_id,
                text=f"🔔 **MÃ NẠP MỚI**\nID: `{user_id}`\nTiền: `{amount:,}đ`\nMã: `{magd}`\n👉 `/duyet {magd}`",
                parse_mode="Markdown"
            )
        except Exception as e:
            logging.error(f"Lỗi gửi thông báo nạp cho admin {admin_id}: {e}")

async def gui_thong_tin_nap(message_target, context: ContextTypes.DEFAULT_TYPE, user_id: int, amount: int):
    magd = str(random.randint(100000, 999999))
    pending_nap[magd] = {"user_id": user_id, "amount": amount}

    asyncio.create_task(_notify_admins_nap(context, user_id, amount, magd))

    noi_dung_ck = f"SHW{user_id}{random.randint(10000, 99999)}"
    qr_url = tao_link_qr(amount, noi_dung_ck)
    current_balance = get_user(user_id)["balance"]

    caption_text = (
        f"🟩 **THÔNG TIN NẠP TIỀN**\n\n"
        f"🆔 ID: `{user_id}`\n"
        f"🪙 Ví TK: `{current_balance:,}`\n\n"
        f"Số tiền nạp: **{amount:,} VNĐ**\n"
        f"Tiền thưởng: **+0**\n"
        f"Dự kiến nhận được: **{amount:,} VNĐ**\n"
        f"Cách nạp: **BANK**\n"
        f"🏦 Ngân hàng: **{BANK_NAME}**\n"
        f"💳 Số TK: **{BANK_STK}**\n"
        f"👤 Tên TK: **{BANK_OWNER}**\n"
        f"📝 Nội dung chuyển khoản:\n`{noi_dung_ck}`\n\n"
        f"⏳ Đơn sẽ hết hạn sau **10 phút**, vui lòng thanh toán trong thời gian này.\n\n"
        f"✅ Sau khi chuyển khoản thành công 3p chưa nhận được tiền liên hệ hỗ trợ bên dưới."
    )

    try:
        img_bytes = await asyncio.to_thread(_fetch_qr_bytes, qr_url)
        await message_target.reply_photo(photo=img_bytes, caption=caption_text, parse_mode="Markdown")
    except Exception as e:
        logging.error(f"Lỗi tải/gửi ảnh QR VietQR: {e}")
        await message_target.reply_text(
            caption_text + f"\n\n🔗 Link QR dự phòng: [Xem mã QR]({qr_url})",
            parse_mode="Markdown"
        )

async def nap_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return
    user_id = update.effective_user.id
    get_user(user_id)
    if not context.args:
        await update.message.reply_text("⚠️ Dùng: `/nap [số_tiền]` (Ví dụ: `/nap 500000` hoặc `/nap 50k`)", parse_mode="Markdown")
        return

    raw = context.args[0].lower().replace(",", "").replace(".", "")
    try:
        if raw.endswith("k"):
            amount = int(raw[:-1]) * 1000
        elif raw.endswith("m"):
            amount = int(raw[:-1]) * 1000000
        else:
            amount = int(raw)
    except ValueError:
        await update.message.reply_text("❌ Số tiền nạp không hợp lệ!", parse_mode="Markdown")
        return

    if amount < 10000:
        await update.message.reply_text("❌ Nạp tối thiểu là **10.000đ**!", parse_mode="Markdown")
        return

    await gui_thong_tin_nap(update.message, context, user_id, amount)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    get_user(user_id)
    text = (
        f"🔵 **ID của bạn là `{user_id}`**\n\n"
        f"🎁 **QUY ĐỊNH NẠP & RÚT:**\n"
        f"• **Nạp lần đầu:** X2 số tiền (Yêu cầu vòng cược **x4** mới được rút)\n"
        f"• **Nạp từ lần 2:** Yêu cầu vòng cược **x2** mới được rút\n\n"
        f"🏛️ Tham gia Room TX để săn hũ và nhận giftcode hằng ngày {TAIXIU_ROOM_URL}"
    )
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=get_main_menu())

async def sodu_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user = get_user(user_id)
    await update.message.reply_text(
        f"🪙 Số dư : `{user['balance']:,} VNĐ`",
        parse_mode="Markdown"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global is_betting_open, is_bac_betting_open
    if not update.message or not update.message.text:
        return

    text = update.message.text.strip()
    user_id = update.effective_user.id
    user = get_user(user_id)

    parts = text.split()
    if len(parts) == 2 and parts[0].upper() in ["T", "X", "C", "L", "P", "H"]:
        choice = parts[0].upper()
        amount_str = parts[1].lower()

        # --- XỬ LÝ CƯỢC BACCARAT (C, P, H) ---
        if choice in ["C", "P", "H"] and update.message.chat.type in ["group", "supergroup"] and update.message.chat.id == GROUP_CHAT_ID:
            pass
        elif choice in ["C", "P", "H"] and (update.message.chat.type == "private" or (update.message.chat.type in ["group", "supergroup"] and update.message.chat.id == BACCARAT_GROUP_CHAT_ID)):
            if not is_bac_betting_open:
                await update.message.reply_text("❌ Đã hết thời gian đặt cược Baccarat cho phiên này! Vui lòng chờ phiên sau.", parse_mode="Markdown")
                return

            if amount_str in ["max", "all"]:
                bet_amount = user["balance"]
                if user["is_newbie"] and bet_amount > 10000:
                    bet_amount = 10000
            else:
                try:
                    cleaned_amount = amount_str.replace(",", "").replace(".", "")
                    if cleaned_amount.endswith("k"):
                        bet_amount = int(cleaned_amount[:-1]) * 1000
                    elif cleaned_amount.endswith("m"):
                        bet_amount = int(cleaned_amount[:-1]) * 1000000
                    else:
                        bet_amount = int(cleaned_amount)
                except ValueError:
                    return

            if bet_amount < 1000:
                await update.message.reply_text("❌ Mức cược tối thiểu Baccarat là `1.000 VNĐ`!", parse_mode="Markdown")
                return

            if bet_amount > 10000000:
                await update.message.reply_text("❌ Mức cược tối đa mỗi người chơi là `10.000.000 VNĐ`!", parse_mode="Markdown")
                return

            if bac_session_bets[choice] + bet_amount > 50000000:
                allowed_max = 50000000 - bac_session_bets[choice]
                await update.message.reply_text(f"❌ Cửa này đã gần đạt mốc tối đa 50M! Bạn chỉ có thể đặt tối đa thêm `{allowed_max:,} VNĐ`.", parse_mode="Markdown")
                return

            if user_id not in user_bac_session_bets:
                user_bac_session_bets[user_id] = {"C": 0, "P": 0, "H": 0}

            current_user_bac_bets = user_bac_session_bets[user_id]
            active_doors_count = sum(1 for d in ["C", "P", "H"] if current_user_bac_bets[d] > 0 or d == choice)
            if active_doors_count > 2 and current_user_bac_bets[choice] == 0:
                await update.message.reply_text("❌ Mỗi phiên chỉ được đặt tối đa **2 cửa** trong C / P / H!", parse_mode="Markdown")
                return

            if user["balance"] < bet_amount:
                await update.message.reply_text("❌ Số dư tài khoản không đủ để đặt cược số tiền này!", parse_mode="Markdown")
                return

            user["balance"] -= bet_amount
            user["total_bet"] += bet_amount
            user["today_bet"] += bet_amount
            save_data()

            bac_session_bets[choice] += bet_amount
            user_bac_session_bets[user_id][choice] += bet_amount

            door_display = {"C": "🔴 Cái", "P": "🔵 Con", "H": "🟡 Hòa"}
            ma_gd = f"SHW{''.join(random.choices('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=12))}"
            masked_id = f"****{str(user_id)[-4:]}"
            max_thang = int(bet_amount * 1.95) if choice in ["C", "P"] else bet_amount * 8

            chat_type = update.message.chat.type
            if chat_type in ["group", "supergroup"]:
                msg_text = (
                    f"✅ Đặt thành công — Phiên #{current_bac_session}\n\n"
                    f"⚡️ ID：`{masked_id}`\n"
                    f"{door_display[choice]} · `{bet_amount:,}`đ\n"
                    f"💲 Tỷ lệ x1.95 · Max thắng số tiền `{max_thang:,}`đ\n\n"
                    f"📎 Mã：`{ma_gd}`"
                )
            else:
                msg_text = (
                    f"Ẩn Danh Đặt thành công — Phiên #{current_bac_session}\n\n"
                    f"⚡️ ID：`{masked_id}`\n"
                    f"{door_display[choice]} · `{bet_amount:,}`đ\n"
                    f"💲 Tỷ lệ x1.95 · Max thắng số tiền `{max_thang:,}`đ\n\n"
                    f"📎 Mã：`{ma_gd}`"
                )
            await update.message.reply_text(msg_text, parse_mode="Markdown")
            return

        # --- XỬ LÝ CƯỢC TÀI XỈU (T, X, C, L) ---
        if choice in ["T", "X", "C", "L"]:
            if not is_betting_open:
                await update.message.reply_text("❌ Đã hết thời gian đặt cược Tài Xỉu cho phiên này! Vui lòng chờ phiên sau.", parse_mode="Markdown")
                return

            if user_id in user_session_bets:
                current_user_bets = user_session_bets[user_id]
                if choice == "T" and current_user_bets.get("X", 0) > 0:
                    await update.message.reply_text("❌ Bạn đã đặt cửa XỈU rồi, không thể đặt thêm TÀI trong phiên này!", parse_mode="Markdown")
                    return
                if choice == "X" and current_user_bets.get("T", 0) > 0:
                    await update.message.reply_text("❌ Bạn đã đặt cửa TÀI rồi, không thể đặt thêm XỈU trong phiên này!", parse_mode="Markdown")
                    return
                if choice == "C" and current_user_bets.get("L", 0) > 0:
                    await update.message.reply_text("❌ Bạn đã đặt cửa LẺ rồi, không thể đặt thêm CHẴN trong phiên này!", parse_mode="Markdown")
                    return
                if choice == "L" and current_user_bets.get("C", 0) > 0:
                    await update.message.reply_text("❌ Bạn đã đặt cửa CHẴN rồi, không thể đặt thêm LẺ trong phiên này!", parse_mode="Markdown")
                    return

            if amount_str in ["max", "all"]:
                bet_amount = user["balance"]
                if user["is_newbie"] and bet_amount > 10000:
                    bet_amount = 10000
            else:
                try:
                    cleaned_amount = amount_str.replace(",", "").replace(".", "")
                    if cleaned_amount.endswith("k"):
                        bet_amount = int(cleaned_amount[:-1]) * 1000
                    elif cleaned_amount.endswith("m"):
                        bet_amount = int(cleaned_amount[:-1]) * 1000000
                    else:
                        bet_amount = int(cleaned_amount)
                except ValueError:
                    return

            if bet_amount < 100:
                await update.message.reply_text("❌ Mức cược tối thiểu là `100 VNĐ`!", parse_mode="Markdown")
                return

            if session_bets[choice] >= 3000000:
                await update.message.reply_text(f"❌ Cửa này đã đạt mức tối đa `3.000.000 VNĐ` (Max 3m). Không nhận thêm cược!", parse_mode="Markdown")
                return

            if session_bets[choice] + bet_amount > 3000000:
                allowed_max = 3000000 - session_bets[choice]
                await update.message.reply_text(f"❌ Cửa này đã gần đạt mốc 3M! Bạn chỉ có thể đặt tối đa thêm `{allowed_max:,} VNĐ`.", parse_mode="Markdown")
                return

            if user["is_newbie"] and bet_amount > 10000:
                await update.message.reply_text("⚠️ Bạn đang là Tân thủ (Giới hạn cược max 10k). Vui lòng nạp tiền hoặc nhờ Admin mở khóa!", parse_mode="Markdown")
                return
            if user["balance"] < bet_amount:
                await update.message.reply_text("❌ Số dư tài khoản không đủ để đặt cược số tiền này!", parse_mode="Markdown")
                return

            user["balance"] -= bet_amount
            user["total_bet"] += bet_amount
            user["today_bet"] += bet_amount
            save_data()

            session_bets[choice] += bet_amount
            if user_id not in user_session_bets:
                user_session_bets[user_id] = {"T": 0, "X": 0, "C": 0, "L": 0}
            user_session_bets[user_id][choice] += bet_amount

            user_session_total_bet[user_id] = user_session_total_bet.get(user_id, 0) + bet_amount

            chat_type = update.message.chat.type
            if chat_type in ["group", "supergroup"]:
                await update.message.reply_text(
                    f"🌟 **Đặt thành công phiên XX**\n"
                    f"**#{current_session}**\n"
                    f"{choice} {bet_amount:,}\n"
                    f"Số dư sau khi cược: {user['balance']:,}",
                    parse_mode="Markdown"
                )
            else:
                await update.message.reply_text(
                    f"🌟 **Đặt thành công phiên XX #{current_session}**\n"
                    f"{choice} {bet_amount:,}\n"
                    f"Số dư sau khi cược: {user['balance']:,}",
                    parse_mode="Markdown"
                )
            return

    if text == "💲 Nạp Tiền":
        await update.message.reply_text(
            f"💳 **NẠP TIỀN**\n\n"
            f"Vui lòng nhấn nút bên dưới để vào bot nạp tiền **@{NAP_BOT_USERNAME}**:\n"
            f"👉 {NAP_BOT_URL}",
            parse_mode="Markdown",
            reply_markup=build_nap_bot_markup()
        )
        return

    if text == "📄 Tài khoản":
        update_vip(user)
        keyboard = [
            [InlineKeyboardButton("📈 LS nạp", callback_data="ls_nap"), InlineKeyboardButton("📉 LS rút", callback_data="ls_rut")],
            [InlineKeyboardButton("📊 LS chơi", callback_data="ls_choi"), InlineKeyboardButton("👑 VIP", callback_data="vip_info")],
            [InlineKeyboardButton("🎁 Nhập giftcode", callback_data="nhap_gc"), InlineKeyboardButton("🎫 Mua giftcode", callback_data="mua_gc")],
            [InlineKeyboardButton("💸 Hoàn cược ngày", callback_data="hc_ngay"), InlineKeyboardButton("💰 Hoàn cược tuần", callback_data="hc_tuan")],
            [InlineKeyboardButton("🛡️ Hoàn thua ngày", callback_data="ht_ngay"), InlineKeyboardButton("🛡️ Hoàn thua tuần", callback_data="ht_tuan")],
            [InlineKeyboardButton("🎧 Hỗ trợ", callback_data="ho_tro")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        x2_status = "Đã sử dụng ✅" if user.get("has_received_x2", False) else "Chưa sử dụng (Được X2 lần nạp đầu) 🔥"
        req_turnover = user.get("required_turnover", 0)
        current_total_bet = user["total_bet"]

        info_text = (
            f"🏛️ **THÔNG TIN TÀI KHOẢN**\n"
            f"🆔 ID: `{user_id}`\n"
            f"🪙 Số dư hiện tại: `{user['balance']:,} VNĐ`\n"
            f"🎁 Khuyến mãi Nạp X2: `{x2_status}`\n"
            f"📊 Vòng cược yêu cầu để rút: `{current_total_bet:,} / {req_turnover:,}đ`\n"
            f"👑 Cấp Vip: `{user['vip_level']}` (Điểm: {user['vip_points']})\n"
            f"🔰 Cấp bậc: {'Tân thủ (Max cược 10k)' if user['is_newbie'] else 'Chính thức (Không giới hạn)'}\n\n"
            f"- Tổng cược tích lũy: `{current_total_bet:,}đ`"
        )
        await update.message.reply_text(info_text, parse_mode="Markdown", reply_markup=reply_markup)
        return

    if text == "📁 Danh sách game":
        await update.message.reply_text(
            f"📁 **DANH SÁCH GAME**\n"
            f"• Tài Xỉu XX: {TAIXIU_ROOM_URL}\n"
            f"• Baccarat: {BACCARAT_ROOM_URL}",
            parse_mode="Markdown"
        )
        return

    if text == "💳 Rút Tiền":
        await update.message.reply_text(
            "💳 **RÚT TIỀN**\nVui lòng liên hệ hỗ trợ hoặc kiểm tra vòng cược trong mục **📄 Tài khoản**.",
            parse_mode="Markdown"
        )
        return

    if text == "🌸 Chuyển Tiền":
        await update.message.reply_text("🌸 Chức năng chuyển tiền đang được cập nhật.", parse_mode="Markdown")
        return

    if text == "🚀 Dua top":
        await update.message.reply_text("🚀 Bảng xếp hạng đua top đang được cập nhật.", parse_mode="Markdown")
        return

    if text == "🎁 Event":
        await update.message.reply_text(
            f"🎁 **SỰ KIỆN & GIFTCODE**\nTham gia room để nhận ưu đãi: {TAIXIU_ROOM_URL}",
            parse_mode="Markdown"
        )
        return

    if text == "🔍 Lệnh":
        await update.message.reply_text(
            "🔍 **DANH SÁCH LỆNH**\n"
            "• `/start` - Mở menu chính\n"
            "• `/sodu` - Kiểm tra số dư\n"
            "• `/nap [số_tiền]` - Tạo đơn nạp trực tiếp\n"
            "• Cược TX: `T 10k`, `X 10k`, `C 10k`, `L 10k`\n"
            "• Cược Baccarat: `C 10k`, `P 10k`, `H 10k`",
            parse_mode="Markdown"
        )
        return

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return

    data = query.data
    user_id = query.from_user.id
    user = get_user(user_id)

    if data == "nap_tien":
        await query.message.reply_text(
            f"💳 Vui lòng vào **@{NAP_BOT_USERNAME}** để thực hiện nạp tiền:\n👉 {NAP_BOT_URL}",
            parse_mode="Markdown",
            reply_markup=build_nap_bot_markup()
        )
        await query.answer()
        return

    if data == "lich_su_phien":
        recent = history_sessions[-10:]
        recent_lines = "\n".join(
            f"• #{s['session']} | {s['d1']} {s['d2']} {s['d3']} | {s['tx']} {s['cl']} ({s['time']})" 
            for s in reversed(recent)
        ) if recent else "Chưa có phiên nào được lưu trong bộ nhớ hiện tại."
        await query.message.reply_text(
            f"📜 **LỊCH SỬ XÚC XẮC**\n\n"
            f"Kênh tổng hợp đầy đủ các phiên vừa qua:\n👉 {HISTORY_CHANNEL_URL}\n\n"
            f"**10 phiên gần nhất:**\n{recent_lines}",
            parse_mode="Markdown",
            reply_markup=build_history_channel_markup()
        )
        await query.answer()
        return

    if data == "ls_nap":
        items = user.get("history_nap", [])
        msg = "📈 **LỊCH SỬ NẠP**\n" + ("\n".join(str(x) for x in items[-10:]) if items else "Chưa có giao dịch.")
    elif data == "ls_rut":
        items = user.get("history_rut", [])
        msg = "📉 **LỊCH SỬ RÚT**\n" + ("\n".join(str(x) for x in items[-10:]) if items else "Chưa có giao dịch.")
    elif data == "ls_choi":
        items = user.get("history_choi", [])
        msg = "📊 **LỊCH SỬ CHƠI**\n" + ("\n".join(str(x) for x in items[-10:]) if items else "Chưa có lượt chơi.")
    elif data == "vip_info":
        update_vip(user)
        msg = f"👑 **THÔNG TIN VIP**\nCấp hiện tại: {user['vip_level']}\nĐiểm VIP: {user['vip_points']}"
    elif data in ["nhap_gc", "mua_gc"]:
        msg = "🎁 Vui lòng liên hệ hỗ trợ để nhận/mua giftcode."
    elif data in ["hc_ngay", "hc_tuan", "ht_ngay", "ht_tuan"]:
        msg = "💰 Chức năng hoàn cược/hoàn thua đang được đồng bộ."
    elif data == "ho_tro":
        msg = f"🎧 Hỗ trợ trực tiếp tại: {TAIXIU_ROOM_URL}"
    else:
        msg = "ℹ️ Đã ghi nhận thao tác."

    await query.answer()
    await query.message.reply_text(msg, parse_mode="Markdown")

async def taixiu_loop(application):
    global is_loop_running, is_betting_open, current_session, session_bets, user_session_bets, user_session_total_bet, huvang_pool, forced_dice_result, history_sessions
    if is_loop_running:
        return
    is_loop_running = True

    while True:
        try:
            session_bets = {"T": 0, "X": 0, "C": 0, "L": 0}
            user_session_bets = {}
            user_session_total_bet = {}
            is_betting_open = True

            await application.bot.send_message(
                chat_id=GROUP_CHAT_ID,
                text=build_open_tx_message(current_session),
                parse_mode="Markdown"
            )

            for remaining in range(45, 0, -1):
                if remaining in (30, 15, 5):
                    await application.bot.send_message(
                        chat_id=GROUP_CHAT_ID,
                        text=f"⏳ Phiên XX #{current_session} còn **{remaining}s** để đặt cược!"
                    )
                await asyncio.sleep(1)
            is_betting_open = False
            await application.bot.send_message(
                chat_id=GROUP_CHAT_ID,
                text=f"🎲 Hết giờ cược phiên XX #{current_session}! Đang tung XX..."
            )

            if forced_dice_result and len(forced_dice_result) == 3:
                d1, d2, d3 = forced_dice_result
                forced_dice_result = None
            else:
                d1, d2, d3 = random.randint(1, 6), random.randint(1, 6), random.randint(1, 6)

            total = d1 + d2 + d3
            tx_label = "TÀI" if total >= 11 else "XỈU"
            cl_label = "CHẴN" if total % 2 == 0 else "LẺ"
            huvang_pool += 132
            now_str = datetime.now().strftime("%H:%M")

            history_sessions.append({
                "session": current_session,
                "d1": d1,
                "d2": d2,
                "d3": d3,
                "total": total,
                "tx": tx_label,
                "cl": cl_label,
                "time": now_str
            })
            if len(history_sessions) > 200:
                history_sessions = history_sessions[-200:]

            result_text = (
                f"🎉 Kết quả XX phiên #{current_session}\n\n"
                f"| {d1} {d2} {d3}  {tx_label} {cl_label}\n"
                f"| Tổng điểm xúc xắc: {total} (3-18)\n"
                f"| Hũ hiện tại: {huvang_pool:,}"
            )
            await application.bot.send_message(
                chat_id=GROUP_CHAT_ID,
                text=result_text,
                reply_markup=build_session_result_markup()
            )

            await publish_session_to_history_channel(
                application, current_session, d1, d2, d3, tx_label, cl_label
            )

            current_session += 1
            await asyncio.sleep(5)
        except Exception as e:
            logging.error(f"Lỗi vòng lặp Tài Xỉu: {e}")
            await asyncio.sleep(5)

async def post_init(application):
    asyncio.create_task(taixiu_loop(application))

def main():
    app_bot = ApplicationBuilder().token(TOKEN).post_init(post_init).build()
    app_bot.add_handler(CommandHandler("start", start))
    app_bot.add_handler(CommandHandler("sodu", sodu_command))
    app_bot.add_handler(CommandHandler("nap", nap_command))
    app_bot.add_handler(CallbackQueryHandler(handle_callback))
    app_bot.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app_bot.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
