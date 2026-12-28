from collections import deque
import base64
import json
import os
import random
import re
import shutil
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import time
import urllib.parse
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import requests

BOT_TOKEN = os.environ.get("BOT_TOKEN", "9185495230:AAH35gLjLIRawiGcCDUmEYjt7Aj3l3_u8JU")
ADMIN_ID = "9218860164"
GROUP_CHAT_ID = "-1006041498179"
BCR_GROUP_CHAT_ID = "-1005793021540"
HISTORY_CHANNEL_ID = "-1005874543919"

GROUP_LINK = "https://t.me/chatmu88"
BCR_GROUP_LINK = "https://t.me/mu88bcrchat"
HISTORY_CHANNEL_LINK = "https://t.me/mu88lichsu"
CODE_CHANNEL_LINK = "https://t.me/mu88kenhphatcode"
SUPPORT_LINK = "https://t.me/phatonline1"
REF_BOT_USERNAME = "mu88room_bot"
TX_BRAND_HEADER = "Mu88 - Săn Game"
TX_TRANH_BA_PLAY_URL = os.environ.get("TX_TRANH_BA_PLAY_URL", "").strip()
BG_IMAGE_URL = os.environ.get("BG_IMAGE_URL", "").strip()
FAN_KEYWORD = "Fan MU88"
FAN_REWARD_AMOUNT = 30_000
FAN_REQUIRED_DAYS = 7

NEWBIE_MAX_BET = 30_000
NEWBIE_EXIT_DEPOSIT = 50_000
MIN_WITHDRAW = 100_000
MAX_WITHDRAW = 50_000_000

# Mốc tương tác nhận code riêng qua ngày
INTERACTION_CODE_TARGET = 100
INTERACTION_CODE_REWARD = 20_000

BANK_BIN = "970423"
BANK_NAME = "TpBank"
BANK_ACCOUNT = "10004040780"
BANK_HOLDER = "PHUONG GIA HUY"

DEPOSIT_COOLDOWN_SEC = 180

NEWBIE_FREE_AMOUNT = 3_000
DEPOSIT_BONUS_RATE = 0.04

# USDT (TRC20 nạp, ERC20 rút) & Thẻ Cào config
USDT_RATE = 25_921
USDT_NETWORK = "TRC20"
USDT_ADDRESS = "TDvi5mJnspoe5U4UUqxJXsBjqgUZMHnry4"
USDT_QR_IMAGE_URL = "https://api.qrserver.com/v1/create-qr-code/?size=400x400&data=TDvi5mJnspoe5U4UUqxJXsBjqgUZMHnry4"
USDT_WITHDRAW_MIN_USD = 10
USDT_WITHDRAW_FEE_RATE = 0.01

CARD_TYPES = {
    "VIETTEL": {"label": "Viettel", "emoji": "❤️", "serial_len": "14 số", "pin_len": "15 số", "cmd": "/viettel"},
    "VINAPHONE": {"label": "Vinaphone", "emoji": "💙", "serial_len": "14 số", "pin_len": "14 số", "cmd": "/vinaphone"},
    "MOBIFONE": {"label": "Mobifone", "emoji": "💛", "serial_len": "15 số", "pin_len": "12 số", "cmd": "/mobifone"},
    "GARENA": {"label": "Garena", "emoji": "🎮", "serial_len": "9–10 số", "pin_len": "16 số", "cmd": "/garena"},
    "ZING": {"label": "Zing", "emoji": "🤝", "serial_len": "12 ký tự", "pin_len": "9 ký tự", "cmd": "/zing"},
}

CARD_AMOUNTS_FEE = [
    (10_000, 0.20, 8_000),
    (20_000, 0.20, 16_000),
    (30_000, 0.20, 24_000),
    (50_000, 0.20, 40_000),
    (100_000, 0.20, 80_000),
    (200_000, 0.20, 160_000),
    (300_000, 0.20, 240_000),
    (500_000, 0.198, 401_000),
    (1_000_000, 0.20, 800_000),
]
CARD_FEE_MAP = {amt: (fee, net) for amt, fee, net in CARD_AMOUNTS_FEE}

MUAGIFT_FEE_RATE = 0.05
MUAGIFT_MIN_UNIT = 1_000
MUAGIFT_MIN_TOTAL_DEPOSIT = 50_000

TRANSFER_MIN_AMOUNT = 10_000
TRANSFER_MAX_AMOUNT = 1_000_000
TRANSFER_FEE_RATE = 0.03

DATA_DIR = os.environ.get("DATA_DIR", ".").strip() or "."
os.makedirs(DATA_DIR, exist_ok=True)
DATA_FILE = os.path.join(DATA_DIR, "data.json")
DATA_BACKUP_FILE = os.path.join(DATA_DIR, "data.json.bak")

VN_TZ = ZoneInfo("Asia/Ho_Chi_Minh")
BASE_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

MIN_DEPOSIT = 10_000
MAX_DEPOSIT = 500_000_000
WITHDRAW_FEE_RATE = 0.01
WAGER_MULTIPLIER = 1

TX_MIN_BET = 1_000
TX_MAX_BET = 3_000_000
ROUND_DURATION_SEC = 50
CAI_WINDOW_SEC = 10
MIN_CAI_AMOUNT = 1_000_000
MAX_CAI_AMOUNT = 5_000_000

BCR_MIN_BET = 1_000
BCR_MAX_PER_USER = 5_000_000
BCR_MAX_PER_SIDE = 50_000_000
BCR_ROUND_DURATION_SEC = 50

REF_MIN_CLAIM = 20_000
REF_COMMISSION_RATE = 0.02

# Shared lock & in-memory data to fix race condition between HTTP /api/bet and bot scheduler
DATA_LOCK = threading.RLock()
_SHARED_DATA: dict | None = None

# Default icons (admin can override via /suaicon, keeping old icons untouched)
DEFAULT_ICONS = {
    "game": "🎲", "account": "👤", "deposit": "💳", "withdraw": "💸",
    "ref": "🤝", "top": "🔥", "event": "🏆", "help": "📖",
    "money": "💰", "vip": "👑", "safe": "🔐", "ok": "✅", "err": "❌",
    "tai": "🔵", "xiu": "🔴", "chan": "⚪", "le": "⚫",
    "bcr_cai": "🔴", "bcr_con": "🔵", "bcr_hoa": "🟡",
    "pot": "🎰", "gift": "🎁", "clock": "⏱", "lock": "🔒",
}

# Default custom messages for TX & BCR (admin can override via /suamsg)
DEFAULT_CUSTOM_MSGS = {
    "tx_open": "",
    "tx_close": "",
    "tx_roll": "",
    "tx_result": "",
    "bcr_open": "",
    "bcr_close": "",
    "bcr_result": "",
}

DEPOSIT_ACCUM_MILESTONES = [
    (1, 50_000, 1_000_000, 20_000),
    (2, 1_000_000, 15_000_000, 60_000),
    (3, 5_000_000, 50_000_000, 170_000),
    (4, 10_000_000, 120_000_000, 300_000),
    (5, 20_000_000, 200_000_000, 600_000),
    (6, 50_000_000, 500_000_000, 1_000_000),
    (7, 1_000_000_000, 10_000_000_000, 4_000_000),
    (8, 2_000_000_000, 20_000_000_000, 7_000_000),
    (9, 5_000_000_000, 50_000_000_000, 10_000_000),
]

