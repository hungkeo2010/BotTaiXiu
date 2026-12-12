import asyncio
import io
import json
import logging
import os
import random
import threading
import urllib.parse
import urllib.request
from datetime import datetime
from flask import Flask
from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup,
    Update,
)
from telegram.ext import (
    ApplicationBuilder,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
# --- TẠO WEB SERVER BẰNG FLASK ĐỂ UPTIMEROBOT NHẬN DIỆN 200 OK ---
app = Flask(__name__)


@app.route("/")
def health_check():
    return "Bot is alive and running 24/7!", 200


def run_web_server():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port, use_reloader=False)


threading.Thread(target=run_web_server, daemon=True).start()

# --- QUẢN LÝ DỮ LIỆU BỀN VỮNG (LƯU RA FILE JSON) ---
DB_FILE = "database.json"
_db_lock = threading.Lock()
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
    with _db_lock:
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
TOKEN = os.environ.get("BOT_TOKEN", "9215787417:AAEkMfWnb1_X8koorlbcl8gQgVokHiALfxA")
ADMIN_IDS = [9271907778]
GROUP_CHAT_ID = -1005883343099
BACCARAT_GROUP_CHAT_ID = -1005729153039

HISTORY_CHANNEL_ID = -1005673796866
HISTORY_CHANNEL_URL = "https://t.me/kk88lichsu"

BOT_URL = "https://t.me/kk88trian_bot"
NAP_BOT_USERNAME = "kk88trian_bot"
NAP_BOT_URL = f"https://t.me/{NAP_BOT_USERNAME}"
TAIXIU_ROOM_URL = "https://t.me/kk88chatgame"
BACCARAT_ROOM_URL = "https://t.me/kk88bacarat"

BANK_BIN = "970423"  # VIETCOMBANK
BANK_NAME = "VIETCOMBANK"
BANK_STK = "9327436960"
BANK_OWNER = "LUC TUAN HUNG"

MIN_NAP = 10000
MAX_NAP = 500000000
WITHDRAW_FEE_RATE = 0.01
MIN_WITHDRAW = 50000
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
    return (
        f"https://img.vietqr.io/image/{BANK_BIN}-{BANK_STK}-compact2.png"
        f"?amount={amount}&addInfo={add_info}&accountName={account_name}"
    )


def _fetch_qr_bytes(qr_url: str) -> io.BytesIO:
    req = urllib.request.Request(qr_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=6) as resp:
        img_bytes = io.BytesIO(resp.read())
        img_bytes.name = "vietqr.png"
        return img_bytes


def get_user(user_id: int):
    today_str = datetime.now().strftime("%Y-%m-%d")
    if user_id not in users_db:
        users_db[user_id] = {
            "balance": 0,
            "total_bet": 0,
            "total_deposited": 0,
            "required_turnover": 0,
            "vip_points": 0,
            "vip_level": "Đồng 🥉",
            "is_newbie": True,
            "has_received_x2": False,
            "bank_info": None,
            "history_nap": [],
            "history_rut": [],
            "history_choi": [],
            "last_bet_date": today_str,
            "yesterday_bet": 0,
            "today_bet": 0,
            "last_claim_hoancuoc_date": "",
        }
        save_data()
    else:
        u = users_db[user_id]
        u.setdefault("total_deposited", 0)
        u.setdefault("today_bet", 0)
        u.setdefault("yesterday_bet", 0)
        u.setdefault("last_bet_date", today_str)
        u.setdefault("last_claim_hoancuoc_date", "")
        u.setdefault("history_choi", [])

        if u["last_bet_date"] != today_str:
            u["yesterday_bet"] = u["today_bet"]
            u["today_bet"] = 0
            u["last_bet_date"] = today_str
            save_data()

    return users_db[user_id]
def update_vip(user_data: dict):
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
        ["🎁 Event", "🔍 Lệnh"],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def build_nap_menu_markup() -> InlineKeyboardMarkup:
    presets = [
        [20000, 30000, 50000],
        [100000, 200000, 500000],
        [1000000, 2000000, 5000000],
        [10000000, 20000000, 50000000],
    ]
    rows = [
        [
            InlineKeyboardButton(f"{amt:,}đ".replace(",", "."), callback_data=f"nap_amt_{amt}")
            for amt in row
        ]
        for row in presets
    ]
    rows.append([InlineKeyboardButton("🤖 Mở bot nạp @kk88trian_bot", url=NAP_BOT_URL)])
    return InlineKeyboardMarkup(rows)


