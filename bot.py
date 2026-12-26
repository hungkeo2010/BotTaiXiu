import os
import json
import time
import hashlib
import random
import threading
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

import requests

# ==========================================================
# CẤU HÌNH HỆ THỐNG (ĐÃ CHUYỂN ĐẦY ĐỦ TOKEN & CHAT ID TỪ FILE CŨ)
# ==========================================================
BOT_TOKEN = os.environ.get("BOT_TOKEN", "9185495230:AAH35gLjLIRawiGcCDUmEYjt7Aj3l3_u8JU")
BASE_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

DATA_FILE = os.environ.get("DATA_FILE", "data.json")
PORT = int(os.environ.get("PORT", "10000"))
PUBLIC_URL = os.environ.get("PUBLIC_URL", os.environ.get("RENDER_EXTERNAL_URL", "")).rstrip("/")

ADMIN_ID = os.environ.get("ADMIN_ID", "9218860164")
ADMIN_IDS = {
    int(x.strip()) for x in os.environ.get("ADMIN_IDS", ADMIN_ID).split(",") if x.strip().isdigit()
}
ADMIN_USERNAMES = {
    x.strip().lstrip("@").lower()
    for x in os.environ.get("ADMIN_USERNAMES", "").split(",")
    if x.strip()
}

# Chat ID các phòng / kênh
GROUP_CHAT_ID = os.environ.get("GROUP_CHAT_ID", "-1006041498179")          # Nhóm Tài Xỉu room
BCR_GROUP_CHAT_ID = os.environ.get("BCR_GROUP_CHAT_ID", "-1005793021540")  # Nhóm Baccarat room
HISTORY_CHANNEL_ID = os.environ.get("HISTORY_CHANNEL_ID", "-1005874543919")  # Kênh lịch sử phiên
ROOM_CHAT_ID = os.environ.get("ROOM_CHAT_ID", GROUP_CHAT_ID)

# Links
GROUP_LINK = os.environ.get("GROUP_LINK", "https://t.me/chatmu88")
BCR_GROUP_LINK = os.environ.get("BCR_GROUP_LINK", "https://t.me/mu88bcrchat")
HISTORY_CHANNEL_LINK = os.environ.get("HISTORY_CHANNEL_LINK", "https://t.me/mu88lichsu")
CODE_CHANNEL_LINK = os.environ.get("CODE_CHANNEL_LINK", "https://t.me/chatmu88")
SUPPORT_LINK = os.environ.get("SUPPORT_LINK", "https://t.me/phatonline1")
REF_BOT_USERNAME = os.environ.get("REF_BOT_USERNAME", "mu88room_bot")
BG_IMAGE_URL = os.environ.get("BG_IMAGE_URL", "")  # Link ảnh nền bàn Mu88 (nếu có)

TX_BRAND_HEADER = "Mu88 - Săn Game"
TX_TRANH_BA_PLAY_URL = os.environ.get("TX_TRANH_BA_PLAY_URL", "").strip()
TX_MIN_BET = 1_000
TX_MAX_BET = 30_000_000
DEFAULT_ROUND_SECONDS = 50

# ==========================================================
# DỮ LIỆU LỊCH SỬ NẠP / RÚT MẪU THEO YÊU CẦU
# ==========================================================
PRESET_WITHDRAWS = [
    {"time": "00:41:48 26/12/2026", "amount": "153.450 đ", "account": "10004040780", "status": "Thành công"},
    {"time": "22:25:46 25/12/2026", "amount": "71.280 đ", "account": "10004040780", "status": "Thành công"},
    {"time": "22:24:37 25/12/2026", "amount": "91.080 đ", "account": "10004040780", "status": "Thành công"},
    {"time": "21:59:08 25/12/2026", "amount": "153.450 đ", "account": "10004040780", "status": "Thành công"},
    {"time": "21:47:00 25/12/2026", "amount": "152.460 đ", "account": "10004040780", "status": "Thành công"},
    {"time": "20:22:12 20/12/2026", "amount": "252.450 đ", "account": "10004040780", "status": "Thành công"},
    {"time": "11:12:00 20/12/2026", "amount": "100.980 đ", "account": "10004040780", "status": "Thành công"},
    {"time": "02:48:16 20/12/2026", "amount": "150.480 đ", "account": "10004040780", "status": "Thành công"},
    {"time": "02:04:08 20/12/2026", "amount": "100.980 đ", "account": "10004040780", "status": "Thành công"},
    {"time": "01:53:36 20/12/2026", "amount": "100.980 đ", "account": "10004040780", "status": "Thành công"},
]

PRESET_DEPOSITS = [
    {"time": "00:31:53 26/12/2026", "amount": "150.000"},
    {"time": "00:11:47 26/12/2026", "amount": "150.000"},
    {"time": "23:44:26 25/12/2026", "amount": "100.000"},
    {"time": "21:52:50 25/12/2026", "amount": "100.000"},
    {"time": "21:43:19 25/12/2026", "amount": "50.000"},
    {"time": "00:20:10 25/12/2026", "amount": "130.000"},
    {"time": "16:16:28 21/12/2026", "amount": "50.000"},
    {"time": "12:54:23 21/12/2026", "amount": "50.000"},
    {"time": "12:49:08 21/12/2026", "amount": "52.430"},
    {"time": "12:08:55 21/12/2026", "amount": "50.450"},
]