VIP_LEVELS = [
    (0, 0, "🥉 (Đồng)", 0),
    (1, 10, "🥈 (Bạc)", 100),
    (2, 50, "🥇 (Vàng)", 200),
    (3, 100, "⭐ (Bạch Kim)", 300),
    (4, 500, "💎 (Kim Cương)", 400),
    (5, 1_000, "🏆 (Cao Thủ)", 500),
    (6, 5_000, "⚔️ (Chiến Tướng)", 600),
    (7, 10_000, "💎 (Đại Tướng)", 700),
    (8, 50_000, "👑 (Huyền Thoại)", 800),
    (9, 100_000, "💰 (Chí Tôn)", 1_000),
]

EVENT_INTERACTION_REWARDS = [50_000, 30_000, 20_000, 10_000, 5_000, 5_000, 5_000, 5_000, 5_000, 5_000]
DEPOSIT_PRESETS = [
    [20_000, 30_000, 50_000],
    [100_000, 200_000, 500_000],
    [1_000_000, 2_000_000, 5_000_000],
    [10_000_000, 20_000_000, 50_000_000],
]
D3_MULTIPLIERS = {9: 7, 10: 7, 11: 7, 12: 7, 8: 9, 13: 9, 7: 12, 14: 12, 6: 15, 15: 15, 5: 18, 16: 18, 4: 25, 17: 25, 3: 30, 18: 30}
XIEN_ALIASES = {"TC": "TC", "CT": "TC", "TL": "TL", "LT": "TL", "XC": "XC", "CX": "XC", "XL": "XL", "LX": "XL"}
BASIC_ALIASES = {
    "T": ("T", False, False), "X": ("X", False, False), "C": ("C", False, False), "L": ("L", False, False),
    "TT": ("T", True, False), "XX": ("X", True, False), "CC": ("C", True, False), "LL": ("L", True, False),
    "T2": ("T", False, True), "X2": ("X", False, True), "C2": ("C", False, True), "L2": ("L", False, True),
    "TT2": ("T", True, True), "XX2": ("X", True, True), "CC2": ("C", True, True), "LL2": ("L", True, True),
}

GAME_GUIDES = {
    "tx_tranh_ba": "👏 Mời bạn ấn vào nút Play để chơi game.",
    "xuc_xac": "<b>🎲 Xúc Xắc</b>\n• Cú pháp: <code>XXC [tiền]</code>, <code>XXL [tiền]</code>, <code>XXT [tiền]</code>",
    "bau_cua": "<b>🦀 Bầu Cua</b>\n• Cú pháp: <code>BAU CUA CA 5000</code> hoặc <code>CUA 10000</code>",
    "chan_le_tele": "<b>🪙 Chẵn Lẻ Tele</b>\n• Cú pháp: <code>C/L/T/X [tiền]</code>",
    "slot_tele": "<b>🎰 Slot Tele</b>\n• Gửi trực tiếp icon <code>🎰</code> của Telegram vào khung chat để quay.",
    "bong_da": "<b>⚽ Bóng Đá</b>\n• Cú pháp: <code>BD [tiền]</code>",
    "bong_ro": "<b>🏀 Bóng Rổ</b>\n• Cú pháp: <code>BR [tiền]</code>",
    "solo_xx": "<b>🎟 SOLO Xúc Xắc</b>\n• Tạo phòng: <code>solo [tiền]</code> | Vào: <code>/solo [mã]</code> | Hủy: <code>/huy [mã]</code>",
    "kbb": "<b>✊ Kéo Búa Bao</b>\n• Đấu nhanh: <code>/kbb [tiền]</code> | Tạo: <code>solokbb [tiền]</code> | Vào: <code>/solokbb [mã]</code>",
    "lo_de": "<b>🏮 Lô Đề</b>\n• <code>/lo 00 10d</code>, <code>/de 00 10d</code>, <code>/xienhai</code>, <code>/xienba</code>, <code>/xienbon</code>",
    "slot_jili": "<b>🕹 Slot JILI</b>\n• Sảnh game đang mở — gõ <code>/help</code> để xem các lệnh hỗ trợ.",
    "live_casino": "<b>🃏 LIVE Casino</b>\n• Sảnh game đang mở — gõ <code>/help</code> để xem các lệnh hỗ trợ.",
    "slot_pg": "<b>🎮 Slot PG</b>\n• Sảnh game đang mở — gõ <code>/help</code> để xem các lệnh hỗ trợ.",
}

def get_icon(data: dict | None, key: str, default: str = "") -> str:
    if isinstance(data, dict):
        icons = data.get("custom_icons")
        if isinstance(icons, dict) and icons.get(key):
            return str(icons[key])
    return DEFAULT_ICONS.get(key, default)

def get_custom_msg(data: dict | None, key: str, default: str) -> str:
    if isinstance(data, dict):
        msgs = data.get("custom_msgs")
        if isinstance(msgs, dict) and msgs.get(key):
            return str(msgs[key])
    return default

def _fmt_dot(val: int) -> str:
    return f"{int(val):,}".replace(",", ".")

def _fmt_vnd(val: int) -> str:
    return _fmt_dot(val) + "đ"

def _fmt_short_money(val: int) -> str:
    if val >= 1_000_000_000 and val % 1_000_000_000 == 0:
        return f"{val // 1_000_000_000}B"
    if val >= 1_000_000 and val % 1_000_000 == 0:
        return f"{val // 1_000_000}M"
    if val >= 1_000 and val % 1_000 == 0:
        return f"{val // 1_000}K"
    return _fmt_dot(val)

def _fmt_comma_dec(val: float) -> str:
    return f"{val:.2f}".replace(".", ",")

def _mask_uid(uid_str: str) -> str:
    s = str(uid_str).strip()
    return ("*" * max(0, 5 - len(s)) + s) if len(s) <= 5 else ("*****" + s[-5:])

def _mask_uid_bcr(uid_str: str) -> str:
    s = str(uid_str).strip()
    return ("****" + s[-4:]) if len(s) >= 4 else ("****" + s)

def _mask_stk(stk: str) -> str:
    s = str(stk or "").strip()
    if len(s) <= 6:
        return s
    return f"{s[:4]}••••{s[-2:]}"

def _rank_emoji(idx: int) -> str:
    return {0: "1️⃣", 1: "2️⃣", 2: "3️⃣"}.get(idx, "🏅")

def _has_valid_group_chat() -> bool:
    return bool(GROUP_CHAT_ID and str(GROUP_CHAT_ID).strip() not in ("", "0", "DAN_ID_NHOM_VAO_DAY"))

def _has_valid_bcr_chat() -> bool:
    return bool(BCR_GROUP_CHAT_ID and str(BCR_GROUP_CHAT_ID).strip() not in ("", "0"))