def build_nap_menu_text() -> str:
    return (
        "💳 **Chọn mệnh giá nạp tiền**\n\n"
        f"Nạp tối thiểu: **{MIN_NAP:,} đ**\n"
        f"Nạp tối đa: **{MAX_NAP:,} đ**\n\n"
        "Bấm vào button dưới để nạp tiền qua **Chuyển khoản Ngân hàng**\n\n"
        "✍️ **Cách lấy thông tin nạp:**\n"
        "• Gõ lệnh: `/nap số_tiền`\n"
        "  Ví dụ: `/nap 100000`\n"
        "• Hoặc bấm nút số tiền bên dưới để lấy nhanh.\n\n"
        "⚠️ **Lưu ý:**\n"
        "✅ Chuyển đúng **SỐ TIỀN** và **NỘI DUNG** được cung cấp.\n"
        "✅ Mỗi lần nạp cần lấy thông tin **MỚI**.\n"
        "⭕ Không dùng thông tin cũ cho giao dịch sau.\n"
        f"🚨 Nạp tối thiểu: **{MIN_NAP:,}đ**"
    )
def get_withdraw_status(user: dict) -> dict:
    deposited = int(user.get("total_deposited", 0))
    balance = int(user.get("balance", 0))
    current_bet = int(user.get("total_bet", 0))
    newbie_factor = 3 if user.get("is_newbie", False) else 0
    required_bet = max(
        int(user.get("required_turnover", 0)),
        deposited + balance * newbie_factor,
    )
    eligible = current_bet >= required_bet and balance >= MIN_WITHDRAW
    max_raw = max(0, balance)
    max_after_fee = int(max_raw * (1 - WITHDRAW_FEE_RATE))
    return {
        "deposited": deposited,
        "required_bet": required_bet,
        "current_bet": current_bet,
        "eligible": eligible,
        "max_after_fee": max_after_fee,
    }


def build_rut_info_text(user: dict) -> str:
    bank_info = user.get("bank_info")
    if isinstance(bank_info, dict):
        stk_line = (
            f"`{bank_info.get('stk', 'Chưa cài')}` - "
            f"**{bank_info.get('bank', BANK_NAME)}** - "
            f"**{bank_info.get('owner', 'CHƯA CÀI')}**"
        )
    elif bank_info:
        stk_line = f"`{bank_info}`"
    else:
        stk_line = "`Chưa cài đặt STK` - Vui lòng liên hệ Admin để cài STK."

    st = get_withdraw_status(user)
    status_line = (
        "✅ **Đủ điều kiện rút tiền.**"
        if st["eligible"]
        else "❌ **Chưa đủ điều kiện! Vui lòng cược thêm.**"
    )
    return (
        "💳 **THÔNG TIN RÚT TIỀN**\n\n"
        "STK đã cài đặt của bạn:\n"
        f"{stk_line}\n\n"
        "Để đổi STK vui lòng liên hệ Admin.\n\n"
        "💰 **Rút tiền về tài khoản trên:**\n"
        "• `/rut [số tiền]` - VD: `/rut 50000`\n"
        "• `/rut all` - Rút tối đa phần khả dụng (đã trừ phí 1%)\n\n"
        "📋 **Điều kiện rút tiền:**\n"
        "• Cược đủ mốc tiền nạp + số dư tân thủ giữ lại x3.\n"
        f"• Số tiền đã nạp: `{st['deposited']:,}`\n"
        f"• Mốc cược cần đủ: `{st['required_bet']:,}`\n"
        f"• Hiện đã cược: `{st['current_bet']:,}`\n\n"
        f"{status_line}\n\n"
        f"⚠️ **Phí rút 1%**. Rút tối thiểu theo cài đặt bot (thường `{MIN_WITHDRAW:,}đ`)."
    )
def build_open_tx_message(session_id: int) -> str:
    return (
        f"🐸 **KK88 TRI ÂN - TUNG XX 🎲**\n"
        f"🔥 Xin mời đặt cược phiên XX #{session_id} 🔥\n\n"
        f"💲 Min: `100` | Max mỗi bên: `3.000.000`\n\n"
        f"🎯 Cách chơi: Cửa cược số tiền (VD: `T 10k`, `T all`)\n"
        f"🔵 Tài: `T` | 🔴 Xỉu: `X` | ⚪ Chẵn: `C` | ⚫ Lẻ: `L`"
    )


def build_nap_bot_markup() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("💳 Nạp tiền tại @kk88trian_bot", url=NAP_BOT_URL)]
    ])


def build_history_channel_markup() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📜 Xem kênh Lịch sử phiên", url=HISTORY_CHANNEL_URL)]
    ])


def build_session_result_markup() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("💳 Nạp tiền", url=NAP_BOT_URL),
            InlineKeyboardButton("📜 Lịch sử phiên", callback_data="lich_su_phien"),
        ]
    ])


def format_channel_session_message(
    session_id: int, d1: int, d2: int, d3: int, tx_label: str, cl_label: str, time_str: str
) -> str:
    tx_dot = "🔵" if tx_label == "TÀI" else "🔴"
    cl_dot = "⚪" if cl_label == "CHẴN" else "⚫"
    return (
        f"🎲 KK88 TRI ÂN - Kết quả phiên {session_id} 🎲\n"
        f"{d1} {d2} {d3} 👉 {tx_label} {cl_label} {tx_dot} {cl_dot}\n"
        f"🕒 {time_str}"
    )