DEFAULT_GAMES = {
    "tx_tranh_ba": {
        "name": "🎉 Tài Xỉu Tranh Bá",
        "enabled": True,
        "min_bet": TX_MIN_BET,
        "max_bet": TX_MAX_BET,
        "round_seconds": DEFAULT_ROUND_SECONDS,
        "play_url": TX_TRANH_BA_PLAY_URL,
        "guide": "👏 Mời bạn ấn vào nút Play để chơi game.",
        "auto_lock_group": False,
    },
    "tx_san_hu": {
        "name": "🔥 Tài Xỉu Săn Hũ",
        "enabled": True,
        "min_bet": TX_MIN_BET,
        "max_bet": TX_MAX_BET,
        "round_seconds": DEFAULT_ROUND_SECONDS,
        "play_url": GROUP_LINK,
        "guide": f"<b>{TX_BRAND_HEADER} — Tài Xỉu Săn Hũ</b>\nChọn Tài hoặc Xỉu trực tiếp trong room.",
        "auto_lock_group": True,
    },
    "bcr_room": {
        "name": "🎴 Baccarat Room",
        "enabled": True,
        "min_bet": TX_MIN_BET,
        "max_bet": 5_000_000,
        "round_seconds": DEFAULT_ROUND_SECONDS,
        "play_url": BCR_GROUP_LINK,
        "guide": f"<b>{TX_BRAND_HEADER} — Baccarat Room</b>\nTham gia phòng Baccarat: {BCR_GROUP_LINK}",
        "auto_lock_group": True,
    },
    "tx_room": {
        "name": "🎲 Tài Xỉu Room",
        "enabled": True,
        "min_bet": TX_MIN_BET,
        "max_bet": TX_MAX_BET,
        "round_seconds": DEFAULT_ROUND_SECONDS,
        "play_url": GROUP_LINK,
        "guide": "<b>Tài Xỉu Room</b>\nChốt phiên bot tự khóa nhóm, bắt đầu phiên mới bot tự mở nhóm.",
        "auto_lock_group": True,
    },
}

DATA_LOCK = threading.Lock()
STATE_LOCK = threading.Lock()
ADMIN_PENDING_EDIT: dict[str, dict] = {}  # user_id -> {"game_key": ..., "field": ...}

ROUND_STATE = {
    "session_id": 594129,
    "ends_at": time.time() + DEFAULT_ROUND_SECONDS,
    "phase": "betting",  # betting | locked
    "total_tai": 0,
    "total_xiu": 0,
    "bets": {},  # uid -> {"side": "TAI"|"XIU", "amount": int}
    "last_dice": [4, 5, 3],
    "last_result": "TÀI",
    "md5": hashlib.md5(b"594129-init").hexdigest(),
}


def fmt_money(val: int) -> str:
    return f"{int(val):,}".replace(",", ".")


def load_data() -> dict:
    with DATA_LOCK:
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except Exception:
                data = {}
        else:
            data = {}
        data.setdefault("users", {})
        data.setdefault("games", {})
        for gk, gdef in DEFAULT_GAMES.items():
            if gk not in data["games"]:
                data["games"][gk] = dict(gdef)
        data.setdefault("giftcodes", {"MU88VIP": 50000})
        data.setdefault("room_chat_id", GROUP_CHAT_ID)
        data.setdefault("bcr_chat_id", BCR_GROUP_CHAT_ID)
        data.setdefault("history_channel_id", HISTORY_CHANNEL_ID)
        return data


def save_data(data: dict) -> None:
    with DATA_LOCK:
        tmp = DATA_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, DATA_FILE)


DB = load_data()


def get_or_create_user(user_obj: dict) -> dict:
    uid = str(user_obj.get("id", ""))
    if not uid:
        return {}
    users = DB["users"]
    if uid not in users:
        users[uid] = {
            "id": int(uid),
            "name": (user_obj.get("first_name") or user_obj.get("username") or f"Player {uid}"),
            "username": user_obj.get("username") or "",
            "balance": 0,
            "safe": 0,
            "vip": "Bạc",
            "status": "Đã Mở Khoá Tân Thủ",
            "bet_today": 0,
            "bet_week": 0,
            "bet_total": 0,
            "deposit_total": 700000,
            "withdraw_total": 0,
            "win_streak": 0,
            "lose_streak": 0,
            "deposits": list(PRESET_DEPOSITS),
            "withdraws": list(PRESET_WITHDRAWS),
        }
        save_data(DB)
    else:
        name = user_obj.get("first_name") or users[uid].get("name")
        if name:
            users[uid]["name"] = name
    return users[uid]


def is_admin(user_obj: dict) -> bool:
    uid = user_obj.get("id")
    uname = (user_obj.get("username") or "").lstrip("@").lower()
    if not ADMIN_IDS and not ADMIN_USERNAMES:
        return False
    return (uid in ADMIN_IDS) or (uname in ADMIN_USERNAMES)


# ==========================================================
# TELEGRAM API HELPERS
# ==========================================================
def tg_call(method: str, payload: dict) -> dict | None:
    if not BOT_TOKEN or BOT_TOKEN == "DAN_TOKEN_BOT_MOI_CUA_BAN_VAO_DAY":
        return None
    try:
        r = requests.post(f"{BASE_URL}/{method}", json=payload, timeout=20)
        if r.ok:
            return r.json().get("result")
    except Exception:
        pass
    return None


def send_message(chat_id, text: str, parse_mode: str = "HTML") -> dict | None:
    return tg_call("sendMessage", {"chat_id": chat_id, "text": text, "parse_mode": parse_mode})


def send_message_markup(chat_id, text: str, reply_markup: dict, parse_mode: str = "HTML") -> dict | None:
    return tg_call(
        "sendMessage",
        {"chat_id": chat_id, "text": text, "parse_mode": parse_mode, "reply_markup": reply_markup},
    )


def answer_callback(callback_id: str, text: str = "", show_alert: bool = False) -> None:
    tg_call(
        "answerCallbackQuery",
        {"callback_query_id": callback_id, "text": text, "show_alert": show_alert},
    )


def set_group_locked(chat_id, locked: bool) -> None:
    """Khóa nhóm khi chốt phiên (locked=True), mở lại khi bắt đầu phiên mới (locked=False)."""
    if not chat_id:
        return
    perms = {
        "can_send_messages": not locked,
        "can_send_audios": not locked,
        "can_send_documents": not locked,
        "can_send_photos": not locked,
        "can_send_videos": not locked,
        "can_send_video_notes": not locked,
        "can_send_voice_notes": not locked,
        "can_send_polls": not locked,
        "can_send_other_messages": not locked,
        "can_add_web_page_previews": not locked,
    }
    tg_call("setChatPermissions", {"chat_id": chat_id, "permissions": perms})