def _has_valid_history_channel() -> bool:
    return bool(HISTORY_CHANNEL_ID and str(HISTORY_CHANNEL_ID).strip() not in ("", "0"))

def _is_bcr_chat(chat_id, chat_type: str = "") -> bool:
    if chat_type not in ("group", "supergroup"):
        return False
    return _has_valid_bcr_chat() and str(chat_id) == str(BCR_GROUP_CHAT_ID)

def _today_iso() -> str:
    return datetime.now(VN_TZ).strftime("%Y-%m-%d")

def _today_dmy() -> str:
    return datetime.now(VN_TZ).strftime("%d/%m/%Y")

def _get_vip_info(points: float) -> tuple[int, str, int, int, int]:
    pts = float(points)
    cur = VIP_LEVELS[0]
    nxt_req = VIP_LEVELS[1][1]
    for i, item in enumerate(VIP_LEVELS):
        if pts >= item[1]:
            cur = item
            nxt_req = VIP_LEVELS[i + 1][1] if (i + 1) < len(VIP_LEVELS) else item[1]
        else:
            break
    return cur[0], cur[2], cur[1], nxt_req, cur[3]

def _default_data() -> dict:
    return {
        "users": {}, "deposits": {}, "withdraws": {}, "giftcodes": {},
        "deposit_maintenance": False,
        "custom_icons": dict(DEFAULT_ICONS),
        "custom_msgs": {},
        "deposit_bank": {"bin": BANK_BIN, "bank_name": BANK_NAME, "account": BANK_ACCOUNT, "holder": BANK_HOLDER},
        "tx": {
            "session": 228081, "bets": [], "history": [], "pot": 500_000,
            "phase": "idle", "round_start_ts": 0, "cai_end_ts": 0,
            "cai": None, "lucky_number": None, "lucky_reward": 0, "lucky_claimed_by": [],
            "rig_mode": None, "announced_marks": [],
        },
        "bcr": {
            "session": 110857, "bets": [], "history": [], "pot": 2_339_925,
            "phase": "idle", "round_start_ts": 0, "announced_marks": [],
        },
    }

def load_data() -> dict:
    global _SHARED_DATA
    with DATA_LOCK:
        if _SHARED_DATA is not None:
            return _SHARED_DATA
        d = None
        for path in (DATA_FILE, DATA_BACKUP_FILE):
            if os.path.exists(path):
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        loaded = json.load(f)
                        if isinstance(loaded, dict):
                            d = loaded
                            break
                except Exception as e:
                    print("LOAD_ERR:", path, repr(e))
        if d is None:
            d = _default_data()
        d.setdefault("users", {})
        d.setdefault("deposits", {})
        d.setdefault("withdraws", {})
        d.setdefault("giftcodes", {})
        d.setdefault("deposit_maintenance", False)
        d.setdefault("custom_icons", dict(DEFAULT_ICONS))
        d.setdefault("custom_msgs", {})
        d.setdefault("deposit_bank", {"bin": BANK_BIN, "bank_name": BANK_NAME, "account": BANK_ACCOUNT, "holder": BANK_HOLDER})
        d.setdefault("tx", {})
        d.setdefault("bcr", {})
        _SHARED_DATA = d
        return _SHARED_DATA