async def publish_session_to_history_channel(
    application, session_id: int, d1: int, d2: int, d3: int, tx_label: str, cl_label: str
):
    if not HISTORY_CHANNEL_ID:
        return
    now_str = datetime.now().strftime("%H:%M")
    channel_msg = format_channel_session_message(
        session_id, d1, d2, d3, tx_label, cl_label, now_str
    )
    try:
        await application.bot.send_message(chat_id=HISTORY_CHANNEL_ID, text=channel_msg)
    except Exception as e:
        logging.error(f"Lỗi gửi kết quả phiên #{session_id} lên kênh lịch sử: {e}")


async def _notify_admins_nap(
    context: ContextTypes.DEFAULT_TYPE, user_id: int, amount: int, magd: str
):
    for admin_id in ADMIN_IDS:
        try:
            await context.bot.send_message(
                chat_id=admin_id,
                text=(
                    f"🔔 **MÃ NẠP MỚI**\n"
                    f"ID: `{user_id}`\n"
                    f"Tiền: `{amount:,}đ`\n"
                    f"Mã: `{magd}`\n"
                    f"👉 `/duyet {magd}`"
                ),
                parse_mode="Markdown",
            )
        except Exception as e:
            logging.error(f"Lỗi gửi thông báo nạp cho admin {admin_id}: {e}")
async def gui_thong_tin_nap(
    message_target, context: ContextTypes.DEFAULT_TYPE, user_id: int, amount: int
):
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
        f"👤 Chủ TK: **{BANK_OWNER}**\n"
        f"📝 Nội dung chuyển khoản:\n`{noi_dung_ck}`\n\n"
        f"⏳ Đơn sẽ hết hạn sau **10 phút**, vui lòng thanh toán trong thời gian này.\n\n"
        f"✅ Sau khi chuyển khoản thành công 3p chưa nhận được tiền liên hệ hỗ trợ bên dưới."
    )

    try:
        img_bytes = await asyncio.to_thread(_fetch_qr_bytes, qr_url)
        await message_target.reply_photo(
            photo=img_bytes, caption=caption_text, parse_mode="Markdown"
        )
    except Exception as e:
        logging.error(f"Lỗi tải/gửi ảnh QR VietQR: {e}")
        await message_target.reply_text(
            caption_text + f"\n\n🔗 Link QR dự phòng: [Xem mã QR]({qr_url})",
            parse_mode="Markdown",
        )


def _parse_amount(raw: str):
    cleaned = raw.strip().lower().replace(",", "").replace(".", "")
    if cleaned.endswith("k"):
        return int(cleaned[:-1]) * 1000
    if cleaned.endswith("m"):
        return int(cleaned[:-1]) * 1000000
    return int(cleaned)
async def nap_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return
    user_id = update.effective_user.id
    get_user(user_id)
    if not context.args:
        await update.message.reply_text(
            build_nap_menu_text(),
            parse_mode="Markdown",
            reply_markup=build_nap_menu_markup(),
        )
        return
    try:
        amount = _parse_amount(context.args[0])
    except ValueError:
        await update.message.reply_text("❌ Số tiền nạp không hợp lệ!", parse_mode="Markdown")
        return
    if amount < MIN_NAP:
        await update.message.reply_text(f"❌ Nạp tối thiểu là **{MIN_NAP:,}đ**!", parse_mode="Markdown")
        return
    if amount > MAX_NAP:
        await update.message.reply_text(f"❌ Nạp tối đa là **{MAX_NAP:,}đ**!", parse_mode="Markdown")
        return
    await gui_thong_tin_nap(update.message, context, user_id, amount)