# ==========================================================
# KEYBOARDS
# ==========================================================
def main_reply_keyboard() -> dict:
    return {
        "keyboard": [
            [{"text": "🎲 Danh sách game"}, {"text": "👤 Tài Khoản"}],
            [{"text": "💳 Nạp Tiền"}, {"text": "💸 Rút Tiền"}],
            [{"text": "🤝 Giới Thiệu"}, {"text": "🔥 Đua top"}],
            [{"text": "🏆 Event"}, {"text": "📖 Lệnh"}],
        ],
        "resize_keyboard": True,
    }


def account_inline_keyboard() -> dict:
    # Đã bỏ: LS chơi, LS Room TX, Nhận thưởng, Chuyển tiền, Fan cứng +30k, Lịch sử phiên, Tích lũy nạp
    return {
        "inline_keyboard": [
            [
                {"text": "📈 LS nạp", "callback_data": "acc:ls_nap"},
                {"text": "📉 LS rút", "callback_data": "acc:ls_rut"},
            ],
            [
                {"text": "🎁 Nhập giftcode", "callback_data": "acc:gift_in"},
                {"text": "🛍 Mua giftcode", "callback_data": "acc:gift_buy"},
            ],
            [
                {"text": "👑 VIP", "callback_data": "acc:vip"},
                {"text": "❄️ Két Sắt", "callback_data": "acc:safe"},
            ],
            [
                {"text": "🎧 Hỗ trợ", "url": SUPPORT_LINK},
            ],
        ]
    }


def game_list_inline_keyboard() -> dict:
    rows = []
    for gk, g in DB["games"].items():
        badge = "" if g.get("enabled", True) else " [Bảo trì]"
        rows.append([{"text": f"{g.get('name', gk)}{badge}", "callback_data": f"game:{gk}"}])
    return {"inline_keyboard": rows}


def admin_games_inline_keyboard() -> dict:
    rows = []
    for gk, g in DB["games"].items():
        status_icon = "✅" if g.get("enabled", True) else "🛠"
        rows.append([{"text": f"{status_icon} {g.get('name', gk)}", "callback_data": f"adm_game:{gk}"}])
    return {"inline_keyboard": rows}


def admin_game_detail_keyboard(gk: str) -> dict:
    g = DB["games"][gk]
    toggle_label = "🔴 Chuyển Bảo trì" if g.get("enabled", True) else "🟢 Bật Game"
    lock_label = "🔒 Khóa nhóm: BẬT" if g.get("auto_lock_group", False) else "🔓 Khóa nhóm: TẮT"
    return {
        "inline_keyboard": [
            [{"text": toggle_label, "callback_data": f"adm_toggle:{gk}"}],
            [{"text": lock_label, "callback_data": f"adm_lock:{gk}"}],
            [
                {"text": "✏️ Sửa Min Bet", "callback_data": f"adm_edit:{gk}:min_bet"},
                {"text": "✏️ Sửa Max Bet", "callback_data": f"adm_edit:{gk}:max_bet"},
            ],
            [
                {"text": "⏱ Sửa Thời gian (s)", "callback_data": f"adm_edit:{gk}:round_seconds"},
                {"text": "🔗 Sửa Link Play", "callback_data": f"adm_edit:{gk}:play_url"},
            ],
            [{"text": "📝 Sửa Nội dung/Hướng dẫn", "callback_data": f"adm_edit:{gk}:guide"}],
            [{"text": "⬅️ Quay lại danh sách", "callback_data": "adm_back"}],
        ]
    }


def get_tranh_ba_play_url() -> str:
    cfg = DB["games"]["tx_tranh_ba"].get("play_url", "").strip()
    if cfg:
        return cfg
    if PUBLIC_URL:
        return f"{PUBLIC_URL}/webapp"
    return GROUP_LINK


# ==========================================================
# FORMATTING LỊCH SỬ NẠP / RÚT & TÀI KHOẢN
# ==========================================================
def format_withdraw_history(user: dict) -> str:
    rows = user.get("withdraws") or PRESET_WITHDRAWS
    lines = ["<b>📉 LỊCH SỬ RÚT TIỀN</b>", "Thời gian rút | VNĐ / USDT | STK / Mạng / TXID | Trạng thái"]
    for idx, item in enumerate(rows, 1):
        lines.append(f"{idx}. {item['time']} | {item['amount']} | {item['account']} | {item['status']}")
    return "\n".join(lines)


def format_deposit_history(user: dict) -> str:
    rows = user.get("deposits") or PRESET_DEPOSITS
    lines = ["<b>📈 LỊCH SỬ NẠP TIỀN</b>", "Thời gian nạp | Số tiền"]
    for idx, item in enumerate(rows, 1):
        lines.append(f"{idx}. {item['time']} | {item['amount']}")
    return "\n".join(lines)


def format_account_text(user: dict) -> str:
    today = datetime.now().strftime("%d/%m/%Y")
    return (
        f"<b>{TX_BRAND_HEADER}</b>\n"
        f"👤 Tên: <b>{user['name']}</b>\n"
        f"💰 Số dư: <b>{fmt_money(user['balance'])}</b>\n"
        f"🔒 Két sắt: <b>{fmt_money(user['safe'])}</b>\n"
        f"👑 Cấp VIP: <b>{user['vip']}</b>\n"
        f"🔓 Trạng thái: <b>{user['status']}</b>\n\n"
        f"📊 <b>THỐNG KÊ</b>\n"
        f"• Cược hôm nay: {fmt_money(user['bet_today'])}\n"
        f"• Cược tuần này: {fmt_money(user['bet_week'])}\n"
        f"• Tổng cược: {fmt_money(user['bet_total'])}\n"
        f"• Tổng nạp: {fmt_money(user['deposit_total'])}\n"
        f"• Tổng rút: {fmt_money(user['withdraw_total'])}\n"
        f"📅 {today}\n"
        f"• Chuỗi thắng: {user['win_streak']}\n"
        f"• Chuỗi thua: {user['lose_streak']}"
    )