def save_data(data: dict) -> None:
    with DATA_LOCK:
        try:
            tmp_path = f"{DATA_FILE}.tmp"
            with open(tmp_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
                f.flush()
                os.fsync(f.fileno())
            if os.path.exists(DATA_FILE):
                try:
                    shutil.copy2(DATA_FILE, DATA_BACKUP_FILE)
                except Exception:
                    pass
            os.replace(tmp_path, DATA_FILE)
        except Exception:
            try:
                with open(DATA_FILE, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
            except Exception:
                pass

def send_message(chat_id, text: str, reply_to_message_id: int | None = None) -> dict | None:
    if not BOT_TOKEN or BOT_TOKEN == "DAN_TOKEN_BOT_MOI_CUA_BAN_VAO_DAY":
        return None
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "HTML", "disable_web_page_preview": True}
    if reply_to_message_id:
        payload["reply_to_message_id"] = int(reply_to_message_id)
    try:
        r = requests.post(f"{BASE_URL}/sendMessage", json=payload, timeout=15)
        if r.ok:
            return r.json().get("result")
    except Exception:
        pass
    return None

def delete_message(chat_id, message_id: int | None) -> None:
    if not BOT_TOKEN or not message_id:
        return
    try:
        requests.post(f"{BASE_URL}/deleteMessage", json={"chat_id": chat_id, "message_id": int(message_id)}, timeout=10)
    except Exception:
        pass

def pin_chat_message(chat_id, message_id: int | None) -> None:
    if not BOT_TOKEN or not message_id:
        return
    try:
        requests.post(f"{BASE_URL}/pinChatMessage", json={"chat_id": chat_id, "message_id": int(message_id), "disable_notification": False}, timeout=15)
    except Exception:
        pass

def send_message_markup(chat_id, text: str, reply_markup: dict) -> dict | None:
    if not BOT_TOKEN or BOT_TOKEN == "DAN_TOKEN_BOT_MOI_CUA_BAN_VAO_DAY":
        return None
    try:
        r = requests.post(
            f"{BASE_URL}/sendMessage",
            json={"chat_id": chat_id, "text": text, "parse_mode": "HTML", "disable_web_page_preview": True, "reply_markup": reply_markup},
            timeout=15,
        )
        if r.ok:
            return r.json().get("result")
    except Exception:
        pass
    return None

def answer_callback(callback_id: str | None, text: str = "") -> None:
    if not callback_id or not BOT_TOKEN:
        return
    try:
        requests.post(f"{BASE_URL}/answerCallbackQuery", json={"callback_query_id": callback_id, "text": text, "show_alert": False}, timeout=10)
    except Exception:
        pass

def send_dice_full(chat_id, emoji: str = "🎲") -> tuple[int, int | None]:
    if BOT_TOKEN and BOT_TOKEN != "DAN_TOKEN_BOT_MOI_CUA_BAN_VAO_DAY":
        try:
            r = requests.post(f"{BASE_URL}/sendDice", json={"chat_id": chat_id, "emoji": emoji}, timeout=15)
            if r.ok:
                res = r.json().get("result", {})
                v = int(res.get("dice", {}).get("value", 0))
                mid = res.get("message_id")
                if 1 <= v <= 6:
                    return v, mid
        except Exception:
            pass
    return random.randint(1, 6), None

def send_dice_value(chat_id, emoji: str = "🎲") -> int:
    v, _ = send_dice_full(chat_id, emoji)
    return v

def set_group_chat_locked(chat_id, locked: bool) -> None:
    if not BOT_TOKEN:
        return
    perms = {
        "can_send_messages": not locked, "can_send_audios": not locked, "can_send_documents": not locked,
        "can_send_photos": not locked, "can_send_videos": not locked, "can_send_video_notes": not locked,
        "can_send_voice_notes": not locked, "can_send_polls": not locked, "can_send_other_messages": not locked,
        "can_add_web_page_previews": not locked,
    }
    try:
        requests.post(f"{BASE_URL}/setChatPermissions", json={"chat_id": chat_id, "permissions": perms}, timeout=10)
    except Exception:
        pass

def is_admin(user_obj: dict | None) -> bool:
    return bool(user_obj and ADMIN_ID and str(user_obj.get("id", "")).strip() == str(ADMIN_ID).strip())

def is_tan_thu(user: dict) -> bool:
    ensure_user_fields(user)
    return int(user.get("total_deposit", 0)) < NEWBIE_EXIT_DEPOSIT

def sync_tan_thu_status(user: dict) -> bool:
    ensure_user_fields(user)
    was_tt = bool(user.get("is_tan_thu", True))
    now_tt = int(user.get("total_deposit", 0)) < NEWBIE_EXIT_DEPOSIT
    user["is_tan_thu"] = now_tt
    if was_tt and not now_tt:
        user["tan_thu_unlocked"] = True
        return True
    return False

def ensure_user_fields(user: dict, user_obj: dict | None = None) -> dict:
    today_str = _today_dmy()
    today_iso = _today_iso()
    if user_obj:
        full_name = f"{user_obj.get('first_name', '')} {user_obj.get('last_name', '')}".strip() or user_obj.get("username") or "Người chơi"
        user["name"] = full_name
        uname = (user_obj.get("username") or "").strip()
        if uname:
            user["username"] = f"@{uname}"
        elif not user.get("username"):
            user["username"] = full_name

    user.setdefault("name", "Người chơi")
    user.setdefault("username", "Người chơi")
    user.setdefault("balance", 0)
    user.setdefault("safe_balance", 0)
    user.setdefault("vip_points", 0.0)
    user.setdefault("vip_level", "🥉 (Đồng)")
    user.setdefault("bet_today", 0)
    user.setdefault("bet_week", 0)
    user.setdefault("deposit_today", 0)
    user.setdefault("loss_today", 0)
    user.setdefault("loss_week", 0)
    user.setdefault("total_bet", 0)
    user.setdefault("total_deposit", 0)
    user.setdefault("total_withdraw", 0)
    user.setdefault("last_deposit_ts", 0)
    user.setdefault("win_streak", 0)
    user.setdefault("lose_streak", 0)
    user.setdefault("is_tan_thu", int(user.get("total_deposit", 0)) < NEWBIE_EXIT_DEPOSIT)
    user.setdefault("tan_thu_unlocked", True)
    user.setdefault("claimed_tanthu", False)
    user.setdefault("stat_date", today_str)
    user.setdefault("accum_date", today_iso)
    user.setdefault("accum_codes", {})
    user.setdefault("fan_days", 0)
    user.setdefault("fan_last_date", "")
    user.setdefault("fan_claimed", False)
    user.setdefault("pending_reward_amount", 0)
    user.setdefault("pending_hc_day", 0)
    user.setdefault("pending_ht_day", 0)
    user.setdefault("pending_hc_week", 0)
    user.setdefault("pending_ht_week", 0)
    user.setdefault("reward_last_day", today_iso)
    now_vn = datetime.now(VN_TZ)
    cur_week_key = f"{now_vn.isocalendar()[0]}-W{now_vn.isocalendar()[1]:02d}"
    user.setdefault("reward_last_week", cur_week_key)
    user.setdefault("card_state", None)
    user.setdefault("wd_usdt_state", None)
    user.setdefault("interaction_code_sent_date", "")

    if user.get("reward_last_day") != today_iso:
        prev_bet_day = int(user.get("bet_today", 0))
        prev_loss_day = int(user.get("loss_today", 0))
        if prev_bet_day >= 100_000:
            user["pending_hc_day"] = int(user.get("pending_hc_day", 0)) + int(round(prev_bet_day * 0.004))
        if prev_loss_day >= 100_000:
            user["pending_ht_day"] = int(user.get("pending_ht_day", 0)) + int(round(prev_loss_day * 0.01))
        user["pending_reward_amount"] = (
            int(user.get("pending_hc_day", 0)) + int(user.get("pending_ht_day", 0))
            + int(user.get("pending_hc_week", 0)) + int(user.get("pending_ht_week", 0))
        )
        user["reward_last_day"] = today_iso

    if user.get("reward_last_week") != cur_week_key:
        prev_bet_week = int(user.get("bet_week", 0))
        prev_loss_week = int(user.get("loss_week", 0))
        if prev_bet_week >= 100_000:
            user["pending_hc_week"] = int(user.get("pending_hc_week", 0)) + int(round(prev_bet_week * 0.004))
        if prev_loss_week >= 100_000:
            user["pending_ht_week"] = int(user.get("pending_ht_week", 0)) + int(round(prev_loss_week * 0.01))
        user["bet_week"] = 0
        user["loss_week"] = 0
        user["pending_reward_amount"] = (
            int(user.get("pending_hc_day", 0)) + int(user.get("pending_ht_day", 0))
            + int(user.get("pending_hc_week", 0)) + int(user.get("pending_ht_week", 0))
        )
        user["reward_last_week"] = cur_week_key

    if user.get("accum_date") != today_iso:
        user["accum_date"] = today_iso
        user["deposit_today"] = 0
        user["bet_today"] = 0
        user["loss_today"] = 0
        user["accum_codes"] = {}

    if user.get("chat_stat_date") != today_str:
        user["chat_stat_date"] = today_str
        user["chat_msg_today"] = 0

    user.setdefault("bank", None)
    user.setdefault("bank_locked", False)
    user.setdefault("withdraw_target", 0)
    user.setdefault("withdraw_wagered", 0)
    user.setdefault("referrer_id", None)
    user.setdefault("referrals", [])
    user.setdefault("valid_event_refs", 0)
    user.setdefault("claimed_ref_chests", 0)
    user.setdefault("ref_commission_today", 0)
    user.setdefault("ref_commission_total", 0)
    user.setdefault("ref_claimable", 0)
    user.setdefault("ref_stat_date", today_str)
    user.setdefault("chat_msg_today", 0)
    user.setdefault("chat_stat_date", today_str)
    user.setdefault("last_chat_text", "")

    _, vip_label, _, _, _ = _get_vip_info(float(user.get("vip_points", 0.0)))
    user["vip_level"] = vip_label
    return user

def ensure_user(data: dict, user_obj: dict | None) -> tuple[str, dict]:
    users = data.setdefault("users", {})
    uid = str((user_obj or {}).get("id", "0"))
    if uid not in users or not isinstance(users[uid], dict):
        users[uid] = {}
    ensure_user_fields(users[uid], user_obj)
    return uid, users[uid]

def record_wager(user: dict, amount: int) -> float:
    ensure_user_fields(user)
    amt = int(amount)
    user["bet_today"] = int(user.get("bet_today", 0)) + amt
    user["bet_week"] = int(user.get("bet_week", 0)) + amt
    user["total_bet"] = int(user.get("total_bet", 0)) + amt
    user["withdraw_wagered"] = int(user.get("withdraw_wagered", 0)) + amt
    vip_gain = round(amt / 300_000, 2)
    if vip_gain <= 0 and amt > 0:
        vip_gain = 0.01
    user["vip_points"] = round(float(user.get("vip_points", 0.0)) + vip_gain, 2)
    _, vip_label, _, _, _ = _get_vip_info(float(user.get("vip_points", 0.0)))
    user["vip_level"] = vip_label
    return vip_gain

def record_group_interaction(data: dict, chat_type: str, uid: str, user: dict, text: str, user_obj: dict | None) -> None:
    if chat_type not in ("group", "supergroup"):
        return
    clean = (text or "").strip()
    if not clean or clean.startswith("/"):
        return
    ensure_user_fields(user, user_obj)
    if len(clean) < 2 or clean.lower() == str(user.get("last_chat_text", "")).lower():
        return
    compact = clean.replace(" ", "")
    if len(compact) >= 4 and len(set(compact)) == 1:
        return
    user["last_chat_text"] = clean
    user["chat_msg_today"] = int(user.get("chat_msg_today", 0)) + 1

    # Đủ mốc 100 tin nhắn -> tự động tạo & gửi code riêng qua ngày
    today_iso = _today_iso()
    if int(user["chat_msg_today"]) >= INTERACTION_CODE_TARGET and user.get("interaction_code_sent_date") != today_iso:
        user["interaction_code_sent_date"] = today_iso
        codes = data.setdefault("giftcodes", {})
        while True:
            code_str = "TT100-" + "".join(random.choices("ABCDEFGHJKLMNPQRSTUVWXYZ23456789", k=6))
            if code_str not in codes:
                break
        codes[code_str] = {
            "code": code_str,
            "amount": INTERACTION_CODE_REWARD,
            "wager_req": 0,
            "max_uses": 1,
            "used_by": [],
            "created_by": "SYSTEM_INTERACTION_100",
            "created_at": datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S"),
        }
        save_data(data)
        if str(uid).isdigit():
            send_message(
                int(uid),
                f"🎉 <b>CHÚC MỪNG ĐẠT MỐC {INTERACTION_CODE_TARGET} TIN NHẮN TƯƠNG TÁC!</b>\n\n"
                f"• Mã giftcode riêng của bạn: <code>{code_str}</code>\n"
                f"• Giá trị: <b>{_fmt_vnd(INTERACTION_CODE_REWARD)}</b>\n"
                f"• Cách nhập: <code>/giftcode {code_str}</code>",
            )

def send_withdraw_menu(chat_id, uid: str, user: dict, data: dict | None = None) -> None:
    ensure_user_fields(user)
    sync_tan_thu_status(user)
    bank = user.get("bank")
    if isinstance(bank, dict) and bank.get("stk"):
        b_name = bank.get("bank_name") or bank.get("bank_code") or ""
        bank_block = f"🏦 Ngân hàng: <b>{b_name}</b>\n💳 Số TK: <code>{bank.get('stk', '')}</code>\n👤 Chủ TK: <b>{bank.get('holder', '')}</b>"
    else:
        bank_block = "<i>Chưa cài đặt — dùng /caidatbank [stk] [tên ngân hàng] [tên chủ tk]</i>"

    target = int(user.get("withdraw_target", 0))
    wagered = int(user.get("withdraw_wagered", 0))
    miss_wager = max(0, target - wagered)
    status_line = "✅ <b>Bạn đã đủ điều kiện vòng cược để rút tiền.</b>" if (not is_tan_thu(user) and miss_wager == 0) else "❌ <b>Chưa đủ điều kiện vui lòng cược tiếp.</b>"

    text = (
        "🧾 <b>THÔNG TIN RÚT TIỀN</b>\n\n"
        f"{bank_block}\n"
        "Để đổi STK bấm <code>/caidatbank</code> hoặc vui lòng liên hệ Admin.\n\n"
        "💵 <b>Rút tiền ngân hàng:</b>\n"
        "• <code>/rutbank [số tiền]</code> - VD: <code>/rutbank 50000</code>\n\n"
        "💵 <b>Rút USDT:</b>\n"
        "Chọn ERC20 bên dưới, nhập địa chỉ ví nhận và số tiền VNĐ muốn rút.\n\n"
        "📋 <b>Điều kiện rút tiền:</b>\n"
        f"• Vòng cược tiền nạp còn thiếu: <b>{_fmt_dot(miss_wager)} đ</b>\n"
        f"• Hiện đã cược: <b>{_fmt_dot(wagered)} đ</b>\n\n"
        f"{status_line}\n\n"
        f"💎 Rút tối thiểu: <b>{_fmt_dot(MIN_WITHDRAW)} đ</b>\n"
        f"💎 Rút tối đa: <b>{_fmt_dot(MAX_WITHDRAW)} đ</b>\n\n"
        "⚠️ Phí rút USDT áp dụng theo cấu hình admin.\n"
        f"💎 Rút USDT tối thiểu: <b>${USDT_WITHDRAW_MIN_USD} USDT</b>"
    )
    markup = {
        "inline_keyboard": [
            [{"text": "₮ USDT ERC20", "callback_data": "wd_usdt:menu"}],
            [{"text": "🏦 Rút ngân hàng", "callback_data": "wd_bank:menu"}],
        ]
    }
    send_message_markup(chat_id, text, markup)

def ensure_tx(data: dict) -> dict:
    tx = data.setdefault("tx", {})
    tx.setdefault("session", 228081)
    tx.setdefault("bets", [])
    tx.setdefault("history", [])
    tx.setdefault("pot", 500_000)
    tx.setdefault("phase", "idle")
    tx.setdefault("round_start_ts", 0)
    tx.setdefault("cai_end_ts", 0)
    tx.setdefault("cai", None)
    tx.setdefault("lucky_number", None)
    tx.setdefault("lucky_reward", 0)
    tx.setdefault("lucky_claimed_by", [])
    tx.setdefault("rig_mode", None)
    tx.setdefault("announced_marks", [])
    return tx

def ensure_bcr(data: dict) -> dict:
    bcr = data.setdefault("bcr", {})
    bcr.setdefault("session", 110857)
    bcr.setdefault("bets", [])
    bcr.setdefault("history", [])
    bcr.setdefault("pot", 2_339_925)
    bcr.setdefault("phase", "idle")
    bcr.setdefault("round_start_ts", 0)
    bcr.setdefault("announced_marks", [])
    return bcr

def _pick_rigged_dice(rig_mode: dict | None) -> list[int] | None:
    if not isinstance(rig_mode, dict):
        return None
    rtype = rig_mode.get("type")
    if rtype == "dice":
        vals = rig_mode.get("dice")
        if isinstance(vals, list) and len(vals) == 3 and all(int(x) in range(1, 7) for x in vals):
            return [int(x) for x in vals]
    elif rtype == "side":
        side = str(rig_mode.get("side", "")).upper()
        candidates = []
        for a in range(1, 7):
            for b in range(1, 7):
                for c in range(1, 7):
                    s = a + b + c
                    if side == "T" and s >= 11:
                        candidates.append([a, b, c])
                    elif side == "X" and s <= 10:
                        candidates.append([a, b, c])
                    elif side == "C" and (s % 2 == 0):
                        candidates.append([a, b, c])
                    elif side == "L" and (s % 2 == 1):
                        candidates.append([a, b, c])
        if candidates:
            return random.choice(candidates)
    return None

def _roll_dice_with_motion(chat_id, session_id: int, rig_mode: dict | None, bets: list[dict] | None = None) -> list[int]:
    """Tung xúc xắc thật. Nếu đang bật /eptai hoặc /epxiu, tung chậm và xoá ngay viên sai để không ai thấy lộ."""
    target = _pick_rigged_dice(rig_mode)
    if not target:
        d1 = send_dice_value(chat_id, "🎲")
        time.sleep(0.35)
        d2 = send_dice_value(chat_id, "🎲")
        time.sleep(0.35)
        d3 = send_dice_value(chat_id, "🎲")
        return [d1, d2, d3]

    rolled = []
    for want in target:
        got = None
        for _ in range(40):
            v, mid = send_dice_full(chat_id, "🎲")
            if v == want:
                got = v
                time.sleep(0.45)
                break
            delete_message(chat_id, mid)
            time.sleep(0.25)
        rolled.append(got if got is not None else want)
    return rolled

def handle_admin_commands(data: dict, chat_id, user_obj: dict, cmd: str, args: list[str]) -> bool:
    admin_cmds = (
        "/eptai", "/epxiu", "/tatep",
        "/checkid",
        "/listicon", "/suaicon", "/reseticon",
        "/listmsg", "/suamsg", "/resetmsg",
        "/duyet", "/tuchoi", "/duyetrut", "/tuchoirut",
        "/taocode", "/cong", "/tru", "/setbalance",
        "/chinhxx", "/bomhu", "/tb", "/thongbao",
    )
    if cmd not in admin_cmds:
        return False
    if not is_admin(user_obj):
        return True

    # ÉP TÀI / ÉP XỈU / TẮT ÉP
    if cmd in ("/eptai", "/epxiu", "/tatep"):
        tx = ensure_tx(data)
        if cmd == "/tatep":
            tx["rig_mode"] = None
            save_data(data)
            send_message(chat_id, "✅ Đã tắt ép xúc xắc.")
            return True
        if args:
            joined = "".join(args).strip()
            if len(joined) == 3 and all(ch in "123456" for ch in joined):
                dice_vals = [int(ch) for ch in joined]
                tx["rig_mode"] = {"type": "dice", "dice": dice_vals}
                save_data(data)
                send_message(chat_id, f"✅ Đã bật ép <b>{cmd[3:].upper()}</b> đúng bộ <b>{dice_vals}</b>.")
                return True
        side = "T" if cmd == "/eptai" else "X"
        tx["rig_mode"] = {"type": "side", "side": side}
        save_data(data)
        send_message(chat_id, f"✅ Đã bật ép <b>{'TÀI' if side == 'T' else 'XỈU'}</b> (tung chậm, ẩn viên sai).")
        return True

    # CHECK ID FULL THÔNG TIN
    if cmd == "/checkid":
        if not args:
            send_message(chat_id, "❌ Cú pháp: <code>/checkid [user_id]</code>")
            return True
        target_id = args[0].strip()
        target_user = data.setdefault("users", {}).get(target_id)
        if not isinstance(target_user, dict):
            send_message(chat_id, f"❌ Không tìm thấy người chơi ID <code>{target_id}</code>.")
            return True
        ensure_user_fields(target_user)
        bank = target_user.get("bank")
        bank_str = f"{bank.get('bank_name')} | {bank.get('stk')} | {bank.get('holder')}" if isinstance(bank, dict) and bank.get("stk") else "Chưa cài đặt"
        tt_str = "Tân Thủ" if is_tan_thu(target_user) else "Đã Mở Khoá Tân Thủ"
        send_message(
            chat_id,
            f"🔎 <b>THÔNG TIN CHI TIẾT ID <code>{target_id}</code></b>\n\n"
            f"• Tên: <b>{target_user.get('name')}</b>\n"
            f"• Username: <b>{target_user.get('username')}</b>\n"
            f"• Trạng thái: <b>{tt_str}</b>\n"
            f"• Số dư khả dụng: <b>{_fmt_dot(target_user.get('balance', 0))} đ</b>\n"
            f"• Két sắt: <b>{_fmt_dot(target_user.get('safe_balance', 0))} đ</b>\n"
            f"• Cấp VIP: <b>{target_user.get('vip_level')}</b> ({_fmt_comma_dec(float(target_user.get('vip_points', 0.0)))} điểm)\n"
            f"• Ngân hàng: <b>{bank_str}</b>\n\n"
            f"📊 <b>THỐNG KÊ</b>\n"
            f"• Cược hôm nay: <b>{_fmt_dot(target_user.get('bet_today', 0))}</b>\n"
            f"• Cược tuần này: <b>{_fmt_dot(target_user.get('bet_week', 0))}</b>\n"
            f"• Tổng cược: <b>{_fmt_dot(target_user.get('total_bet', 0))}</b>\n"
            f"• Tổng nạp: <b>{_fmt_dot(target_user.get('total_deposit', 0))}</b>\n"
            f"• Tổng rút: <b>{_fmt_dot(target_user.get('total_withdraw', 0))}</b>\n"
            f"• Thua hôm nay / tuần: <b>{_fmt_dot(target_user.get('loss_today', 0))}</b> / <b>{_fmt_dot(target_user.get('loss_week', 0))}</b>\n"
            f"• Chuỗi thắng / thua: <b>{target_user.get('win_streak', 0)}</b> / <b>{target_user.get('lose_streak', 0)}</b>\n"
            f"• Vòng cược: <b>{_fmt_dot(target_user.get('withdraw_wagered', 0))}</b> / <b>{_fmt_dot(target_user.get('withdraw_target', 0))}</b>\n"
            f"• Tin nhắn hôm nay: <b>{target_user.get('chat_msg_today', 0)}</b>\n"
            f"• Số đệ tử (Ref): <b>{len(target_user.get('referrals', []))}</b> | HH chờ nhận: <b>{_fmt_dot(target_user.get('ref_claimable', 0))}</b>",
        )
        return True

    # TỰ SỬA ICON CHO ADMIN (giữ nguyên icon cũ)
    if cmd == "/listicon":
        icons = data.setdefault("custom_icons", dict(DEFAULT_ICONS))
        lines = [f"• <code>{k}</code>: {v}" for k, v in icons.items()]
        send_message(chat_id, "🎨 <b>DANH SÁCH ICON HIỆN TẠI</b>\n" + "\n".join(lines) + "\n\nSửa: <code>/suaicon [key] [icon_mới]</code>\nReset: <code>/reseticon [key|all]</code>")
        return True

    if cmd == "/suaicon":
        if len(args) < 2:
            send_message(chat_id, "❌ Cú pháp: <code>/suaicon [key] [icon_mới]</code>\nXem danh sách key: <code>/listicon</code>")
            return True
        key = args[0].strip().lower()
        new_val = " ".join(args[1:]).strip()
        icons = data.setdefault("custom_icons", dict(DEFAULT_ICONS))
        old_val = icons.get(key, DEFAULT_ICONS.get(key, ""))
        icons[key] = new_val
        save_data(data)
        send_message(chat_id, f"✅ Đã sửa icon <code>{key}</code>: {old_val} → {new_val}")
        return True

    if cmd == "/reseticon":
        if not args:
            send_message(chat_id, "❌ Cú pháp: <code>/reseticon [key|all]</code>")
            return True
        key = args[0].strip().lower()
        icons = data.setdefault("custom_icons", dict(DEFAULT_ICONS))
        if key == "all":
            data["custom_icons"] = dict(DEFAULT_ICONS)
        elif key in DEFAULT_ICONS:
            icons[key] = DEFAULT_ICONS[key]
        save_data(data)
        send_message(chat_id, f"✅ Đã khôi phục icon <code>{key}</code> về mặc định.")
        return True

    # TỰ ĐỔI TIN NHẮN TÀI XỈU & BCR (giữ nguyên mặc định)
    if cmd == "/listmsg":
        cmsgs = data.setdefault("custom_msgs", {})
        lines = [f"• <code>{k}</code>: {'Đã tuỳ chỉnh' if cmsgs.get(k) else 'Mặc định'}" for k in DEFAULT_CUSTOM_MSGS.keys()]
        send_message(chat_id, "📝 <b>DANH SÁCH MẪU TIN NHẮN TX &amp; BCR</b>\n" + "\n".join(lines) + "\n\nSửa: <code>/suamsg [key] [nội dung]</code>\nReset: <code>/resetmsg [key|all]</code>")
        return True

    if cmd == "/suamsg":
        if len(args) < 2:
            send_message(chat_id, "❌ Cú pháp: <code>/suamsg [key] [nội dung mới]</code>\nXem danh sách key: <code>/listmsg</code>")
            return True
        key = args[0].strip().lower()
        new_text = " ".join(args[1:]).strip()
        if key not in DEFAULT_CUSTOM_MSGS:
            send_message(chat_id, f"❌ Key <code>{key}</code> không hợp lệ. Gõ <code>/listmsg</code> để xem.")
            return True
        data.setdefault("custom_msgs", {})[key] = new_text
        save_data(data)
        send_message(chat_id, f"✅ Đã cập nhật mẫu tin nhắn <code>{key}</code>.")
        return True

    if cmd == "/resetmsg":
        if not args:
            send_message(chat_id, "❌ Cú pháp: <code>/resetmsg [key|all]</code>")
            return True
        key = args[0].strip().lower()
        cmsgs = data.setdefault("custom_msgs", {})
        if key == "all":
            data["custom_msgs"] = {}
        elif key in cmsgs:
            del cmsgs[key]
        save_data(data)
        send_message(chat_id, f"✅ Đã khôi phục tin nhắn <code>{key}</code> về mặc định.")
        return True

    return False

def handle_callback(cq: dict, data: dict) -> None:
    cb_id = cq.get("id")
    cb_data = cq.get("data", "")
    msg = cq.get("message", {})
    chat_id = msg.get("chat", {}).get("id")
    from_user = cq.get("from", {})
    answer_callback(cb_id, "")
    if not chat_id:
        return

    uid, user = ensure_user(data, from_user)

    if cb_data == "wd_usdt:menu":
        user["wd_usdt_state"] = {"step": "address", "expire_ts": int(time.time()) + 900}
        save_data(data)
        send_message(chat_id, "Nhập địa chỉ ví nhận USDT mạng <b>ERC20</b> trong vòng 15 phút. Gửi <code>/huy</code> để hủy.")
        return

    if cb_data == "wd_bank:menu":
        send_message(chat_id, "🏦 Gõ lệnh <code>/rutbank [số tiền]</code> hoặc <code>/rut [số tiền]</code> để rút về ngân hàng đã cài đặt.")
        return

def handle_message(msg: dict, data: dict) -> None:
    chat = msg.get("chat", {})
    chat_id = chat.get("id")
    chat_type = chat.get("type", "private")
    user_obj = msg.get("from", {})
    if not chat_id or not user_obj:
        return

    uid, user = ensure_user(data, user_obj)
    text = (msg.get("text") or "").strip()
    if not text:
        return

    # Hủy trạng thái rút USDT ERC20
    if text.lower() == "/huy" and user.get("wd_usdt_state"):
        user["wd_usdt_state"] = None
        save_data(data)
        send_message(chat_id, "✅ Đã hủy thao tác rút USDT ERC20.")
        return

    # Xử lý nhập địa chỉ ví USDT ERC20 & số tiền
    usdt_state = user.get("wd_usdt_state")
    if chat_type == "private" and isinstance(usdt_state, dict) and not text.startswith("/"):
        if int(time.time()) > int(usdt_state.get("expire_ts", 0)):
            user["wd_usdt_state"] = None
            save_data(data)
            send_message(chat_id, "⌛ Đã hết 15 phút, vui lòng chọn lại <b>USDT ERC20</b>.")
            return
        if usdt_state.get("step") == "address":
            addr = text.strip()
            if not (addr.startswith("0x") and len(addr) == 42):
                send_message(chat_id, "❌ Địa chỉ ví ERC20 không hợp lệ (phải bắt đầu bằng <code>0x</code> và đủ 42 ký tự). Gửi lại hoặc gõ <code>/huy</code>.")
                return
            user["wd_usdt_state"] = {"step": "amount", "address": addr, "expire_ts": int(time.time()) + 900}
            save_data(data)
            send_message(chat_id, f"✅ Đã ghi nhận ví: <code>{addr}</code>\nNhập số tiền VNĐ muốn rút (tối thiểu {_fmt_dot(MIN_WITHDRAW)} đ):")
            return
        if usdt_state.get("step") == "amount":
            raw = text.replace(".", "").replace(",", "").strip()
            if not raw.isdigit():
                send_message(chat_id, "❌ Số tiền không hợp lệ. Vui lòng nhập số VNĐ.")
                return
            amt = int(raw)
            bal = int(user.get("balance", 0))
            if amt < MIN_WITHDRAW or amt > bal:
                send_message(chat_id, f"❌ Số tiền không hợp lệ hoặc vượt số dư (<b>{_fmt_dot(bal)} đ</b>).")
                return
            usd_val = round(amt / USDT_RATE, 2)
            if usd_val < USDT_WITHDRAW_MIN_USD:
                send_message(chat_id, f"❌ Quy đổi hiện tại là <b>${usd_val} USDT</b>, tối thiểu <b>${USDT_WITHDRAW_MIN_USD} USDT</b>.")
                return
            addr = usdt_state.get("address", "")
            user["balance"] = bal - amt
            user["wd_usdt_state"] = None
            code = "WDU" + datetime.now(VN_TZ).strftime("%y%m%d%H%M%S")
            data.setdefault("withdraws", {})[code] = {
                "code": code, "uid": uid, "name": user.get("name", "Người chơi"),
                "amount": amt, "fee": int(amt * USDT_WITHDRAW_FEE_RATE),
                "receive": amt - int(amt * USDT_WITHDRAW_FEE_RATE),
                "bank": {"bank_name": "USDT ERC20", "stk": addr, "holder": f"{usd_val} USDT"},
                "status": "pending", "created_at": datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S"),
            }
            save_data(data)
            send_message(chat_id, f"✅ Đã gửi yêu cầu rút <b>{_fmt_dot(amt)} đ</b> (~<b>${usd_val} USDT</b>) về ví ERC20:\n<code>{addr}</code>\nMã đơn: <code>{code}</code>")
            if ADMIN_ID:
                send_message(int(ADMIN_ID), f"📤 <b>YÊU CẦU RÚT USDT ERC20</b>\n• Mã: <code>{code}</code>\n• ID: <code>{uid}</code>\n• Số tiền: <b>{_fmt_dot(amt)} đ</b> (~${usd_val})\n• Ví: <code>{addr}</code>")
            return

    record_group_interaction(data, chat_type, uid, user, text, user_obj)
    lower = text.lower()
    if lower in ("rút tiền", "💸 rút tiền"):
        send_withdraw_menu(chat_id, uid, user, data)
        return

    if text.startswith("/"):
        parts = text.split()
        cmd = parts[0].lower().split("@")[0]
        args = parts[1:]
        if handle_admin_commands(data, chat_id, user_obj, cmd, args):
            return
        if cmd in ("/rut", "/rutbank"):
            if not args:
                send_withdraw_menu(chat_id, uid, user, data)
                return

class _HealthHandler(BaseHTTPRequestHandler):
    def _send_json(self, code: int, payload: dict):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/state":
            qs = urllib.parse.parse_qs(parsed.query)
            uid = (qs.get("uid") or ["0"])[0]
            with DATA_LOCK:
                data = load_data()
                tx = ensure_tx(data)
                user = data.get("users", {}).get(uid, {})
                now_ts = int(time.time())
                phase = tx.get("phase", "betting")
                if phase == "betting":
                    start_ts = int(tx.get("round_start_ts", 0))
                    rem = max(0, ROUND_DURATION_SEC - (now_ts - start_ts)) if start_ts else ROUND_DURATION_SEC
                elif phase == "cai_window":
                    cai_end = int(tx.get("cai_end_ts", 0))
                    rem = max(0, cai_end - now_ts) if cai_end else 0
                else:
                    rem = 0
                bets = tx.get("bets", [])
                total_tai = sum(int(b.get("amount", 0)) for b in bets if b.get("type") == "T")
                total_xiu = sum(int(b.get("amount", 0)) for b in bets if b.get("type") == "X")
                last_hist = (tx.get("history") or [{}])[-1]
                payload = {
                    "session_id": tx.get("session", 228081),
                    "remaining": rem,
                    "phase": phase,
                    "total_tai": total_tai,
                    "total_xiu": total_xiu,
                    "last_dice": last_hist.get("dice", [1, 2, 3]),
                    "cau_history": [("T" if h.get("total", 0) >= 11 else "X") for h in (tx.get("history") or [])[-12:]],
                    "last_result": user.get("last_tx_result") if isinstance(user, dict) else None,
                    "balance": int(user.get("balance", 0)) if isinstance(user, dict) else 0,
                }
            self._send_json(200, payload)
            return
        self.send_response(200)
        self.send_header("Content-type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"OK")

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
            amount = int(body.get("amount", 0) or 0)
            if side not in ("TAI", "XIU"):
                self._send_json(400, {"ok": False, "message": "Cửa cược không hợp lệ!"})
                return
            if amount < 1_000 or amount > 30_000_000:
                self._send_json(400, {"ok": False, "message": "Cược từ 1.000 đ (1K) đến 30.000.000 đ (30M)!"})
                return
            # Dùng chung DATA_LOCK & _SHARED_DATA để KHÔNG bị vòng lặp bot ghi đè làm hoàn tiền
            with DATA_LOCK:
                data = load_data()
                tx = ensure_tx(data)
                if tx.get("phase") != "betting":
                    self._send_json(400, {"ok": False, "message": "Phiên đã khóa, chờ phiên mới!"})
                    return
                u_key, user = ensure_user(data, {"id": int(uid) if uid.isdigit() else 0, "first_name": body.get("name", "Khách")})
                if int(user.get("balance", 0)) < amount:
                    self._send_json(400, {"ok": False, "message": "Số dư không đủ!"})
                    return
                user["balance"] = int(user.get("balance", 0)) - amount
                record_wager(user, amount)
                btype = "T" if side == "TAI" else "X"
                bet_code = "".join(random.choices("ABCDEFGHJKLMNPQRSTUVWXYZ0123456789", k=15))
                tx.setdefault("bets", []).append({
                    "code": bet_code, "uid": u_key, "name": user.get("name", "Người chơi"),
                    "type": btype, "target": None, "hidden": True, "is_cl2": False,
                    "amount": amount, "label": btype, "vip_gain": 0.0,
                })
                save_data(data)
            self._send_json(200, {"ok": True, "message": f"Đã đặt {_fmt_dot(amount)} đ vào {side}!"})
            return
        self._send_json(404, {"ok": False, "error": "Not found"})

    def log_message(self, format, *args):
        return

def _poll_once(data: dict, poll_timeout: int = 25, http_timeout: int = 35) -> bool:
    changed = False
    try:
        last_uid = int(data.get("last_update_id", 0))
    except Exception:
        last_uid = 0
    offset = last_uid + 1
    try:
        r = requests.get(
            f"{BASE_URL}/getUpdates",
            params={"offset": offset, "timeout": poll_timeout, "allowed_updates": json.dumps(["message", "callback_query"])},
            timeout=http_timeout,
        )
        if not r.ok:
            return False
        updates = r.json().get("result", [])
    except Exception:
        return False

    for upd in updates:
        upd_id = int(upd.get("update_id", 0))
        if upd_id >= offset:
            data["last_update_id"] = upd_id
            changed = True
        try:
            if "message" in upd:
                handle_message(upd["message"], data)
                changed = True
            elif "callback_query" in upd:
                handle_callback(upd["callback_query"], data)
                changed = True
        except Exception as e:
            print("UPD_ERR:", upd_id, repr(e))
    return changed

def _start_web_server() -> None:
    port = int(os.environ.get("PORT", "10000"))
    server = HTTPServer(("0.0.0.0", port), _HealthHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()

def run_forever() -> None:
    data = load_data()
    print(f"BOT_STARTED: users={len(data.get('users', {}))}")
    last_save_ts = time.time()
    while True:
        try:
            had_updates = _poll_once(data, poll_timeout=20, http_timeout=30)
            now = time.time()
            if had_updates or (now - last_save_ts) >= 5.0:
                save_data(data)
                last_save_ts = now
            if not had_updates:
                time.sleep(0.2)
        except KeyboardInterrupt:
            save_data(data)
            break
        except Exception as e:
            print("LOOP_ERR:", repr(e))
            time.sleep(1.0)

if __name__ == "__main__":
    _start_web_server()
    run_forever()