async def rut_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return
    user_id = update.effective_user.id
    user = get_user(user_id)
    st = get_withdraw_status(user)
    if not context.args:
        await update.message.reply_text(build_rut_info_text(user), parse_mode="Markdown")
        return
    if not st["eligible"]:
        await update.message.reply_text(build_rut_info_text(user), parse_mode="Markdown")
        return
    arg0 = context.args[0].strip().lower()
    if arg0 in ["all", "max"]:
        withdraw_amt = int(user["balance"])
    else:
        try:
            withdraw_amt = _parse_amount(arg0)
        except ValueError:
            await update.message.reply_text("❌ Số tiền rút không hợp lệ!", parse_mode="Markdown")
            return
    if withdraw_amt < MIN_WITHDRAW:
        await update.message.reply_text(f"❌ Rút tối thiểu là **{MIN_WITHDRAW:,}đ**!", parse_mode="Markdown")
        return
    if withdraw_amt > int(user["balance"]):
        await update.message.reply_text("❌ Số dư không đủ để rút!", parse_mode="Markdown")
        return
    fee = int(withdraw_amt * WITHDRAW_FEE_RATE)
    receive_amt = withdraw_amt - fee
    ma_rut = str(random.randint(100000, 999999))
    user["balance"] -= withdraw_amt
    pending_rut[ma_rut] = {"user_id": user_id, "amount": withdraw_amt, "fee": fee, "receive": receive_amt}
    user["history_rut"].append({"id": ma_rut, "amount": withdraw_amt, "receive": receive_amt, "status": "Chờ duyệt"})
    save_data()
    for admin_id in ADMIN_IDS:
        try:
            await context.bot.send_message(
                chat_id=admin_id,
                text=f"🔔 **YÊU CẦU RÚT TIỀN**\nID: `{user_id}`\nRút: `{withdraw_amt:,}đ` (Phí: `{fee:,}đ`, Nhận: `{receive_amt:,}đ`)\nMã: `{ma_rut}`",
                parse_mode="Markdown",
            )
        except Exception as e:
            logging.error(f"Lỗi báo rút cho admin {admin_id}: {e}")
    await update.message.reply_text(
        f"✅ Đã tạo lệnh rút `{ma_rut}`: Rút `{withdraw_amt:,}đ`, phí `{fee:,}đ`, thực nhận `{receive_amt:,}đ`.",
        parse_mode="Markdown",
    )


async def chuyen_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or len(context.args) < 2:
        await update.message.reply_text("⚠️ Dùng: `/chuyen [id_nhận] [số_tiền]`", parse_mode="Markdown")
        return
    sender_id = update.effective_user.id
    sender = get_user(sender_id)
    try:
        target_id = int(context.args[0])
        amt = _parse_amount(context.args[1])
    except ValueError:
        await update.message.reply_text("❌ Tham số chuyển tiền không hợp lệ!", parse_mode="Markdown")
        return
    if amt < 1000 or sender["balance"] < amt or target_id == sender_id:
        await update.message.reply_text("❌ Số tiền tối thiểu 1.000đ, số dư không đủ hoặc ID trùng nhau!", parse_mode="Markdown")
        return
    receiver = get_user(target_id)
    sender["balance"] -= amt
    receiver["balance"] += amt
    save_data()
    await update.message.reply_text(f"✅ Đã chuyển `{amt:,}đ` cho ID `{target_id}`.", parse_mode="Markdown")
# --- BỔ SUNG LỆNH ADMIN DUYỆT NẠP/RÚT, CÀI STK, CỘNG TIỀN & ÉP XX ---
async def duyet_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or update.effective_user.id not in ADMIN_IDS:
        return
    if not context.args:
        await update.message.reply_text("⚠️ Dùng: `/duyet [mã_gd]`", parse_mode="Markdown")
        return
    code = context.args[0].strip()
    if code in pending_nap:
        item = pending_nap.pop(code)
        uid, amt = item["user_id"], item["amount"]
        u = get_user(uid)
        is_first = not u.get("has_received_x2", False)
        credit = amt * 2 if is_first else amt
        u["balance"] += credit
        u["total_deposited"] += amt
        u["required_turnover"] += amt * (4 if is_first else 2)
        if is_first:
            u["has_received_x2"] = True
        u["history_nap"].append({"id": code, "amount": amt, "credit": credit, "time": datetime.now().strftime("%H:%M %d/%m")})
        save_data()
        await update.message.reply_text(f"✅ Đã duyệt nạp `{code}` cho `{uid}`: +{credit:,}đ", parse_mode="Markdown")
        try:
            await context.bot.send_message(chat_id=uid, text=f"🎉 Nạp `{amt:,}đ` đã duyệt! Cộng `{credit:,}đ` vào ví.", parse_mode="Markdown")
        except Exception:
            pass
        return
    if code in pending_rut:
        item = pending_rut.pop(code)
        uid, amt, rec = item["user_id"], item["amount"], item["receive"]
        u = get_user(uid)
        for h in reversed(u.get("history_rut", [])):
            if h.get("id") == code:
                h["status"] = "Đã duyệt"
                break
        save_data()
        await update.message.reply_text(f"✅ Đã duyệt rút `{code}` cho `{uid}` (Rút `{amt:,}đ`, nhận `{rec:,}đ`).", parse_mode="Markdown")
        try:
            await context.bot.send_message(chat_id=uid, text=f"✅ Lệnh rút `{code}` (`{rec:,}đ`) đã hoàn tất!", parse_mode="Markdown")
        except Exception:
            pass
        return
    await update.message.reply_text("❌ Không tìm thấy mã giao dịch chờ duyệt.", parse_mode="Markdown")