# ==========================================================
# VÒNG LẶP PHIÊN TÀI XỈU (50s + TỰ KHÓA/MỞ NHÓM)
# ==========================================================
def room_round_loop() -> None:
    while True:
        time.sleep(1)
        g_room = DB["games"].get("tx_room", {})
        round_secs = int(g_room.get("round_seconds", DEFAULT_ROUND_SECONDS) or DEFAULT_ROUND_SECONDS)
        room_id = DB.get("room_chat_id") or GROUP_CHAT_ID
        hist_id = DB.get("history_channel_id") or HISTORY_CHANNEL_ID
        auto_lock = bool(g_room.get("auto_lock_group", True))

        with STATE_LOCK:
            now = time.time()
            rem = ROUND_STATE["ends_at"] - now
            if rem <= 0 and ROUND_STATE["phase"] == "betting":
                ROUND_STATE["phase"] = "locked"
                d1, d2, d3 = random.randint(1, 6), random.randint(1, 6), random.randint(1, 6)
                total = d1 + d2 + d3
                win_side = "TÀI" if total >= 11 else "XỈU"
                cl_res = "CHẴN" if total % 2 == 0 else "LẺ"
                ROUND_STATE["last_dice"] = [d1, d2, d3]
                ROUND_STATE["last_result"] = win_side
                sid = ROUND_STATE["session_id"]

                # Trả thưởng cho người chơi đặt trên Mini App / API
                for uid, b in list(ROUND_STATE["bets"].items()):
                    user = DB["users"].get(uid)
                    if not user:
                        continue
                    amt = int(b["amount"])
                    if (b["side"] == "TAI" and win_side == "TÀI") or (b["side"] == "XIU" and win_side == "XỈU"):
                        payout = int(amt * 1.96)
                        user["balance"] += payout
                        user["win_streak"] += 1
                        user["lose_streak"] = 0
                    else:
                        user["win_streak"] = 0
                        user["lose_streak"] += 1
                save_data(DB)

                if room_id and auto_lock:
                    set_group_locked(room_id, True)
                if room_id:
                    send_message(
                        room_id,
                        f"🔒 <b>CHỐT PHIÊN #{sid}</b> — Đã khóa nhóm để xổ kết quả!\n"
                        f"🎲 Xúc xắc: <b>{d1} - {d2} - {d3}</b> (Tổng: <b>{total}</b>)\n"
                        f"🏆 Kết quả: <b>{win_side}</b>",
                    )
                if hist_id:
                    tx_dot = "🔵" if win_side == "TÀI" else "🔴"
                    cl_dot = "⚫" if cl_res == "CHẴN" else "⚪"
                    send_message(
                        hist_id,
                        f"🎲 Kết quả phiên {sid} 🎲\n{d1} {d2} {d3} 👉 {win_side} {cl_res} {tx_dot}{cl_dot}",
                    )

                time.sleep(5)
                ROUND_STATE["session_id"] += 1
                ROUND_STATE["bets"] = {}
                ROUND_STATE["total_tai"] = 0
                ROUND_STATE["total_xiu"] = 0
                ROUND_STATE["ends_at"] = time.time() + round_secs
                ROUND_STATE["md5"] = hashlib.md5(f"{ROUND_STATE['session_id']}-{time.time()}".encode()).hexdigest()
                ROUND_STATE["phase"] = "betting"

                if room_id and auto_lock:
                    set_group_locked(room_id, False)
                if room_id:
                    send_message(
                        room_id,
                        f"🔓 <b>BẮT ĐẦU PHIÊN MỚI #{ROUND_STATE['session_id']}</b> — Nhóm đã mở!\n"
                        f"⏱ Thời gian đặt cược: <b>{round_secs}s</b>",
                    )


# ==========================================================
# GIAO DIỆN WEB APP MU88 - SĂN GAME (NẶN 50S, MIN 1K MAX 30M)
# ==========================================================
WEBAPP_HTML = """<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>Mu88 - Săn Game</title>
<script src="https://telegram.org/js/telegram-web-app.js"></script>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, -apple-system, sans-serif; }
  body {
    min-height: 100vh;
    color: #fff;
    background: radial-gradient(circle at top, #5c0f15 0%, #160406 60%, #090203 100%);
    background-size: cover;
    background-position: center;
    overflow: hidden;
  }
  .topbar {
    display: flex; justify-content: space-between; align-items: center;
    padding: 10px 14px;
    background: linear-gradient(90deg, #7f1219, #49090d);
    border-bottom: 1px solid #d4a64a;
  }
  .brand { font-weight: 800; color: #ffd97d; font-size: 15px; }
  .user-box { display: flex; gap: 10px; align-items: center; font-size: 12px; }
  .pill { background: rgba(0,0,0,0.45); border: 1px solid #d4a64a; padding: 4px 9px; border-radius: 99px; }
  .wrap { padding: 14px; display: flex; flex-direction: column; align-items: center; gap: 12px; }
  .banner {
    width: 100%; max-width: 420px; text-align: center;
    background: linear-gradient(90deg, transparent, rgba(160,18,28,0.9), transparent);
    border-top: 1px solid #ffd97d; border-bottom: 1px solid #ffd97d;
    padding: 8px; font-weight: 900; font-size: 20px; letter-spacing: 1px; color: #ffe08a;
  }
  .table {
    width: 100%; max-width: 420px;
    background: rgba(58, 8, 12, 0.88);
    border: 2px solid #e0b253;
    border-radius: 22px;
    padding: 14px 12px;
    box-shadow: 0 0 28px rgba(255, 196, 70, 0.25);
  }
  .session-row { display: flex; justify-content: space-between; align-items: center; font-size: 12px; color: #ffd97d; margin-bottom: 10px; }
  .grid { display: grid; grid-template-columns: 1fr 120px 1fr; align-items: center; gap: 8px; }
  .side { text-align: center; }
  .side h2 { font-size: 24px; font-weight: 900; margin-bottom: 4px; }
  .tai h2 { color: #ffe28c; text-shadow: 0 0 8px #ffb700; }
  .xiu h2 { color: #d8eeff; text-shadow: 0 0 8px #4da6ff; }
  .pool { font-size: 14px; font-weight: 700; color: #ffcc55; margin-bottom: 8px; }
  .bet-btn {
    width: 100%; padding: 8px 0; border-radius: 99px; border: 1px solid #ffd97d;
    background: linear-gradient(180deg, #a81c24, #5c0a10); color: #fff; font-weight: 800; font-size: 13px;
  }
  .bet-btn.active { background: linear-gradient(180deg, #f3c14b, #b87c11); color: #1b0505; }
  .bowl-wrap { position: relative; width: 116px; height: 116px; margin: 0 auto; }
  .plate {
    position: absolute; inset: 0; border-radius: 50%;
    background: radial-gradient(circle, #331012 40%, #1c0507 100%);
    border: 4px solid #e0b253;
    display: flex; align-items: center; justify-content: center; gap: 4px; font-size: 22px; font-weight: 900;
  }
  .bowl {
    position: absolute; inset: 2px; border-radius: 50%;
    background: radial-gradient(circle at 35% 30%, #ffffff, #d9d9d9 65%, #b59d6a 100%);
    border: 3px solid #d4a64a;
    display: flex; align-items: center; justify-content: center;
    color: #2b1300; font-weight: 900; font-size: 24px;
    cursor: grab; touch-action: none; user-select: none;
    transition: transform 0.12s ease-out;
  }
  .hint { text-align: center; margin-top: 8px; font-size: 12px; color: #ffe08a; background: rgba(12, 34, 72, 0.8); padding: 5px; border-radius: 8px; }
  .controls { width: 100%; max-width: 420px; background: rgba(0,0,0,0.5); border: 1px solid #8a6928; border-radius: 14px; padding: 10px; }
  .limits { font-size: 11px; color: #ffd97d; margin-bottom: 6px; text-align: center; }
  .input-row { display: flex; gap: 8px; margin-bottom: 8px; }
  input { flex: 1; padding: 9px 10px; border-radius: 8px; border: 1px solid #d4a64a; background: #1c080a; color: #fff; font-weight: 700; }
  .chips { display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px; }
  .chip { padding: 7px 0; border-radius: 8px; border: 1px solid #d4a64a; background: #3b0d12; color: #ffe08a; font-weight: 700; font-size: 12px; }
  .submit-btn {
    width: 100%; margin-top: 8px; padding: 10px; border-radius: 10px; border: none;
    background: linear-gradient(180deg, #ffd463, #c48715); color: #1b0505; font-weight: 900; font-size: 15px;
  }
  .msg { text-align: center; font-size: 12px; min-height: 16px; margin-top: 6px; color: #9effa9; }
</style>
</head>
<body>
  <div class="topbar">
    <div class="brand">Mu88 - Săn Game</div>
    <div class="user-box">
      <div class="pill">👤 <span id="playerName">Người chơi</span></div>
      <div class="pill">💰 <span id="playerBalance">0</span> đ</div>
    </div>
  </div>
  <div class="wrap">
    <div class="banner">TÀI XỈU NẶN 50S</div>
    <div class="table">
      <div class="session-row">
        <span>Phiên #<b id="sessionId">594129</b></span>
        <span>⏱ <b id="timer">50</b>s</span>
      </div>
      <div class="grid">
        <div class="side tai">
          <h2>TÀI</h2>
          <div class="pool" id="poolTai">0</div>
          <button class="bet-btn active" id="btnTai" onclick="pickSide('TAI')">CƯỢC</button>
        </div>
        <div class="bowl-wrap">
          <div class="plate" id="diceResult">🎲 🎲 🎲</div>
          <div class="bowl" id="bowl">50</div>
        </div>
        <div class="side xiu">
          <h2>XỈU</h2>
          <div class="pool" id="poolXiu">0</div>
          <button class="bet-btn" id="btnXiu" onclick="pickSide('XIU')">CƯỢC</button>
        </div>
      </div>
      <div class="hint" id="hintText">Xin mời nặn! Kéo nắp bát sang bên để mở.</div>
    </div>

    <div class="controls">
      <div class="limits">Giới hạn đặt cược: Tối thiểu <b>1K</b> (1.000 đ) — Tối đa <b>30M</b> (30.000.000 đ)</div>
      <div class="input-row">
        <input id="betAmount" type="number" min="1000" max="30000000" placeholder="Nhập tiền cược (1000 - 30000000)" value="1000">
      </div>
      <div class="chips">
        <button class="chip" onclick="setAmt(1000)">1K</button>
        <button class="chip" onclick="setAmt(50000)">50K</button>
        <button class="chip" onclick="setAmt(1000000)">1M</button>
        <button class="chip" onclick="setAmt(30000000)">30M</button>
      </div>
      <button class="submit-btn" onclick="placeBet()">XÁC NHẬN ĐẶT CƯỢC</button>
      <div class="msg" id="msg"></div>
    </div>
  </div>

<script>
const tg = window.Telegram && window.Telegram.WebApp ? window.Telegram.WebApp : null;
if (tg) tg.expand();
const tgUser = (tg && tg.initDataUnsafe && tg.initDataUnsafe.user) ? tg.initDataUnsafe.user : { id: 0, first_name: "Khách" };
let side = "TAI";

document.getElementById("playerName").textContent = tgUser.first_name || tgUser.username || "Người chơi";

function fmt(n) { return Number(n || 0).toLocaleString("vi-VN"); }
function pickSide(s) {
  side = s;
  document.getElementById("btnTai").classList.toggle("active", s === "TAI");
  document.getElementById("btnXiu").classList.toggle("active", s === "XIU");
}
function setAmt(v) { document.getElementById("betAmount").value = v; }

async function refreshState() {
  try {
    const r = await fetch(`/api/state?uid=${tgUser.id || 0}`);
    const d = await r.json();
    document.getElementById("sessionId").textContent = d.session_id;
    document.getElementById("timer").textContent = d.remaining;
    document.getElementById("bowl").textContent = d.phase === "betting" ? d.remaining : "MỞ";
    document.getElementById("poolTai").textContent = fmt(d.total_tai);
    document.getElementById("poolXiu").textContent = fmt(d.total_xiu);
    document.getElementById("playerBalance").textContent = fmt(d.balance);
    document.getElementById("diceResult").textContent = (d.last_dice || [1,2,3]).join(" ");
  } catch (e) {}
}

async function placeBet() {
  const amt = parseInt(document.getElementById("betAmount").value || "0", 10);
  const msg = document.getElementById("msg");
  if (isNaN(amt) || amt < 1000 || amt > 30000000) {
    msg.style.color = "#ff8585";
    msg.textContent = "Cược phải từ 1.000 đ (1K) đến 30.000.000 đ (30M)!";
    return;
  }
  const r = await fetch("/api/bet", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ uid: tgUser.id || 0, name: tgUser.first_name || "Khách", side, amount: amt })
  });
  const d = await r.json();
  msg.style.color = d.ok ? "#9effa9" : "#ff8585";
  msg.textContent = d.message || (d.ok ? "Đặt cược thành công!" : "Lỗi đặt cược");
  refreshState();
}

// Kéo nắp bát để nặn
const bowl = document.getElementById("bowl");
let dragging = false, startX = 0, startY = 0;
bowl.addEventListener("pointerdown", e => { dragging = true; startX = e.clientX; startY = e.clientY; bowl.setPointerCapture(e.pointerId); });
bowl.addEventListener("pointermove", e => {
  if (!dragging) return;
  const dx = e.clientX - startX, dy = e.clientY - startY;
  bowl.style.transform = `translate(${dx}px, ${dy}px)`;
});
bowl.addEventListener("pointerup", () => { dragging = false; bowl.style.transform = "translate(0, 0)"; });

setInterval(refreshState, 1000);
refreshState();
</script>
</body>
</html>
"""