async def setstk_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or update.effective_user.id not in ADMIN_IDS:
        return
    if len(context.args) < 4:
        await update.message.reply_text("⚠️ Dùng: `/setstk [user_id] [stk] [ngân_hàng] [chủ_tk]`", parse_mode="Markdown")
        return
    try:
        uid = int(context.args[0])
    except ValueError:
        return
    u = get_user(uid)
    u["bank_info"] = {"stk": context.args[1], "bank": context.args[2].upper(), "owner": " ".join(context.args[3:]).upper()}
    save_data()
    await update.message.reply_text(f"✅ Đã cài STK cho `{uid}`.", parse_mode="Markdown")


async def congtien_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or update.effective_user.id not in ADMIN_IDS or len(context.args) < 2:
        return
    try:
        uid = int(context.args[0])
        amt = _parse_amount(context.args[1])
    except ValueError:
        return
    u = get_user(uid)
    u["balance"] += amt
    save_data()
    await update.message.reply_text(f"✅ Đã cộng `{amt:,}đ` cho `{uid}`.", parse_mode="Markdown")


async def epxx_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global forced_dice_result
    if not update.message or update.effective_user.id not in ADMIN_IDS or len(context.args) != 3:
        return
    try:
        d = [int(x) for x in context.args]
        if all(1 <= x <= 6 for x in d):
            forced_dice_result = d
            await update.message.reply_text(f"✅ Đã ép xúc xắc phiên tới: `{d}`", parse_mode="Markdown")
    except ValueError:
        pass


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return
    user_id = update.effective_user.id
    get_user(user_id)
    text = (
        f"🔵 **ID của bạn là `{user_id}`**\n\n"
        f"🎁 **QUY ĐỊNH NẠP & RÚT:**\n"
        f"• **Nạp lần đầu:** X2 số tiền (Yêu cầu vòng cược **x4** mới được rút)\n"
        f"• **Nạp từ lần 2:** Yêu cầu vòng cược **x2** mới được rút\n\n"
        f"🏛️ Tham gia Room **KK88 TRI ÂN** để săn hũ và nhận giftcode hằng ngày: {TAIXIU_ROOM_URL}"
    )
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=get_main_menu())