# ==========================================================
# HTTP SERVER (HEALTH CHECK + WEB APP + API)
# ==========================================================
class BotHTTPHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def _send_json(self, code: int, payload: dict):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/health"):
            self._send_json(200, {"ok": True, "brand": TX_BRAND_HEADER})
            return
        if parsed.path == "/webapp":
            html = WEBAPP_HTML
            if BG_IMAGE_URL:
                html = html.replace(
                    "background: radial-gradient(circle at top, #5c0f15 0%, #160406 60%, #090203 100%);",
                    f"background: url('{BG_IMAGE_URL}') center/cover no-repeat fixed;",
                )
            body = html.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path == "/api/state":
            qs = parse_qs(parsed.query)
            uid = (qs.get("uid") or ["0"])[0]
            user = DB["users"].get(uid, {})
            with STATE_LOCK:
                rem = max(0, int(ROUND_STATE["ends_at"] - time.time()))
                payload = {
                    "session_id": ROUND_STATE["session_id"],
                    "remaining": rem,
                    "phase": ROUND_STATE["phase"],
                    "total_tai": ROUND_STATE["total_tai"],
                    "total_xiu": ROUND_STATE["total_xiu"],
                    "last_dice": ROUND_STATE["last_dice"],
                    "last_result": ROUND_STATE["last_result"],
                    "balance": int(user.get("balance", 0)),
                }
            self._send_json(200, payload)
            return
        self._send_json(404, {"ok": False, "error": "Not found"})

    def do_POST(self):
        if self.path == "/api/bet":
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length).decode("utf-8") if length else "{}"
            try:
                body = json.loads(raw)
            except Exception:
                self._send_json(400, {"ok": False, "message": "Dữ liệu không hợp lệ"})
                return

            uid = str(body.get("uid", "0"))
            side = str(body.get("side", "TAI")).upper()
            try:
                amount = int(body.get("amount", 0))
            except Exception:
                amount = 0

            g = DB["games"]["tx_tranh_ba"]
            min_b = int(g.get("min_bet", TX_MIN_BET))
            max_b = int(g.get("max_bet", TX_MAX_BET))

            if not g.get("enabled", True):
                self._send_json(400, {"ok": False, "message": "Game đang bảo trì!"})
                return
            if side not in ("TAI", "XIU"):
                self._send_json(400, {"ok": False, "message": "Cửa cược không hợp lệ!"})
                return
            if amount < min_b or amount > max_b:
                self._send_json(400, {"ok": False, "message": f"Cược từ {fmt_money(min_b)} đ đến {fmt_money(max_b)} đ!"})
                return

            with STATE_LOCK:
                if ROUND_STATE["phase"] != "betting":
                    self._send_json(400, {"ok": False, "message": "Phiên đã khóa, chờ phiên mới!"})
                    return
                user = get_or_create_user({"id": int(uid) if uid.isdigit() else 0, "first_name": body.get("name", "Khách")})
                if not user or user["balance"] < amount:
                    self._send_json(400, {"ok": False, "message": "Số dư không đủ!"})
                    return
                user["balance"] -= amount
                user["bet_today"] += amount
                user["bet_week"] += amount
                user["bet_total"] += amount
                ROUND_STATE["bets"][uid] = {"side": side, "amount": amount}
                if side == "TAI":
                    ROUND_STATE["total_tai"] += amount
                else:
                    ROUND_STATE["total_xiu"] += amount
                save_data(DB)

            self._send_json(200, {"ok": True, "message": f"Đã đặt {fmt_money(amount)} đ vào {side}!"})
            return
        self._send_json(404, {"ok": False, "error": "Not found"})


# ==========================================================
# XỬ LÝ TIN NHẮN & CALLBACK TELEGRAM
# ==========================================================
def handle_callback(cb: dict) -> None:
    cb_id = cb.get("id", "")
    cb_data = cb.get("data", "")
    user_obj = cb.get("from") or {}
    msg = cb.get("message") or {}
    chat_id = (msg.get("chat") or {}).get("id")
    uid_str = str(user_obj.get("id", ""))
    user = get_or_create_user(user_obj)

    if cb_data.startswith("game:"):
        gkey = cb_data.split(":", 1)[1]
        g = DB["games"].get(gkey)
        if not g:
            answer_callback(cb_id, "Game không tồn tại!", True)
            return
        if not g.get("enabled", True):
            answer_callback(cb_id, "Game đang bảo trì!", True)
            return
        if gkey == "tx_tranh_ba":
            play_url = get_tranh_ba_play_url()
            btn = {"text": "➡️ Play", "web_app": {"url": play_url}} if play_url.startswith("https://") else {"text": "➡️ Play", "url": play_url}
            send_message_markup(chat_id, g.get("guide", "👏 Mời bạn ấn vào nút Play để chơi game."), {"inline_keyboard": [[btn]]})
            answer_callback(cb_id)
            return
        if gkey == "tx_san_hu":
            send_message_markup(chat_id, g.get("guide", ""), {"inline_keyboard": [[{"text": "Chơi Ngay", "url": g.get("play_url", GROUP_LINK)}]]})
            answer_callback(cb_id)
            return
        if gkey == "bcr_room":
            send_message_markup(chat_id, g.get("guide", ""), {"inline_keyboard": [[{"text": "Vào phòng Baccarat", "url": g.get("play_url", BCR_GROUP_LINK)}]]})
            answer_callback(cb_id)
            return
        send_message(chat_id, g.get("guide", ""))
        answer_callback(cb_id)
        return

    if cb_data.startswith("acc:"):
        act = cb_data.split(":", 1)[1]
        if act == "ls_nap":
            send_message(chat_id, format_deposit_history(user))
        elif act == "ls_rut":
            send_message(chat_id, format_withdraw_history(user))
        elif act == "gift_in":
            send_message(chat_id, "🎁 Gõ lệnh <code>/code &lt;mã&gt;</code> để nhận giftcode.")
        elif act == "gift_buy":
            send_message(chat_id, "🛍 Liên hệ Admin để mua giftcode.")
        elif act == "vip":
            send_message(chat_id, f"👑 Cấp VIP hiện tại của bạn: <b>{user.get('vip', 'Bạc')}</b>")
        elif act == "safe":
            send_message(chat_id, f"❄️ Số dư két sắt: <b>{fmt_money(user.get('safe', 0))} đ</b>")
        answer_callback(cb_id)
        return

    # --- ADMIN: SỬA TẤT CẢ GAME ---
    if cb_data.startswith("adm_"):
        if not is_admin(user_obj):
            answer_callback(cb_id, "Bạn không có quyền Admin!", True)
            return
        if cb_data == "adm_back":
            send_message_markup(chat_id, "🛠 <b>QUẢN LÝ & SỬA TẤT CẢ GAME</b>\nChọn game cần chỉnh sửa:", admin_games_inline_keyboard())
            answer_callback(cb_id)
            return
        if cb_data.startswith("adm_game:"):
            gk = cb_data.split(":", 1)[1]
            g = DB["games"][gk]
            info = (
                f"⚙️ <b>{g['name']}</b>\n"
                f"• Trạng thái: <b>{'Đang bật' if g.get('enabled', True) else 'Bảo trì'}</b>\n"
                f"• Min Bet: <b>{fmt_money(g.get('min_bet', TX_MIN_BET))}</b>\n"
                f"• Max Bet: <b>{fmt_money(g.get('max_bet', TX_MAX_BET))}</b>\n"
                f"• Thời gian phiên: <b>{g.get('round_seconds', DEFAULT_ROUND_SECONDS)}s</b>\n"
                f"• Tự khóa/mở nhóm: <b>{'BẬT' if g.get('auto_lock_group') else 'TẮT'}</b>\n"
                f"• Link Play: <code>{g.get('play_url', '')}</code>"
            )
            send_message_markup(chat_id, info, admin_game_detail_keyboard(gk))
            answer_callback(cb_id)
            return
        if cb_data.startswith("adm_toggle:"):
            gk = cb_data.split(":", 1)[1]
            DB["games"][gk]["enabled"] = not DB["games"][gk].get("enabled", True)
            save_data(DB)
            answer_callback(cb_id, "Đã đổi trạng thái game!", True)
            send_message_markup(chat_id, f"Đã cập nhật <b>{DB['games'][gk]['name']}</b>", admin_game_detail_keyboard(gk))
            return
        if cb_data.startswith("adm_lock:"):
            gk = cb_data.split(":", 1)[1]
            DB["games"][gk]["auto_lock_group"] = not DB["games"][gk].get("auto_lock_group", False)
            save_data(DB)
            answer_callback(cb_id, "Đã đổi chế độ khóa/mở nhóm!", True)
            send_message_markup(chat_id, f"Đã cập nhật <b>{DB['games'][gk]['name']}</b>", admin_game_detail_keyboard(gk))
            return
        if cb_data.startswith("adm_edit:"):
            _, gk, field = cb_data.split(":", 2)
            ADMIN_PENDING_EDIT[uid_str] = {"game_key": gk, "field": field}
            send_message(chat_id, f"✏️ Gửi giá trị mới cho <b>{field}</b> của <b>{DB['games'][gk]['name']}</b> (gõ <code>/huy</code> để hủy):")
            answer_callback(cb_id)
            return