async def sodu_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return
    user = get_user(update.effective_user.id)
    await update.message.reply_text(f"🪙 Số dư : `{user['balance']:,} VNĐ`", parse_mode="Markdown")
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
        if choice in ["C", "P", "H"] and (
            update.message.chat.type == "private"
            or (update.message.chat.type in ["group", "supergroup"] and update.message.chat.id == BACCARAT_GROUP_CHAT_ID)
        ):
            if not is_bac_betting_open:
                await update.message.reply_text("❌ Đã hết thời gian đặt cược Baccarat cho phiên này!", parse_mode="Markdown")
                return
            try:
                bet_amount = user["balance"] if amount_str in ["max", "all"] else _parse_amount(amount_str)
            except ValueError:
                return
            if user["is_newbie"] and bet_amount > 10000:
                bet_amount = min(bet_amount, 10000)
            if bet_amount < 1000 or bet_amount > 10000000 or user["balance"] < bet_amount:
                await update.message.reply_text("❌ Mức cược không hợp lệ hoặc số dư không đủ!", parse_mode="Markdown")
                return
            if bac_session_bets[choice] + bet_amount > 50000000:
                await update.message.reply_text("❌ Cửa này đã đạt mốc tối đa 50M!", parse_mode="Markdown")
                return
            user_bac_session_bets.setdefault(user_id, {"C": 0, "P": 0, "H": 0})
            if sum(1 for d in ["C", "P", "H"] if user_bac_session_bets[user_id][d] > 0 or d == choice) > 2 and user_bac_session_bets[user_id][choice] == 0:
                await update.message.reply_text("❌ Mỗi phiên chỉ được đặt tối đa **2 cửa** trong C / P / H!", parse_mode="Markdown")
                return
            user["balance"] -= bet_amount
            user["total_bet"] += bet_amount
            user["today_bet"] += bet_amount
            update_vip(user)
            save_data()
            bac_session_bets[choice] += bet_amount
            user_bac_session_bets[user_id][choice] += bet_amount
            door_display = {"C": "🔴 Cái", "P": "🔵 Con", "H": "🟡 Hòa"}
            max_thang = int(bet_amount * 1.95) if choice in ["C", "P"] else bet_amount * 8
            await update.message.reply_text(
                f"✅ Đặt thành công — Phiên #{current_bac_session}\n{door_display[choice]} · `{bet_amount:,}`đ · Max thắng `{max_thang:,}`đ",
                parse_mode="Markdown",
            )
            return
        if choice in ["T", "X", "C", "L"]:
            if not is_betting_open:
                await update.message.reply_text("❌ Đã hết thời gian đặt cược **KK88 TRI ÂN** cho phiên này!", parse_mode="Markdown")
                return
            cur_u = user_session_bets.get(user_id, {"T": 0, "X": 0, "C": 0, "L": 0})
            if (choice == "T" and cur_u.get("X", 0) > 0) or (choice == "X" and cur_u.get("T", 0) > 0) or (choice == "C" and cur_u.get("L", 0) > 0) or (choice == "L" and cur_u.get("C", 0) > 0):
                await update.message.reply_text("❌ Không thể đặt hai cửa đối nghịch trong cùng một phiên!", parse_mode="Markdown")
                return
            try:
                bet_amount = user["balance"] if amount_str in ["max", "all"] else _parse_amount(amount_str)
            except ValueError:
                return
            if user["is_newbie"] and bet_amount > 10000:
                await update.message.reply_text("⚠️ Tân thủ giới hạn cược tối đa `10.000 VNĐ`!", parse_mode="Markdown")
                return
            if bet_amount < 100 or user["balance"] < bet_amount:
                await update.message.reply_text("❌ Mức cược tối thiểu `100 VNĐ` hoặc số dư không đủ!", parse_mode="Markdown")
                return
            if session_bets[choice] + bet_amount > 3000000:
                await update.message.reply_text("❌ Cửa này đã đạt giới hạn `3.000.000 VNĐ`!", parse_mode="Markdown")
                return
            user["balance"] -= bet_amount
            user["total_bet"] += bet_amount
            user["today_bet"] += bet_amount
            update_vip(user)
            save_data()
            session_bets[choice] += bet_amount
            user_session_bets[user_id] = cur_u
            user_session_bets[user_id][choice] += bet_amount
            user_session_total_bet[user_id] = user_session_total_bet.get(user_id, 0) + bet_amount
            await update.message.reply_text(
                f"🌟 **KK88 TRI ÂN — Đặt thành công phiên XX #{current_session}**\n{choice} {bet_amount:,}\nSố dư sau khi cược: {user['balance']:,}",
                parse_mode="Markdown",
            )
            return
    if text == "💲 Nạp Tiền":
        await update.message.reply_text(build_nap_menu_text(), parse_mode="Markdown", reply_markup=build_nap_menu_markup())
    elif text == "💳 Rút Tiền":
        await update.message.reply_text(build_rut_info_text(user), parse_mode="Markdown")
    elif text == "📄 Tài khoản":
        update_vip(user)
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("📈 LS nạp", callback_data="ls_nap"), InlineKeyboardButton("📉 LS rút", callback_data="ls_rut")],
            [InlineKeyboardButton("📊 LS chơi", callback_data="ls_choi"), InlineKeyboardButton("👑 VIP", callback_data="vip_info")],
        ])
        x2_status = "Đã sử dụng ✅" if user.get("has_received_x2", False) else "Chưa sử dụng 🔥"
        await update.message.reply_text(
            f"🏛️ **THÔNG TIN TÀI KHOẢN**\n🆔 ID: `{user_id}`\n🪙 Số dư: `{user['balance']:,} VNĐ`\n🎁 Nạp X2: `{x2_status}`\n👑 VIP: `{user['vip_level']}` ({user['vip_points']})\n📊 Tổng cược: `{user['total_bet']:,}đ`",
            parse_mode="Markdown",
            reply_markup=keyboard,
        )
    elif text == "📁 Danh sách game":
        await update.message.reply_text(f"📁 **DANH SÁCH GAME**\n• TX (KK88 TRI ÂN): {TAIXIU_ROOM_URL}\n• Baccarat: {BACCARAT_ROOM_URL}", parse_mode="Markdown")
    elif text == "🌸 Chuyển Tiền":
        await update.message.reply_text("🌸 Dùng lệnh `/chuyen [id_nhận] [số_tiền]` để chuyển tiền.", parse_mode="Markdown")
    elif text == "🚀 Dua top":
        top_users = sorted(users_db.items(), key=lambda kv: kv[1].get("total_bet", 0), reverse=True)[:10]
        lines = [f"{i+1}. ID `{uid}` — `{d.get('total_bet', 0):,}đ`" for i, (uid, d) in enumerate(top_users)]
        await update.message.reply_text("🚀 **TOP TỔNG CƯỢC KK88 TRI ÂN**\n" + ("\n".join(lines) or "Chưa có dữ liệu."), parse_mode="Markdown")
    elif text == "🎁 Event":
        await update.message.reply_text(f"🎁 **SỰ KIỆN KK88 TRI ÂN**: {TAIXIU_ROOM_URL}", parse_mode="Markdown")
    elif text == "🔍 Lệnh":
        await update.message.reply_text("🔍 `/start`, `/sodu`, `/nap [tiền]`, `/rut [tiền|all]`, `/chuyen [id] [tiền]`, cược `T/X/C/L 10k`.", parse_mode="Markdown")


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    data = query.data
    user_id = query.from_user.id
    user = get_user(user_id)
    if data.startswith("nap_amt_"):
        amount = int(data.replace("nap_amt_", ""))
        await query.answer()
        await gui_thong_tin_nap(query.message, context, user_id, amount)
        return
    if data == "nap_tien":
        await query.answer()
        await query.message.reply_text(build_nap_menu_text(), parse_mode="Markdown", reply_markup=build_nap_menu_markup())
        return
    if data == "lich_su_phien":
        recent = history_sessions[-10:]
        lines = "\n".join(f"• #{s['session']} | {s['d1']} {s['d2']} {s['d3']} | {s['tx']} {s['cl']} ({s['time']})" for s in reversed(recent)) or "Chưa có phiên."
        await query.answer()
        await query.message.reply_text(f"📜 **LỊCH SỬ XX — KK88 TRI ÂN**\n{lines}\n👉 {HISTORY_CHANNEL_URL}", parse_mode="Markdown", reply_markup=build_history_channel_markup())
        return
    if data == "ls_nap":
        msg = "📈 **LS NẠP**\n" + ("\n".join(str(x) for x in user.get("history_nap", [])[-10:]) or "Chưa có.")
    elif data == "ls_rut":
        msg = "📉 **LS RÚT**\n" + ("\n".join(str(x) for x in user.get("history_rut", [])[-10:]) or "Chưa có.")
    elif data == "ls_choi":
        msg = "📊 **LS CHƠI**\n" + ("\n".join(str(x) for x in user.get("history_choi", [])[-10:]) or "Chưa có.")
    elif data == "vip_info":
        update_vip(user)
        msg = f"👑 **VIP**: {user['vip_level']} (Điểm: {user['vip_points']})"
    else:
        msg = "ℹ️ Đã ghi nhận."
    await query.answer()
    await query.message.reply_text(msg, parse_mode="Markdown")


async def settle_taixiu_session(application, session_id: int, tx_label: str, cl_label: str):
    winning_doors = {"T" if tx_label == "TÀI" else "X", "C" if cl_label == "CHẴN" else "L"}
    for uid, bets in list(user_session_bets.items()):
        u = get_user(uid)
        total_wager = sum(bets.values())
        won_amt = 0
        for door, amt in bets.items():
            if door in winning_doors and amt > 0:
                won_amt += int(amt * 1.95)
        if won_amt > 0:
            u["balance"] += won_amt
        u["history_choi"].append({"game": "TX", "session": session_id, "bets": bets, "won": won_amt, "time": datetime.now().strftime("%H:%M")})
        u["history_choi"] = u["history_choi"][-100:]
        if total_wager > 0:
            try:
                await application.bot.send_message(
                    chat_id=uid,
                    text=f"🎲 **KK88 TRI ÂN — Phiên #{session_id}** ({tx_label} {cl_label})\n• Tổng cược: `{total_wager:,}đ`\n• Thắng trả về: `{won_amt:,}đ`\n• Ví hiện tại: `{u['balance']:,}đ`",
                    parse_mode="Markdown",
                )
            except Exception:
                pass
    save_data()


async def settle_baccarat_session(application, session_id: int, win_door: str):
    for uid, bets in list(user_bac_session_bets.items()):
        u = get_user(uid)
        total_wager = sum(bets.values())
        won_amt = 0
        for door, amt in bets.items():
            if door == win_door and amt > 0:
                won_amt += amt * 8 if door == "H" else int(amt * 1.95)
        if won_amt > 0:
            u["balance"] += won_amt
        u["history_choi"].append({"game": "BACCARAT", "session": session_id, "bets": bets, "won": won_amt, "time": datetime.now().strftime("%H:%M")})
        u["history_choi"] = u["history_choi"][-100:]
        if total_wager > 0:
            try:
                await application.bot.send_message(
                    chat_id=uid,
                    text=f"🃏 **BACCARAT — Phiên #{session_id}** (Thắng: `{win_door}`)\n• Tổng cược: `{total_wager:,}đ`\n• Thắng: `{won_amt:,}đ`\n• Ví: `{u['balance']:,}đ`",
                    parse_mode="Markdown",
                )
            except Exception:
                pass
    save_data()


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
            await application.bot.send_message(chat_id=GROUP_CHAT_ID, text=build_open_tx_message(current_session), parse_mode="Markdown")
            for remaining in range(45, 0, -1):
                if remaining in (30, 15, 5):
                    await application.bot.send_message(chat_id=GROUP_CHAT_ID, text=f"⏳ **KK88 TRI ÂN** — Phiên XX #{current_session} còn **{remaining}s**!", parse_mode="Markdown")
                await asyncio.sleep(1)
            is_betting_open = False
            await application.bot.send_message(chat_id=GROUP_CHAT_ID, text=f"🎲 **KK88 TRI ÂN** — Hết giờ cược phiên XX #{current_session}! Đang tung xúc xắc...", parse_mode="Markdown")
            dice_msg_1 = await application.bot.send_dice(chat_id=GROUP_CHAT_ID, emoji="🎲")
            dice_msg_2 = await application.bot.send_dice(chat_id=GROUP_CHAT_ID, emoji="🎲")
            dice_msg_3 = await application.bot.send_dice(chat_id=GROUP_CHAT_ID, emoji="🎲")
            await asyncio.sleep(4)
            if forced_dice_result and len(forced_dice_result) == 3:
                d1, d2, d3 = forced_dice_result
                forced_dice_result = None
            else:
                d1 = dice_msg_1.dice.value if dice_msg_1 and dice_msg_1.dice else random.randint(1, 6)
                d2 = dice_msg_2.dice.value if dice_msg_2 and dice_msg_2.dice else random.randint(1, 6)
                d3 = dice_msg_3.dice.value if dice_msg_3 and dice_msg_3.dice else random.randint(1, 6)
            total = d1 + d2 + d3
            tx_label = "TÀI" if total >= 11 else "XỈU"
            cl_label = "CHẴN" if total % 2 == 0 else "LẺ"
            huvang_pool += 132
            now_str = datetime.now().strftime("%H:%M")
            history_sessions.append({"session": current_session, "d1": d1, "d2": d2, "d3": d3, "total": total, "tx": tx_label, "cl": cl_label, "time": now_str})
            history_sessions = history_sessions[-200:]
            await application.bot.send_message(
                chat_id=GROUP_CHAT_ID,
                text=f"🎉 KK88 TRI ÂN — Kết quả XX phiên #{current_session}\n\n| {d1} {d2} {d3}  {tx_label} {cl_label}\n| Tổng điểm xúc xắc: {total} (3-18)\n| Hũ hiện tại: {huvang_pool:,}",
                reply_markup=build_session_result_markup(),
            )
            await settle_taixiu_session(application, current_session, tx_label, cl_label)
            await publish_session_to_history_channel(application, current_session, d1, d2, d3, tx_label, cl_label)
            current_session += 1
            await asyncio.sleep(5)
        except Exception as e:
            logging.error(f"Lỗi vòng lặp Tài Xỉu: {e}")
            await asyncio.sleep(5)