def handle_message(msg: dict) -> None:
    chat = msg.get("chat") or {}
    chat_id = chat.get("id")
    user_obj = msg.get("from") or {}
    uid_str = str(user_obj.get("id", ""))
    text = (msg.get("text") or "").strip()
    if not text or not chat_id:
        return

    user = get_or_create_user(user_obj)

    # Xử lý bước nhập liệu khi Admin đang sửa game
    if uid_str in ADMIN_PENDING_EDIT and is_admin(user_obj):
        if text.lower() == "/huy":
            ADMIN_PENDING_EDIT.pop(uid_str, None)
            send_message(chat_id, "✅ Đã hủy chỉnh sửa.")
            return
        pending = ADMIN_PENDING_EDIT.pop(uid_str)
        gk, field = pending["game_key"], pending["field"]
        g = DB["games"][gk]
        if field in ("min_bet", "max_bet", "round_seconds"):
            digits = "".join(ch for ch in text if ch.isdigit())
            if not digits:
                send_message(chat_id, "❌ Vui lòng nhập số hợp lệ.")
                return
            g[field] = int(digits)
        else:
            g[field] = text
        save_data(DB)
        send_message_markup(chat_id, f"✅ Đã cập nhật <b>{field}</b> cho <b>{g['name']}</b>!", admin_game_detail_keyboard(gk))
        return

    cmd = text.split()[0].lower()

    if cmd == "/start":
        send_message_markup(
            chat_id,
            f"👋 Chào mừng <b>{user['name']}</b> đến với <b>{TX_BRAND_HEADER}</b>!\nChọn mục bên dưới để bắt đầu.",
            main_reply_keyboard(),
        )
        return

    if cmd == "/setroom" and is_admin(user_obj):
        DB["room_chat_id"] = str(chat_id)
        save_data(DB)
        send_message(chat_id, f"✅ Đã đặt nhóm này (<code>{chat_id}</code>) làm phòng Tài Xỉu tự khóa/mở phiên.")
        return

    if cmd == "/setbcr" and is_admin(user_obj):
        DB["bcr_chat_id"] = str(chat_id)
        save_data(DB)
        send_message(chat_id, f"✅ Đã đặt nhóm này (<code>{chat_id}</code>) làm phòng Baccarat.")
        return

    if cmd == "/suagame" and is_admin(user_obj):
        send_message_markup(
            chat_id,
            "🛠 <b>QUẢN LÝ & SỬA TẤT CẢ GAME (ADMIN)</b>\nChọn game bạn muốn chỉnh sửa:",
            admin_games_inline_keyboard(),
        )
        return

    if cmd == "/code":
        parts = text.split(maxsplit=1)
        if len(parts) < 2:
            send_message(chat_id, "Cú pháp: <code>/code &lt;mã&gt;</code>")
            return
        code = parts[1].strip().upper()
        val = DB["giftcodes"].pop(code, None)
        if val:
            user["balance"] += int(val)
            save_data(DB)
            send_message(chat_id, f"🎉 Nhận thành công <b>{fmt_money(val)} đ</b> từ mã <code>{code}</code>!")
        else:
            send_message(chat_id, "❌ Mã giftcode không tồn tại hoặc đã dùng.")
        return

    if text in ("🎲 Danh sách game", "Danh sách game"):
        send_message_markup(chat_id, f"<b>{TX_BRAND_HEADER} — DANH SÁCH GAME</b>", game_list_inline_keyboard())
        return

    if text in ("👤 Tài Khoản", "Tài Khoản"):
        send_message_markup(chat_id, format_account_text(user), account_inline_keyboard())
        return

    if text in ("💳 Nạp Tiền", "Nạp Tiền"):
        send_message(chat_id, "💳 Liên hệ Admin hoặc bấm <b>Hỗ trợ</b> để nạp tiền nhanh.")
        return

    if text in ("💸 Rút Tiền", "Rút Tiền"):
        send_message(chat_id, "💸 Liên hệ Admin hoặc gõ lệnh rút tiền theo hướng dẫn phòng.")
        return

    if text in ("📖 Lệnh", "Lệnh"):
        admin_hint = "\n• <code>/suagame</code> — Sửa tất cả game (Admin)\n• <code>/setroom</code> — Đặt nhóm Tài Xỉu (Admin)\n• <code>/setbcr</code> — Đặt nhóm Baccarat (Admin)" if is_admin(user_obj) else ""
        send_message(chat_id, f"📖 <b>DANH SÁCH LỆNH</b>\n• <code>/start</code> — Mở menu chính\n• <code>/code &lt;mã&gt;</code> — Nhập giftcode{admin_hint}")
        return


def poll_updates() -> None:
    if not BOT_TOKEN or BOT_TOKEN == "DAN_TOKEN_BOT_MOI_CUA_BAN_VAO_DAY":
        print("⚠️ Chưa cấu hình BOT_TOKEN. Đang chỉ chạy HTTP/WebApp server...")
        while True:
            time.sleep(60)
    offset = 0
    while True:
        try:
            r = requests.get(
                f"{BASE_URL}/getUpdates",
                params={"offset": offset, "timeout": 25},
                timeout=35,
            )
            if not r.ok:
                time.sleep(3)
                continue
            for upd in r.json().get("result", []):
                offset = upd["update_id"] + 1
                if "callback_query" in upd:
                    handle_callback(upd["callback_query"])
                elif "message" in upd:
                    handle_message(upd["message"])
        except Exception:
            time.sleep(3)


if __name__ == "__main__":
    threading.Thread(target=room_round_loop, daemon=True).start()
    threading.Thread(target=poll_updates, daemon=True).start()
    server = ThreadingHTTPServer(("0.0.0.0", PORT), BotHTTPHandler)
    print(f"Mu88 - Săn Game running on port {PORT}")
    server.serve_forever()