async def baccarat_loop(application):
    global is_bac_loop_running, is_bac_betting_open, current_bac_session, bac_session_bets, user_bac_session_bets, history_bac_sessions
    if is_bac_loop_running or not BACCARAT_GROUP_CHAT_ID:
        return
    is_bac_loop_running = True
    while True:
        try:
            bac_session_bets = {"C": 0, "P": 0, "H": 0}
            user_bac_session_bets = {}
            is_bac_betting_open = True
            await application.bot.send_message(chat_id=BACCARAT_GROUP_CHAT_ID, text=f"🃏 **BACCARAT — Mở cược phiên #{current_bac_session}**\nCược `C` (Cái) / `P` (Con) / `H` (Hòa), ví dụ `P 10k`.", parse_mode="Markdown")
            await asyncio.sleep(35)
            is_bac_betting_open = False
            c_pts = random.randint(0, 9)
            p_pts = random.randint(0, 9)
            win_door = "H" if c_pts == p_pts else ("C" if c_pts > p_pts else "P")
            history_bac_sessions.append({"session": current_bac_session, "C": c_pts, "P": p_pts, "win": win_door})
            history_bac_sessions = history_bac_sessions[-100:]
            await application.bot.send_message(chat_id=BACCARAT_GROUP_CHAT_ID, text=f"🃏 **Kết quả Baccarat #{current_bac_session}**: Cái `{c_pts}` - Con `{p_pts}` 👉 Thắng: **`{win_door}`**", parse_mode="Markdown")
            await settle_baccarat_session(application, current_bac_session, win_door)
            current_bac_session += 1
            await asyncio.sleep(5)
        except Exception as e:
            logging.error(f"Lỗi vòng lặp Baccarat: {e}")
            await asyncio.sleep(5)


async def post_init(application):
    asyncio.create_task(taixiu_loop(application))
    asyncio.create_task(baccarat_loop(application))


def main():
    app_bot = ApplicationBuilder().token(TOKEN).post_init(post_init).build()
    app_bot.add_handler(CommandHandler("start", start))
    app_bot.add_handler(CommandHandler("sodu", sodu_command))
    app_bot.add_handler(CommandHandler("nap", nap_command))
    app_bot.add_handler(CommandHandler("rut", rut_command))
    app_bot.add_handler(CommandHandler("chuyen", chuyen_command))
    app_bot.add_handler(CommandHandler("duyet", duyet_command))
    app_bot.add_handler(CommandHandler("setstk", setstk_command))
    app_bot.add_handler(CommandHandler("congtien", congtien_command))
    app_bot.add_handler(CommandHandler("epxx", epxx_command))
    app_bot.add_handler(CallbackQueryHandler(handle_callback))
    app_bot.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app_bot.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
