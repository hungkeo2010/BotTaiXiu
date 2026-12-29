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

BOT_TOKEN = os.environ.get("BOT_TOKEN", "9258297953:AAHRxWuFKZTdqn3jOV8upO0jk_eeX-37nwU")
ADMIN_ID = "9218860164"
ADMIN_IDS = [
    "9218860164",
    "ID_ADMIN_THU_2",  # Thay bang ID Telegram cua admin thu 2
]


def get_admin_ids() -> list[str]:
    ids: list[str] = []
    raw_env = os.environ.get("ADMIN_IDS", "").strip()
    if raw_env:
        for part in re.split(r"[,\s;]+", raw_env):
            p = part.strip()
            if p and p != "DAN_ID_ADMIN_VAO_DAY" and p not in ids:
                ids.append(p)
    for aid in ADMIN_IDS:
        p = str(aid).strip()
        if p and p != "DAN_ID_ADMIN_VAO_DAY" and p not in ids:
            ids.append(p)
    if ADMIN_ID:
        p = str(ADMIN_ID).strip()
        if p and p != "DAN_ID_ADMIN_VAO_DAY" and p not in ids:
            ids.append(p)
    return ids


def notify_admins_text(text: str) -> None:
    for aid in get_admin_ids():
        if aid.isdigit():
            send_message(int(aid), text)


def notify_admins_markup(text: str, reply_markup: dict) -> None:
    for aid in get_admin_ids():
        if aid.isdigit():
            send_message_markup(int(aid), text, reply_markup)
GROUP_CHAT_ID = "-1006041498179"
BCR_GROUP_CHAT_ID = "-1005793021540"
HISTORY_CHANNEL_ID = "-1005874543919"

GROUP_LINK = "https://t.me/chatmu88"
BCR_GROUP_LINK = "https://t.me/mu88bcrchat"
HISTORY_CHANNEL_LINK = "https://t.me/mu88lichsu"
CODE_CHANNEL_LINK = "https://t.me/mu88kenhphatcode"
SUPPORT_LINK = "https://t.me/phatonline1"
REF_BOT_USERNAME = "mu88taixiu_bot"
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

BANK_BIN = "970423"
BANK_NAME = "TpBank"
BANK_ACCOUNT = "10004040780"
BANK_HOLDER = "PHUONG GIA HUY"

DEPOSIT_COOLDOWN_SEC = 180

NEWBIE_FREE_AMOUNT = 3_000
DEPOSIT_BONUS_RATE = 0.04

# USDT (TRC20) & Thẻ Cào config
USDT_RATE = 25_921
USDT_NETWORK = "TRC20"
USDT_ADDRESS = "TDvi5mJnspoe5U4UUqxJXsBjqgUZMHnry4"
USDT_QR_IMAGE_URL = "https://api.qrserver.com/v1/create-qr-code/?size=400x400&data=TDvi5mJnspoe5U4UUqxJXsBjqgUZMHnry4"

USDT_ERC20_NETWORK = "ERC20"
USDT_ERC20_ADDRESS = os.environ.get("USDT_ERC20_ADDRESS", USDT_ADDRESS)
USDT_ERC20_MIN_WITHDRAW = 100_000


CARD_TYPES = {
    "VIETTEL": {
        "label": "Viettel",
        "emoji": "❤️",
        "serial_len": "14 số",
        "pin_len": "15 số",
        "cmd": "/viettel",
    },
    "VINAPHONE": {
        "label": "Vinaphone",
        "emoji": "💙",
        "serial_len": "14 số",
        "pin_len": "14 số",
        "cmd": "/vinaphone",
    },
    "MOBIFONE": {
        "label": "Mobifone",
        "emoji": "💛",
        "serial_len": "15 số",
        "pin_len": "12 số",
        "cmd": "/mobifone",
    },
    "GARENA": {
        "label": "Garena",
        "emoji": "🎮",
        "serial_len": "9–10 số",
        "pin_len": "16 số",
        "cmd": "/garena",
    },
    "ZING": {
        "label": "Zing",
        "emoji": "🤝",
        "serial_len": "12 ký tự",
        "pin_len": "9 ký tự",
        "cmd": "/zing",
    },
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

# Baccarat Room config
BCR_MIN_BET = 1_000
BCR_MAX_PER_USER = 5_000_000
BCR_MAX_PER_SIDE = 50_000_000
BCR_ROUND_DURATION_SEC = 50

REF_MIN_CLAIM = 20_000
REF_COMMISSION_RATE = 0.02

# Tích lũy nạp 9 mốc trong ngày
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

# VIP config (10 cấp VIP 0 - VIP 9)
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

TOP_DAILY_REWARDS = [
    100_000, 50_000, 30_000, 25_000,
    10_000, 10_000, 10_000, 10_000, 10_000, 10_000,
]

EVENT_INTERACTION_REWARDS = [
    50_000, 30_000, 20_000, 10_000,
    5_000, 5_000, 5_000, 5_000, 5_000, 5_000,
]

DEPOSIT_PRESETS = [
    [20_000, 30_000, 50_000],
    [100_000, 200_000, 500_000],
    [1_000_000, 2_000_000, 5_000_000],
    [10_000_000, 20_000_000, 50_000_000],
]

D3_MULTIPLIERS = {
    9: 7, 10: 7, 11: 7, 12: 7,
    8: 9, 13: 9,
    7: 12, 14: 12,
    6: 15, 15: 15,
    5: 18, 16: 18,
    4: 25, 17: 25,
    3: 30, 18: 30,
}

XIEN_ALIASES = {
    "TC": "TC", "CT": "TC",
    "TL": "TL", "LT": "TL",
    "XC": "XC", "CX": "XC",
    "XL": "XL", "LX": "XL",
}

BASIC_ALIASES = {
    "T": ("T", False, False), "X": ("X", False, False),
    "C": ("C", False, False), "L": ("L", False, False),
    "TT": ("T", True, False), "XX": ("X", True, False),
    "CC": ("C", True, False), "LL": ("L", True, False),
    "T2": ("T", False, True), "X2": ("X", False, True),
    "C2": ("C", False, True), "L2": ("L", False, True),
    "TT2": ("T", True, True), "XX2": ("X", True, True),
    "CC2": ("C", True, True), "LL2": ("L", True, True),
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


def _fmt_dot(val: int) -> str:
    return f"{int(val):,}".replace(",", ".")


def _fmt_vnd(val: int) -> str:
    return _fmt_dot(val) + "đ"


def _fmt_top_k(val: int) -> str:
    return _fmt_dot(val) + " k"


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
    """Return (vip_idx, vip_label, cur_req, next_req, rate_per_point)."""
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


def format_channel_result(session_id: int, dice: list[int]) -> str:
    d1, d2, d3 = int(dice[0]), int(dice[1]), int(dice[2])
    total = d1 + d2 + d3
    tx_res = "TÀI" if total >= 11 else "XỈU"
    cl_res = "CHẴN" if total % 2 == 0 else "LẺ"
    tx_dot = "🔵" if tx_res == "TÀI" else "🔴"
    cl_dot = "⚫" if cl_res == "CHẴN" else "⚪"
    return (
        f"🎲 Kết quả phiên {session_id} 🎲\n"
        f"{d1} {d2} {d3} 👉 {tx_res} {cl_res} {tx_dot}{cl_dot}"
    )


def publish_history_only(session_id: int, dice: list[int]) -> None:
    """Chỉ đăng duy nhất format kết quả phiên 2 dòng vào kênh/nhóm lịch sử (@mu88lichsu)."""
    if not _has_valid_history_channel():
        return
    if not BOT_TOKEN or BOT_TOKEN == "DAN_TOKEN_BOT_MOI_CUA_BAN_VAO_DAY":
        return
    text = format_channel_result(session_id, dice)
    try:
        requests.post(
            f"{BASE_URL}/sendMessage",
            json={
                "chat_id": HISTORY_CHANNEL_ID,
                "text": text,
                "disable_web_page_preview": True,
            },
            timeout=15,
        )
    except Exception:
        pass


TX_SAN_HU_TEXT = (
    "💥 <b>GAME TÀI XỈU SĂN HŨ</b> 💥\n"
    f"🏛️ Nhóm chơi game: {GROUP_LINK}\n\n"
    "- T: Tổng 3 viên XX từ 11 - 18 Tài.\n"
    "- X: Tổng 3 viên XX từ 3 - 10 Xỉu.\n"
    "- C: Tổng 3 viên XX là Chẵn.\n"
    "- L: Tổng 3 viên XX là Lẻ.\n\n"
    "📌 <b>Tỷ lệ trả thưởng:</b>\n"
    "- T/X/C/L: x1.9\n"
    "- TC/TL/XC/XL: x3\n"
    "- D1 [mặt]: x5\n"
    "- D2 [2 mặt]: x10\n"
    "- D3 [tổng]: 9/10/11/12 x7; 8/13 x9; 7/14 x12; 6/15 x15; 5/16 x18; 4/17 x25; 3/18 x30\n\n"
    f"👉 Tối thiểu {_fmt_dot(TX_MIN_BET)} và tối đa mỗi bên 3.000.000\n\n"
    "📌 <b>Cách chơi:</b>\n"
    "• T 20000 / X 20000 / C 20000 / L 20000\n"
    "• Cược max số dư/giới hạn: T max / XX MAX\n"
    "• Cược ẩn danh (bot/nhóm): TT/XX/CC/LL [tiền]\n"
    "• Xiên: TC/CT 20000, XL/LX 20000\n"
    "• D1: D1 4 20000\n"
    "• D2: D2 46 20000\n"
    "• D3: D3 13 20000 / D3 13 max / D3 13 all"
)


def _default_data() -> dict:
    return {
        "users": {}, "deposits": {}, "withdraws": {}, "giftcodes": {},
        "deposit_maintenance": False,
        "deposit_bank": {
            "bin": BANK_BIN,
            "bank_name": BANK_NAME,
            "account": BANK_ACCOUNT,
            "holder": BANK_HOLDER,
        },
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


# === BỔ SUNG TỪ bot (5) (12).py ===
# Mốc tương tác nhận code riêng qua ngày
INTERACTION_CODE_TARGET = 100
INTERACTION_CODE_REWARD = 20_000

# Shared lock & in-memory data to fix race condition between HTTP /api/bet and bot scheduler
DATA_LOCK = threading.RLock()
_SHARED_DATA: dict | None = None
_LAST_DATA_REF: dict | None = None

# Default icons (admin can override via /suaicon, keeping old icons untouched)
DEFAULT_ICONS = {
    "game": "🎲", "account": "👤", "deposit": "💳", "withdraw": "💸",
    "ref": "🤝", "top": "🔥", "event": "🏆", "help": "📖",
    "money": "💰", "vip": "👑", "safe": "🔐", "ok": "✅", "err": "❌",
    "tai": "🔵", "xiu": "🔴", "chan": "⚪", "le": "⚫",
    "bcr_cai": "🔴", "bcr_con": "🔵", "bcr_hoa": "🟡",
    "pot": "🎰", "gift": "🎁", "clock": "⏱", "lock": "🔒",
    "tx_tranh_ba": "🎉", "tx_san_hu": "🔥", "bcr_room": "🎴",
    "xuc_xac": "🎲", "bau_cua": "🦀", "chan_le_tele": "🪙",
    "slot_tele": "🎰", "bong_da": "⚽", "bong_ro": "🏀",
    "solo_xx": "🎟", "kbb": "✊", "lo_de": "🏮",
    "slot_jili": "🕹", "live_casino": "🃏", "slot_pg": "🎮",
    "support": "🎧", "bolt": "⚡️", "target": "🎯", "cal": "📅",
    "chart_up": "📈", "chart_down": "📉", "receipt": "🧾", "refresh": "🔄",
    "thumb": "👍", "rich": "🤑", "star": "⭐️", "clover": "🍀",
    "diamond": "💎", "bank_b": "🏛", "wind": "💨", "scroll": "📜",
    "tool": "🛠", "announce": "📢", "mail": "📩", "inbox": "📥",
    "outbox": "📤", "warn": "⚠️", "circle_no": "⭕", "check": "✔️",
    "rocket": "🚀", "pin": "📌", "bulb": "💡", "boom": "💥",
    "seed": "🌱", "unlock": "🔓", "bag": "🛍", "card_ic": "🎫",
    "dollar": "💵", "bank": "🏦", "edit": "✏️", "alarm": "⏰",
    "repeat": "🔁", "flag": "🏁", "hourglass": "⏳", "calendar_m": "📆",
    "dragon": "🐉", "clip": "📎", "money_s": "💲", "stop": "🛑",
    "bar": "📊", "snow": "❄️", "sparkle": "✨", "trash": "🗑",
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

def get_icon(data: dict | None, key: str, default: str = "") -> str:
    if isinstance(data, dict):
        icons = data.get("custom_icons")
        if isinstance(icons, dict) and icons.get(key):
            return str(icons[key])
    return DEFAULT_ICONS.get(key, default)

def _extract_first_custom_emoji(msg: dict | None) -> tuple[str, str]:
    if not isinstance(msg, dict):
        return "", ""
    text = msg.get("text") or msg.get("caption") or ""
    for ent in msg.get("entities") or msg.get("caption_entities") or []:
        if ent.get("type") == "custom_emoji" and ent.get("custom_emoji_id"):
            eid = str(ent["custom_emoji_id"]).strip()
            off = int(ent.get("offset", 0))
            ln = int(ent.get("length", 0))
            fb = text[off:off + ln] if text and ln > 0 else "💰"
            return eid, fb
    return "", ""

def get_emoji_html(data: dict | None, key: str, default: str = "") -> str:
    fallback = get_icon(data, key, default or DEFAULT_ICONS.get(key, ""))
    eid = ""
    if isinstance(data, dict):
        em = data.get("custom_emojis")
        if isinstance(em, dict):
            eid = str(em.get(key) or "").strip()
    return f'<tg-emoji emoji-id="{eid}">{fallback}</tg-emoji>' if eid else fallback

def _extract_custom_emojis_list(msg: dict | None) -> list[tuple[str, str]]:
    if not isinstance(msg, dict):
        return []
    text = msg.get("text") or msg.get("caption") or ""
    out: list[tuple[str, str]] = []
    for ent in msg.get("entities") or msg.get("caption_entities") or []:
        if ent.get("type") == "custom_emoji" and ent.get("custom_emoji_id"):
            eid = str(ent["custom_emoji_id"]).strip()
            off = int(ent.get("offset", 0))
            ln = int(ent.get("length", 0))
            fb = text[off:off + ln] if text and ln > 0 else "💰"
            out.append((eid, fb))
    return out

def _get_custom_emoji_id(data: dict | None, key: str) -> str:
    if isinstance(data, dict):
        em = data.get("custom_emojis")
        if isinstance(em, dict):
            return str(em.get(key) or "").strip()
    return ""

def apply_custom_emojis_html(text: str, data: dict | None) -> str:
    if not text or not isinstance(data, dict):
        return text
    em = data.get("custom_emojis")
    if not isinstance(em, dict) or not em:
        return text
    icons = data.get("custom_icons") if isinstance(data.get("custom_icons"), dict) else {}
    # Build unicode -> (key, eid) pairs from DEFAULT_ICONS & custom_icons
    pairs: list[tuple[str, str]] = []
    for k, eid in em.items():
        eid_s = str(eid or "").strip()
        if not eid_s:
            continue
        candidates = []
        if k in icons and icons[k]:
            candidates.append(str(icons[k]))
        if k in DEFAULT_ICONS and DEFAULT_ICONS[k]:
            candidates.append(str(DEFAULT_ICONS[k]))
        for ch in candidates:
            if ch and all(ord(c) >= 0x2600 or c in ("#", "*") for c in ch):
                pairs.append((ch, eid_s))
    if not pairs:
        return text
    # Sort longest first to avoid partial replacement
    pairs.sort(key=lambda x: len(x[0]), reverse=True)
    # Protect existing <tg-emoji ...>...</tg-emoji> blocks
    protected: list[str] = []
    def _protect(m):
        protected.append(m.group(0))
        return f"@@TGEMOJI{len(protected)-1}@@"
    work = re.sub(r"<tg-emoji\b[^>]*>.*?</tg-emoji>", _protect, text, flags=re.DOTALL)
    for ch, eid_s in pairs:
        if ch in work:
            work = work.replace(ch, f'<tg-emoji emoji-id="{eid_s}">{ch}</tg-emoji>')
    for i, orig in enumerate(protected):
        work = work.replace(f"@@TGEMOJI{i}@@", orig)
    return work


def apply_custom_emojis_markup(reply_markup: dict | None, data: dict | None) -> dict | None:
    if not isinstance(reply_markup, dict) or not isinstance(data, dict):
        return reply_markup
    em = data.get("custom_emojis")
    if not isinstance(em, dict) or not em:
        return reply_markup
    icons = data.get("custom_icons") if isinstance(data.get("custom_icons"), dict) else {}

    pairs: list[tuple[str, str]] = []
    for k, eid in em.items():
        eid_s = str(eid or "").strip()
        if not eid_s:
            continue
        for ch in (str(icons.get(k) or ""), str(DEFAULT_ICONS.get(k) or "")):
            if ch:
                pairs.append((ch, eid_s))
    pairs.sort(key=lambda x: len(x[0]), reverse=True)

    for field in ("inline_keyboard", "keyboard"):
        rows = reply_markup.get(field)
        if not isinstance(rows, list):
            continue
        for row in rows:
            if not isinstance(row, list):
                continue
            for btn in row:
                if not isinstance(btn, dict) or btn.get("icon_custom_emoji_id"):
                    continue
                txt = str(btn.get("text") or "")
                for ch, eid_s in pairs:
                    if txt.startswith(ch):
                        btn["icon_custom_emoji_id"] = eid_s
                        cleaned = txt[len(ch):].lstrip()
                        if cleaned:
                            btn["text"] = cleaned
                        break
    return reply_markup

def get_custom_msg(data: dict | None, key: str, default: str) -> str:
    if isinstance(data, dict):
        msgs = data.get("custom_msgs")
        if isinstance(msgs, dict) and msgs.get(key):
            return str(msgs[key])
    return default

def delete_message(chat_id, message_id: int | None) -> None:
    if not BOT_TOKEN or not message_id:
        return
    try:
        requests.post(f"{BASE_URL}/deleteMessage", json={"chat_id": chat_id, "message_id": int(message_id)}, timeout=10)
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
        d.setdefault("custom_emojis", {})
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
            global _LAST_DATA_REF
            _LAST_DATA_REF = data
            os.replace(tmp_path, DATA_FILE)
        except Exception:
            try:
                with open(DATA_FILE, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
            except Exception:
                pass



def is_deposit_maintenance(data: dict) -> bool:
    return bool(data.get("deposit_maintenance", False))


def notify_deposit_maintenance(chat_id) -> None:
    send_message_markup(
        chat_id,
        "🛠 <b>Hệ thống nạp tiền đang tạm bảo trì.</b>\n"
        "Vui lòng quay lại sau hoặc liên hệ hỗ trợ bên dưới.",
        {"inline_keyboard": [[{"text": "🎧 Hỗ trợ", "url": SUPPORT_LINK}]]},
    )


def send_message(chat_id, text: str, reply_to_message_id: int | None = None) -> dict | None:
    if not BOT_TOKEN or BOT_TOKEN == "DAN_TOKEN_BOT_MOI_CUA_BAN_VAO_DAY":
        return None
    _d = _LAST_DATA_REF if _LAST_DATA_REF is not None else _SHARED_DATA
    text = apply_custom_emojis_html(text, _d)
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    if reply_to_message_id:
        payload["reply_to_message_id"] = int(reply_to_message_id)
    try:
        r = requests.post(f"{BASE_URL}/sendMessage", json=payload, timeout=15)
        if r.ok:
            return r.json().get("result")
    except Exception:
        pass
    return None


def pin_chat_message(chat_id, message_id: int | None) -> None:
    if not BOT_TOKEN or BOT_TOKEN == "DAN_TOKEN_BOT_MOI_CUA_BAN_VAO_DAY" or not message_id:
        return
    try:
        requests.post(
            f"{BASE_URL}/pinChatMessage",
            json={
                "chat_id": chat_id,
                "message_id": int(message_id),
                "disable_notification": False,
            },
            timeout=15,
        )
    except Exception:
        pass


def send_message_markup(chat_id, text: str, reply_markup: dict) -> dict | None:
    if not BOT_TOKEN or BOT_TOKEN == "DAN_TOKEN_BOT_MOI_CUA_BAN_VAO_DAY":
        return None
    try:
        r = requests.post(
            f"{BASE_URL}/sendMessage",
            json={
                "chat_id": chat_id, "text": apply_custom_emojis_html(text, _LAST_DATA_REF if _LAST_DATA_REF is not None else _SHARED_DATA), "parse_mode": "HTML",
                "disable_web_page_preview": True, "reply_markup": apply_custom_emojis_markup(reply_markup, _LAST_DATA_REF if _LAST_DATA_REF is not None else _SHARED_DATA),
            },
            timeout=15,
        )
        if r.ok:
            return r.json().get("result")
    except Exception:
        pass
    return None


def answer_callback(callback_id: str | None, text: str = "") -> None:
    if not callback_id or not BOT_TOKEN or BOT_TOKEN == "DAN_TOKEN_BOT_MOI_CUA_BAN_VAO_DAY":
        return
    try:
        requests.post(
            f"{BASE_URL}/answerCallbackQuery",
            json={"callback_query_id": callback_id, "text": text, "show_alert": False},
            timeout=10,
        )
    except Exception:
        pass


def send_dice_value(chat_id, emoji: str = "🎲") -> int:
    v, _ = send_dice_full(chat_id, emoji)
    return v



def set_group_chat_locked(chat_id, locked: bool) -> None:
    if not BOT_TOKEN or BOT_TOKEN == "DAN_TOKEN_BOT_MOI_CUA_BAN_VAO_DAY":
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
    try:
        requests.post(
            f"{BASE_URL}/setChatPermissions",
            json={"chat_id": chat_id, "permissions": perms},
            timeout=10,
        )
    except Exception:
        pass


def is_admin(user_obj: dict | None) -> bool:
    if not user_obj:
        return False
    uid = str(user_obj.get("id", "")).strip()
    return bool(uid) and uid in get_admin_ids()


def is_tan_thu(user: dict) -> bool:
    ensure_user_fields(user)
    return int(user.get("total_deposit", 0)) < NEWBIE_EXIT_DEPOSIT


def sync_tan_thu_status(user: dict) -> bool:
    ensure_user_fields(user)
    was_tan_thu = bool(user.get("is_tan_thu", True))
    now_tan_thu = int(user.get("total_deposit", 0)) < NEWBIE_EXIT_DEPOSIT
    user["is_tan_thu"] = now_tan_thu
    if was_tan_thu and not now_tan_thu:
        user["tan_thu_unlocked"] = True
        return True
    return False


def ensure_user_fields(user: dict, user_obj: dict | None = None) -> dict:
    today_str = _today_dmy()
    today_iso = _today_iso()
    if user_obj:
        full_name = (
            f"{user_obj.get('first_name', '')} {user_obj.get('last_name', '')}".strip()
            or user_obj.get("username")
            or "Người chơi"
        )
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

    # Tự động chốt thưởng ngày khi qua ngày mới (sau 23:59)
    if user.get("reward_last_day") != today_iso:
        prev_bet_day = int(user.get("bet_today", 0))
        prev_loss_day = int(user.get("loss_today", 0))
        if prev_bet_day >= 100_000:
            user["pending_hc_day"] = int(user.get("pending_hc_day", 0)) + int(round(prev_bet_day * 0.004))
        if prev_loss_day >= 100_000:
            user["pending_ht_day"] = int(user.get("pending_ht_day", 0)) + int(round(prev_loss_day * 0.01))
        user["pending_reward_amount"] = (
            int(user.get("pending_hc_day", 0))
            + int(user.get("pending_ht_day", 0))
            + int(user.get("pending_hc_week", 0))
            + int(user.get("pending_ht_week", 0))
        )
        user["reward_last_day"] = today_iso

    # Tự động chốt thưởng tuần khi sang Thứ Hai tuần mới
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
            int(user.get("pending_hc_day", 0))
            + int(user.get("pending_ht_day", 0))
            + int(user.get("pending_hc_week", 0))
            + int(user.get("pending_ht_week", 0))
        )
        user["reward_last_week"] = cur_week_key

    if user.get("accum_date") != today_iso:
        user["accum_date"] = today_iso
        user["deposit_today"] = 0
        user["bet_today"] = 0
        user["loss_today"] = 0
        user["accum_codes"] = {}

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


def apply_deposit_wager_req(user: dict, deposit_amount: int) -> bool:
    ensure_user_fields(user)
    amt = int(deposit_amount)
    user["total_deposit"] = int(user.get("total_deposit", 0)) + amt
    user["deposit_today"] = int(user.get("deposit_today", 0)) + amt
    user["withdraw_target"] = int(user.get("withdraw_target", 0)) + (amt * WAGER_MULTIPLIER)
    return sync_tan_thu_status(user)


def record_ref_loss_commission(data: dict, player_user: dict, loss_amount: int) -> None:
    ref_uid = player_user.get("referrer_id")
    if not ref_uid:
        return
    ref_user = data.get("users", {}).get(str(ref_uid))
    if not isinstance(ref_user, dict):
        return
    ensure_user_fields(ref_user)
    comm = int(round(int(loss_amount) * REF_COMMISSION_RATE))
    if comm > 0:
        ref_user["ref_commission_today"] = int(ref_user.get("ref_commission_today", 0)) + comm
        ref_user["ref_commission_total"] = int(ref_user.get("ref_commission_total", 0)) + comm
        ref_user["ref_claimable"] = int(ref_user.get("ref_claimable", 0)) + comm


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



def format_deposit_success_msg(amount: int, bonus: int, wager_target: int, balance: int, code: str) -> str:
    return (
        f"✅ Nạp tiền thành công <b>{_fmt_dot(amount)}</b>\n\n"
        f"🎉 Khuyến mãi thêm 4%: +<b>{_fmt_dot(bonus)}</b>\n"
        f"🎯 Cần cược để rút: <b>{_fmt_dot(wager_target)}</b>\n\n"
        f"- Số dư hiện tại: <b>{_fmt_dot(balance)}</b>\n"
        f"🧾 Mã đối soát: <code>{code}</code>"
    )


def notify_group_deposit_success(uid: str, amount: int, bonus: int, wager_target: int = 0, balance: int = 0, code: str = "") -> None:
    if not _has_valid_group_chat():
        return
    send_message(
        GROUP_CHAT_ID,
        format_deposit_success_msg(amount, bonus, wager_target, balance, code),
    )


def notify_group_withdraw_success(uid: str, receive_amount: int) -> None:
    if not _has_valid_group_chat():
        return
    send_message(
        GROUP_CHAT_ID,
        "💸 <b>Rút thành công</b>\n\n"
        f"⚡️ Player：<code>{_mask_uid(uid)}</code>\n"
        f"🤑 Rút：<b>{_fmt_dot(receive_amount)}</b>\n\n"
        "Chúc mừng!",
    )


def notify_group_giftcode_success(uid: str, code_str: str, reward: int) -> None:
    if not _has_valid_group_chat():
        return
    send_message(
        GROUP_CHAT_ID,
        f"↪️ Người chơi <code>{_mask_uid(uid)}</code>\n"
        f"Nhận giftcode <code>{code_str}</code> thành công! Giá trị: <b>{_fmt_dot(reward)}</b>",
    )


def format_withdraw_submitted_msg(uid: str, bal_after: int, receive: int, amount: int, fee: int, bank: dict, code: str) -> str:
    b_name = bank.get("bank_name") or bank.get("bank_code") or ""
    stk_masked = _mask_stk(bank.get("stk", ""))
    return (
        "🔄 <b>Đã gửi yêu cầu rút tiền</b>\n\n"
        f"⚡️ ID：<code>{uid}</code>\n"
        f"👍 Ví Mu88：<b>{_fmt_dot(bal_after)}</b>\n\n"
        f"<b>{_fmt_dot(receive)}</b>\n"
        "Dự kiến nhận được\n\n"
        f"Số tiền rút：<b>{_fmt_dot(amount)}</b>\n"
        f"Phí：<b>{_fmt_dot(fee)}</b>\n"
        f"Tài khoản nhận：<b>{b_name} · {stk_masked}</b>\n\n"
        f"Mã đơn：<code>{code}</code>\n\n"
        "Đang được xử lý, sau khi gửi không thể huỷ."
    )


def format_withdraw_approved_msg(uid: str, cur_bal: int, receive: int, amount: int, fee: int, bank: dict, code: str) -> str:
    b_name = bank.get("bank_name") or bank.get("bank_code") or ""
    stk_masked = _mask_stk(bank.get("stk", ""))
    return (
        "✅ <b>Rút tiền thành công</b>\n\n"
        f"⚡️ ID：<code>{uid}</code>\n"
        f"👍 Ví Mu88：<b>{_fmt_dot(cur_bal)}</b>\n\n"
        f"<b>{_fmt_dot(receive)}</b>\n"
        "Đã chuyển vào tài khoản nhận\n\n"
        f"Số tiền rút：<b>{_fmt_dot(amount)}</b>\n"
        f"Phí：<b>{_fmt_dot(fee)}</b>\n"
        f"Tài khoản nhận：<b>{b_name} · {stk_masked}</b>\n\n"
        f"Mã đơn：<code>{code}</code>"
    )


def handle_nhan_tanthu(data: dict, chat_id, uid: str, user: dict) -> None:
    ensure_user_fields(user)
    if not user.get("tan_thu_unlocked", True):
        send_message(chat_id, "❌ Tài khoản của bạn hiện đang bị khóa quà tân thủ.")
        return
    if user.get("claimed_tanthu"):
        send_message(chat_id, f"❌ Bạn đã nhận quà tân thủ <b>{_fmt_dot(NEWBIE_FREE_AMOUNT)}</b> rồi.")
        return

    user["claimed_tanthu"] = True
    user["balance"] = int(user.get("balance", 0)) + NEWBIE_FREE_AMOUNT
    save_data(data)
    send_message(
        chat_id,
        f"🎁 <b>Chúc mừng người mới!</b>\n"
        f"• Nhận miễn phí: +<b>{_fmt_dot(NEWBIE_FREE_AMOUNT)}</b>\n"
        f"• Số dư hiện tại: <b>{_fmt_dot(user['balance'])}</b>",
    )


def send_muagift_guide(chat_id) -> None:
    send_message(
        chat_id,
        "🎉 Mua giftcode theo cú pháp:\n"
        "<code>/muagift [số lượng] [giá trị mỗi code]</code>\n\n"
        "VD: <code>/muagift 5 20000</code> hoặc <code>/muagift 3 5000</code>\n\n"
        "⚠️ Phí 5%. Mệnh giá mỗi code tối thiểu 1.000đ. Cần tổng nạp >50k.",
    )


def handle_mua_gift(data: dict, chat_id, uid: str, user: dict, args: list[str]) -> None:
    ensure_user_fields(user)
    if len(args) < 2:
        send_muagift_guide(chat_id)
        return
    if int(user.get("total_deposit", 0)) <= MUAGIFT_MIN_TOTAL_DEPOSIT:
        send_message(
            chat_id,
            f"❌ Cần tổng nạp trên <b>{_fmt_vnd(MUAGIFT_MIN_TOTAL_DEPOSIT)}</b> để mua giftcode.\n"
            f"• Tổng nạp hiện tại: <b>{_fmt_vnd(int(user.get('total_deposit', 0)))}</b>",
        )
        return
    if not args[0].strip().isdigit():
        send_muagift_guide(chat_id)
        return
    qty = int(args[0].strip())
    if qty < 1 or qty > 100:
        send_message(chat_id, "❌ Số lượng code mỗi lần phải từ <b>1</b> đến <b>100</b>.")
        return
    raw_unit = args[1].replace(".", "").replace(",", "").strip()
    if not raw_unit.isdigit() or int(raw_unit) < MUAGIFT_MIN_UNIT:
        send_message(chat_id, f"❌ Mệnh giá mỗi code tối thiểu <b>{_fmt_vnd(MUAGIFT_MIN_UNIT)}</b>.")
        return
    unit_val = int(raw_unit)
    subtotal = qty * unit_val
    fee = int(round(subtotal * MUAGIFT_FEE_RATE))
    total_cost = subtotal + fee
    bal = int(user.get("balance", 0))
    if bal < total_cost:
        send_message(
            chat_id,
            f"❌ Số dư không đủ!\n"
            f"• Tiền code ({qty} x {_fmt_dot(unit_val)}): <b>{_fmt_dot(subtotal)}</b>\n"
            f"• Phí 5%: <b>{_fmt_dot(fee)}</b>\n"
            f"• Tổng cần: <b>{_fmt_dot(total_cost)}</b> | Hiện có: <b>{_fmt_dot(bal)}</b>",
        )
        return

    user["balance"] = bal - total_cost
    codes = data.setdefault("giftcodes", {})
    created = []
    now_str = datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S")
    for _ in range(qty):
        while True:
            code_str = "MU88-" + "".join(random.choices("ABCDEFGHJKLMNPQRSTUVWXYZ23456789", k=8))
            if code_str not in codes:
                break
        codes[code_str] = {
            "code": code_str,
            "amount": unit_val,
            "wager_req": 0,
            "wager_mult": 0,
            "max_uses": 1,
            "used_by": [],
            "created_by": uid,
            "created_at": now_str,
        }
        created.append(f"<code>{code_str}</code>")
    save_data(data)
    send_message(
        chat_id,
        f"🎉 <b>Mua {qty} Giftcode thành công!</b>\n"
        f"• Mệnh giá mỗi code: <b>{_fmt_vnd(unit_val)}</b>\n"
        f"• Phí 5%: <b>{_fmt_dot(fee)}</b> | Tổng trừ: <b>{_fmt_dot(total_cost)}</b>\n"
        f"• Số dư còn lại: <b>{_fmt_dot(user['balance'])}</b>\n\n"
        + "\n".join(created),
    )


def handle_mua_code(data: dict, chat_id, uid: str, user: dict, args: list[str]) -> None:
    if len(args) >= 2:
        handle_mua_gift(data, chat_id, uid, user, args)
        return
    if not args:
        send_muagift_guide(chat_id)
        return
    handle_mua_gift(data, chat_id, uid, user, ["1", args[0]])


def _parse_wager_req_token(token: str, amount: int) -> tuple[int, str]:
    raw = token.strip().lower().replace(" ", "")
    if not raw or raw in ("0", "none", "off"):
        return 0, "Không có"
    if raw.endswith("x"):
        num_str = raw[:-1].replace(",", ".")
        try:
            mult = float(num_str)
            if mult > 0:
                req = int(round(amount * mult))
                label = f"x{int(mult) if mult.is_integer() else mult} ({_fmt_dot(req)})"
                return req, label
        except Exception:
            pass
    cleaned = raw.replace(".", "").replace(",", "")
    if cleaned.isdigit() and int(cleaned) > 0:
        req = int(cleaned)
        return req, _fmt_dot(req)
    return 0, "Không có"


def handle_nhap_code(data: dict, chat_id, uid: str, user: dict, args: list[str]) -> None:
    ensure_user_fields(user)
    if not args:
        send_message(
            chat_id,
            "🎁 <b>NHẬP GIFTCODE</b>\n"
            "• Cú pháp: <code>nhap code [mã]</code> hoặc <code>/giftcode [mã]</code>",
        )
        return
    code_str = args[0].strip().upper()
    codes = data.setdefault("giftcodes", {})
    gc = codes.get(code_str)
    if not isinstance(gc, dict):
        send_message(chat_id, "❌ Mã giftcode không tồn tại.")
        return

    today_iso = _today_iso()
    if gc.get("expire_date") and str(gc.get("expire_date")) < today_iso:
        send_message(chat_id, "❌ Mã giftcode này đã hết hạn sử dụng.")
        return

    used_by = gc.setdefault("used_by", [])
    max_uses = int(gc.get("max_uses", 1))
    if uid in used_by:
        send_message(chat_id, "❌ Bạn đã sử dụng mã giftcode này rồi.")
        return
    if len(used_by) >= max_uses:
        send_message(chat_id, "❌ Mã giftcode này đã hết lượt sử dụng.")
        return

    reward = int(gc.get("amount", 0))
    wager_req = int(gc.get("wager_req", 0))
    used_by.append(uid)
    user["balance"] = int(user.get("balance", 0)) + reward
    if wager_req > 0:
        user["withdraw_target"] = int(user.get("withdraw_target", 0)) + wager_req
    save_data(data)

    wager_line = f"\n• Vòng cược cộng thêm: <b>{_fmt_dot(wager_req)}</b>" if wager_req > 0 else ""
    send_message(
        chat_id,
        f"🎉 <b>Nhập Giftcode thành công!</b>\n"
        f"• Mã: <code>{code_str}</code>\n"
        f"• Nhận thưởng: +<b>{_fmt_vnd(reward)}</b>{wager_line}\n"
        f"• Số dư hiện tại: <b>{_fmt_dot(user['balance'])}</b>",
    )
    notify_group_giftcode_success(uid, code_str, reward)


def handle_tao_code(data: dict, chat_id, user_obj: dict, args: list[str]) -> None:
    if not is_admin(user_obj):
        return
    if len(args) < 2:
        send_message(
            chat_id,
            "❌ Cú pháp: <code>/taocode [mã] [tiền] [số_lượt=1] [vòng_cược=0]</code>\n"
            "Ví dụ: <code>/taocode VIP50 50000 10 3x</code> hoặc <code>/taocode VIP50 50000 10 150000</code>",
        )
        return
    code_str = args[0].strip().upper()
    raw_amt = args[1].replace(".", "").replace(",", "").strip()
    if not raw_amt.isdigit() or int(raw_amt) <= 0:
        send_message(chat_id, "❌ Số tiền giftcode không hợp lệ.")
        return
    amt = int(raw_amt)
    max_uses = 1
    if len(args) >= 3 and args[2].strip().isdigit() and int(args[2].strip()) > 0:
        max_uses = int(args[2].strip())

    wager_req, wager_label = (0, "Không có")
    if len(args) >= 4:
        wager_req, wager_label = _parse_wager_req_token(args[3], amt)

    codes = data.setdefault("giftcodes", {})
    codes[code_str] = {
        "code": code_str,
        "amount": amt,
        "wager_req": wager_req,
        "max_uses": max_uses,
        "used_by": [],
        "created_by": str(user_obj.get("id", "")),
        "created_at": datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S"),
    }
    save_data(data)
    send_message(
        chat_id,
        f"✅ <b>Đã tạo Giftcode thành công!</b>\n"
        f"• Mã: <code>{code_str}</code>\n"
        f"• Giá trị: <b>{_fmt_vnd(amt)}</b>\n"
        f"• Số lượt: <b>{max_uses}</b>\n"
        f"• Vòng cược: <b>{wager_label}</b>",
    )


def handle_ket_sat(data: dict, chat_id, uid: str, user: dict, mode: str, args: list[str]) -> None:
    ensure_user_fields(user)
    user.setdefault("safe_balance", 0)
    bal = int(user.get("balance", 0))
    safe_bal = int(user.get("safe_balance", 0))

    if not args:
        send_message(
            chat_id,
            f"🔐 <b>KÉT SẮT CÁ NHÂN</b>\n"
            f"• Tiền trong két: <b>{_fmt_dot(safe_bal)}</b>\n"
            f"• Số dư khả dụng: <b>{_fmt_dot(bal)}</b>\n\n"
            f"• Gửi vào két: <code>/ketgui [số_tiền hoặc all]</code>\n"
            f"• Rút khỏi két: <code>/ketrut [số_tiền hoặc all]</code>",
        )
        return

    raw = args[0].strip().lower().replace(".", "").replace(",", "")
    if mode == "gui":
        if raw == "all":
            amt = bal
        elif raw.isdigit():
            amt = int(raw)
        else:
            send_message(chat_id, "❌ Số tiền không hợp lệ.")
            return
        if amt <= 0 or amt > bal:
            send_message(chat_id, "❌ Số dư khả dụng không đủ để gửi vào két.")
            return
        user["balance"] = bal - amt
        user["safe_balance"] = safe_bal + amt
        save_data(data)
        send_message(
            chat_id,
            f"✅ Đã gửi <b>{_fmt_dot(amt)}</b> vào két!\n"
            f"• Tiền trong két: <b>{_fmt_dot(user['safe_balance'])}</b>\n"
            f"• Số dư khả dụng: <b>{_fmt_dot(user['balance'])}</b>",
        )
    else:
        if raw == "all":
            amt = safe_bal
        elif raw.isdigit():
            amt = int(raw)
        else:
            send_message(chat_id, "❌ Số tiền không hợp lệ.")
            return
        if amt <= 0 or amt > safe_bal:
            send_message(chat_id, "❌ Số dư trong két không đủ để rút.")
            return
        user["safe_balance"] = safe_bal - amt
        user["balance"] = bal + amt
        save_data(data)
        send_message(
            chat_id,
            f"✅ Đã rút <b>{_fmt_dot(amt)}</b> từ két về số dư!\n"
            f"• Tiền trong két: <b>{_fmt_dot(user['safe_balance'])}</b>\n"
            f"• Số dư khả dụng: <b>{_fmt_dot(user['balance'])}</b>",
        )


def handle_chuyen_tien(data: dict, chat_id, uid: str, user: dict, args: list[str]) -> None:
    ensure_user_fields(user)
    if len(args) < 2:
        send_message(
            chat_id,
            "💸 <b>CHUYỂN TIỀN CHO NGƯỜI CHƠI KHÁC</b>\n"
            f"• Mức chuyển: <b>{_fmt_dot(TRANSFER_MIN_AMOUNT)}</b> – <b>{_fmt_dot(TRANSFER_MAX_AMOUNT)}</b>\n"
            f"• Phí giao dịch: <b>3%</b>\n"
            "• Cú pháp: <code>/chuyen [user_id_nhận] [số_tiền]</code>\n"
            "• Ví dụ: <code>/chuyen 9271907778 20000</code>",
        )
        return

    target_id = args[0].strip()
    raw_amt = args[1].strip().lower().replace(".", "").replace(",", "")
    if raw_amt.endswith("m") and raw_amt[:-1].isdigit():
        amt = int(raw_amt[:-1]) * 1_000_000
    elif raw_amt.endswith("k") and raw_amt[:-1].isdigit():
        amt = int(raw_amt[:-1]) * 1_000
    elif raw_amt.isdigit():
        amt = int(raw_amt)
    else:
        send_message(chat_id, "❌ Số tiền chuyển không hợp lệ.")
        return

    if target_id == str(uid):
        send_message(chat_id, "❌ Bạn không thể tự chuyển tiền cho chính mình.")
        return

    if amt < TRANSFER_MIN_AMOUNT:
        send_message(chat_id, f"❌ Số tiền chuyển tối thiểu là <b>{_fmt_dot(TRANSFER_MIN_AMOUNT)}</b>.")
        return

    if amt > TRANSFER_MAX_AMOUNT:
        send_message(chat_id, f"❌ Số tiền chuyển tối đa mỗi lần là <b>{_fmt_dot(TRANSFER_MAX_AMOUNT)}</b>.")
        return

    fee = int(round(amt * TRANSFER_FEE_RATE))
    total_deduct = amt + fee
    bal = int(user.get("balance", 0))
    if bal < total_deduct:
        send_message(
            chat_id,
            f"❌ Số dư không đủ!\n"
            f"• Tiền chuyển: <b>{_fmt_dot(amt)}</b>\n"
            f"• Phí (3%): <b>{_fmt_dot(fee)}</b>\n"
            f"• Tổng cần có: <b>{_fmt_dot(total_deduct)}</b> | Hiện có: <b>{_fmt_dot(bal)}</b>",
        )
        return

    target_user = data.setdefault("users", {}).get(target_id)
    if not isinstance(target_user, dict):
        send_message(chat_id, f"❌ Không tìm thấy người nhận có ID <code>{target_id}</code>.")
        return

    ensure_user_fields(target_user)
    user["balance"] = bal - total_deduct
    target_user["balance"] = int(target_user.get("balance", 0)) + amt
    save_data(data)

    send_message(
        chat_id,
        f"✅ Đã chuyển <b>{_fmt_vnd(amt)}</b> cho ID <code>{target_id}</code>!\n"
        f"• Phí (3%): <b>{_fmt_dot(fee)}</b>\n"
        f"• Tổng trừ: <b>{_fmt_dot(total_deduct)}</b>\n"
        f"• Số dư còn lại: <b>{_fmt_dot(user['balance'])}</b>",
    )
    try:
        send_message(
            int(target_id),
            f"💸 Bạn nhận được <b>{_fmt_vnd(amt)}</b> từ ID <code>{uid}</code>!\n"
            f"• Số dư hiện tại: <b>{_fmt_dot(target_user['balance'])}</b>",
        )
    except Exception:
        pass


def send_vip_menu(chat_id, user: dict) -> None:
    ensure_user_fields(user)
    pts = float(user.get("vip_points", 0.0))
    pts_int = int(pts)
    vip_idx, vip_label, _, nxt_req, rate = _get_vip_info(pts)
    nxt_vip = min(9, vip_idx + 1)
    if vip_idx >= 9:
        progress_line = f"🚀 Điểm VIP: <b>{pts_int}</b> (Đã đạt cấp tối đa)"
    else:
        progress_line = f"🚀 Điểm VIP: <b>{pts_int}/{nxt_req}</b> up VIP {nxt_vip}"

    text = (
        f"👑 Cấp VIP hiện tại: <b>{vip_label}</b>\n"
        f"{progress_line}\n"
        f"🖐 Số điểm VIP có thể đổi: <b>{pts_int}</b>\n\n"
        "Với mỗi 300K tiền cược, bạn nhận 1 điểm VIP.\n"
        "Điểm này dùng để xét tăng cấp VIP và đổi thưởng.\n\n"
        "💎 Tỉ lệ quy đổi: đạt VIP 1 để mở đổi điểm (VIP 1: 1 điểm = 100đ)\n\n"
        "🏆 <b>CẤP VIP VÀ BIỂU TƯỢNG</b>\n"
        "VIP 0: 🥉 (Đồng)\n"
        "VIP 1: 🥈 (Bạc)\n"
        "VIP 2: 🥇 (Vàng)\n"
        "VIP 3: ⭐ (Bạch Kim)\n"
        "VIP 4: 💎 (Kim Cương)\n"
        "VIP 5: 🏆 (Cao Thủ)\n"
        "VIP 6: ⚔️ (Chiến Tướng)\n"
        "VIP 7: 💎 (Đại Tướng)\n"
        "VIP 8: 👑 (Huyền Thoại)\n"
        "VIP 9: 💰 (Chí Tôn)\n\n"
        "📌 <b>ĐIỂM YÊU CẦU ĐỂ ĐẠT CẤP VIP</b>\n"
        "VIP 1: 10\nVIP 2: 50\nVIP 3: 100\nVIP 4: 500\nVIP 5: 1000\n"
        "VIP 6: 5000\nVIP 7: 10000\nVIP 8: 50000\nVIP 9: 100000\n\n"
        "💎 <b>TỈ LỆ QUY ĐỔI ĐIỂM</b>\n"
        "VIP 1: 1 điểm = 100\nVIP 2: 1 điểm = 200\nVIP 3: 1 điểm = 300\n"
        "VIP 4: 1 điểm = 400\nVIP 5: 1 điểm = 500\nVIP 6: 1 điểm = 600\n"
        "VIP 7: 1 điểm = 700\nVIP 8: 1 điểm = 800\nVIP 9: 1 điểm = 1.000\n\n"
        "❤️ <b>Cách đổi điểm VIP</b>\n"
        "<code>/doidiemvip [số điểm]</code>\n"
        "VD: <code>/doidiemvip 100</code>"
    )
    send_message(chat_id, text)


def handle_doidiemvip(data: dict, chat_id, uid: str, user: dict, args: list[str]) -> None:
    ensure_user_fields(user)
    pts = float(user.get("vip_points", 0.0))
    vip_idx, vip_label, _, _, rate = _get_vip_info(pts)
    if vip_idx < 1:
        send_message(chat_id, "❌ Cần đạt tối thiểu <b>VIP 1</b> (10 điểm) để mở đổi điểm VIP.")
        return
    if not args or not args[0].strip().isdigit():
        send_message(chat_id, "❌ Cú pháp: <code>/doidiemvip [số điểm]</code>\nVD: <code>/doidiemvip 100</code>")
        return
    req_pts = int(args[0].strip())
    if req_pts <= 0 or req_pts > int(pts):
        send_message(chat_id, f"❌ Số điểm không hợp lệ. Bạn hiện có <b>{int(pts)}</b> điểm có thể đổi.")
        return
    reward = req_pts * rate
    user["vip_points"] = round(pts - req_pts, 2)
    user["balance"] = int(user.get("balance", 0)) + reward
    _, new_label, _, _, _ = _get_vip_info(float(user["vip_points"]))
    user["vip_level"] = new_label
    save_data(data)
    send_message(
        chat_id,
        f"✅ Đổi thành công <b>{req_pts}</b> điểm VIP ({vip_label}: 1 điểm = {_fmt_dot(rate)}đ)\n"
        f"• Nhận được: +<b>{_fmt_vnd(reward)}</b>\n"
        f"• Điểm VIP còn lại: <b>{int(user['vip_points'])}</b>\n"
        f"• Số dư hiện tại: <b>{_fmt_dot(user['balance'])}</b>",
    )


def send_tich_luy_menu(data: dict, chat_id, uid: str, user: dict) -> None:
    ensure_user_fields(user)
    today_iso = _today_iso()
    dep_today = int(user.get("deposit_today", 0))
    bet_today = int(user.get("bet_today", 0))
    accum_codes = user.setdefault("accum_codes", {})
    giftcodes = data.setdefault("giftcodes", {})

    highest_reached = 0
    changed = False
    for tier, req_dep, req_bet, code_val in DEPOSIT_ACCUM_MILESTONES:
        if dep_today >= req_dep and bet_today >= req_bet:
            highest_reached = tier
            t_key = str(tier)
            if t_key not in accum_codes:
                while True:
                    c_str = f"TL{tier}-" + "".join(random.choices("ABCDEFGHJKLMNPQRSTUVWXYZ23456789", k=6))
                    if c_str not in giftcodes:
                        break
                giftcodes[c_str] = {
                    "code": c_str,
                    "amount": code_val,
                    "wager_req": 0,
                    "max_uses": 1,
                    "used_by": [],
                    "created_by": "SYSTEM_ACCUM",
                    "expire_date": today_iso,
                    "created_at": datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S"),
                }
                accum_codes[t_key] = c_str
                changed = True
    if changed:
        save_data(data)

    used_list = []
    unused_list = []
    for t_key, c_str in sorted(accum_codes.items(), key=lambda x: int(x[0])):
        gc = giftcodes.get(c_str)
        if isinstance(gc, dict) and uid in gc.get("used_by", []):
            used_list.append(f"Mốc {t_key}: <code>{c_str}</code>")
        elif isinstance(gc, dict):
            unused_list.append(f"Mốc {t_key}: <code>{c_str}</code> ({_fmt_short_money(int(gc.get('amount', 0)))})")

    if highest_reached == 0:
        reached_txt = "Chưa đạt"
    else:
        reached_txt = f"Mốc {highest_reached}"

    next_block = ""
    if highest_reached < 9:
        n_tier, n_dep, n_bet, _ = DEPOSIT_ACCUM_MILESTONES[highest_reached]
        miss_dep = max(0, n_dep - dep_today)
        miss_bet = max(0, n_bet - bet_today)
        next_block = (
            f"\n📈 Tiến độ mốc {n_tier}:\n"
            f"• Thiếu nạp: <b>{_fmt_dot(miss_dep)}</b>\n"
            f"• Thiếu cược: <b>{_fmt_dot(miss_bet)}</b>\n"
        )

    table_lines = ["Mốc | Nạp | Cược | Giftcode"]
    for tier, req_dep, req_bet, code_val in DEPOSIT_ACCUM_MILESTONES:
        table_lines.append(
            f"{tier} | {_fmt_short_money(req_dep)} | {_fmt_short_money(req_bet)} | {_fmt_short_money(code_val)}"
        )

    used_txt = ", ".join(used_list) if used_list else "Chưa có"
    unused_txt = ", ".join(unused_list) if unused_list else "Chưa có"
    avail_txt = "\n".join(f"• {x}" for x in unused_list) if unused_list else "• Chưa có code khả dụng."

    text = (
        "🎯 <b>TÍCH LŨY NẠP, SĂN GIFTCODE</b>\n"
        + "\n".join(table_lines)
        + "\n\n⚡ Cơ chế: tính nạp/cược dồn trong ngày. Mỗi mốc đạt được sẽ nhận 1 code riêng biệt tương ứng.\n"
        "⏰ Code chỉ có hạn sử dụng trong ngày, sang 00:00 sẽ tự động reset và hủy code chưa dùng.\n"
        "🔁 Mỗi mốc chỉ nhận 1 lần/ngày.\n"
        f"📌 Ngày tính: <b>{today_iso}</b>\n"
        f"- Nạp hôm nay: <b>{_fmt_dot(dep_today)}</b>\n"
        f"- Cược hôm nay: <b>{_fmt_dot(bet_today)}</b>\n\n"
        f"🏁 Mốc hiện tại đạt: <b>{reached_txt}</b>"
        f"{next_block}\n"
        "🎟️ Trạng thái giftcode mốc hôm nay:\n"
        f"• Đã sử dụng: {used_txt}\n"
        f"• Chưa sử dụng: {unused_txt}\n\n"
        "🎁 Code chưa sử dụng:\n"
        f"{avail_txt}\n\n"
        "💡 Khi đạt mốc mới, bấm 🔄 Làm mới để nhận code ngay."
    )
    markup = {"inline_keyboard": [[{"text": "🔄 Làm mới", "callback_data": "acc:tich_luy"}]]}
    send_message_markup(chat_id, text, markup)


def handle_fan_cung_check(data: dict, chat_id, uid: str, user: dict, user_obj: dict | None = None) -> None:
    ensure_user_fields(user, user_obj)
    if user.get("fan_claimed"):
        send_message(chat_id, f"✅ Bạn đã nhận thưởng <b>Fan cứng {_fmt_dot(FAN_REWARD_AMOUNT)}đ</b> rồi.")
        return

    full_name = str(user.get("name", ""))
    has_name = FAN_KEYWORD.lower() in full_name.lower()
    has_photo = False
    has_bio = False
    ref_link = f"https://t.me/{REF_BOT_USERNAME}?start={uid}"

    try:
        r_photo = requests.get(f"{BASE_URL}/getUserProfilePhotos", params={"user_id": uid, "limit": 1}, timeout=10)
        if r_photo.ok:
            total_p = int(r_photo.json().get("result", {}).get("total_count", 0))
            has_photo = total_p > 0
    except Exception:
        has_photo = False

    try:
        r_chat = requests.get(f"{BASE_URL}/getChat", params={"chat_id": uid}, timeout=10)
        if r_chat.ok:
            bio = str(r_chat.json().get("result", {}).get("bio", ""))
            has_bio = (REF_BOT_USERNAME.lower() in bio.lower()) or (f"?start={uid}" in bio)
    except Exception:
        has_bio = False

    if not (has_name and has_photo and has_bio):
        name_status = f"✅ Tên đã chứa {FAN_KEYWORD}" if has_name else f"❌ Tên không chứa {FAN_KEYWORD}"
        photo_status = "✅ Ảnh đại diện đã đúng yêu cầu" if has_photo else "❌ Bạn chưa đặt ảnh đại diện"
        bio_status = "✅ Tiểu sử đã chứa link giới thiệu" if has_bio else "❌ Tiểu sử không chứa link giới thiệu"
        send_message(
            chat_id,
            f"❌ <b>BẠN CHƯA ĐẶT TÊN / ẢNH / TIỂU SỬ ĐÚNG YÊU CẦU ĐỂ NHẬN {_fmt_dot(FAN_REWARD_AMOUNT)}</b>\n\n"
            f"👤 Tên hiện tại: <b>{full_name}</b>\n"
            f"{name_status}\n"
            f"{photo_status}\n"
            f"{bio_status}\n\n"
            f"✏️ Yêu cầu tên phải chứa cụm:\n<code>{FAN_KEYWORD}</code>\n\n"
            f"✏️ Ví dụ tên hợp lệ:\n<code>{full_name} {FAN_KEYWORD}</code>\n\n"
            f"✏️ Set tiểu sử Telegram chứa link giới thiệu:\n⭐️ <code>{ref_link}</code>\n\n"
            "👉 Sau khi đổi xong → gửi lại <code>/baodanh</code> để điểm danh!\n"
            f"📌 Đủ <b>{FAN_REQUIRED_DAYS} ngày</b> sẽ nhận được <b>{_fmt_dot(FAN_REWARD_AMOUNT)}đ</b>.",
        )
        return

    today_iso = _today_iso()
    if user.get("fan_last_date") == today_iso:
        send_message(
            chat_id,
            f"✅ Hôm nay bạn đã điểm danh Fan cứng rồi!\n"
            f"• Tiến độ: <b>{int(user.get('fan_days', 0))}/{FAN_REQUIRED_DAYS}</b> ngày.",
        )
        return

    user["fan_last_date"] = today_iso
    user["fan_days"] = int(user.get("fan_days", 0)) + 1
    if user["fan_days"] >= FAN_REQUIRED_DAYS:
        user["fan_claimed"] = True
        user["balance"] = int(user.get("balance", 0)) + FAN_REWARD_AMOUNT
        save_data(data)
        send_message(
            chat_id,
            f"🎉 <b>CHÚC MỪNG! ĐÃ ĐỦ {FAN_REQUIRED_DAYS} NGÀY FAN CỨNG!</b>\n"
            f"• Nhận thưởng: +<b>{_fmt_vnd(FAN_REWARD_AMOUNT)}</b>\n"
            f"• Số dư hiện tại: <b>{_fmt_dot(user['balance'])}</b>",
        )
        return

    save_data(data)
    send_message(
        chat_id,
        f"✅ <b>Điểm danh Fan cứng thành công!</b>\n"
        f"• Tiến độ: <b>{user['fan_days']}/{FAN_REQUIRED_DAYS}</b> ngày\n"
        f"• Còn thiếu <b>{FAN_REQUIRED_DAYS - user['fan_days']}</b> ngày để nhận <b>{_fmt_vnd(FAN_REWARD_AMOUNT)}</b>.",
    )


def send_reward_center(chat_id, uid: str, user: dict) -> None:
    ensure_user_fields(user)
    now = datetime.now(VN_TZ)
    end_of_day = now.replace(hour=23, minute=59, second=59, microsecond=0)
    rem_day_sec = max(0, int((end_of_day - now).total_seconds()))
    dh, dm_rem = divmod(rem_day_sec, 3600)
    dm, ds = divmod(dm_rem, 60)
    day_cd = f"{dh:02d}:{dm:02d}:{ds:02d}"

    days_to_sunday = 6 - now.weekday()
    end_of_week = (now + timedelta(days=days_to_sunday)).replace(hour=23, minute=59, second=59, microsecond=0)
    rem_week_sec = max(0, int((end_of_week - now).total_seconds()))
    w_days, w_rem = divmod(rem_week_sec, 86400)
    wh, w_rem = divmod(w_rem, 3600)
    wm, ws = divmod(w_rem, 60)
    week_cd = f"{w_days} ngày {wh:02d}:{wm:02d}:{ws:02d}"

    bet_today = int(user.get("bet_today", 0))
    bet_week = int(user.get("bet_week", 0))
    loss_today = int(user.get("loss_today", 0))
    loss_week = int(user.get("loss_week", 0))

    if bet_today >= 100_000:
        hc_day_line = f"✅ Tỷ lệ 0,4% · Dự kiến <b>{_fmt_dot(int(bet_today * 0.004))}</b>"
    else:
        hc_day_line = "❌ Chưa đạt mốc tối thiểu 100.000đ"

    hc_week_est = int(bet_week * 0.004)
    hc_week_line = f"✅ Tỷ lệ 0,4% · Dự kiến <b>{_fmt_dot(hc_week_est)}</b>" if bet_week > 0 else "❌ Chưa đạt mốc tối thiểu 100.000đ"

    if loss_today >= 100_000:
        ht_day_line = f"✅ Tỷ lệ 1,0% · Dự kiến <b>{_fmt_dot(int(loss_today * 0.01))}</b>"
    else:
        ht_day_line = "❌ Chưa đạt mốc tối thiểu 100.000đ"

    ht_week_est = int(loss_week * 0.01)
    ht_week_line = f"✅ Tỷ lệ 1,0% · Dự kiến <b>{_fmt_dot(ht_week_est)}</b>" if loss_week > 0 else "❌ Chưa đạt mốc tối thiểu 100.000đ"

    text = (
        "🎁 <b>TRUNG TÂM NHẬN THƯỞNG</b>\n"
        "Theo dõi tiến độ và khoản thưởng dự kiến của bạn\n\n"
        "🎯 <b>HOÀN CƯỢC NGÀY</b>\n"
        f"Doanh số: <b>{_fmt_dot(bet_today)}</b>\n"
        f"{hc_day_line}\n"
        f"⏳ Còn {day_cd}\n\n"
        "🚀 <b>HOÀN CƯỢC TUẦN</b>\n"
        f"Doanh số: <b>{_fmt_dot(bet_week)}</b>\n"
        f"{hc_week_line}\n"
        f"⏳ Còn {week_cd}\n\n"
        "📉 <b>HOÀN THUA NGÀY</b>\n"
        f"Thua ròng: <b>{_fmt_dot(loss_today)}</b>\n"
        f"{ht_day_line}\n"
        f"⏳ Còn {day_cd}\n\n"
        "📆 <b>HOÀN THUA TUẦN</b>\n"
        f"Thua ròng: <b>{_fmt_dot(loss_week)}</b>\n"
        f"{ht_week_line}\n"
        f"⏳ Còn {week_cd}\n\n"
        "📌 Ngày chốt lúc 23:59. Tuần chung toàn hệ thống: Thứ Hai 00:00 — Chủ Nhật 23:59.\n"
        "💡 Khi có khoản thưởng đã chốt, nút Nhận thưởng sẽ tự động xuất hiện bên dưới.\n"
        "🧾 Số liệu chỉ tính các giao dịch và cược hợp lệ đã hoàn tất."
    )
    p_hc_day = int(user.get("pending_hc_day", 0))
    p_ht_day = int(user.get("pending_ht_day", 0))
    p_hc_week = int(user.get("pending_hc_week", 0))
    p_ht_week = int(user.get("pending_ht_week", 0))
    pending = int(user.get("pending_reward_amount", 0))
    btn_rows = []
    if p_hc_day > 0:
        btn_rows.append([{"text": f"🎯 Nhận Hoàn Cược Ngày ({_fmt_dot(p_hc_day)}đ)", "callback_data": "acc:claim_hc_day"}])
    if p_ht_day > 0:
        btn_rows.append([{"text": f"📉 Nhận Hoàn Thua Ngày ({_fmt_dot(p_ht_day)}đ)", "callback_data": "acc:claim_ht_day"}])
    if p_hc_week > 0:
        btn_rows.append([{"text": f"🚀 Nhận Hoàn Cược Tuần ({_fmt_dot(p_hc_week)}đ)", "callback_data": "acc:claim_hc_week"}])
    if p_ht_week > 0:
        btn_rows.append([{"text": f"📆 Nhận Hoàn Thua Tuần ({_fmt_dot(p_ht_week)}đ)", "callback_data": "acc:claim_ht_week"}])
    if not btn_rows and pending > 0:
        btn_rows.append([{"text": f"🎁 Nhận thưởng ({_fmt_dot(pending)}đ)", "callback_data": "acc:claim_reward"}])
    if btn_rows:
        send_message_markup(chat_id, text, {"inline_keyboard": btn_rows})
    else:
        send_message(chat_id, text)


def send_account_menu(chat_id, uid: str, user: dict) -> None:
    ensure_user_fields(user)
    sync_tan_thu_status(user)
    now_str = _today_dmy()
    cur_dep = int(user.get("total_deposit", 0))
    if is_tan_thu(user):
        remain_dep = max(0, NEWBIE_EXIT_DEPOSIT - cur_dep)
        tan_thu_line = (
            f"🌱 Trạng thái: <b>Tân Thủ</b> (còn nạp {_fmt_dot(remain_dep)})\n"
            f"🔒 Quyền rút/cược thường: <b>Tân Thủ</b>"
        )
    else:
        tan_thu_line = "🔓 Trạng thái: <b>Đã Mở Khoá Tân Thủ</b>"

    text = (
        f"✔️ ID: <code>{uid}</code>\n"
        f"💰 Số dư: <b>{_fmt_dot(user.get('balance', 0))}</b>\n"
        f"🔐 Két sắt: <b>{_fmt_dot(user.get('safe_balance', 0))}</b>\n"
        f"👑 Cấp VIP: <b>{user.get('vip_level', '🥉 (Đồng)')}</b>\n"
        f"{tan_thu_line}\n\n"
        f"📈 <b>THỐNG KÊ</b>\n"
        f"• Cược hôm nay: <b>{_fmt_dot(user.get('bet_today', 0))}</b>\n"
        f"• Cược tuần này: <b>{_fmt_dot(user.get('bet_week', 0))}</b>\n"
        f"• Tổng cược: <b>{_fmt_dot(user.get('total_bet', 0))}</b>\n"
        f"• Tổng nạp: <b>{_fmt_dot(user.get('total_deposit', 0))}</b>\n"
        f"• Tổng rút: <b>{_fmt_dot(user.get('total_withdraw', 0))}</b>\n"
        f"📅 <b>{now_str}</b>\n"
        f"• Chuỗi thắng: <b>{int(user.get('win_streak', 0))}</b>\n"
        f"• Chuỗi thua: <b>{int(user.get('lose_streak', 0))}</b>"
    )
    d_acc = _LAST_DATA_REF if _LAST_DATA_REF is not None else _SHARED_DATA
    markup = {
        "inline_keyboard": [
            [
                _inline_btn(d_acc, "deposit", "📈", "LS nạp", callback_data="acc:ls_nap"),
                _inline_btn(d_acc, "withdraw", "📉", "LS rút", callback_data="acc:ls_rut"),
            ],
            [
                _inline_btn(d_acc, "gift", "🎁", "Nhập giftcode", callback_data="acc:nhap_code"),
                _inline_btn(d_acc, "money", "🛍", "Mua giftcode", callback_data="acc:mua_code"),
            ],
            [
                _inline_btn(d_acc, "vip", "👑", "VIP", callback_data="acc:vip"),
                _inline_btn(d_acc, "safe", "❄️", "Két Sắt", callback_data="acc:ket_sat"),
            ],
            [
                _inline_btn(d_acc, "support", "🎧", "Hỗ trợ", url=SUPPORT_LINK),
            ],
        ]
    }
    send_message_markup(chat_id, text, markup)


def send_start_menu(chat_id, uid: str, user: dict, chat_type: str = "private") -> None:
    ensure_user_fields(user)
    send_message(
        chat_id,
        f"✔️ ID của bạn là <code>{uid}</code>\n\n"
        f"🏛 Tham gia <b>{TX_BRAND_HEADER}</b> để săn hũ và nhận giftcode hằng ngày {GROUP_LINK}",
    )
    send_message_markup(
        chat_id,
        "💨 Tham gia kênh thông báo để nhận code hàng ngày 🔽",
        {
            "inline_keyboard": [
                [{"text": "🎁 KÊNH PHÁT CODE", "url": CODE_CHANNEL_LINK}],
                [{"text": "📜 Lịch sử phiên", "url": HISTORY_CHANNEL_LINK}],
            ]
        },
    )
    if _is_bcr_chat(chat_id, chat_type):
        return
    _kb_data = _LAST_DATA_REF if _LAST_DATA_REF is not None else _SHARED_DATA
    def _kb_btn(key: str, fallback_emoji: str, label: str) -> dict:
        eid = _get_custom_emoji_id(_kb_data, key)
        if eid:
            return {"text": label, "icon_custom_emoji_id": eid}
        return {"text": f"{fallback_emoji} {label}".strip()}
    kb_rows = [
        [_kb_btn("game", "🎲", "Danh sách game"), _kb_btn("account", "👤", "Tài Khoản")],
        [_kb_btn("deposit", "💳", "Nạp Tiền"), _kb_btn("withdraw", "💸", "Rút Tiền")],
        [_kb_btn("ref", "🤝", "Giới Thiệu"), _kb_btn("top", "🔥", "Đua top")],
        [_kb_btn("event", "🏆", "Event"), _kb_btn("help", "📖", "Lệnh")],
    ]
    if str(uid).strip() in get_admin_ids():
        kb_rows.append([{"text": "✨ Đổi Emoji Premium"}])
    reply_keyboard = {
        "keyboard": kb_rows,
        "resize_keyboard": True,
        "is_persistent": True,
    }
    send_message_markup(
        chat_id,
        f"💰 Số dư hiện tại: <b>{_fmt_dot(user.get('balance', 0))}</b> | 👑 VIP: <b>{_fmt_comma_dec(float(user.get('vip_points', 0.0)))}</b>",
        reply_keyboard,
    )


def _inline_btn(data: dict | None, key: str, default_emoji: str, label: str, **extra) -> dict:
    eid = _get_custom_emoji_id(data, key)
    if eid:
        btn = {"text": label, "icon_custom_emoji_id": eid}
    else:
        ic = get_icon(data, key, default_emoji)
        btn = {"text": f"{ic} {label}".strip()}
    btn.update(extra)
    return btn


def send_game_list_menu(chat_id, data: dict | None = None) -> None:
    d = data if isinstance(data, dict) else (_LAST_DATA_REF if _LAST_DATA_REF is not None else _SHARED_DATA)
    game_keyboard = {
        "inline_keyboard": [
            [_inline_btn(d, "tx_tranh_ba", "🎉", "Tài Xỉu Tranh Bá", callback_data="game:tx_tranh_ba")],
            [_inline_btn(d, "tx_san_hu", "🔥", "Tài Xỉu Săn Hũ", callback_data="game:tx_san_hu")],
            [_inline_btn(d, "bcr_room", "🎴", "Baccarat Room", url=BCR_GROUP_LINK)],
            [_inline_btn(d, "xuc_xac", "🎲", "Xúc Xắc", callback_data="game:xuc_xac"), _inline_btn(d, "bau_cua", "🦀", "Bầu Cua", callback_data="game:bau_cua")],
            [_inline_btn(d, "chan_le_tele", "🪙", "Chẵn Lẻ Tele", callback_data="game:chan_le_tele"), _inline_btn(d, "slot_tele", "🎰", "Slot Tele", callback_data="game:slot_tele")],
            [_inline_btn(d, "bong_da", "⚽", "Bóng Đá", callback_data="game:bong_da"), _inline_btn(d, "bong_ro", "🏀", "Bóng Rổ", callback_data="game:bong_ro")],
            [_inline_btn(d, "solo_xx", "🎟", "SOLO Xúc Xắc", callback_data="game:solo_xx"), _inline_btn(d, "kbb", "✊", "Kéo Búa Bao", callback_data="game:kbb")],
            [_inline_btn(d, "lo_de", "🏮", "Lô Đề", callback_data="game:lo_de"), _inline_btn(d, "slot_jili", "🕹", "Slot JILI", callback_data="game:slot_jili")],
            [_inline_btn(d, "live_casino", "🃏", "LIVE Casino", callback_data="game:live_casino"), _inline_btn(d, "slot_pg", "🎮", "Slot PG", callback_data="game:slot_pg")],
        ]
    }
    send_message_markup(chat_id, "Vui lòng chọn Game", game_keyboard)


def send_help(chat_id, is_admin_user: bool = False) -> None:
    help_text = (
        "📖 <b>DANH SÁCH LỆNH BOT</b>\n\n"
        "<b>🔥 TÀI XỈU SĂN HŨ</b>\n"
        "• <code>T/X/C/L [tiền]</code> — Tài / Xỉu / Chẵn / Lẻ\n"
        "• <code>TT/XX/CC/LL [tiền]</code> — Cược ẩn danh\n"
        "• <code>T2/X2/C2/L2 [tiền]</code> — Cược x2.3 (thua tổng 9-12)\n"
        "• <code>TC/CT/TL/LT/XC/CX/XL/LX [tiền]</code> — Xiên x3\n"
        "• <code>D1 [mặt] [tiền]</code> | <code>D2 [2 mặt] [tiền]</code> | <code>D3 [tổng] [tiền]</code>\n"
        "• <code>/lamcai [tiền]</code> | <code>/nhanthuong</code>\n\n"
        "<b>🎴 BACCARAT ROOM</b>\n"
        "• <code>C/P/H [tiền]</code> — Cái / Con / Hòa\n"
        "• <code>LC/LP [tiền]</code> — Long Bảo Cái / Con (lệch 4–9)\n"
        "• <code>LC4–LC9 / LP4–LP9 [tiền]</code> — Lệch đúng\n\n"
        "<b>🎟 GIFTCODE &amp; TÂN THỦ</b>\n"
        "• <code>/muagift [số lượng] [giá trị]</code>\n"
        "• <code>nhap code [mã]</code> / <code>/giftcode [mã]</code>\n"
        f"• <code>/tanthu</code> hoặc <code>tan thu</code> — Nhận quà tân thủ {_fmt_dot(NEWBIE_FREE_AMOUNT)}\n\n"
        "<b>🎮 MINI-GAME &amp; PHÒNG SOLO</b>\n"
        "• <code>XXC/XXL/XXT [tiền]</code> — Xúc xắc nhanh\n"
        "• <code>BAU CUA [mặt] [tiền]</code> hoặc <code>[MẶT] [tiền]</code> — Bầu cua\n"
        "• Gửi icon <code>🎰</code> — Slot Tele\n"
        "• <code>BD [tiền]</code> | <code>BR [tiền]</code> — Bóng đá / Bóng rổ\n"
        "• <code>solo [tiền]</code> | <code>/solo [mã]</code> | <code>/huy [mã]</code> — Solo xúc xắc\n"
        "• <code>/kbb [tiền]</code> | <code>solokbb [tiền]</code> | <code>/solokbb [mã]</code>\n"
        "• <code>/lo</code>, <code>/de</code>, <code>/xienhai</code>, <code>/xienba</code>, <code>/xienbon</code>\n\n"
        "<b>💰 TÀI KHOẢN &amp; KHÁC</b>\n"
        "• <code>/sd</code> — Xem số dư ví\n"
        "• <code>/nap [tiền]</code> (+4% KM) | <code>/rut [tiền]</code> hoặc <code>/rut all</code>\n"
        "• <code>/chuyen [id] [tiền]</code> | <code>/ketgui [tiền]</code> | <code>/ketrut [tiền]</code>\n"
        "• <code>/caidatbank [stk] [tên ngân hàng] [tên chủ tk]</code>\n"
        "• <code>/doidiemvip [số điểm]</code> | <code>/baodanh</code>\n"
        "• <code>/ref</code> | <code>/bxh</code> | <code>/bxhn</code> | <code>/bxhr</code> | <code>/help</code>"
    )
    send_message(chat_id, help_text)


BANK_BIN_MAP = {
    "VCB": "970436", "VIETCOMBANK": "970436",
    "MB": "970422", "MBBANK": "970422",
    "TCB": "970407", "TECHCOMBANK": "970407",
    "ACB": "970416",
    "BIDV": "970418",
    "VTB": "970415", "VIETINBANK": "970415", "CTG": "970415",
    "AGRIBANK": "970405", "VBA": "970405",
    "VPB": "970432", "VPBANK": "970432",
    "TPB": "970423", "TPBANK": "970423",
    "STB": "970403", "SACOMBANK": "970403",
    "HDB": "970437", "HDBANK": "970437",
    "VIB": "970441",
    "SHB": "970443",
    "EIB": "970431", "EXIMBANK": "970431",
    "MSB": "970426",
    "OCB": "970448",
    "SEAB": "970440", "SEABANK": "970440",
    "LPB": "970449", "LIENVIETPOSTBANK": "970449",
    "SCB": "970429",
    "BVB": "970438", "BAOVIETBANK": "970438",
    "PVCOMBANK": "970412", "PVCB": "970412",
    "CAKE": "546034",
    "UBANK": "546035",
    "TIMO": "963388",
    "ABBANK": "970425", "ABB": "970425",
    "NAB": "970428", "NAMABANK": "970428",
    "PGBANK": "970430", "PGB": "970430",
    "SGB": "970400", "SAIGONBANK": "970400",
    "KLB": "970452", "KIENLONGBANK": "970452",
    "NCB": "970419",
    "SHBVN": "970424", "SHINHAN": "970424",
    "WOORI": "970457",
}


def get_deposit_bank(data: dict | None = None) -> dict:
    db = data.get("deposit_bank") if isinstance(data, dict) else None
    if isinstance(db, dict) and db.get("account") and db.get("bin"):
        return {
            "bin": str(db.get("bin", BANK_BIN)).strip(),
            "bank_name": str(db.get("bank_name", BANK_NAME)).strip(),
            "account": str(db.get("account", BANK_ACCOUNT)).strip(),
            "holder": str(db.get("holder", BANK_HOLDER)).strip().upper(),
        }
    return {
        "bin": BANK_BIN,
        "bank_name": BANK_NAME,
        "account": BANK_ACCOUNT,
        "holder": BANK_HOLDER,
    }


def build_vietqr_url(amount: int, memo: str, bank_info: dict | None = None) -> str:
    b = bank_info if isinstance(bank_info, dict) else {
        "bin": BANK_BIN,
        "account": BANK_ACCOUNT,
        "holder": BANK_HOLDER,
    }
    b_bin = str(b.get("bin", BANK_BIN)).strip()
    b_acc = str(b.get("account", BANK_ACCOUNT)).strip()
    b_holder = str(b.get("holder", BANK_HOLDER)).strip().upper()
    acc_name = urllib.parse.quote(b_holder)
    add_info = urllib.parse.quote(memo)
    return (
        f"https://img.vietqr.io/image/{b_bin}-{b_acc}-compact2.png"
        f"?amount={int(amount)}&addInfo={add_info}&accountName={acc_name}"
    )


def notify_admin_deposit(data: dict, dep: dict, bonus: int, total_receive: int) -> None:
    if not ADMIN_ID or str(ADMIN_ID).strip() == "DAN_ID_ADMIN_VAO_DAY":
        return
    code = dep.get("code", "")
    uid = dep.get("uid", "")
    name = dep.get("name", "Người chơi")
    amt = int(dep.get("amount", 0))
    text = (
        f"📥 <b>YÊU CẦU NẠP TIỀN MỚI</b>\n"
        f"• Mã đơn: <code>{code}</code>\n"
        f"• Người chơi: <b>{name}</b> (<code>{uid}</code>)\n"
        f"• Tiền nạp: <b>{_fmt_vnd(amt)}</b>\n"
        f"• KM (4%): +<b>{_fmt_dot(bonus)}</b>\n"
        f"• Tổng cộng: <b>{_fmt_dot(total_receive)}</b>\n"
        f"• Thời gian: <b>{dep.get('created_at', '')}</b>\n\n"
        f"Lệnh nhanh: <code>/duyet {code}</code> | <code>/tuchoi {code}</code>"
    )
    markup = {
        "inline_keyboard": [
            [
                {"text": "✅ Duyệt nạp", "callback_data": f"adm_dep:ok:{code}"},
                {"text": "❌ Từ chối", "callback_data": f"adm_dep:no:{code}"},
            ]
        ]
    }
    notify_admins_markup(text, markup)


def notify_admin_withdraw(data: dict, wd: dict) -> None:
    if not ADMIN_ID or str(ADMIN_ID).strip() == "DAN_ID_ADMIN_VAO_DAY":
        return
    code = wd.get("code", "")
    uid = wd.get("uid", "")
    name = wd.get("name", "Người chơi")
    bank = wd.get("bank") if isinstance(wd.get("bank"), dict) else {}
    b_name = bank.get("bank_name") or bank.get("bank_code") or ""
    stk = bank.get("stk", "")
    holder = bank.get("holder", "")
    text = (
        f"📤 <b>YÊU CẦU RÚT TIỀN MỚI</b>\n"
        f"• Mã đơn: <code>{code}</code>\n"
        f"• Người chơi: <b>{name}</b> (<code>{uid}</code>)\n"
        f"• Tiền trừ: <b>{_fmt_dot(int(wd.get('amount', 0)))}</b>\n"
        f"• Phí (1%): <b>{_fmt_dot(int(wd.get('fee', 0)))}</b>\n"
        f"• Thực nhận: <b>{_fmt_dot(int(wd.get('receive', 0)))}</b>\n"
        f"• Ngân hàng: <b>{b_name}</b> | STK: <code>{stk}</code> | <b>{holder}</b>\n"
        f"• Thời gian: <b>{wd.get('created_at', '')}</b>\n\n"
        f"Lệnh nhanh:\n"
        f"• <code>/duyetrut {code}</code>\n"
        f"• <code>/tuchoirut {code} [lý do]</code>\n"
        f"• <code>/lydorut {code} [lý do]</code>"
    )
    markup = {
        "inline_keyboard": [
            [
                {"text": "✅ Duyệt rút", "callback_data": f"adm_wd:ok:{code}"},
                {"text": "❌ Từ chối", "callback_data": f"adm_wd:no:{code}"},
            ]
        ]
    }
    notify_admins_markup(text, markup)


def create_deposit_order(data: dict, chat_id, user_obj: dict, amount: int) -> None:
    if is_deposit_maintenance(data) and not is_admin(user_obj):
        notify_deposit_maintenance(chat_id)
        return

    if amount < MIN_DEPOSIT or amount > MAX_DEPOSIT:
        send_message(chat_id, f"❌ Số tiền nạp phải từ <b>{_fmt_vnd(MIN_DEPOSIT)}</b> đến <b>{_fmt_vnd(MAX_DEPOSIT)}</b>.")
        return

    uid, user = ensure_user(data, user_obj)
    now_ts = int(time.time())
    last_dep_ts = int(user.get("last_deposit_ts", 0))
    remain = DEPOSIT_COOLDOWN_SEC - (now_ts - last_dep_ts)
    if last_dep_ts > 0 and remain > 0:
        mins, secs = divmod(remain, 60)
        wait_str = f"{mins} phút {secs} giây" if mins > 0 else f"{secs} giây"
        send_message(
            chat_id,
            f"⏳ Bạn vừa tạo lệnh nạp gần đây. Vui lòng đợi <b>{wait_str}</b> nữa để tạo lệnh nạp tiếp theo.",
        )
        return

    deposits = data.setdefault("deposits", {})
    while True:
        suffix = "".join(random.choices("0123456789ABCDEF", k=8))
        memo = f"NAP{uid}{suffix}"[-14:]
        if memo not in deposits:
            break

    bonus = int(round(int(amount) * DEPOSIT_BONUS_RATE))
    total_receive = int(amount) + bonus

    user["last_deposit_ts"] = now_ts
    deposits[memo] = {
        "code": memo, "uid": uid,
        "name": user_obj.get("first_name") or user_obj.get("username") or "Người chơi",
        "amount": int(amount), "bonus": bonus, "total_receive": total_receive,
        "status": "pending",
        "created_at": datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S"),
    }
    save_data(data)
    notify_admin_deposit(data, deposits[memo], bonus, total_receive)

    dep_bank = get_deposit_bank(data)
    amt_plain = _fmt_dot(amount)
    caption = (
        f"📌 Lệnh nạp <b>{_fmt_vnd(amount)}</b> đã tạo.\n\n"
        f"🏦 Ngân hàng: <b>{dep_bank['bank_name']}</b>\n"
        f"💳 Số TK: <code>{dep_bank['account']}</code>\n"
        f"👤 Chủ TK: <b>{dep_bank['holder']}</b>\n"
        f"💵 Số tiền: <b>{amt_plain}</b>\n"
        f"🎁 KM nạp (4%): +<b>{_fmt_dot(bonus)}</b> (Tổng nhận: <b>{_fmt_dot(total_receive)}</b>)\n"
        f"📝 Nội dung nạp: <code>{memo}</code>\n"
        f"⏳ Hiệu lực: <b>10 phút</b>\n\n"
        f"✅ Sau khi chuyển khoản thành công 3p chưa nhận được tiền liên hệ hỗ trợ bên dưới."
    )
    markup = {"inline_keyboard": [[{"text": "🎧 Hỗ trợ", "url": SUPPORT_LINK}]]}
    qr_url = build_vietqr_url(amount, memo, dep_bank)
    try:
        resp = requests.post(
            f"{BASE_URL}/sendPhoto",
            json={"chat_id": chat_id, "photo": qr_url, "caption": caption, "parse_mode": "HTML", "reply_markup": markup},
            timeout=20,
        )
        if resp.ok:
            return
    except Exception:
        pass
    send_message_markup(chat_id, f"🔗 Link mã QR: {qr_url}\n\n{caption}", markup)


def send_deposit_menu(chat_id, data: dict | None = None, user_obj: dict | None = None) -> None:
    if data is not None and is_deposit_maintenance(data) and not is_admin(user_obj):
        notify_deposit_maintenance(chat_id)
        return

    text = (
        "💳 <b>Chọn mệnh giá nạp tiền</b>\n\n"
        f"Nạp tối thiểu: <b>{_fmt_vnd(MIN_DEPOSIT)}</b>\n"
        f"Nạp tối đa: <b>{_fmt_vnd(MAX_DEPOSIT)}</b>\n"
        "🎁 Khuyến mãi nạp: <b>+4%</b>\n\n"
        "Bấm vào button dưới để nạp tiền qua <b>Chuyển khoản Ngân hàng</b>\n\n"
        "➡️ <b>Cách lấy thông tin nạp:</b>\n"
        "✨ Gõ lệnh: <code>/nap số_tiền</code>\n"
        "Ví dụ: <code>/nap 100000</code>\n\n"
        "✨ Hoặc bấm nút số tiền bên dưới để lấy nhanh.\n\n"
        "⚠️ <b>Lưu ý:</b>\n"
        "✅ Chuyển đúng <b>SỐ TIỀN</b> và <b>NỘI DUNG</b> được cung cấp.\n"
        "✅ Mỗi lần nạp cần lấy thông tin <b>MỚI</b>.\n"
        "⭕ Không dùng thông tin cũ cho giao dịch sau.\n"
        f"🎁 Nạp tối thiểu: <b>{_fmt_vnd(MIN_DEPOSIT)}</b>"
    )
    rows = [[{"text": _fmt_vnd(amt), "callback_data": f"nap:{amt}"} for amt in row] for row in DEPOSIT_PRESETS]
    rows.append([
        {"text": "💵 Nạp USD (USDT)", "callback_data": "nap_usd:menu"},
        {"text": "🎫 Nạp Thẻ Cào", "callback_data": "nap_card:menu"},
    ])
    send_message_markup(chat_id, text, {"inline_keyboard": rows})


def send_usd_deposit_menu(chat_id, uid: str, user: dict, data: dict | None = None, user_obj: dict | None = None) -> None:
    if data is not None and is_deposit_maintenance(data) and not is_admin(user_obj):
        notify_deposit_maintenance(chat_id)
        return
    ensure_user_fields(user)
    bal = int(user.get("balance", 0))
    caption = (
        f"💰 <b>USDT · {USDT_NETWORK}</b>\n\n"
        f"⚡️ ID: <code>{uid}</code>\n"
        f"🤑 Ví TK: <b>{_fmt_dot(bal)}</b>\n\n"
        f"📌 Địa chỉ nạp\n"
        f"<code>{USDT_ADDRESS}</code>\n\n"
        "❗️ Gửi nhầm mạng là mất.\n"
        f"🐛 Nạp 1 USDT = <b>{_fmt_dot(USDT_RATE)}</b>\n"
        "⏰ Dự kiến 2 phút vào số dư.\n"
        "✍️ Dưới 1 USDT để đó, đủ 1 USDT mới cộng.\n"
        "✍️ Chuyển bao nhiêu cộng bấy nhiêu.\n"
        "Quá 10p Không Nhận Tiền Nhắn Hỗ Trợ @phatonline1"
    )
    markup = {
        "inline_keyboard": [
            [{"text": "‹ Nạp", "callback_data": "menu:nap"}, {"text": "👤 Tài khoản", "callback_data": "acc:menu"}],
            [{"text": "🎧 Hỗ trợ", "url": SUPPORT_LINK}],
        ]
    }
    try:
        resp = requests.post(
            f"{BASE_URL}/sendPhoto",
            json={
                "chat_id": chat_id,
                "photo": USDT_QR_IMAGE_URL,
                "caption": caption,
                "parse_mode": "HTML",
                "reply_markup": markup,
            },
            timeout=20,
        )
        if resp.ok:
            return
    except Exception:
        pass
    send_message_markup(chat_id, caption, markup)


def send_card_deposit_menu(chat_id, data: dict | None = None, user_obj: dict | None = None) -> None:
    if data is not None and is_deposit_maintenance(data) and not is_admin(user_obj):
        notify_deposit_maintenance(chat_id)
        return
    text = (
        "💰 <b>Thẻ cào</b>\n\n"
        "Thẻ điện thoại: ❤️ Viettel, ❤️ Vinaphone, ❤️ Mobifone.\n"
        "Thẻ game: 🎮 Garena, 🤝 Zing.\n"
        "Chọn loại thẻ, rồi chọn đúng mệnh giá in trên thẻ.\n\n"
        "Mã thẻ là dãy số dưới lớp bạc. Số seri in bên ngoài."
    )
    markup = {
        "inline_keyboard": [
            [{"text": "Viettel", "callback_data": "nap_card_type:VIETTEL"}],
            [{"text": "Vinaphone", "callback_data": "nap_card_type:VINAPHONE"}],
            [{"text": "Mobifone", "callback_data": "nap_card_type:MOBIFONE"}],
            [{"text": "Garena", "callback_data": "nap_card_type:GARENA"}],
            [{"text": "Zing", "callback_data": "nap_card_type:ZING"}],
            [
                {"text": "‹ Nạp", "callback_data": "menu:nap"},
                {"text": "Tài khoản", "callback_data": "acc:menu"},
            ],
        ]
    }
    send_message_markup(chat_id, text, markup)


def send_card_type_detail(chat_id, telco_key: str) -> None:
    info = CARD_TYPES.get(telco_key.upper())
    if not info:
        send_card_deposit_menu(chat_id)
        return
    label = info["label"]
    emoji = info["emoji"]
    cmd = info["cmd"]
    fee_lines = []
    for amt, fee_rate, net_val in CARD_AMOUNTS_FEE:
        pct_str = f"{fee_rate * 100:.1f}".rstrip("0").rstrip(".").replace(".", ",")
        fee_lines.append(f"{_fmt_dot(amt)} · phí {pct_str}% · gốc khoảng {_fmt_dot(net_val)}")
    text = (
        f"{emoji} <b>Thẻ cào {label}</b>\n\n"
        "Mã thẻ là dãy số dưới lớp bạc. Số seri in bên ngoài.\n"
        f"{label}: số seri {info['serial_len']}, mã thẻ {info['pin_len']}.\n\n"
        "Chọn mệnh giá, rồi gửi 1 dòng: số seri, dấu cách, mã thẻ.\n"
        "Hoặc gửi lệnh:\n"
        f"<code>{cmd} 50000 số_seri mã_thẻ</code>\n"
        f"<code>{cmd} 50k số_seri mã_thẻ</code>\n\n"
        "Chọn sai mệnh giá: lấy mức nhỏ hơn, trừ 50%, không trừ thêm phí thường.\n\n"
        + "\n".join(fee_lines)
    )
    rows = []
    row = []
    for amt, _, _ in CARD_AMOUNTS_FEE:
        row.append({"text": _fmt_dot(amt), "callback_data": f"nap_card_amt:{telco_key.upper()}:{amt}"})
        if len(row) == 3:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    rows.append([
        {"text": "‹ Thẻ cào", "callback_data": "nap_card:menu"},
        {"text": "Tài khoản", "callback_data": "acc:menu"},
    ])
    send_message_markup(chat_id, text, {"inline_keyboard": rows})


def _parse_card_amount(raw: str) -> int | None:
    s = raw.strip().lower().replace(".", "").replace(",", "")
    if s.endswith("k") and s[:-1].isdigit():
        return int(s[:-1]) * 1_000
    if s.endswith("m") and s[:-1].isdigit():
        return int(s[:-1]) * 1_000_000
    if s.isdigit():
        return int(s)
    return None


def create_card_deposit_order(data: dict, chat_id, user_obj: dict, telco_key: str, face_val: int, serial: str, pin: str) -> None:
    if is_deposit_maintenance(data) and not is_admin(user_obj):
        notify_deposit_maintenance(chat_id)
        return
    t_key = telco_key.strip().upper()
    info = CARD_TYPES.get(t_key)
    if not info:
        send_message(chat_id, "❌ Loại thẻ không hợp lệ.")
        return
    if face_val not in CARD_FEE_MAP:
        send_message(chat_id, "❌ Mệnh giá thẻ không hợp lệ (10k, 20k, 30k, 50k, 100k, 200k, 300k, 500k, 1.000k).")
        return
    fee_rate, net_amount = CARD_FEE_MAP[face_val]
    uid, user = ensure_user(data, user_obj)
    user["card_state"] = None

    deposits = data.setdefault("deposits", {})
    while True:
        code = "CARD" + "".join(random.choices("0123456789ABCDEF", k=8))
        if code not in deposits:
            break

    deposits[code] = {
        "code": code,
        "uid": uid,
        "name": user_obj.get("first_name") or user_obj.get("username") or "Người chơi",
        "method": "CARD",
        "telco": info["label"],
        "face_value": face_val,
        "serial": serial,
        "pin": pin,
        "amount": net_amount,
        "bonus": 0,
        "total_receive": net_amount,
        "status": "pending",
        "created_at": datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S"),
    }
    save_data(data)

    if ADMIN_ID and str(ADMIN_ID).strip() != "DAN_ID_ADMIN_VAO_DAY":
        pct_str = f"{fee_rate * 100:.1f}".rstrip("0").rstrip(".").replace(".", ",")
        adm_text = (
            f"🎫 <b>YÊU CẦU NẠP THẺ CÀO MỚI</b>\n"
            f"• Mã đơn: <code>{code}</code>\n"
            f"• Người chơi: <b>{deposits[code]['name']}</b> (<code>{uid}</code>)\n"
            f"• Loại thẻ: <b>{info['label']}</b>\n"
            f"• Mệnh giá: <b>{_fmt_vnd(face_val)}</b> (phí {pct_str}%)\n"
            f"• Thực nhận: <b>{_fmt_vnd(net_amount)}</b>\n"
            f"• Số seri: <code>{serial}</code>\n"
            f"• Mã thẻ: <code>{pin}</code>\n"
            f"• Thời gian: <b>{deposits[code]['created_at']}</b>\n\n"
            f"Lệnh nhanh:\n"
            f"• <code>/duyet {code}</code>\n"
            f"• <code>/tuchoi {code} [lý do]</code>\n"
            f"• <code>/lydonap {code} [lý do]</code>"
        )
        adm_markup = {
            "inline_keyboard": [
                [
                    {"text": "✅ Duyệt thẻ", "callback_data": f"adm_dep:ok:{code}"},
                    {"text": "❌ Từ chối", "callback_data": f"adm_dep:no:{code}"},
                ]
            ]
        }
        notify_admins_markup(adm_text, adm_markup)

    send_message(
        chat_id,
        f"✅ <b>Đã gửi thẻ cào chờ duyệt!</b>\n\n"
        f"• Mã đơn: <code>{code}</code>\n"
        f"• Loại thẻ: <b>{info['label']}</b> | Mệnh giá: <b>{_fmt_vnd(face_val)}</b>\n"
        f"• Thực nhận sau phí: <b>{_fmt_vnd(net_amount)}</b>\n"
        f"• Số seri: <code>{serial}</code>\n"
        f"⏳ Vui lòng chờ Admin duyệt đơn.",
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
    cur_dep = int(user.get("total_deposit", 0))
    tan_thu_line = (
        f"🌱 Đang là <b>Tân Thủ</b>: cần nạp đủ <b>{_fmt_vnd(NEWBIE_EXIT_DEPOSIT)}</b> (đã nạp <b>{_fmt_dot(cur_dep)}</b>) để rút &amp; mở khóa.\n"
        if is_tan_thu(user)
        else "🔓 <b>Đã Mở Khoá Tân Thủ</b> (đủ điều kiện rút thường)\n"
    )
    status_line = "✅ <b>Đủ điều kiện rút</b>" if (not is_tan_thu(user) and wagered >= target) else "❌ <b>Chưa đủ điều kiện vui lòng cược tiếp</b>"

    send_message(
        chat_id,
        "🧾 <b>THÔNG TIN RÚT TIỀN</b>\n\n"
        "STK đã cài đặt của bạn:\n"
        f"{bank_block}\n\n"
        "Để đổi STK vui lòng liên hệ Admin.\n\n"
        f"{get_emoji_html(data, 'withdraw', '💸')} <b>Rút tiền về tài khoản trên:</b>\n"
        "• <code>/rut [số tiền]</code> - VD: <code>/rut 100000</code>\n"
        "• <code>/rut all</code> - Rút tối đa phần khả dụng (đã trừ phí 1%)\n"
        f"• Hạn mức rút: tối thiểu <b>{_fmt_dot(MIN_WITHDRAW)}</b> — tối đa <b>{_fmt_dot(MAX_WITHDRAW)}</b>\n\n"
        "📋 <b>Điều kiện rút tiền:</b>\n"
        f"{tan_thu_line}"
        f"• Vòng cược: <b>x{WAGER_MULTIPLIER}</b>\n"
        "• Cược đủ mốc tiền nạp\n"
        f"• Mốc cược cần đủ: <b>{_fmt_dot(target)}</b>\n"
        f"• Hiện đã cược: <b>{_fmt_dot(wagered)}</b>\n\n"
        f"{status_line}\n\n"
        f"🌐 Rút ví USDT (ERC20): dùng <code>/ruterc20 [địa_chỉ_erc20] [số_tiền]</code> (tối thiểu {_fmt_dot(USDT_ERC20_MIN_WITHDRAW)})",
    )


def handle_caidatbank(data: dict, chat_id, uid: str, user: dict, args: list[str]) -> None:
    ensure_user_fields(user)
    if user.get("bank_locked") or (isinstance(user.get("bank"), dict) and user["bank"].get("stk")):
        send_message(
            chat_id,
            "❌ Mỗi tài khoản chỉ được cài đặt ngân hàng <b>1 lần duy nhất</b>.\n"
            "Muốn đổi hoặc thêm ngân hàng khác, vui lòng nhắn <b>Admin</b>.",
        )
        return
    if len(args) < 3:
        send_message(
            chat_id,
            "❌ Sai cú pháp!\nDùng: <code>/caidatbank [stk] [tên ngân hàng] [tên chủ tk]</code>",
        )
        return
    stk = args[0].strip()
    bank_name = args[1].strip().upper()
    holder = " ".join(args[2:]).strip().upper()
    if not stk or not bank_name or not holder:
        send_message(chat_id, "❌ Vui lòng nhập đầy đủ <b>STK</b>, <b>tên ngân hàng</b> và <b>tên chủ tài khoản</b>.")
        return

    user["bank"] = {"stk": stk, "bank_code": bank_name, "bank_name": bank_name, "holder": holder}
    user["bank_locked"] = True
    save_data(data)
    send_message(
        chat_id,
        "✅ <b>Cập nhật ngân hàng rút tiền thành công!</b>\n\n"
        f"🏦 Ngân hàng: <b>{bank_name}</b>\n"
        f"💳 Số TK: <code>{stk}</code>\n"
        f"👤 Chủ TK: <b>{holder}</b>\n\n"
        "⚠️ <i>Mỗi nick chỉ được cài đặt 1 lần duy nhất. Muốn đổi/thêm ngân hàng khác vui lòng liên hệ Admin.</i>",
    )


def handle_rut(data: dict, chat_id, uid: str, user: dict, args: list[str]) -> None:
    ensure_user_fields(user)
    if not args:
        send_withdraw_menu(chat_id, uid, user, data)
        return
    bank = user.get("bank")
    if not isinstance(bank, dict) or not bank.get("stk"):
        send_message(chat_id, "❌ Bạn chưa cài đặt STK! Dùng <code>/caidatbank [stk] [tên ngân hàng] [tên chủ tk]</code>.")
        return

    sync_tan_thu_status(user)
    if is_tan_thu(user):
        cur_dep = int(user.get("total_deposit", 0))
        need_more = max(0, NEWBIE_EXIT_DEPOSIT - cur_dep)
        send_message(
            chat_id,
            f"❌ Tài khoản đang ở trạng thái <b>Tân Thủ</b>, cần nạp đủ <b>{_fmt_vnd(NEWBIE_EXIT_DEPOSIT)}</b> để mở khóa rút tiền và thoát Tân Thủ.\n"
            f"• Đã nạp: <b>{_fmt_dot(cur_dep)}</b> | Còn thiếu: <b>{_fmt_dot(need_more)}</b>",
        )
        return

    target = int(user.get("withdraw_target", 0))
    wagered = int(user.get("withdraw_wagered", 0))
    if wagered < target:
        send_message(
            chat_id,
            "❌ <b>Chưa đủ điều kiện vui lòng cược tiếp</b>\n"
            f"• Mốc cược cần đủ: <b>{_fmt_dot(target)}</b>\n"
            f"• Hiện đã cược: <b>{_fmt_dot(wagered)}</b>",
        )
        return

    bal = int(user.get("balance", 0))
    raw = args[0].strip().lower().replace(".", "").replace(",", "")
    if raw == "all":
        if bal < MIN_WITHDRAW:
            send_message(chat_id, f"❌ Số tiền rút tối thiểu là <b>{_fmt_dot(MIN_WITHDRAW)}</b>.")
            return
        deduct = min(bal, MAX_WITHDRAW)
    else:
        if not raw.isdigit() or int(raw) <= 0:
            send_message(chat_id, "❌ Cú pháp: <code>/rut [số tiền]</code> hoặc <code>/rut all</code>")
            return
        deduct = int(raw)
        if deduct < MIN_WITHDRAW:
            send_message(chat_id, f"❌ Số tiền rút tối thiểu là <b>{_fmt_dot(MIN_WITHDRAW)}</b>.")
            return
        if deduct > MAX_WITHDRAW:
            send_message(chat_id, f"❌ Số tiền rút tối đa mỗi lần là <b>{_fmt_dot(MAX_WITHDRAW)}</b>.")
            return
        if deduct > bal:
            send_message(chat_id, f"❌ Số dư không đủ! Hiện có: <b>{_fmt_dot(bal)}</b>.")
            return

    fee = int(deduct * WITHDRAW_FEE_RATE)
    receive = deduct - fee
    bal_after = bal - deduct
    user["balance"] = bal_after
    user["withdraw_target"] = 0
    user["withdraw_wagered"] = 0

    withdraws = data.setdefault("withdraws", {})
    while True:
        ts_part = datetime.now(VN_TZ).strftime("%y%m%d%H%M%S")
        rand_part = "".join(random.choices("0123456789", k=3))
        code = f"WD{ts_part}{rand_part}"
        if code not in withdraws:
            break

    withdraws[code] = {
        "code": code, "uid": uid, "name": user.get("name", "Người chơi"),
        "amount": deduct, "fee": fee, "receive": receive, "bank": bank,
        "status": "pending", "created_at": datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S"),
    }
    save_data(data)
    notify_admin_withdraw(data, withdraws[code])
    send_message(
        chat_id,
        format_withdraw_submitted_msg(uid, bal_after, receive, deduct, fee, bank, code),
    )


def handle_broadcast_admin(data: dict, chat_id, user_obj: dict, args: list[str]) -> None:
    if not is_admin(user_obj):
        return
    if not args:
        send_message(
            chat_id,
            "❌ Cú pháp: <code>/tb [nội dung thông báo]</code>\n"
            f"Ví dụ: <code>/tb Chào mừng đến với {TX_BRAND_HEADER}!</code>",
        )
        return

    raw_msg = " ".join(args).strip()
    users = data.get("users", {})
    if not isinstance(users, dict) or not users:
        send_message(chat_id, "❌ Hiện chưa có người chơi nào trong dữ liệu.")
        return

    sent_count = 0
    failed_count = 0
    seen_ids = set()

    for uid_str in users.keys():
        uid_clean = str(uid_str).strip()
        if not uid_clean.isdigit() or uid_clean in seen_ids:
            continue
        seen_ids.add(uid_clean)

        res = send_message(int(uid_clean), f"📢 <b>THÔNG BÁO TỪ ADMIN</b>\n\n{raw_msg}")
        if res is not None:
            sent_count += 1
        else:
            failed_count += 1
        time.sleep(0.05)

    send_message(
        chat_id,
        f"✅ <b>Đã gửi thông báo xong!</b>\n"
        f"• Thành công: <b>{sent_count}</b> người chơi\n"
        f"• Thất bại: <b>{failed_count}</b>",
    )


def handle_admin_commands(data: dict, chat_id, user_obj: dict, cmd: str, args: list[str]) -> bool:
    admin_cmds = (
        "/duyet", "/tuchoi", "/lydonap", "/tbnap", "/thongbaonap",
        "/duyetrut", "/tuchoirut",
        "/lydorut", "/tbrut", "/thongbaorut",
        "/taocode", "/taonhieucode", "/taocodehangloat", "/listcode", "/xoacode",
        "/themvong", "/resetvong",
        "/mokhoatanthu", "/themtanthu",
        "/chinhxx", "/eptai", "/epxiu", "/tatep", "/suaicon", "/xemicon", "/xoaemoji", "/suamsg", "/checkid",
        "/cong", "/tru", "/setbalance",
        "/gostk", "/xoastk",
        "/bomhu", "/conghu",
        "/tb", "/thongbao", "/tbrieng", "/pm",
        "/baotrinap",
        "/doistk", "/setbanknap", "/doibanknap", "/xemstknap",
    )
    if cmd not in admin_cmds:
        return False
    if not is_admin(user_obj):
        return True

    if cmd in ("/lydonap", "/tbnap", "/thongbaonap"):
        if len(args) < 2:
            send_message(
                chat_id,
                f"📢 <b>THÔNG BÁO LÝ DO NẠP TIỀN CHO KHÁCH</b>\n"
                f"• Cú pháp: <code>{cmd} [mã_đơn_nạp] [lý do]</code>\n"
                f"• Ví dụ: <code>{cmd} CARD1234ABCD Thẻ sai mệnh giá hoặc đã sử dụng.</code>",
            )
            return True
        dep_code = args[0].strip().upper()
        reason_text = " ".join(args[1:]).strip()
        dep = data.setdefault("deposits", {}).get(dep_code)
        if not isinstance(dep, dict):
            send_message(chat_id, f"❌ Không tìm thấy đơn nạp mã <code>{dep_code}</code>.")
            return True
        dep_uid = str(dep.get("uid", "")).strip()
        amt = int(dep.get("amount", 0))
        dep["reason"] = reason_text
        dep["reason_at"] = datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S")
        save_data(data)

        notice = (
            f"📩 <b>THÔNG BÁO VỀ ĐƠN NẠP TIỀN</b>\n\n"
            f"• Mã đơn: <code>{dep_code}</code>\n"
            f"• Số tiền nạp: <b>{_fmt_dot(amt)}</b>\n"
            f"• Lý do / Ghi chú từ Admin:\n<b>{reason_text}</b>\n\n"
            f"Nếu cần hỗ trợ thêm, vui lòng liên hệ Admin."
        )
        res = send_message(int(dep_uid), notice) if dep_uid.isdigit() else None
        if res is not None:
            send_message(chat_id, f"✅ Đã gửi thông báo lý do nạp tiền cho đơn <code>{dep_code}</code>.")
        else:
            send_message(chat_id, f"⚠️ Đã lưu lý do nhưng không gửi được tin nhắn cho ID <code>{dep_uid}</code>.")
        return True

    if cmd in ("/lydorut", "/tbrut", "/thongbaorut"):
        if len(args) < 2:
            send_message(
                chat_id,
                f"📢 <b>THÔNG BÁO LÝ DO RÚT TIỀN CHO KHÁCH</b>\n"
                f"• Cú pháp: <code>{cmd} [mã_đơn_rút] [lý do]</code>\n"
                f"• Ví dụ: <code>{cmd} WD261220123456123 Sai thông tin tên chủ tài khoản, vui lòng liên hệ Admin.</code>",
            )
            return True
        wd_code = args[0].strip().upper()
        reason_text = " ".join(args[1:]).strip()
        wd = data.setdefault("withdraws", {}).get(wd_code)
        if not isinstance(wd, dict):
            send_message(chat_id, f"❌ Không tìm thấy đơn rút mã <code>{wd_code}</code>.")
            return True
        wd_uid = str(wd.get("uid", "")).strip()
        amt = int(wd.get("amount", 0))
        rec_amt = int(wd.get("receive", amt - int(wd.get("fee", 0))))
        wd["reason"] = reason_text
        wd["reason_at"] = datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S")
        save_data(data)

        notice = (
            f"📩 <b>THÔNG BÁO VỀ ĐƠN RÚT TIỀN</b>\n\n"
            f"• Mã đơn: <code>{wd_code}</code>\n"
            f"• Số tiền rút: <b>{_fmt_dot(amt)}</b> (Thực nhận: <b>{_fmt_dot(rec_amt)}</b>)\n"
            f"• Lý do / Ghi chú từ Admin:\n<b>{reason_text}</b>\n\n"
            f"Nếu cần hỗ trợ thêm, vui lòng liên hệ Admin."
        )
        res = send_message(int(wd_uid), notice) if wd_uid.isdigit() else None
        if res is not None:
            send_message(chat_id, f"✅ Đã gửi thông báo lý do rút tiền cho đơn <code>{wd_code}</code>.")
        else:
            send_message(chat_id, f"⚠️ Đã lưu lý do nhưng không gửi được tin nhắn cho ID <code>{wd_uid}</code>.")
        return True

    if cmd in ("/doistk", "/setbanknap", "/doibanknap", "/xemstknap"):
        cur_bank = get_deposit_bank(data)
        if cmd == "/xemstknap" or not args:
            send_message(
                chat_id,
                "🏦 <b>THÔNG TIN STK NHẬN TIỀN HIỆN TẠI</b>\n"
                f"• Ngân hàng: <b>{cur_bank['bank_name']}</b> (BIN: <code>{cur_bank['bin']}</code>)\n"
                f"• Số TK: <code>{cur_bank['account']}</code>\n"
                f"• Chủ TK: <b>{cur_bank['holder']}</b>",
            )
            return True

        first_tok = args[0].strip().upper()
        if len(args) >= 3 and (first_tok in BANK_BIN_MAP or (first_tok.isdigit() and len(first_tok) == 6)):
            new_bin = first_tok if (first_tok.isdigit() and len(first_tok) == 6) else BANK_BIN_MAP[first_tok]
            new_bank_name = first_tok if not (first_tok.isdigit() and len(first_tok) == 6) else next(
                (k for k, v in BANK_BIN_MAP.items() if v == new_bin),
                cur_bank["bank_name"],
            )
            new_acc = args[1].strip()
            new_holder = " ".join(args[2:]).strip().upper()
        elif len(args) >= 2 and args[0].strip().replace("-", "").isdigit():
            new_bin = cur_bank["bin"]
            new_bank_name = cur_bank["bank_name"]
            new_acc = args[0].strip()
            new_holder = " ".join(args[1:]).strip().upper()
        else:
            send_message(chat_id, "❌ Sai cú pháp đổi STK!")
            return True

        if not new_acc or not new_holder:
            send_message(chat_id, "❌ Vui lòng nhập đầy đủ số tài khoản và tên chủ tài khoản.")
            return True

        data["deposit_bank"] = {
            "bin": new_bin,
            "bank_name": new_bank_name,
            "account": new_acc,
            "holder": new_holder,
        }
        save_data(data)
        send_message(chat_id, f"✅ Đã cập nhật STK: <b>{new_bank_name}</b> | <code>{new_acc}</code> | <b>{new_holder}</b>")
        return True

    if cmd == "/baotrinap":
        if not args:
            cur_status = "ĐANG BẬT" if is_deposit_maintenance(data) else "ĐANG TẮT"
            send_message(chat_id, f"🛠 Trạng thái bảo trì nạp tiền: <b>{cur_status}</b>")
            return True
        opt = args[0].strip().lower()
        if opt in ("on", "bat", "bật", "1", "true"):
            data["deposit_maintenance"] = True
            save_data(data)
            send_message(chat_id, "🛠 Đã <b>BẬT</b> chế độ bảo trì nạp tiền.")
        elif opt in ("off", "tat", "tắt", "0", "false"):
            data["deposit_maintenance"] = False
            save_data(data)
            send_message(chat_id, "✅ Đã <b>TẮT</b> chế độ bảo trì nạp tiền.")
        return True

    if cmd in ("/tb", "/thongbao"):
        handle_broadcast_admin(data, chat_id, user_obj, args)
        return True

    if cmd in ("/tbrieng", "/pm"):
        if len(args) < 2:
            send_message(chat_id, f"❌ Cú pháp: <code>{cmd} [user_id] [nội dung]</code>")
            return True
        target_id = args[0].strip()
        private_msg = " ".join(args[1:]).strip()
        if not target_id.isdigit() or not private_msg:
            return True
        res = send_message(int(target_id), f"📩 <b>THÔNG BÁO RIÊNG TỪ ADMIN</b>\n\n{private_msg}")
        send_message(chat_id, "✅ Đã gửi thông báo riêng." if res else "❌ Không gửi được.")
        return True

    users = data.setdefault("users", {})
    giftcodes = data.setdefault("giftcodes", {})

    if cmd in ("/bomhu", "/conghu"):
        if not args:
            tx = ensure_tx(data)
            send_message(chat_id, f"🎰 Hũ hiện tại: <b>{_fmt_dot(int(tx.get('pot', 0)))}</b>")
            return True
        raw_amt = args[0].replace(".", "").replace(",", "").strip()
        if not raw_amt.isdigit() or int(raw_amt) <= 0:
            return True
        tx = ensure_tx(data)
        tx["pot"] = int(tx.get("pot", 0)) + int(raw_amt)
        save_data(data)
        send_message(chat_id, f"✅ Đã bơm hũ! Hiện tại: <b>{_fmt_dot(tx['pot'])}</b>")
        return True

    if cmd in ("/gostk", "/xoastk"):
        if not args:
            return True
        target_id = args[0].strip()
        target_user = users.get(target_id)
        if not isinstance(target_user, dict):
            return True
        ensure_user_fields(target_user)
        target_user["bank"] = None
        target_user["bank_locked"] = False
        save_data(data)
        send_message(chat_id, f"✅ Đã gỡ STK cho ID <code>{target_id}</code>.")
        return True

    if cmd == "/taocode":
        handle_tao_code(data, chat_id, user_obj, args)
        return True

    if cmd in ("/taonhieucode", "/taocodehangloat"):
        if len(args) < 2 or not args[0].strip().isdigit():
            return True
        count = min(100, max(1, int(args[0].strip())))
        raw_amt = args[1].replace(".", "").replace(",", "").strip()
        if not raw_amt.isdigit():
            return True
        amt = int(raw_amt)
        max_uses = int(args[2].strip()) if (len(args) >= 3 and args[2].strip().isdigit()) else 1
        wager_req, wager_label = _parse_wager_req_token(args[3], amt) if len(args) >= 4 else (0, "Không có")
        created_list = []
        now_str = datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S")
        for _ in range(count):
            while True:
                code_str = "MU88-" + "".join(random.choices("ABCDEFGHJKLMNPQRSTUVWXYZ23456789", k=8))
                if code_str not in giftcodes:
                    break
            giftcodes[code_str] = {
                "code": code_str, "amount": amt, "wager_req": wager_req,
                "max_uses": max_uses, "used_by": [], "created_by": str(user_obj.get("id", "")),
                "created_at": now_str,
            }
            created_list.append(f"<code>{code_str}</code>")
        save_data(data)
        send_message(chat_id, f"✅ Đã tạo {count} code ({_fmt_vnd(amt)}, VC: {wager_label}):\n" + "\n".join(created_list[:40]))
        return True

    if cmd == "/listcode":
        if not giftcodes:
            send_message(chat_id, "🎟 Hiện chưa có giftcode nào.")
            return True
        lines = [
            f"• <code>{c_code}</code>: <b>{_fmt_vnd(int(info.get('amount', 0)))}</b> ({len(info.get('used_by', []))}/{int(info.get('max_uses', 1))})"
            for c_code, info in list(giftcodes.items())[-20:]
        ]
        send_message(chat_id, "🎟 <b>DANH SÁCH GIFTCODE</b>\n" + "\n".join(lines))
        return True

    if cmd == "/xoacode":
        if not args:
            return True
        c_code = args[0].strip().upper()
        if c_code in giftcodes:
            del giftcodes[c_code]
            save_data(data)
            send_message(chat_id, f"✅ Đã xóa giftcode <code>{c_code}</code>.")
        return True

    if cmd in ("/cong", "/tru", "/setbalance"):
        if len(args) < 2:
            return True
        target_id = args[0].strip()
        raw_amt = args[1].replace(".", "").replace(",", "").strip()
        if not raw_amt.isdigit():
            return True
        amt = int(raw_amt)
        target_user = users.get(target_id)
        if not isinstance(target_user, dict):
            return True
        ensure_user_fields(target_user)
        cur_bal = int(target_user.get("balance", 0))
        if cmd == "/cong":
            target_user["balance"] = cur_bal + amt
        elif cmd == "/tru":
            target_user["balance"] = max(0, cur_bal - amt)
        else:
            target_user["balance"] = amt
        save_data(data)
        send_message(chat_id, f"✅ Số dư mới của <code>{target_id}</code>: <b>{_fmt_dot(target_user['balance'])}</b>")
        return True

    if cmd == "/chinhxx":
        tx = ensure_tx(data)
        if not args:
            send_message(chat_id, f"🎲 Chỉnh XX: <b>{tx.get('rig_mode') or 'Tắt'}</b>")
            return True
        joined = "".join(args).strip().lower()
        if joined in ("off", "tat", "reset", "none", "0"):
            tx["rig_mode"] = None
            save_data(data)
            send_message(chat_id, "✅ Đã tắt chỉnh XX.")
            return True
        if len(args) >= 3 and all(a.strip() in {"1", "2", "3", "4", "5", "6"} for a in args[:3]):
            tx["rig_mode"] = {"type": "dice", "dice": [int(args[0]), int(args[1]), int(args[2])]}
            save_data(data)
            send_message(chat_id, f"✅ Đã bật chỉnh XX: {tx['rig_mode']['dice']}")
            return True
        if len(joined) == 3 and all(ch in "123456" for ch in joined):
            tx["rig_mode"] = {"type": "dice", "dice": [int(ch) for ch in joined]}
            save_data(data)
            send_message(chat_id, f"✅ Đã bật chỉnh XX: {tx['rig_mode']['dice']}")
            return True
        mode_map = {"t": "T", "tai": "T", "x": "X", "xiu": "X", "c": "C", "chan": "C", "l": "L", "le": "L"}
        if joined in mode_map:
            tx["rig_mode"] = {"type": "side", "side": mode_map[joined]}
            save_data(data)
            send_message(chat_id, f"✅ Đã bật chỉnh XX cửa: <b>{mode_map[joined]}</b>")
            return True
        return True

    if cmd == "/eptai":
        tx = ensure_tx(data)
        joined = "".join(args).strip()
        if joined == "666":
            tx["rig_mode"] = {"type": "dice", "dice": [6, 6, 6]}
            save_data(data)
            send_message(chat_id, "✅ Đã bật ép Tài bão <b>6-6-6</b> (tung chậm, ẩn viên sai).")
            return True
        if joined and len(joined) == 3 and all(ch in "123456" for ch in joined):
            vals = [int(ch) for ch in joined]
            if sum(vals) >= 11:
                tx["rig_mode"] = {"type": "dice", "dice": vals}
                save_data(data)
                send_message(chat_id, f"✅ Đã bật ép Tài <b>{vals}</b> (tung chậm, ẩn viên sai).")
                return True
        tx["rig_mode"] = {"type": "side", "side": "T"}
        save_data(data)
        send_message(chat_id, "✅ Đã bật ép <b>TÀI</b> (tung chậm, ẩn viên sai).")
        return True

    if cmd == "/epxiu":
        tx = ensure_tx(data)
        joined = "".join(args).strip()
        if joined == "111":
            tx["rig_mode"] = {"type": "dice", "dice": [1, 1, 1]}
            save_data(data)
            send_message(chat_id, "✅ Đã bật ép Xỉu bão <b>1-1-1</b> (tung chậm, ẩn viên sai).")
            return True
        if joined and len(joined) == 3 and all(ch in "123456" for ch in joined):
            vals = [int(ch) for ch in joined]
            if sum(vals) <= 10:
                tx["rig_mode"] = {"type": "dice", "dice": vals}
                save_data(data)
                send_message(chat_id, f"✅ Đã bật ép Xỉu <b>{vals}</b> (tung chậm, ẩn viên sai).")
                return True
        tx["rig_mode"] = {"type": "side", "side": "X"}
        save_data(data)
        send_message(chat_id, "✅ Đã bật ép <b>XỈU</b> (tung chậm, ẩn viên sai).")
        return True

    if cmd == "/tatep":
        tx = ensure_tx(data)
        tx["rig_mode"] = None
        save_data(data)
        send_message(chat_id, "✅ Đã tắt ép kết quả xúc xắc.")
        return True

    if cmd == "/xemicon":
        icons = data.setdefault("custom_icons", dict(DEFAULT_ICONS))
        lines = [f"• <code>{k}</code>: {v}" for k, v in icons.items()]
        send_message(chat_id, "🎨 <b>DANH SÁCH ICON HIỆN TẠI (ĐÃ GIỮ ICON CŨ)</b>\n" + "\n".join(lines))
        return True

    if cmd == "/xoaemoji":
        key = args[0].strip().lower() if args else "withdraw"
        em = data.setdefault("custom_emojis", {})
        if key in em:
            del em[key]
            save_data(data)
            send_message(chat_id, f"✅ Đã xóa custom emoji của <code>{key}</code>.")
        else:
            send_message(chat_id, f"ℹ️ Key <code>{key}</code> chưa có custom emoji.")
        return True

    if cmd == "/suaicon":
        icons = data.setdefault("custom_icons", dict(DEFAULT_ICONS))
        if len(args) < 2:
            avail = ", ".join(sorted(DEFAULT_ICONS.keys()))
            send_message(chat_id, f"🎨 Dùng: <code>/suaicon [key] [icon]</code>\nKey hỗ trợ: <code>{avail}</code>")
            return True
        key = args[0].strip().lower()
        val = args[1].strip()
        if key not in DEFAULT_ICONS:
            send_message(chat_id, f"❌ Key icon <code>{key}</code> không tồn tại.")
            return True
        icons[key] = val
        save_data(data)
        send_message(chat_id, f"✅ Đã cập nhật icon <code>{key}</code> -> {val} (mặc định vẫn giữ trong DEFAULT_ICONS).")
        return True

    if cmd == "/suamsg":
        msgs = data.setdefault("custom_msgs", {})
        if len(args) < 2:
            avail = ", ".join(sorted(DEFAULT_CUSTOM_MSGS.keys()))
            send_message(chat_id, f"✉️ Dùng: <code>/suamsg [key] [nội dung]</code>\nKey hỗ trợ: <code>{avail}</code>")
            return True
        key = args[0].strip().lower()
        if key not in DEFAULT_CUSTOM_MSGS:
            send_message(chat_id, f"❌ Key tin nhắn <code>{key}</code> không tồn tại.")
            return True
        msgs[key] = " ".join(args[1:]).strip()
        save_data(data)
        send_message(chat_id, f"✅ Đã lưu mẫu tin nhắn <code>{key}</code>.")
        return True

    if cmd == "/checkid" and args:
        target_id = args[0].strip()
        target_user = users.get(target_id)
        if not isinstance(target_user, dict):
            return True
        ensure_user_fields(target_user)
        bank_info = target_user.get("bank") if isinstance(target_user.get("bank"), dict) else {}
        bank_str = f"{bank_info.get('bank_name','')} | {bank_info.get('stk','')} | {bank_info.get('holder','')}" if bank_info.get("stk") else "Chưa cài"
        send_message(
            chat_id,
            f"🔎 <b>HỒ SƠ ĐẦY ĐỦ ID <code>{target_id}</code></b>\n"
            f"• Tên: <b>{target_user.get('name')}</b> ({target_user.get('username')})\n"
            f"• Số dư: <b>{_fmt_dot(target_user.get('balance', 0))}</b> | Két: <b>{_fmt_dot(target_user.get('safe_balance', 0))}</b>\n"
            f"• VIP: <b>{target_user.get('vip_level')}</b> ({target_user.get('vip_points', 0)})\n"
            f"• Nạp hôm nay / Tổng nạp: <b>{_fmt_dot(target_user.get('deposit_today', 0))}</b> / <b>{_fmt_dot(target_user.get('total_deposit', 0))}</b>\n"
            f"• Tổng rút: <b>{_fmt_dot(target_user.get('total_withdraw', 0))}</b>\n"
            f"• Cược hôm nay / Tuần / Tổng: <b>{_fmt_dot(target_user.get('bet_today', 0))}</b> / <b>{_fmt_dot(target_user.get('bet_week', 0))}</b> / <b>{_fmt_dot(target_user.get('total_bet', 0))}</b>\n"
            f"• Vòng cược: <b>{_fmt_dot(target_user.get('withdraw_wagered', 0))}</b> / <b>{_fmt_dot(target_user.get('withdraw_target', 0))}</b>\n"
            f"• Tương tác hôm nay: <b>{int(target_user.get('chat_msg_today', 0))}</b> tin\n"
            f"• Ngân hàng: <code>{bank_str}</code>\n"
            f"• Người giới thiệu: <code>{target_user.get('referrer_id') or 'Không'}</code> | Đệ tử: <b>{len(target_user.get('referrals', []))}</b>",
        )
        return True

    if cmd == "/themvong" and len(args) >= 2:
        target_user = users.get(args[0].strip())
        raw_amt = args[1].replace(".", "").replace(",", "").strip()
        if isinstance(target_user, dict) and raw_amt.isdigit():
            ensure_user_fields(target_user)
            target_user["withdraw_target"] = int(target_user.get("withdraw_target", 0)) + int(raw_amt)
            save_data(data)
            send_message(chat_id, f"✅ Đã cộng vòng cược cho <code>{args[0]}</code>.")
        return True

    if cmd == "/resetvong" and args:
        target_user = users.get(args[0].strip())
        if isinstance(target_user, dict):
            ensure_user_fields(target_user)
            target_user["withdraw_target"] = 0
            target_user["withdraw_wagered"] = 0
            save_data(data)
            send_message(chat_id, f"✅ Đã reset vòng cược cho <code>{args[0]}</code>.")
        return True

    if cmd == "/mokhoatanthu" and args:
        target_user = users.get(args[0].strip())
        if isinstance(target_user, dict):
            ensure_user_fields(target_user)
            target_user["tan_thu_unlocked"] = True
            target_user["claimed_tanthu"] = False
            save_data(data)
            send_message(chat_id, f"✅ Đã mở khóa tân thủ cho <code>{args[0]}</code>.")
        return True

    if cmd == "/themtanthu" and len(args) >= 2:
        target_user = users.get(args[0].strip())
        raw_amt = args[1].replace(".", "").replace(",", "").strip()
        if isinstance(target_user, dict) and raw_amt.isdigit():
            ensure_user_fields(target_user)
            target_user["balance"] = int(target_user.get("balance", 0)) + int(raw_amt)
            save_data(data)
            send_message(chat_id, f"✅ Đã cộng tiền tân thủ cho <code>{args[0]}</code>.")
        return True

    if not args:
        return True

    code = args[0].strip().upper()
    if cmd in ("/duyet", "/tuchoi"):
        dep = data.setdefault("deposits", {}).get(code)
        if not dep or dep.get("status") != "pending":
            send_message(chat_id, "❌ Không tìm thấy đơn nạp chờ duyệt.")
            return True
        target_user = users.get(str(dep.get("uid")))
        if cmd == "/duyet":
            dep["status"] = "approved"
            amt = int(dep.get("amount", 0))
            bonus = int(dep.get("bonus", round(amt * DEPOSIT_BONUS_RATE)))
            total_credit = amt + bonus
            wager_target = 0
            cur_bal = 0
            if isinstance(target_user, dict):
                ensure_user_fields(target_user)
                target_user["balance"] = int(target_user.get("balance", 0)) + total_credit
                apply_deposit_wager_req(target_user, amt)
                wager_target = int(target_user.get("withdraw_target", 0))
                cur_bal = int(target_user.get("balance", 0))
                send_message(
                    dep["uid"],
                    format_deposit_success_msg(amt, bonus, wager_target, cur_bal, code),
                )
            save_data(data)
            send_message(chat_id, f"✅ Đã duyệt nạp <code>{code}</code> (tổng cộng: <b>{_fmt_dot(total_credit)}</b>).")
            notify_group_deposit_success(str(dep.get("uid", "")), amt, bonus, wager_target, cur_bal, code)
        else:
            reason_text = " ".join(args[1:]).strip() if len(args) > 1 else ""
            dep["status"] = "rejected"
            if reason_text:
                dep["reason"] = reason_text
                dep["reason_at"] = datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S")
            save_data(data)
            dep_uid = str(dep.get("uid", "")).strip()
            if dep_uid.isdigit():
                reason_line = f"\n• Lý do: <b>{reason_text}</b>" if reason_text else ""
                send_message(int(dep_uid), f"🚫 Đơn nạp <code>{code}</code> đã bị từ chối.{reason_line}")
            send_message(chat_id, f"🚫 Đã từ chối nạp <code>{code}</code>.")
        return True

    if cmd in ("/duyetrut", "/tuchoirut"):
        wd = data.setdefault("withdraws", {}).get(code)
        if not wd or wd.get("status") != "pending":
            send_message(chat_id, "❌ Không tìm thấy đơn rút chờ duyệt.")
            return True
        wd_uid = str(wd.get("uid"))
        target_user = users.get(wd_uid)
        amt = int(wd.get("amount", 0))
        fee = int(wd.get("fee", 0))
        rec_amt = int(wd.get("receive", amt - fee))
        bank = wd.get("bank") if isinstance(wd.get("bank"), dict) else {}
        if cmd == "/duyetrut":
            wd["status"] = "approved"
            if isinstance(target_user, dict):
                ensure_user_fields(target_user)
                target_user["total_withdraw"] = int(target_user.get("total_withdraw", 0)) + amt
                cur_bal = int(target_user.get("balance", 0))
                send_message(wd_uid, format_withdraw_approved_msg(wd_uid, cur_bal, rec_amt, amt, fee, bank, code))
            save_data(data)
            send_message(chat_id, f"✅ Đã duyệt rút <code>{code}</code>.")
            notify_group_withdraw_success(wd_uid, rec_amt)
        else:
            reason_text = " ".join(args[1:]).strip() if len(args) > 1 else ""
            wd["status"] = "rejected"
            if reason_text:
                wd["reason"] = reason_text
                wd["reason_at"] = datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S")
            if isinstance(target_user, dict):
                ensure_user_fields(target_user)
                target_user["balance"] = int(target_user.get("balance", 0)) + amt
                reason_line = f"\n• Lý do: <b>{reason_text}</b>" if reason_text else ""
                send_message(wd_uid, f"🚫 Đơn rút <code>{code}</code> bị từ chối, đã hoàn <b>{_fmt_dot(amt)}</b>.{reason_line}")
            save_data(data)
            send_message(chat_id, f"🚫 Đã từ chối rút <code>{code}</code> và hoàn tiền.")
        return True

    return False


def send_top_menu(data: dict, chat_id, uid: str, user: dict) -> None:
    ensure_user_fields(user)
    now_str = _today_dmy()
    users_dict = data.get("users", {})
    ranked = []
    for u_id, u_info in users_dict.items():
        if isinstance(u_info, dict):
            ensure_user_fields(u_info)
            ranked.append((str(u_id), int(u_info.get("bet_today", 0))))
    ranked.sort(key=lambda x: x[1], reverse=True)
    rank_lines = []
    for i in range(10):
        icon = _rank_emoji(i)
        if i < len(ranked) and ranked[i][1] > 0:
            _, b_val = ranked[i]
            rank_lines.append(f"{icon} Top {i + 1}: <b>{_fmt_dot(b_val)}</b>")
        else:
            rank_lines.append(f"{icon} Top {i + 1}: <i>Chưa có</i>")
    my_bet = int(user.get("bet_today", 0))
    if my_bet > 0:
        pos = next((idx + 1 for idx, (u_id, _) in enumerate(ranked) if u_id == str(uid)), None)
        my_rank = f"Top {pos}" if pos else "Chưa xếp hạng"
    else:
        my_rank = "Chưa có cược hôm nay"
    send_message(
        chat_id,
        f"🔥 <b>TOP CƯỢC NGÀY {now_str}</b> 🔥\n\n"
        + "\n".join(rank_lines)
        + f"\n\n📌 Thứ hạng của bạn: <b>{my_rank}</b>",
    )


def send_top_deposit_menu(data: dict, chat_id) -> None:
    users_dict = data.get("users", {})
    ranked = [
        (str(u_id), int(u_info.get("total_deposit", 0)))
        for u_id, u_info in users_dict.items()
        if isinstance(u_info, dict) and int(u_info.get("total_deposit", 0)) > 0
    ]
    ranked.sort(key=lambda x: x[1], reverse=True)
    lines = [
        f"{_rank_emoji(i)} <code>{_mask_uid(ranked[i][0])}</code>: <b>{_fmt_dot(ranked[i][1])}</b>"
        for i in range(min(10, len(ranked)))
    ] or ["<i>Chưa có dữ liệu</i>"]
    send_message(chat_id, "💎 <b>BXH TỔNG NẠP</b>\n\n" + "\n".join(lines))


def send_top_withdraw_menu(data: dict, chat_id) -> None:
    users_dict = data.get("users", {})
    ranked = [
        (str(u_id), int(u_info.get("total_withdraw", 0)))
        for u_id, u_info in users_dict.items()
        if isinstance(u_info, dict) and int(u_info.get("total_withdraw", 0)) > 0
    ]
    ranked.sort(key=lambda x: x[1], reverse=True)
    lines = [
        f"{_rank_emoji(i)} <code>{_mask_uid(ranked[i][0])}</code>: <b>{_fmt_dot(ranked[i][1])}</b>"
        for i in range(min(10, len(ranked)))
    ] or ["<i>Chưa có dữ liệu</i>"]
    send_message(chat_id, "💸 <b>BXH TỔNG RÚT</b>\n\n" + "\n".join(lines))


def send_referral_menu(chat_id, uid: str, user: dict) -> None:
    ensure_user_fields(user)
    invite_link = f"https://t.me/{REF_BOT_USERNAME}?start={uid}"
    share_msg = urllib.parse.quote(f"Tham gia @{REF_BOT_USERNAME} cùng mình: {invite_link}")
    share_url = f"https://t.me/share/url?url={urllib.parse.quote(invite_link)}&text={share_msg}"

    text = (
        f"<b>GIỚI THIỆU BẠN — @{REF_BOT_USERNAME}</b>\n\n"
        f"➡️ Link mời: <code>{invite_link}</code>\n\n"
        f"🌸 Hoa hồng đệ tử: <b>2%</b> tiền cược thua đệ (không HH nạp)\n\n"
        f"👥 Số đệ tử: <b>{len(user.get('referrals', []))}</b> | Hợp lệ event: <b>{int(user.get('valid_event_refs', 0))}</b>\n\n"
        f"Hoa hồng hôm nay: <b>{_fmt_dot(user.get('ref_commission_today', 0))}</b>\n"
        f"Tổng hoa hồng: <b>{_fmt_dot(user.get('ref_commission_total', 0))}</b>\n"
        f"🎁 Có thể nhận: <b>{_fmt_dot(user.get('ref_claimable', 0))}</b>\n"
        f"• Nhận tối thiểu: <b>{_fmt_dot(REF_MIN_CLAIM)}</b>"
    )
    markup = {
        "inline_keyboard": [
            [{"text": "Nhận hoa hồng", "callback_data": "ref:claim"}],
            [{"text": "Chia sẻ ngay", "url": share_url}],
            [{"text": "Rương đệ tử 28-58k", "callback_data": "ref:chest"}],
        ]
    }
    send_message_markup(chat_id, text, markup)


def send_event_interaction_menu(data: dict, chat_id, uid: str, user: dict, user_obj: dict | None = None) -> None:
    ensure_user_fields(user, user_obj)
    users_dict = data.get("users", {})
    entries = []
    for u_id, u_info in users_dict.items():
        if isinstance(u_info, dict):
            ensure_user_fields(u_info)
            label = (u_info.get("username") or u_info.get("name") or f"ID {u_id}").strip()
            entries.append((str(u_id), label, int(u_info.get("chat_msg_today", 0))))
    entries.sort(key=lambda x: x[2], reverse=True)

    rank_lines = []
    for i in range(10):
        badge = _rank_emoji(i) if i < 3 else f"<b>{i + 1}.</b>"
        rw = _fmt_vnd(EVENT_INTERACTION_REWARDS[i])
        if i < len(entries) and entries[i][2] > 0:
            _, u_label, cnt = entries[i]
            rank_lines.append(f"{badge} <b>{u_label}</b> · <b>{cnt}</b> tin · 🎁 <b>{rw}</b>")
        else:
            rank_lines.append(f"{badge} <i>Chưa có</i> · <b>0</b> tin · 🎁 <b>{rw}</b>")

    my_cnt = int(user.get("chat_msg_today", 0))
    if my_cnt > 0:
        pos = next((idx + 1 for idx, (u_id, _, _) in enumerate(entries) if u_id == str(uid)), len(entries) + 1)
        my_rank_line = f"#{pos} · <b>{my_cnt}</b> tin"
    else:
        my_rank_line = f"Chưa xếp hạng · <b>{my_cnt}</b> tin"

    send_message(
        chat_id,
        "🏆 <b>TOP TƯƠNG TÁC HÔM NAY</b>\n\n"
        "📌 Tính theo số tin nhắn hợp lệ trong nhóm bot tương tác.\n\n"
        "1️⃣ Top 1 · <b>50.000đ</b>\n"
        "2️⃣ Top 2 · <b>30.000đ</b>\n"
        "3️⃣ Top 3 · <b>20.000đ</b>\n"
        "🏅 Top 4 · <b>10.000đ</b>\n"
        "🎖 Top 5–10 · <b>5.000đ</b>\n\n"
        "⏱ Xếp hạng và chốt thưởng theo ngày.\n"
        "📋 <b>Xếp hạng nhóm hiện tại</b>\n"
        + "\n".join(rank_lines)
        + f"\n\n🐒 Thứ hạng hiện tại của bạn: <b>{my_rank_line}</b>",
    )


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


def _parse_tx_amount(token: str, balance: int, max_bet_limit: int = TX_MAX_BET) -> int | None:
    raw = token.strip().lower().replace(" ", "")
    if raw in ("max", "all"):
        cap = min(max(0, int(balance)), int(max_bet_limit))
        return cap if cap >= TX_MIN_BET else -1

    m = re.fullmatch(r"(\d+(?:[.,]\d+)?)([km])", raw)
    if m:
        num_str, unit = m.groups()
        if "." in num_str and "," in num_str:
            val_float = float(num_str.replace(".", "").replace(",", "."))
        elif "," in num_str:
            p = num_str.split(",")
            val_float = float(num_str.replace(",", "")) if (len(p) == 2 and len(p[1]) == 3) else float(num_str.replace(",", "."))
        elif "." in num_str:
            p = num_str.split(".")
            val_float = float(num_str.replace(".", "")) if (len(p) == 2 and len(p[1]) == 3 and int(p[0]) >= 1) else float(num_str)
        else:
            val_float = float(num_str)
        return int(round(val_float * (1_000 if unit == "k" else 1_000_000)))

    cleaned = raw.replace(".", "").replace(",", "")
    return int(cleaned) if cleaned.isdigit() else None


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



def _bet_display_name(spec: dict) -> str:
    btype = str(spec.get("type", "")).upper()
    target = spec.get("target")
    if btype == "T":
        return "Tài"
    if btype == "X":
        return "Xỉu"
    if btype == "C":
        return "Chẵn"
    if btype == "L":
        return "Lẻ"
    if btype == "XIEN" and target:
        return f"Xiên {target}"
    if btype == "D1" and target:
        return f"D1 {target}"
    if btype == "D2" and target:
        return f"D2 {target}"
    if btype == "D3" and target:
        return f"D3 {target}"
    return str(spec.get("label", btype))


def _bet_rate_and_payout(spec: dict, amt: int) -> tuple[str, int]:
    btype = str(spec.get("type", "")).upper()
    target = spec.get("target")
    is_cl2 = bool(spec.get("is_cl2", False))
    if btype in ("T", "X", "C", "L"):
        mult = 2.3 if is_cl2 else 1.92
    elif btype == "XIEN":
        mult = 3.0
    elif btype == "D1":
        mult = 5.0
    elif btype == "D2":
        mult = 10.0
    elif btype == "D3":
        mult = float(D3_MULTIPLIERS.get(int(target), 7)) if target else 7.0
    else:
        mult = 1.92
    rate_str = f"x{int(mult)}" if float(mult).is_integer() else f"x{mult}"
    win_amt = int(round(amt * mult))
    return rate_str, win_amt


def start_new_bcr_round(data: dict, chat_id) -> None:
    set_group_chat_locked(chat_id, False)
    bcr = ensure_bcr(data)
    bcr["phase"] = "betting"
    bcr["round_start_ts"] = int(time.time())
    bcr["announced_marks"] = []
    bcr["bets"] = []
    save_data(data)

    sess = bcr["session"]
    text = (
        f"👍 <b>Bắt đầu nhận cược • Phiên #{sess}</b>\n"
        f"💰 Min {_fmt_dot(BCR_MIN_BET)} · Max/ng {_fmt_dot(BCR_MAX_PER_USER)} · Max/cửa {_fmt_dot(BCR_MAX_PER_SIDE)}\n"
        "🔥 <b>CỬA CƯỢC</b>\n"
        "🔴 Cái C | 🔵 Con P\n"
        "🟡 Hòa H\n"
        "Mỗi phiên tối đa 2 cửa trong C/P/H（cùng cửa được cộng thêm）\n"
        "🔮 <b>Long Bảo</b>\n"
        "🔴🐉 Long Cái LC\n"
        "🔵🐉 Long Con LP\n"
        "Bên chọn thắng · cách biệt 4–9 điểm mới ăn\n"
        "🪙 <b>Lệch đúng</b>\n"
        "🔴 LC4–LC9 · 🔵 LP4–LP9\n"
        "Đúng số mới ăn · gõ dính LC8 5K（khác LC 5K）\n"
        "✅ <b>Cách cược</b>\n"
        "C 5000 · LC 10000 · LC8 5K · H max\n"
        "💡 /sd Số dư · /bxh BXH · /bxhn Nạp · /bxhr Rút · /help Luật"
    )
    bot_nap_link = f"https://t.me/{REF_BOT_USERNAME}?start=nap"
    markup = {
        "inline_keyboard": [
            [{"text": "💰 Nạp tiền", "url": bot_nap_link}, {"text": "💸 Rút tiền", "url": f"https://t.me/{REF_BOT_USERNAME}"}],
            [{"text": "📜 Lịch sử phiên", "url": HISTORY_CHANNEL_LINK}],
        ]
    }
    send_message_markup(chat_id, text, markup)


def handle_bcr_bet(data: dict, chat_id, uid: str, user: dict, text: str, reply_to_msg_id: int | None = None) -> bool:
    parts = text.strip().split()
    if len(parts) < 2:
        return False
    raw_side = parts[0].upper()
    if raw_side in ("CÁI", "CAI"):
        side = "C"
    elif raw_side == "CON":
        side = "P"
    elif raw_side in ("HÒA", "HOA"):
        side = "H"
    elif raw_side in ("C", "P", "H", "LC", "LP"):
        side = raw_side
    elif re.fullmatch(r"L[CP][4-9]", raw_side):
        side = raw_side
    else:
        return False

    bcr = ensure_bcr(data)
    if bcr.get("phase") != "betting":
        send_message(chat_id, "Hiện chưa có phiên Baccarat mở cược.", reply_to_message_id=reply_to_msg_id)
        return True

    ensure_user_fields(user)
    bal = int(user.get("balance", 0))
    amt = _parse_tx_amount(parts[1], bal, BCR_MAX_PER_USER)
    if amt is None:
        return False
    if amt == -1 or amt < BCR_MIN_BET:
        send_message(chat_id, f"❌ Cược tối thiểu là <b>{_fmt_dot(BCR_MIN_BET)}</b>.", reply_to_message_id=reply_to_msg_id)
        return True
    if bal < amt:
        send_message(chat_id, f"❌ Số dư không đủ! Hiện có: <b>{_fmt_dot(bal)}</b>.", reply_to_message_id=reply_to_msg_id)
        return True

    if side in ("C", "P", "H"):
        existing_cph = {b["side"] for b in bcr["bets"] if str(b.get("uid")) == uid and b.get("side") in ("C", "P", "H")}
        if side not in existing_cph and len(existing_cph) >= 2:
            send_message(chat_id, "❌ Mỗi phiên tối đa 2 cửa trong C/P/H.", reply_to_message_id=reply_to_msg_id)
            return True

    bet_code = "".join(random.choices("ABCDEFGHJKLMNPQRSTUVWXYZ0123456789", k=15))
    user["balance"] = bal - amt
    record_wager(user, amt)
    bcr["bets"].append({"code": bet_code, "uid": uid, "side": side, "amount": amt})
    save_data(data)

    side_labels = {"C": "🔴 Cái", "P": "🔵 Con", "H": "🟡 Hòa", "LC": "🔴🐉 Long Cái", "LP": "🔵🐉 Long Con"}
    disp_side = side_labels.get(side, f"🪙 {side}")
    rate = 2.10 if side in ("C", "P") else (8.0 if side == "H" else (4.0 if side in ("LC", "LP") else 10.0))
    max_win = int(round(amt * rate))
    msg = (
        f"✅ Đặt thành công — Phiên #{bcr['session']}\n\n"
        f"⚡️ ID：<code>{_mask_uid_bcr(uid)}</code>\n"
        f"{disp_side} · <b>{_fmt_dot(amt)}</b>\n"
        f"💲 Tỷ lệ x{rate:.2f} · Max thắng <b>{_fmt_dot(max_win)}</b>\n\n"
        f"📎 Mã：<code>{bet_code}</code>"
    )
    send_message(chat_id, msg, reply_to_message_id=reply_to_msg_id)
    return True


def settle_bcr_round(data: dict, chat_id) -> None:
    set_group_chat_locked(chat_id, True)
    bcr = ensure_bcr(data)
    sess = int(bcr["session"])
    bets = bcr.get("bets", [])

    if not bets:
        send_message(
            chat_id,
            f"🏁 <b>Phiên #{sess} — Đã chốt</b>\n\n"
            "<i>Phiên này chưa có cược</i>\n\n"
            "🎲 Ngừng nhận cược, chuẩn bị đổ Baccarat!",
        )
    else:
        send_message(chat_id, f"🏁 <b>Phiên #{sess} — Đã chốt</b>\n🎲 Ngừng nhận cược, chuẩn bị đổ Baccarat!")

    send_message(chat_id, f"🎲 Phiên #{sess} — Đang đổ 🔵 Con......")
    c_dice = [send_dice_value(chat_id, "🎲") for _ in range(3)]
    time.sleep(0.5)
    send_message(chat_id, f"🎲 Phiên #{sess} — Đang đổ 🔴 Cái......")
    b_dice = [send_dice_value(chat_id, "🎲") for _ in range(3)]

    c_pts = sum(c_dice) % 10
    b_pts = sum(b_dice) % 10
    diff = abs(b_pts - c_pts)

    if b_pts > c_pts:
        winner = "C"
        res_line = f"🔴 Cái thắng · lệch <b>{diff}</b>"
    elif c_pts > b_pts:
        winner = "P"
        res_line = f"🔵 Con thắng · lệch <b>{diff}</b>"
    else:
        winner = "H"
        res_line = "🟡 Hòa (bằng điểm)"

    users = data.setdefault("users", {})
    total_win = 0
    total_lose = 0
    pot_add = 0
    bcr_player_summaries: dict[str, dict] = {}

    for bet in bets:
        b_uid = str(bet.get("uid", ""))
        u_info = users.get(b_uid)
        stake = int(bet.get("amount", 0))
        side = bet.get("side", "")
        won = False
        mult = 0.0

        if winner == "H":
            if side == "H":
                won = True
                mult = 8.0
        elif side == winner:
            won = True
            mult = 2.10
        elif side == "LC" and winner == "C" and 4 <= diff <= 9:
            won = True
            mult = 4.0
        elif side == "LP" and winner == "P" and 4 <= diff <= 9:
            won = True
            mult = 4.0
        elif side == f"LC{diff}" and winner == "C":
            won = True
            mult = 10.0
        elif side == f"LP{diff}" and winner == "P":
            won = True
            mult = 10.0

        payout = int(round(stake * mult)) if (won and mult > 0) else 0
        if won and mult > 0:
            total_win += payout
            if isinstance(u_info, dict):
                ensure_user_fields(u_info)
                u_info["balance"] = int(u_info.get("balance", 0)) + payout
        else:
            total_lose += stake
            pot_add += int(stake * 0.05)
            if isinstance(u_info, dict):
                ensure_user_fields(u_info)
                u_info["loss_today"] = int(u_info.get("loss_today", 0)) + stake
                u_info["loss_week"] = int(u_info.get("loss_week", 0)) + stake

        p_sum = bcr_player_summaries.setdefault(b_uid, {"bets": [], "payout": 0, "stake": 0})
        p_sum["bets"].append({
            "code": bet.get("code", f"BCR{sess}"),
            "side": side,
            "amount": stake,
            "status": "Thắng" if (won and mult > 0) else "Thua",
        })
        p_sum["payout"] += payout
        p_sum["stake"] += stake

    bcr["pot"] = int(bcr.get("pot", 2_339_925)) + pot_add
    history = bcr.setdefault("history", [])
    history.append({"session": sess, "winner": winner, "diff": diff})
    bcr["history"] = history[-20:]
    bcr["session"] = sess + 1
    bcr["bets"] = []
    bcr["phase"] = "idle"
    save_data(data)

    icon_map = {"C": "🔴", "P": "🔵", "H": "🟡"}
    hist_icons = " ".join(icon_map.get(h["winner"], "🟡") for h in bcr["history"][-7:])
    hist_diffs = " ".join(str(h["diff"]) for h in bcr["history"][-7:])

    c_str = " ".join(str(x) for x in c_dice)
    b_str = " ".join(str(x) for x in b_dice)
    if winner == "P":
        bcr_verdict_short = f"Con thắng · lệch {diff}"
    elif winner == "C":
        bcr_verdict_short = f"Cái thắng · lệch {diff}"
    else:
        bcr_verdict_short = "Hòa"

    for p_uid, p_sum in bcr_player_summaries.items():
        if not p_uid.isdigit():
            continue
        p_user = users.get(p_uid)
        cur_bal = int(p_user.get("balance", 0)) if isinstance(p_user, dict) else 0
        cur_vip = float(p_user.get("vip_points", 0.0)) if isinstance(p_user, dict) else 0.0
        vip_gain_bcr = round(p_sum["stake"] / 300_000, 2)
        if vip_gain_bcr <= 0 and p_sum["stake"] > 0:
            vip_gain_bcr = 0.01
        bet_blocks = []
        for b_item in p_sum["bets"]:
            bet_blocks.append(
                f"Mã cược：<code>{b_item['code']}</code>\n"
                f"Đặt cược：<b>{b_item['side']}　{_fmt_dot(b_item['amount'])}</b>\n"
                f"Trạng thái：<b>{b_item['status']}</b>"
            )
        hoan_van = int(round(p_sum["stake"] * 0.004))
        bet_today_val = int(p_user.get("bet_today", 0)) if isinstance(p_user, dict) else 0
        hoan_today = int(round(bet_today_val * 0.004))
        dm_bcr_text = (
            "🎉 <b>Kết quả</b>\n\n"
            f"⚡️ ID：<code>{p_uid}</code>\n\n"
            "Sảnh：Mu88  🟡🔴🔵 <b>Baccarat Xúc Xắc</b>\n"
            f"Kỳ：<b>#{sess}</b>\n"
            f"Kết quả：<b>Con {c_str} → {c_pts} · Cái {b_str} → {b_pts} · {bcr_verdict_short}</b>\n\n"
            + "\n\n".join(bet_blocks)
            + "\n\n"
            f"Tổng trả thưởng：<b>{_fmt_dot(p_sum['payout'])}</b>\n"
            f"Ví TK：<b>{_fmt_dot(cur_bal)}</b>\n"
            f"⭐️ Kỳ này +{_fmt_comma_dec(vip_gain_bcr)} điểm VIP (hiện có {_fmt_comma_dec(cur_vip)} điểm)\n"
            f"🎁 Ván này hoàn cược +{_fmt_dot(hoan_van)} · hôm nay chờ nhận {_fmt_dot(hoan_today)}"
        )
        send_message(int(p_uid), dm_bcr_text)
        time.sleep(0.03)

    send_message(
        chat_id,
        f"🎉 <b>Kết quả phiên #{sess}</b>\n\n"
        f"🔵 Con <code>[{c_str}]</code> → <b>{c_pts}</b>\n"
        f"🔴 Cái <code>[{b_str}]</code> → <b>{b_pts}</b>\n"
        f"{res_line}\n\n"
        f"• Tổng thắng: <b>{_fmt_dot(total_win)}</b>\n"
        f"• Tổng thua: <b>{_fmt_dot(total_lose)}</b>\n"
        f"• Cộng hũ: <b>+{_fmt_dot(pot_add)}</b>\n"
        f"• Hũ hiện tại: <b>{_fmt_dot(bcr['pot'])}</b>\n\n"
        f"📊 <b>7 phiên gần nhất</b>\n{hist_icons}\n{hist_diffs}",
    )


def start_new_tx_round(data: dict, chat_id) -> None:
    set_group_chat_locked(chat_id, False)
    tx = ensure_tx(data)
    now_ts = int(time.time())
    session_id = int(tx["session"])
    tx["phase"] = "betting"
    tx["round_start_ts"] = now_ts
    tx["announced_marks"] = []
    tx["bets"] = []
    tx["cai"] = None
    tx["lucky_number"] = None
    tx["lucky_reward"] = 0
    tx["lucky_claimed_by"] = []
    save_data(data)

    text = (
        f"🎲 <b>{TX_BRAND_HEADER}</b>\n"
        f"📣 <b>Xin mời đặt cược phiên XX #{session_id}</b>\n"
        f"⏱ Thời gian: <b>{ROUND_DURATION_SEC}s</b> | Min: <b>{_fmt_dot(TX_MIN_BET)}</b> | Max mỗi bên: <b>{_fmt_dot(TX_MAX_BET)}</b> (Tân Thủ max: <b>{_fmt_dot(NEWBIE_MAX_BET)}</b>)\n\n"
        "📌 <b>Cách chơi: [Cửa cược] [số tiền]</b>\n"
        "🔵 Tài: <code>T</code> | 🔴 Xỉu: <code>X</code> | ⚪ Chẵn: <code>C</code> | ⚫ Lẻ: <code>L</code>\n"
        "🎭 Ẩn danh thường: <code>TT/XX/CC/LL</code>\n"
        "🔥 <code>T2/X2/C2/L2</code> trả <b>x2.3</b>: thua tổng khi 3 XX <b>9/10/11/12</b> điểm\n"
        "🥷 Ẩn danh CLTX2: <code>TT2/XX2/CC2/LL2</code>\n"
        "🎯 <code>D1 [mặt]</code> x5: đoán viên đầu, VD <code>D1 4 20000</code>\n"
        "🎯 <code>D2 [2 mặt]</code> x10: đoán viên 1 và 2 đúng thứ tự, VD <code>D2 46 20000</code>\n"
        "🎯 <code>D3 [tổng]</code>: 9/10/11/12 x7; 8/13 x9; 7/14 x12; 6/15 x15; 5/16 x18; 4/17 x25; 3/18 x30\n"
        "💎 Xiên <code>TC/CT/TL/LT/XC/CX/XL/LX</code> trả <b>x3</b>\n\n"
        "✅ VD: <code>T 50000</code> hoặc <code>T 100k</code>"
    )
    bot_deep_link = f"https://t.me/{REF_BOT_USERNAME}"
    send_message_markup(
        chat_id,
        text,
        {
            "inline_keyboard": [
                [
                    {"text": "Vào bot chơi", "url": bot_deep_link},
                    {"text": "📜 Lịch sử phiên", "url": HISTORY_CHANNEL_LINK},
                ]
            ]
        },
    )


def handle_tx_bet(data: dict, chat_id, uid: str, user: dict, text: str, chat_type: str = "private", reply_to_msg_id: int | None = None) -> bool:
    parts = text.strip().split()
    if len(parts) < 2:
        return False
    head = parts[0].upper()
    if head not in BASIC_ALIASES and head not in XIEN_ALIASES and head not in ("D1", "D2", "D3"):
        return False

    tx = ensure_tx(data)
    now_ts = int(time.time())
    if tx.get("phase") != "betting" or (
        int(tx.get("round_start_ts", 0)) > 0 and (now_ts - int(tx["round_start_ts"])) >= ROUND_DURATION_SEC
    ):
        send_message(chat_id, "Hiện chưa có phiên mở cược.", reply_to_message_id=reply_to_msg_id if chat_type in ("group", "supergroup") else None)
        return True

    ensure_user_fields(user)
    sync_tan_thu_status(user)
    bal = int(user.get("balance", 0))
    user_is_tan_thu = is_tan_thu(user)
    max_bet_limit = NEWBIE_MAX_BET if user_is_tan_thu else TX_MAX_BET

    already_bet_session = sum(
        int(b.get("amount", 0))
        for b in tx.get("bets", [])
        if str(b.get("uid", "")) == str(uid)
    )
    remain_cap = max(0, max_bet_limit - already_bet_session)
    if already_bet_session >= max_bet_limit:
        send_message(
            chat_id,
            "Bạn Đã Đặt Tối Đa Phiên Này",
            reply_to_message_id=reply_to_msg_id if chat_type in ("group", "supergroup") else None,
        )
        return True

    effective_max = remain_cap
    spec = None

    def _reject_bet(amt_val: int | None) -> bool:
        if amt_val is None:
            return False
        if amt_val == -1 or amt_val < TX_MIN_BET:
            send_message(
                chat_id,
                f"❌ Cược tối thiểu là <b>{_fmt_dot(TX_MIN_BET)}</b>.",
                reply_to_message_id=reply_to_msg_id if chat_type in ("group", "supergroup") else None,
            )
            return True
        if already_bet_session + amt_val > max_bet_limit:
            send_message(
                chat_id,
                "Bạn Đã Đặt Tối Đa Phiên Này",
                reply_to_message_id=reply_to_msg_id if chat_type in ("group", "supergroup") else None,
            )
            return True
        return False

    if head in BASIC_ALIASES and len(parts) == 2:
        code, hidden, is_cl2 = BASIC_ALIASES[head]
        amt = _parse_tx_amount(parts[1], bal, effective_max)
        if _reject_bet(amt):
            return True
        if amt is None:
            return False
        spec = {"type": code, "target": None, "hidden": hidden, "is_cl2": is_cl2, "amount": amt, "label": head}

    elif head in XIEN_ALIASES and len(parts) == 2:
        amt = _parse_tx_amount(parts[1], bal, effective_max)
        if _reject_bet(amt):
            return True
        if amt is None:
            return False
        spec = {"type": "XIEN", "target": XIEN_ALIASES[head], "hidden": False, "is_cl2": False, "amount": amt, "label": head}

    elif head == "D1" and len(parts) == 3 and parts[1] in {"1", "2", "3", "4", "5", "6"}:
        amt = _parse_tx_amount(parts[2], bal, effective_max)
        if _reject_bet(amt):
            return True
        if amt is None:
            return False
        spec = {"type": "D1", "target": parts[1], "hidden": False, "is_cl2": False, "amount": amt, "label": f"D1 {parts[1]}"}

    elif head == "D2" and len(parts) == 3 and re.fullmatch(r"[1-6]{2}", parts[1]):
        amt = _parse_tx_amount(parts[2], bal, effective_max)
        if _reject_bet(amt):
            return True
        if amt is None:
            return False
        spec = {"type": "D2", "target": parts[1], "hidden": False, "is_cl2": False, "amount": amt, "label": f"D2 {parts[1]}"}

    elif head == "D3" and len(parts) == 3 and parts[1].isdigit() and 3 <= int(parts[1]) <= 18:
        amt = _parse_tx_amount(parts[2], bal, effective_max)
        if _reject_bet(amt):
            return True
        if amt is None:
            return False
        spec = {"type": "D3", "target": parts[1], "hidden": False, "is_cl2": False, "amount": amt, "label": f"D3 {parts[1]}"}

    else:
        return False

    amt = int(spec["amount"])
    if bal < amt:
        send_message(
            chat_id,
            f"❌ Số dư không đủ! Hiện có: <b>{_fmt_dot(bal)}</b>.",
            reply_to_message_id=reply_to_msg_id if chat_type in ("group", "supergroup") else None,
        )
        return True

    bet_code = "".join(random.choices("ABCDEFGHJKLMNPQRSTUVWXYZ0123456789", k=15))
    user["balance"] = bal - amt
    vip_gain = record_wager(user, amt)
    tx["bets"].append({
        "code": bet_code,
        "uid": uid, "name": user.get("name", "Người chơi"),
        "type": spec["type"], "target": spec["target"],
        "hidden": spec["hidden"], "is_cl2": spec["is_cl2"],
        "amount": amt, "label": spec["label"],
        "vip_gain": vip_gain,
    })
    save_data(data)

    side_name = _bet_display_name(spec)
    rate_str, win_amt = _bet_rate_and_payout(spec, amt)
    amt_fmt = _fmt_dot(amt)
    win_fmt = _fmt_dot(win_amt)
    sess_id = tx["session"]

    if chat_type in ("group", "supergroup"):
        group_msg = (
            f"✅ Đặt thành công — Phiên #{sess_id}\n\n"
            f"🎯 {side_name} · <b>{amt_fmt}</b>\n"
            f"💲 Tỷ lệ {rate_str} · Thắng <b>{win_fmt}</b>\n\n"
            f"📎 Mã：<code>{bet_code}</code>"
        )
        send_message(chat_id, group_msg, reply_to_message_id=reply_to_msg_id)
    else:
        bot_msg = (
            f"✅ Đặt thành công — Phiên #{sess_id}\n\n"
            f"Ẩn Danh · <code>{_mask_uid(uid)}</code>\n"
            f"🎯 {side_name} · <b>{amt_fmt}</b>\n"
            f"💲 Tỷ lệ {rate_str} · Thắng <b>{win_fmt}</b>\n\n"
            f"📎 Mã：<code>{bet_code}</code>"
        )
        send_message(chat_id, bot_msg, reply_to_message_id=reply_to_msg_id)
        if _has_valid_group_chat():
            send_message(GROUP_CHAT_ID, bot_msg)
    return True


def _build_cau_bar(history: list[dict], limit: int = 12) -> str:
    recent = history[-limit:]
    if not recent:
        return "<i>Chưa có dữ liệu cầu</i>"
    tx_row = "".join("🔵" if int(h.get("total", 0)) >= 11 else "🔴" for h in recent)
    cl_row = "".join("⚫" if int(h.get("total", 0)) % 2 == 0 else "⚪" for h in recent)
    return f"{tx_row}\n{cl_row}"


def _build_12_chart(history: list[dict]) -> str:
    return _build_cau_bar(history, limit=12)



def settle_tx_and_open_cai(data: dict, chat_id) -> None:
    set_group_chat_locked(chat_id, True)
    tx = ensure_tx(data)
    now_ts = int(time.time())
    session_id = int(tx["session"])
    bets = tx.get("bets", [])

    tai_sum = sum(int(b.get("amount", 0)) for b in bets if b.get("type") == "T")
    xiu_sum = sum(int(b.get("amount", 0)) for b in bets if b.get("type") == "X")
    chan_sum = sum(int(b.get("amount", 0)) for b in bets if b.get("type") == "C")
    le_sum = sum(int(b.get("amount", 0)) for b in bets if b.get("type") == "L")

    send_message(
        chat_id,
        f"🔒 <b>Đã khóa chat nhóm để mở bát phiên #{session_id}!</b>\n"
        f"🎲 <b>{TX_BRAND_HEADER}</b>\n"
        f"🛑 <b>Hết thời gian đặt cược phiên #{session_id}</b>\n"
        f"🔵 TÀI: <b>{_fmt_dot(tai_sum)}</b>\n"
        f"🔴 XỈU: <b>{_fmt_dot(xiu_sum)}</b>\n\n"
        f"⚪ CHẴN: <b>{_fmt_dot(chan_sum)}</b>\n"
        f"⚫ LẺ: <b>{_fmt_dot(le_sum)}</b>",
    )
    send_message(chat_id, f"💥 <b>Bắt đầu tung XX phiên #{session_id}</b> — <i>{TX_BRAND_HEADER}</i>")

    dice = _roll_dice_with_motion(chat_id, session_id, tx.get("rig_mode"), bets)
    total = sum(dice)
    verdict = "TÀI" if total >= 11 else "XỈU"
    parity = "LẺ" if (total % 2 == 1) else "CHẴN"
    dice_str = " ".join(str(d) for d in dice)

    # Chỉ gửi đúng định dạng 2 dòng vào nhóm/kênh lịch sử (@mu88lichsu)
    publish_history_only(session_id, dice)

    users = data.setdefault("users", {})
    total_win = 0
    total_lose = 0
    pot_add = 0
    player_summaries: dict[str, dict] = {}
    winner_uids: list[str] = []
    win_bet_labels: dict[str, str] = {}

    for bet in bets:
        b_uid = str(bet.get("uid", ""))
        u_info = users.get(b_uid)
        stake = int(bet.get("amount", 0))
        btype = bet.get("type")
        target = bet.get("target")
        is_cl2 = bool(bet.get("is_cl2", False))
        label = bet.get("label") or str(btype)
        bet_code = bet.get("code") or ""
        vip_gain = float(bet.get("vip_gain", round(stake / 300_000, 2)))

        won = False
        mult = 0.0
        if btype == "T":
            won = total >= 11
            mult = 2.3 if (is_cl2 and total not in (9, 10, 11, 12)) else (1.9 if not is_cl2 else 0.0)
        elif btype == "X":
            won = total <= 10
            mult = 2.3 if (is_cl2 and total not in (9, 10, 11, 12)) else (1.9 if not is_cl2 else 0.0)
        elif btype == "C":
            won = (total % 2 == 0)
            mult = 2.3 if (is_cl2 and total not in (9, 10, 11, 12)) else (1.9 if not is_cl2 else 0.0)
        elif btype == "L":
            won = (total % 2 == 1)
            mult = 2.3 if (is_cl2 and total not in (9, 10, 11, 12)) else (1.9 if not is_cl2 else 0.0)
        elif btype == "XIEN":
            if target == "TC":
                won = (total >= 11) and (total % 2 == 0)
            elif target == "TL":
                won = (total >= 11) and (total % 2 == 1)
            elif target == "XC":
                won = (total <= 10) and (total % 2 == 0)
            elif target == "XL":
                won = (total <= 10) and (total % 2 == 1)
            mult = 3.0
        elif btype == "D1" and target:
            won = dice[0] == int(target)
            mult = 5.0
        elif btype == "D2" and target and len(str(target)) == 2:
            won = (dice[0] == int(str(target)[0])) and (dice[1] == int(str(target)[1]))
            mult = 10.0
        elif btype == "D3" and target:
            s_t = int(target)
            won = total == s_t
            mult = float(D3_MULTIPLIERS.get(s_t, 0))

        summary = player_summaries.setdefault(
            b_uid, {"stake": 0, "payout": 0, "vip_gain": 0.0, "codes": [], "bet_lines": []}
        )
        summary["stake"] += stake
        summary["vip_gain"] = round(summary["vip_gain"] + vip_gain, 2)
        if bet_code:
            summary["codes"].append(bet_code)
        summary["bet_lines"].append(f"{label}　{_fmt_dot(stake)}")

        if won and mult > 0:
            payout = int(round(stake * mult))
            total_win += payout
            summary["payout"] += payout
            if b_uid and b_uid not in winner_uids:
                winner_uids.append(b_uid)
                side_disp = {"T": "TÀI", "X": "XỈU", "C": "CHẴN", "L": "LẺ"}.get(str(btype).upper(), str(label))
                win_bet_labels[b_uid] = f"{side_disp} {_fmt_dot(stake)}"
            if isinstance(u_info, dict):
                ensure_user_fields(u_info)
                u_info["balance"] = int(u_info.get("balance", 0)) + payout
                u_info["win_streak"] = int(u_info.get("win_streak", 0)) + 1
                u_info["lose_streak"] = 0
        else:
            total_lose += stake
            pot_add += int(stake * 0.05)
            if isinstance(u_info, dict):
                ensure_user_fields(u_info)
                u_info["lose_streak"] = int(u_info.get("lose_streak", 0)) + 1
                u_info["win_streak"] = 0
                u_info["loss_today"] = int(u_info.get("loss_today", 0)) + stake
                u_info["loss_week"] = int(u_info.get("loss_week", 0)) + stake
                record_ref_loss_commission(data, u_info, stake)

    tx["pot"] = int(tx.get("pot", 500_000)) + pot_add

    jackpot_notice = ""
    if dice in ([1, 1, 1], [6, 6, 6]):
        jackpot_pool = int(tx.get("pot", 500_000))
        dice_code = " ".join(str(x) for x in dice)
        if winner_uids and jackpot_pool > 0:
            payout_pool = int(jackpot_pool * 0.30)
            share = payout_pool // len(winner_uids)
            actual_paid = share * len(winner_uids)
            rank_lines = []
            for idx, r_uid in enumerate(winner_uids, start=1):
                r_user = users.get(r_uid)
                if isinstance(r_user, dict):
                    ensure_user_fields(r_user)
                    r_user["balance"] = int(r_user.get("balance", 0)) + share
                bet_desc = win_bet_labels.get(r_uid, verdict)
                rank_lines.append(f"{idx}. <code>{_mask_uid(r_uid)}</code> | {bet_desc} | +<b>{_fmt_dot(share)}</b>")
            tx["pot"] = max(0, jackpot_pool - actual_paid)
            pin_res = send_message(
                chat_id,
                f"🔥 <b>Nổ hũ Vàng {dice_code}</b> 🔥\n"
                + "\n".join(rank_lines)
                + f"\n💰 Quỹ trả hũ: <b>{_fmt_dot(payout_pool)}</b>\n"
                f"🏆 Đã trả: <b>{_fmt_dot(actual_paid)}</b>\n"
                f"💎 Số tiền trong hũ còn lại: <b>{_fmt_dot(tx['pot'])}</b>",
            )
            if isinstance(pin_res, dict):
                pin_chat_message(chat_id, pin_res.get("message_id"))
            jackpot_notice = (
                f"\n\n💥🎰 <b>NỔ HŨ BÃO {dice_code}!</b> Đã chia 30% hũ (<b>{_fmt_dot(actual_paid)}</b>) cho <b>{len(winner_uids)}</b> người cược thắng."
            )
        else:
            pin_res = send_message(
                chat_id,
                f"🔥 <b>Nổ hũ Vàng {dice_code}</b> 🔥\n"
                f"• Không có người cược thắng ở phiên này\n"
                f"💰 Quỹ trả hũ: <b>0</b>\n"
                f"🏆 Đã trả: <b>0</b>\n"
                f"💎 Số tiền trong hũ còn lại: <b>{_fmt_dot(tx['pot'])}</b>",
            )
            if isinstance(pin_res, dict):
                pin_chat_message(chat_id, pin_res.get("message_id"))
            jackpot_notice = (
                f"\n\n💥🎰 <b>NỔ HŨ BÃO {dice_code}!</b> Không có người cược thắng, giữ nguyên hũ <b>{_fmt_dot(tx['pot'])}</b>."
            )

    history = tx.setdefault("history", [])
    history.append({"session": session_id, "dice": dice, "total": total, "verdict": verdict, "parity": parity})
    tx["history"] = history[-30:]

    lucky_num = random.randint(0, 99)
    lucky_reward = random.randint(10_000, 30_000)
    tx["lucky_number"] = lucky_num
    tx["lucky_reward"] = lucky_reward
    tx["lucky_claimed_by"] = []

    next_session = session_id + 1
    tx["session"] = next_session
    tx["bets"] = []
    tx["phase"] = "cai_window"
    tx["cai_end_ts"] = now_ts + CAI_WINDOW_SEC
    save_data(data)

    for p_uid, p_sum in player_summaries.items():
        if not p_uid.isdigit():
            continue
        p_user = users.get(p_uid)
        cur_bal = int(p_user.get("balance", 0)) if isinstance(p_user, dict) else 0
        cur_vip = float(p_user.get("vip_points", 0.0)) if isinstance(p_user, dict) else 0.0
        payout_total = int(p_sum["payout"])
        stake_total = int(p_sum["stake"])
        net_delta = payout_total - stake_total if payout_total > 0 else -stake_total
        if isinstance(p_user, dict):
            p_user["last_tx_result"] = {"session": session_id, "delta": net_delta}
        status_label = "Thắng" if payout_total > 0 else "Thua"
        codes_str = ", ".join(p_sum["codes"]) if p_sum["codes"] else f"TX{session_id}"
        bets_str = ", ".join(p_sum["bet_lines"])
        vip_gain_str = _fmt_comma_dec(float(p_sum["vip_gain"]))
        cur_vip_str = _fmt_comma_dec(cur_vip)

        dm_text = (
            "🎉 <b>Kết quả</b>\n\n"
            f"⚡️ ID：<code>{p_uid}</code>\n\n"
            f"Sảnh：{TX_BRAND_HEADER} | 🎲🎲🎲 Câu lạc bộ Tài Xỉu\n"
            f"Kỳ：<b>#{session_id}</b>\n"
            f"Mã cược：<code>{codes_str}</code>\n"
            f"Đặt cược：<b>{bets_str}</b>\n"
            f"Kết quả：<b>{dice_str} tổng {total}</b>\n"
            f"Trạng thái：<b>{status_label}</b>\n\n"
            f"Tổng trả thưởng：<b>{_fmt_dot(payout_total)}</b>\n"
            f"Ví TK：<b>{_fmt_dot(cur_bal)}</b>\n"
            f"⭐️ Kỳ này +{vip_gain_str} điểm VIP (hiện có {cur_vip_str} điểm)"
        )
        send_message(int(p_uid), dm_text)
        time.sleep(0.03)

    bot_nap_link = f"https://t.me/{REF_BOT_USERNAME}?start=nap"
    bot_home_link = f"https://t.me/{REF_BOT_USERNAME}"
    markup = {
        "inline_keyboard": [
            [{"text": "Nạp tiền", "url": bot_nap_link}, {"text": "Vào bot Mu88 - Săn Game", "url": bot_home_link}],
            [{"text": "📜 Lịch sử phiên", "url": HISTORY_CHANNEL_LINK}],
        ]
    }
    send_message_markup(
        chat_id,
        f"🎲 <b>{TX_BRAND_HEADER}</b>\n"
        f"<b>Kết quả XX phiên #{session_id}</b>\n\n"
        f"<b>{dice_str} ➡️ {verdict} {parity}</b>\n"
        f"🎯 Tổng điểm xúc xắc: <b>{total}</b> (3-18)\n\n"
        f"• Tổng thắng: <b>{_fmt_dot(total_win)}</b>\n"
        f"• Tổng thua: <b>{_fmt_dot(total_lose)}</b>\n"
        f"• Cộng hũ: <b>+{_fmt_dot(pot_add)}</b>\n"
        f"• Hũ hiện tại: <b>{_fmt_dot(tx['pot'])}</b>"
        f"{jackpot_notice}\n\n"
        f"📊 <b>Thống kê 12 phiên gần nhất:</b>\n{_build_12_chart(tx['history'])}",
        markup,
    )
    send_message(
        chat_id,
        f"🍀 <b>Con số may mắn của phiên này: {lucky_num:02d}</b>\n"
        f"🎁 Tiền thưởng: <b>{_fmt_dot(lucky_reward)}</b>\n"
        f"Nếu 2 số cuối ID của bạn trùng số may mắn thì chat lệnh <code>/nhanthuong</code> để nhận.",
    )
    send_message(
        chat_id,
        f"👑 <b>Còn {CAI_WINDOW_SEC}s để LÀM CÁI phiên #{next_session}</b>\n\n"
        f"✅ <code>/lamcai [số tiền]</code> ({_fmt_dot(MIN_CAI_AMOUNT)} - {_fmt_dot(MAX_CAI_AMOUNT)})\n"
        f"⚠️ Khi làm CÁI hệ thống sẽ tạm giữ số tiền tương ứng (2x số tiền làm cái làm giới hạn trả thưởng phiên).",
    )


def handle_lamcai(data: dict, chat_id, uid: str, user: dict, args: list[str]) -> None:
    tx = ensure_tx(data)
    if tx.get("phase") != "cai_window" or int(time.time()) > int(tx.get("cai_end_ts", 0)):
        send_message(chat_id, "❌ Hiện không trong thời gian <b>10s LÀM CÁI</b>.")
        return
    if tx.get("cai") is not None:
        send_message(chat_id, "❌ Đã có người nhận làm cái phiên này.")
        return
    if not args:
        send_message(chat_id, f"❌ Dùng: <code>/lamcai [số tiền]</code> ({_fmt_dot(MIN_CAI_AMOUNT)} - {_fmt_dot(MAX_CAI_AMOUNT)})")
        return
    raw = args[0].replace(".", "").replace(",", "").strip()
    if not raw.isdigit():
        send_message(chat_id, "❌ Số tiền làm cái không hợp lệ.")
        return
    amt = int(raw)
    if amt < MIN_CAI_AMOUNT or amt > MAX_CAI_AMOUNT:
        send_message(chat_id, f"❌ Tiền làm cái phải từ <b>{_fmt_dot(MIN_CAI_AMOUNT)}</b> đến <b>{_fmt_dot(MAX_CAI_AMOUNT)}</b>.")
        return
    ensure_user_fields(user)
    bal = int(user.get("balance", 0))
    if bal < amt:
        send_message(chat_id, "❌ Số dư không đủ để làm cái.")
        return
    user["balance"] = bal - amt
    tx["cai"] = {"uid": uid, "name": user.get("name", "Người chơi"), "amount": amt, "cap": amt * 2}
    save_data(data)
    send_message(
        chat_id,
        f"👑 <b>{user.get('name', 'Người chơi')}</b> đã nhận làm cái với <b>{_fmt_dot(amt)}</b> (giới hạn trả thưởng: <b>{_fmt_dot(amt * 2)}</b>).",
    )


def handle_nhanthuong(data: dict, chat_id, uid: str, user: dict) -> None:
    tx = ensure_tx(data)
    lucky_num = tx.get("lucky_number")
    reward = int(tx.get("lucky_reward", 0))
    claimed = tx.setdefault("lucky_claimed_by", [])
    if lucky_num is None or reward <= 0:
        send_message(chat_id, "❌ Hiện chưa có số may mắn khả dụng.")
        return
    last_two = str(uid)[-2:].zfill(2)
    target_two = f"{int(lucky_num):02d}"
    if last_two != target_two:
        send_message(chat_id, f"❌ 2 số cuối ID của bạn (<code>{last_two}</code>) không trùng số may mắn <code>{target_two}</code>.")
        return
    if uid in claimed:
        send_message(chat_id, "❌ Bạn đã nhận thưởng số may mắn của phiên này rồi.")
        return
    ensure_user_fields(user)
    claimed.append(uid)
    user["balance"] = int(user.get("balance", 0)) + reward
    save_data(data)
    send_message(chat_id, f"🍀 Chúc mừng 2 số cuối ID trùng <code>{target_two}</code>! Bạn nhận <b>{_fmt_dot(reward)}</b>.")


def _send_tx_countdown_mark(data: dict, chat_id, mark: int) -> None:
    tx = ensure_tx(data)
    bets = tx.get("bets", [])

    tai_sum = sum(int(b.get("amount", 0)) for b in bets if b.get("type") == "T")
    xiu_sum = sum(int(b.get("amount", 0)) for b in bets if b.get("type") == "X")
    chan_sum = sum(int(b.get("amount", 0)) for b in bets if b.get("type") == "C")
    le_sum = sum(int(b.get("amount", 0)) for b in bets if b.get("type") == "L")

    send_message(
        chat_id,
        f"⏱ Còn {mark} giây phiên #{tx['session']}\n"
        f"🔵 TÀI: <b>{_fmt_dot(tai_sum)}</b>\n"
        f"🔴 XỈU: <b>{_fmt_dot(xiu_sum)}</b>\n\n"
        f"⚪ CHẴN: <b>{_fmt_dot(chan_sum)}</b>\n"
        f"⚫ LẺ: <b>{_fmt_dot(le_sum)}</b>",
    )


def tick_tx_scheduler(data: dict) -> None:
    tx = ensure_tx(data)
    chat_id = GROUP_CHAT_ID
    if not _has_valid_group_chat():
        return

    now_ts = int(time.time())
    phase = tx.get("phase", "idle")

    if phase == "idle":
        start_new_tx_round(data, chat_id)
        return

    if phase == "betting":
        start_ts = int(tx.get("round_start_ts", 0))
        if start_ts <= 0:
            tx["round_start_ts"] = now_ts
            return
        elapsed = now_ts - start_ts
        sec_left = ROUND_DURATION_SEC - elapsed
        announced = tx.setdefault("announced_marks", [])
        triggered = False
        for mark in (40, 20, 10):
            if sec_left <= mark and mark not in announced:
                announced.append(mark)
                _send_tx_countdown_mark(data, chat_id, mark)
                triggered = True
        if triggered:
            save_data(data)
        if elapsed >= ROUND_DURATION_SEC:
            settle_tx_and_open_cai(data, chat_id)
        return

    if phase == "cai_window":
        cai_end = int(tx.get("cai_end_ts", 0))
        if now_ts >= cai_end:
            start_new_tx_round(data, chat_id)


def tick_bcr_scheduler(data: dict) -> None:
    if not _has_valid_bcr_chat():
        return
    bcr = ensure_bcr(data)
    chat_id = BCR_GROUP_CHAT_ID
    now_ts = int(time.time())
    phase = bcr.get("phase", "idle")

    if phase == "idle":
        start_new_bcr_round(data, chat_id)
        return

    if phase == "betting":
        elapsed = now_ts - int(bcr.get("round_start_ts", now_ts))
        sec_left = BCR_ROUND_DURATION_SEC - elapsed
        announced = bcr.setdefault("announced_marks", [])
        for mark in (40, 20, 10):
            if sec_left <= mark and mark not in announced:
                announced.append(mark)
                tip = "Còn ít giây — đặt nhanh!" if mark == 10 else "Nhanh tay đặt cược!"
                send_message(chat_id, f"⏰ Còn <b>{mark} giây</b>\n\n💡 {tip}")
                save_data(data)
        if elapsed >= BCR_ROUND_DURATION_SEC:
            settle_bcr_round(data, chat_id)


def send_admin_emoji_menu(data: dict, chat_id) -> None:
    em = data.get("custom_emojis") if isinstance(data.get("custom_emojis"), dict) else {}
    keys = list(DEFAULT_ICONS.keys())
    rows = []
    row = []
    for k in keys:
        mark = "✅" if em.get(k) else "⬜"
        row.append({"text": f"{mark} {k}", "callback_data": f"adm_em:pick:{k}"})
        if len(row) == 3:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    rows.append([{"text": "🗑 Xóa 1 key", "callback_data": "adm_em:del_menu"}, {"text": "🔄 Làm mới", "callback_data": "adm_em:menu"}])
    send_message_markup(
        chat_id,
        "✨ <b>BẢNG ĐỔI EMOJI PREMIUM (ADMIN)</b>\n"
        "1. Bấm vào nút <b>key</b> muốn đổi.\n"
        "2. Gửi hoặc <b>Reply</b> 1 tin nhắn có icon Premium (hoặc dán ID). Bot tự lưu ngay!",
        {"inline_keyboard": rows},
    )


def _try_apply_pending_emoji(msg: dict, data: dict, uid: str, user_obj: dict, text: str) -> bool:
    if not is_admin(user_obj):
        return False
    pending_key = data.get("admin_pending_emoji_key")
    pending_uid = str(data.get("admin_pending_emoji_uid") or "")
    if not pending_key or pending_uid != str(uid):
        return False
    if text.startswith("/") or text in ("✨ Đổi Emoji Premium",):
        return False

    eid, fb = _extract_first_custom_emoji(msg.get("reply_to_message"))
    if not eid:
        eid, fb = _extract_first_custom_emoji(msg)
    if not eid:
        m = re.search(r"\b(\d{10,25})\b", text or "")
        if m:
            eid = m.group(1)
    if not eid:
        return False

    key_e = str(pending_key).strip().lower()
    if key_e not in DEFAULT_ICONS:
        return False
    data.setdefault("custom_emojis", {})[key_e] = eid
    if fb:
        data.setdefault("custom_icons", dict(DEFAULT_ICONS))[key_e] = fb
    data["admin_pending_emoji_key"] = None
    data["admin_pending_emoji_uid"] = None
    save_data(data)
    chat_id = msg.get("chat", {}).get("id")
    if chat_id:
        send_message(
            chat_id,
            f"✅ Đã lưu <code>{key_e}</code> → <code>{eid}</code>",
        )
        send_admin_emoji_menu(data, chat_id)
    return True


def handle_callback(cq: dict, data: dict) -> None:
    cb_id = cq.get("id")
    cb_data = cq.get("data", "")
    msg = cq.get("message", {})
    chat_id = msg.get("chat", {}).get("id")
    chat_type = msg.get("chat", {}).get("type", "private")
    from_user = cq.get("from", {})

    answer_callback(cb_id, "")
    if not chat_id:
        return

    if cb_data.startswith("adm_em:"):
        if not is_admin(from_user):
            return
        parts_e = cb_data.split(":", 2)
        action_e = parts_e[1] if len(parts_e) > 1 else "menu"
        if action_e == "menu":
            send_admin_emoji_menu(data, chat_id)
            return
        if action_e == "pick" and len(parts_e) == 3:
            k_pick = parts_e[2].strip().lower()
            if k_pick in DEFAULT_ICONS:
                data["admin_pending_emoji_key"] = k_pick
                data["admin_pending_emoji_uid"] = str(from_user.get("id", ""))
                save_data(data)
                cur_eid = (data.get("custom_emojis") or {}).get(k_pick, "Chưa có")
                send_message(
                    chat_id,
                    f"🎯 Đang chọn đổi <code>{k_pick}</code> (ID hiện tại: <code>{cur_eid}</code>).\n"
                    "Hãy gửi hoặc <b>Reply</b> 1 icon Premium (hoặc gửi ID số) ngay bây giờ.",
                )
            return
        if action_e == "del_menu":
            em = data.get("custom_emojis") if isinstance(data.get("custom_emojis"), dict) else {}
            if not em:
                send_message(chat_id, "ℹ️ Chưa có key nào được gán custom emoji.")
                return
            rows_d = [[{"text": f"❌ {k}", "callback_data": f"adm_em:del:{k}"}] for k in sorted(em.keys())]
            rows_d.append([{"text": "‹ Quay lại", "callback_data": "adm_em:menu"}])
            send_message_markup(chat_id, "Chọn key muốn xóa custom emoji:", {"inline_keyboard": rows_d})
            return
        if action_e == "del" and len(parts_e) == 3:
            k_del = parts_e[2].strip().lower()
            em = data.setdefault("custom_emojis", {})
            if k_del in em:
                del em[k_del]
                save_data(data)
                send_message(chat_id, f"✅ Đã xóa custom emoji của <code>{k_del}</code>.")
            send_admin_emoji_menu(data, chat_id)
            return

    if cb_data.startswith("adm_dep:") or cb_data.startswith("adm_wd:"):
        if not is_admin(from_user):
            return
        parts = cb_data.split(":", 2)
        if len(parts) != 3:
            return
        kind, action, code = parts
        users = data.setdefault("users", {})

        if kind == "adm_dep":
            dep = data.setdefault("deposits", {}).get(code)
            if not isinstance(dep, dict) or dep.get("status") != "pending":
                send_message(chat_id, f"⚠️ Đơn nạp <code>{code}</code> đã được xử lý trước đó.")
                return
            target_user = users.get(str(dep.get("uid")))
            if action == "ok":
                dep["status"] = "approved"
                amt = int(dep.get("amount", 0))
                bonus = int(dep.get("bonus", round(amt * DEPOSIT_BONUS_RATE)))
                total_credit = amt + bonus
                wager_target = 0
                cur_bal = 0
                if isinstance(target_user, dict):
                    ensure_user_fields(target_user)
                    target_user["balance"] = int(target_user.get("balance", 0)) + total_credit
                    apply_deposit_wager_req(target_user, amt)
                    wager_target = int(target_user.get("withdraw_target", 0))
                    cur_bal = int(target_user.get("balance", 0))
                    send_message(
                        dep["uid"],
                        format_deposit_success_msg(amt, bonus, wager_target, cur_bal, code),
                    )
                save_data(data)
                send_message(chat_id, f"✅ Đã duyệt nạp <code>{code}</code> (tổng cộng: <b>{_fmt_dot(total_credit)}</b>).")
                notify_group_deposit_success(str(dep.get("uid", "")), amt, bonus, wager_target, cur_bal, code)
            else:
                dep["status"] = "rejected"
                save_data(data)
                send_message(chat_id, f"🚫 Đã từ chối nạp <code>{code}</code>.")
                if dep.get("uid"):
                    send_message(dep["uid"], f"🚫 Đơn nạp <code>{code}</code> đã bị từ chối.")
            return

        if kind == "adm_wd":
            wd = data.setdefault("withdraws", {}).get(code)
            if not isinstance(wd, dict) or wd.get("status") != "pending":
                send_message(chat_id, f"⚠️ Đơn rút <code>{code}</code> đã được xử lý trước đó.")
                return
            wd_uid = str(wd.get("uid"))
            target_user = users.get(wd_uid)
            amt = int(wd.get("amount", 0))
            fee = int(wd.get("fee", 0))
            rec_amt = int(wd.get("receive", amt - fee))
            bank = wd.get("bank") if isinstance(wd.get("bank"), dict) else {}
            if action == "ok":
                wd["status"] = "approved"
                if isinstance(target_user, dict):
                    ensure_user_fields(target_user)
                    target_user["total_withdraw"] = int(target_user.get("total_withdraw", 0)) + amt
                    cur_bal = int(target_user.get("balance", 0))
                    send_message(wd_uid, format_withdraw_approved_msg(wd_uid, cur_bal, rec_amt, amt, fee, bank, code))
                save_data(data)
                send_message(chat_id, f"✅ Đã duyệt rút <code>{code}</code>.")
                notify_group_withdraw_success(wd_uid, rec_amt)
            else:
                wd["status"] = "rejected"
                if isinstance(target_user, dict):
                    ensure_user_fields(target_user)
                    target_user["balance"] = int(target_user.get("balance", 0)) + amt
                    send_message(wd_uid, f"🚫 Đơn rút <code>{code}</code> bị từ chối, hoàn <b>{_fmt_dot(amt)}</b>.")
                save_data(data)
                send_message(chat_id, f"🚫 Đã từ chối rút <code>{code}</code>.")
            return

    if cb_data.startswith("acc:"):
        uid, user = ensure_user(data, from_user)
        action = cb_data.split(":", 1)[1]

        if action == "ls_nap":
            deps = [
                d for d in data.get("deposits", {}).values()
                if isinstance(d, dict) and str(d.get("uid")) == str(uid)
            ][-10:]
            if not deps:
                send_message(chat_id, "📈 <b>LỊCH SỬ NẠP TIỀN</b>\n• Bạn chưa có đơn nạp nào.")
                return
            lines = [
                f"• <code>{d.get('code', '')}</code> | <b>{_fmt_vnd(int(d.get('amount', 0)))}</b> | <b>{d.get('status', '')}</b>"
                for d in reversed(deps)
            ]
            send_message(chat_id, "📈 <b>LỊCH SỬ NẠP TIỀN (10 ĐƠN GẦN NHẤT)</b>\n" + "\n".join(lines))
            return

        if action == "ls_rut":
            wds = [
                w for w in data.get("withdraws", {}).values()
                if isinstance(w, dict) and str(w.get("uid")) == str(uid)
            ][-10:]
            if not wds:
                send_message(chat_id, "📉 <b>LỊCH SỬ RÚT TIỀN</b>\n• Bạn chưa có đơn rút nào.")
                return
            lines = [
                f"• <code>{w.get('code', '')}</code> | <b>{_fmt_vnd(int(w.get('amount', 0)))}</b> | <b>{w.get('status', '')}</b>"
                for w in reversed(wds)
            ]
            send_message(chat_id, "📉 <b>LỊCH SỬ RÚT TIỀN (10 ĐƠN GẦN NHẤT)</b>\n" + "\n".join(lines))
            return

        if action in ("ls_choi", "ls_tx"):
            tx = ensure_tx(data)
            hist = tx.get("history", [])
            if not hist:
                send_message(chat_id, f"📊 <b>CẦU {TX_BRAND_HEADER}</b>\n• Chưa có dữ liệu cầu nào.")
                return
            send_message(chat_id, f"📊 <b>CẦU 12 PHIÊN GẦN NHẤT ({TX_BRAND_HEADER}):</b>\n{_build_12_chart(hist)}")
            return

        if action == "nhap_code":
            send_message(chat_id, "🎁 <b>NHẬP GIFTCODE</b>\n• Gõ lệnh: <code>nhap code [mã]</code> hoặc <code>/giftcode [mã]</code>")
            return

        if action == "mua_code":
            send_muagift_guide(chat_id)
            return

        if action == "nhan_thuong":
            send_reward_center(chat_id, uid, user)
            return

        if action == "menu":
            send_account_menu(chat_id, uid, user)
            return

        if action in ("claim_hc_day", "claim_ht_day", "claim_hc_week", "claim_ht_week"):
            key_map = {
                "claim_hc_day": ("pending_hc_day", "Hoàn cược ngày"),
                "claim_ht_day": ("pending_ht_day", "Hoàn thua ngày"),
                "claim_hc_week": ("pending_hc_week", "Hoàn cược tuần"),
                "claim_ht_week": ("pending_ht_week", "Hoàn thua tuần"),
            }
            p_key, p_label = key_map[action]
            amt_claim = int(user.get(p_key, 0))
            if amt_claim <= 0:
                send_message(chat_id, f"❌ Hiện không có khoản <b>{p_label}</b> đã chốt nào.")
                return
            user[p_key] = 0
            user["pending_reward_amount"] = (
                int(user.get("pending_hc_day", 0))
                + int(user.get("pending_ht_day", 0))
                + int(user.get("pending_hc_week", 0))
                + int(user.get("pending_ht_week", 0))
            )
            user["balance"] = int(user.get("balance", 0)) + amt_claim
            save_data(data)
            send_message(chat_id, f"✅ Đã nhận <b>{_fmt_vnd(amt_claim)}</b> ({p_label})! Số dư: <b>{_fmt_dot(user['balance'])}</b>")
            return

        if action == "claim_reward":
            pending = int(user.get("pending_reward_amount", 0))
            if pending <= 0:
                send_message(chat_id, "❌ Hiện không có khoản thưởng đã chốt nào.")
                return
            user["pending_reward_amount"] = 0
            user["balance"] = int(user.get("balance", 0)) + pending
            save_data(data)
            send_message(chat_id, f"✅ Đã nhận <b>{_fmt_vnd(pending)}</b> thưởng! Số dư: <b>{_fmt_dot(user['balance'])}</b>")
            return

        if action == "chuyen_tien":
            send_message(
                chat_id,
                "💸 <b>CHUYỂN TIỀN</b>\n"
                f"• Tối thiểu: <b>{_fmt_dot(TRANSFER_MIN_AMOUNT)}</b> | Tối đa: <b>{_fmt_dot(TRANSFER_MAX_AMOUNT)}</b>\n"
                "• Phí giao dịch: <b>3%</b>\n"
                "• Cú pháp: <code>/chuyen [user_id_nhận] [số_tiền]</code>",
            )
            return

        if action == "vip":
            send_vip_menu(chat_id, user)
            return

        if action == "fan_cung":
            handle_fan_cung_check(data, chat_id, uid, user, from_user)
            return

        if action == "tich_luy":
            send_tich_luy_menu(data, chat_id, uid, user)
            return

        if action == "ket_sat":
            handle_ket_sat(data, chat_id, uid, user, "gui", [])
            return

    if cb_data.startswith("game:"):
        gkey = cb_data.split(":", 1)[1]
        if gkey == "tx_san_hu":
            send_message_markup(chat_id, TX_SAN_HU_TEXT, {"inline_keyboard": [[{"text": "Chơi Ngay", "url": GROUP_LINK}]]})
            return
        guide = GAME_GUIDES.get(gkey)
        if guide:
            if gkey == "tx_tranh_ba":
                play_url = _get_tranh_ba_play_url()
                if play_url:
                    btn = {"text": "➡️ Play", "web_app": {"url": play_url}} if play_url.startswith("https://") else {"text": "➡️ Play", "url": play_url}
                    send_message_markup(chat_id, guide, {"inline_keyboard": [[btn]]})
                    return
            send_message(chat_id, guide)
        return

    if cb_data == "menu:nap":
        if is_deposit_maintenance(data) and not is_admin(from_user):
            notify_deposit_maintenance(chat_id)
            return
        send_deposit_menu(chat_id, data, from_user)
        return

    if cb_data == "nap_usd:menu":
        uid, user = ensure_user(data, from_user)
        send_usd_deposit_menu(chat_id, uid, user, data, from_user)
        return

    if cb_data == "nap_card:menu":
        send_card_deposit_menu(chat_id, data, from_user)
        return

    if cb_data.startswith("nap_card_type:"):
        telco_key = cb_data.split(":", 1)[1].strip().upper()
        send_card_type_detail(chat_id, telco_key)
        return

    if cb_data.startswith("nap_card_amt:"):
        parts_c = cb_data.split(":")
        if len(parts_c) == 3 and parts_c[2].isdigit():
            telco_key = parts_c[1].strip().upper()
            amt_val = int(parts_c[2])
            uid, user = ensure_user(data, from_user)
            user["card_state"] = {"telco": telco_key, "amount": amt_val}
            save_data(data)
            info = CARD_TYPES.get(telco_key, {"label": telco_key})
            send_message(
                chat_id,
                f"🎫 Đã chọn <b>{info['label']} {_fmt_vnd(amt_val)}</b>.\n"
                "Vui lòng gửi 1 dòng theo mẫu: <code>số_seri mã_thẻ</code>",
            )
        return

    if cb_data.startswith("nap:"):
        if is_deposit_maintenance(data) and not is_admin(from_user):
            notify_deposit_maintenance(chat_id)
            return
        if chat_type in ("group", "supergroup"):
            return
        raw_amt = cb_data.split(":", 1)[1]
        if raw_amt.isdigit():
            create_deposit_order(data, chat_id, from_user, int(raw_amt))
        return

    if cb_data == "wd:erc20":
        uid, user = ensure_user(data, from_user)
        addr = str(user.get("erc20_wallet") or "").strip()
        send_message(
            chat_id,
            f"💵 <b>RÚT VÍ USD (ERC20)</b>\n\n"
            f"• Mạng: <b>ERC20</b> (chỉ hỗ trợ địa chỉ <code>0x...</code>)\n"
            f"• Tỷ giá tham chiếu: <b>{_fmt_dot(USDT_RATE)}đ / 1 USDT</b>\n"
            f"• Ví đã lưu: <code>{addr or 'Chưa cài'}</code>\n\n"
            f"• Lưu ví: <code>/caidatvi [địa_chỉ_ERC20]</code>\n"
            f"• Rút ngay: <code>/ruterc20 [số_tiền_VNĐ] [địa_chỉ_ERC20]</code>",
        )
        return

    if cb_data.startswith("ref:"):
        uid, user = ensure_user(data, from_user)
        action = cb_data.split(":", 1)[1]
        if action == "claim":
            claimable = int(user.get("ref_claimable", 0))
            if claimable < REF_MIN_CLAIM:
                send_message(chat_id, f"❌ Hoa hồng có thể nhận tối thiểu là <b>{_fmt_dot(REF_MIN_CLAIM)}</b>.")
                return
            user["balance"] = int(user.get("balance", 0)) + claimable
            user["ref_claimable"] = 0
            save_data(data)
            send_message(chat_id, f"✅ Đã nhận <b>{_fmt_dot(claimable)}</b> hoa hồng!")
        elif action == "chest":
            valid_cnt = int(user.get("valid_event_refs", 0))
            claimed_cnt = int(user.get("claimed_ref_chests", 0))
            if max(0, valid_cnt - claimed_cnt) <= 0:
                send_message(chat_id, f"📦 Rương đệ tử khả dụng: <b>0</b> (Đệ hợp lệ: <b>{valid_cnt}</b>)")
                return
            rw = random.randint(28_000, 58_000)
            user["claimed_ref_chests"] = claimed_cnt + 1
            user["balance"] = int(user.get("balance", 0)) + rw
            save_data(data)
            send_message(chat_id, f"🎉 Bạn mở rương nhận <b>{_fmt_dot(rw)}</b>!")
        return

    if cb_data == "tx:history":
        tx = ensure_tx(data)
        hist = tx.get("history", [])
        if not hist:
            send_message(chat_id, f"🎲 <b>{TX_BRAND_HEADER}</b>\n📊 Chưa có dữ liệu cầu nào.")
            return
        send_message(chat_id, f"🎲 <b>{TX_BRAND_HEADER}</b>\n📊 <b>Cầu 12 phiên gần nhất:</b>\n\n{_build_12_chart(hist)}")


def handle_message(msg: dict, data: dict) -> None:
    chat = msg.get("chat", {})
    chat_id = chat.get("id")
    chat_type = chat.get("type", "private")
    msg_id = msg.get("message_id")
    user_obj = msg.get("from", {})
    if not chat_id or not user_obj:
        return

    uid, user = ensure_user(data, user_obj)
    text = (msg.get("text") or "").strip()
    if not text:
        return

    if _is_bcr_chat(chat_id, chat_type):
        if text.startswith("/"):
            cmd = text.split()[0].lower().split("@")[0]
            if cmd == "/mophienbcr" and is_admin(user_obj):
                start_new_bcr_round(data, chat_id)
            elif cmd == "/sd":
                send_message(
                    chat_id,
                    f"👍 Ví Mu88：<b>{_fmt_dot(user.get('balance', 0))}</b>",
                    reply_to_message_id=msg_id,
                )
            elif cmd == "/bxh":
                send_top_menu(data, chat_id, uid, user)
            elif cmd == "/bxhn":
                send_top_deposit_menu(data, chat_id)
            elif cmd == "/bxhr":
                send_top_withdraw_menu(data, chat_id)
            elif cmd == "/help":
                send_help(chat_id, False)
            return
        handle_bcr_bet(data, chat_id, uid, user, text, reply_to_msg_id=msg_id)
        return

    lower = text.lower()
    if lower in ("đổi emoji premium", "✨ đổi emoji premium"):
        if is_admin(user_obj):
            send_admin_emoji_menu(data, chat_id)
        return
    if _try_apply_pending_emoji(msg, data, uid, user_obj, text):
        return
    record_group_interaction(data, chat_type, uid, user, text, user_obj)

    if lower in ("danh sách game", "🎲 danh sách game"):
        send_game_list_menu(chat_id, data)
        return
    if lower in ("tài khoản", "👤 tài khoản"):
        send_account_menu(chat_id, uid, user)
        return
    if lower in ("nạp tiền", "💳 nạp tiền"):
        if is_deposit_maintenance(data) and not is_admin(user_obj):
            notify_deposit_maintenance(chat_id)
            return
        if chat_type in ("group", "supergroup"):
            send_message_markup(
                chat_id,
                "💳 Vui lòng bấm nút bên dưới để vào bot nạp tiền:",
                {"inline_keyboard": [[{"text": "💳 Vào bot nạp tiền", "url": f"https://t.me/{REF_BOT_USERNAME}?start=nap"}]]},
            )
            return
        send_deposit_menu(chat_id, data, user_obj)
        return
    if lower in ("rút tiền", "💸 rút tiền"):
        send_withdraw_menu(chat_id, uid, user, data)
        return
    if lower in ("giới thiệu", "🤝 giới thiệu"):
        send_referral_menu(chat_id, uid, user)
        return
    if lower in ("đua top", "🔥 đua top"):
        send_top_menu(data, chat_id, uid, user)
        return
    if lower in ("event", "🏆 event"):
        send_event_interaction_menu(data, chat_id, uid, user, user_obj)
        return
    if lower in ("lệnh", "📖 lệnh"):
        send_help(chat_id, is_admin(user_obj))
        return
    if lower in ("tan thu", "tân thủ"):
        handle_nhan_tanthu(data, chat_id, uid, user)
        return

    if lower.startswith("mua code") or lower.startswith("muacode"):
        raw_rest = re.sub(r"^(?:mua\s*code|muacode)\b", "", text, flags=re.IGNORECASE).strip()
        handle_mua_code(data, chat_id, uid, user, raw_rest.split() if raw_rest else [])
        return

    if lower.startswith("nhap code") or lower.startswith("nhapcode"):
        raw_rest = re.sub(r"^(?:nhap\s*code|nhapcode)\b", "", text, flags=re.IGNORECASE).strip()
        handle_nhap_code(data, chat_id, uid, user, raw_rest.split() if raw_rest else [])
        return

    if text.startswith("/"):
        parts = text.split()
        cmd = parts[0].lower().split("@")[0]
        args = parts[1:]

        if cmd == "/setemoji" and is_admin(user_obj):
            key_e = args[0].strip().lower() if args else "withdraw"
            if key_e not in DEFAULT_ICONS:
                send_message(chat_id, f"❌ Key <code>{key_e}</code> không tồn tại.")
                return
            eid, fb = _extract_first_custom_emoji(msg.get("reply_to_message"))
            if not eid:
                eid, fb = _extract_first_custom_emoji(msg)
            if not eid:
                send_message(
                    chat_id,
                    "❌ Không thấy icon Premium. Hãy <b>Reply</b> tin nhắn có icon rồi gõ <code>/setemoji withdraw</code>.",
                )
                return
            data.setdefault("custom_emojis", {})[key_e] = eid
            if fb:
                data.setdefault("custom_icons", dict(DEFAULT_ICONS))[key_e] = fb
            save_data(data)
            send_message(
                chat_id,
                f"✅ Đã lưu <code>{key_e}</code> → <code>{eid}</code>",
            )
            return

        if cmd == "/setemojiall" and is_admin(user_obj):
            em_store = data.setdefault("custom_emojis", {})
            ic_store = data.setdefault("custom_icons", dict(DEFAULT_ICONS))
            updated: list[str] = []

            # Mode A: key=id pairs in args
            kv_pairs = [a for a in args if "=" in a]
            if kv_pairs:
                for tok in kv_pairs:
                    k, v = tok.split("=", 1)
                    k = k.strip().lower()
                    v = v.strip()
                    if k in DEFAULT_ICONS and v:
                        em_store[k] = v
                        updated.append(k)
            else:
                # Mode B: extract ordered custom emojis from reply or current message
                extracted = _extract_custom_emojis_list(msg.get("reply_to_message"))
                if not extracted:
                    extracted = _extract_custom_emojis_list(msg)
                if not extracted:
                    send_message(
                        chat_id,
                        "❌ Không thấy danh sách icon Premium. Hãy <b>Reply</b> tin nhắn chứa nhiều icon Premium rồi gõ <code>/setemojiall</code> hoặc gửi <code>/setemojiall game=ID account=ID</code>.",
                    )
                    return
                keys_order = [a.strip().lower() for a in args if a.strip().lower() in DEFAULT_ICONS] or list(DEFAULT_ICONS.keys())
                for k, (eid_i, fb_i) in zip(keys_order, extracted):
                    em_store[k] = eid_i
                    if fb_i:
                        ic_store[k] = fb_i
                    updated.append(k)

            save_data(data)
            send_message(
                chat_id,
                f"✅ Đã cập nhật <b>{len(updated)}</b> icon Premium: "
                + ", ".join(f"<code>{k}</code>" for k in updated[:20]),
            )
            return

        if handle_admin_commands(data, chat_id, user_obj, cmd, args):
            return

        if cmd == "/sd":
            send_message(
                chat_id,
                f"👍 Ví Mu88：<b>{_fmt_dot(user.get('balance', 0))}</b>",
                reply_to_message_id=msg_id if chat_type in ("group", "supergroup") else None,
            )
            return

        if cmd == "/start":
            if args and args[0].lower() == "nap":
                send_start_menu(chat_id, uid, user, chat_type)
                send_deposit_menu(chat_id, data, user_obj)
                return
            if args and args[0].isdigit():
                ref_uid = args[0]
                if ref_uid != uid and not user.get("referrer_id"):
                    ref_user = data.setdefault("users", {}).get(ref_uid)
                    if isinstance(ref_user, dict):
                        ensure_user_fields(ref_user)
                        user["referrer_id"] = ref_uid
                        if uid not in ref_user["referrals"]:
                            ref_user["referrals"].append(uid)
                        save_data(data)
            send_start_menu(chat_id, uid, user, chat_type)
            return

        if cmd in ("/help", "/menu"):
            send_help(chat_id, is_admin(user_obj))
            return
        if cmd == "/bxh":
            send_top_menu(data, chat_id, uid, user)
            return
        if cmd == "/cau":
            tx = ensure_tx(data)
            hist = tx.get("history", [])
            send_message(
                chat_id,
                f"🎲 <b>{TX_BRAND_HEADER}</b>\n📊 <b>Thống kê cầu ({min(len(hist), 12)} phiên gần nhất):</b>\n{_build_cau_bar(hist, 12)}",
                reply_to_message_id=msg_id if chat_type in ("group", "supergroup") else None,
            )
            return
        if cmd == "/bxhn":
            send_top_deposit_menu(data, chat_id)
            return
        if cmd == "/bxhr":
            send_top_withdraw_menu(data, chat_id)
            return
        if cmd == "/tanthu":
            handle_nhan_tanthu(data, chat_id, uid, user)
            return
        if cmd == "/baodanh":
            handle_fan_cung_check(data, chat_id, uid, user, user_obj)
            return
        if cmd == "/doidiemvip":
            handle_doidiemvip(data, chat_id, uid, user, args)
            return
        if cmd == "/muagift":
            handle_mua_gift(data, chat_id, uid, user, args)
            return
        if cmd == "/ref":
            send_referral_menu(chat_id, uid, user)
            return
        if cmd == "/muacode":
            handle_mua_code(data, chat_id, uid, user, args)
            return
        if cmd in ("/giftcode", "/nhapcode", "/code"):
            handle_nhap_code(data, chat_id, uid, user, args)
            return
        if cmd == "/ketgui":
            handle_ket_sat(data, chat_id, uid, user, "gui", args)
            return
        if cmd == "/ketrut":
            handle_ket_sat(data, chat_id, uid, user, "rut", args)
            return
        if cmd == "/chuyen":
            handle_chuyen_tien(data, chat_id, uid, user, args)
            return
        if cmd in ("/viettel", "/vinaphone", "/mobifone", "/garena", "/zing"):
            telco_key = cmd[1:].upper()
            if len(args) < 3:
                send_card_type_detail(chat_id, telco_key)
                return
            face_val = _parse_card_amount(args[0])
            if face_val is None:
                send_message(chat_id, f"❌ Mệnh giá không hợp lệ. VD: <code>{cmd} 50k số_seri mã_thẻ</code>")
                return
            create_card_deposit_order(data, chat_id, user_obj, telco_key, face_val, args[1].strip(), args[2].strip())
            return

        if cmd == "/nap":
            if is_deposit_maintenance(data) and not is_admin(user_obj):
                notify_deposit_maintenance(chat_id)
                return
            if chat_type in ("group", "supergroup"):
                send_message_markup(
                    chat_id,
                    "💳 Vui lòng bấm nút bên dưới để vào bot nạp tiền:",
                    {"inline_keyboard": [[{"text": "💳 Vào bot nạp tiền", "url": f"https://t.me/{REF_BOT_USERNAME}?start=nap"}]]},
                )
                return
            if not args:
                send_deposit_menu(chat_id, data, user_obj)
                return
            raw_amt = args[0].replace(".", "").replace(",", "").strip()
            if raw_amt.isdigit():
                create_deposit_order(data, chat_id, user_obj, int(raw_amt))
            else:
                send_message(chat_id, "❌ Số tiền nạp không hợp lệ. VD: <code>/nap 100000</code>")
            return
        if cmd == "/caidatvi":
            if not args:
                send_message(chat_id, "❌ Cú pháp: <code>/caidatvi [địa_chỉ_ERC20]</code>")
                return
            addr = args[0].strip()
            if not (addr.startswith("0x") and len(addr) >= 38):
                send_message(chat_id, "❌ Địa chỉ ví ERC20 phải bắt đầu bằng <code>0x</code>.")
                return
            user["erc20_wallet"] = addr
            save_data(data)
            send_message(chat_id, f"✅ Đã lưu ví USD ERC20: <code>{addr}</code>")
            return
        if cmd == "/ruterc20":
            if len(args) < 2:
                send_message(chat_id, f"🌐 Cú pháp: <code>/ruterc20 [địa_chỉ_ERC20] [số_tiền]</code> (tối thiểu {_fmt_dot(USDT_ERC20_MIN_WITHDRAW)})")
                return
            addr = args[0].strip()
            raw_a = args[1].replace(".", "").replace(",", "").strip()
            if not raw_a.isdigit() or int(raw_a) < USDT_ERC20_MIN_WITHDRAW:
                send_message(chat_id, f"❌ Số tiền rút ERC20 tối thiểu <b>{_fmt_dot(USDT_ERC20_MIN_WITHDRAW)}</b>.")
                return
            amt_e = int(raw_a)
            if int(user.get("balance", 0)) < amt_e:
                send_message(chat_id, "❌ Số dư không đủ.")
                return
            fee_e = int(amt_e * WITHDRAW_FEE_RATE)
            rec_e = amt_e - fee_e
            user["balance"] = int(user.get("balance", 0)) - amt_e
            wds = data.setdefault("withdraws", {})
            code_e = "ERC" + "".join(random.choices("0123456789ABCDEF", k=9))
            wds[code_e] = {
                "code": code_e, "uid": uid, "name": user.get("name", "Người chơi"),
                "method": "ERC20", "wallet": addr, "amount": amt_e, "fee": fee_e, "receive": rec_e,
                "status": "pending", "created_at": datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S"),
            }
            save_data(data)
            send_message(chat_id, f"✅ Đã gửi yêu cầu rút <b>USDT (ERC20)</b> mã <code>{code_e}</code> về <code>{addr}</code> (thực nhận: <b>{_fmt_dot(rec_e)}</b>).")
            if ADMIN_ID:
                notify_admins_text(f"🌐 <b>RÚT ERC20 MỚI</b>: <code>{code_e}</code> | ID <code>{uid}</code> | <code>{addr}</code> | <b>{_fmt_dot(rec_e)}</b>")
            return
        if cmd == "/rut":
            handle_rut(data, chat_id, uid, user, args)
            return
        if cmd == "/caidatbank":
            handle_caidatbank(data, chat_id, uid, user, args)
            return
        if cmd == "/lamcai":
            handle_lamcai(data, chat_id, uid, user, args)
            return
        if cmd == "/nhanthuong":
            handle_nhanthuong(data, chat_id, uid, user)
            return
        if cmd in ("/mophien", "/starttx") and is_admin(user_obj):
            start_new_tx_round(data, chat_id)
            return
        if cmd == "/mophienbcr" and is_admin(user_obj):
            start_new_bcr_round(data, chat_id)
            return

    if _has_valid_bcr_chat() and str(chat_id) == str(BCR_GROUP_CHAT_ID):
        handle_bcr_bet(data, chat_id, uid, user, text, reply_to_msg_id=msg_id)
        return

    if chat_type == "private" and isinstance(user.get("card_state"), dict):
        c_parts = text.split()
        if len(c_parts) == 2 and c_parts[0].isalnum() and c_parts[1].isalnum():
            c_state = user.get("card_state")
            create_card_deposit_order(
                data, chat_id, user_obj,
                c_state.get("telco", "VIETTEL"),
                int(c_state.get("amount", 0)),
                c_parts[0].strip(),
                c_parts[1].strip(),
            )
            return

    handle_tx_bet(data, chat_id, uid, user, text, chat_type=chat_type, reply_to_msg_id=msg_id)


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
            print("POLL_HTTP_ERR:", r.status_code, r.text[:200])
            return False
        updates = r.json().get("result", [])
    except Exception as e:
        print("POLL_ERR:", repr(e))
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


def run_once_poll() -> None:
    data = load_data()
    tick_tx_scheduler(data)
    tick_bcr_scheduler(data)
    _poll_once(data, poll_timeout=10, http_timeout=20)
    tick_tx_scheduler(data)
    tick_bcr_scheduler(data)
    save_data(data)


def run_forever() -> None:
    data = load_data()
    print(f"BOT_STARTED: users={len(data.get('users', {}))}")
    last_save_ts = time.time()
    save_interval_sec = 5.0

    while True:
        try:
            tick_tx_scheduler(data)
            tick_bcr_scheduler(data)
            had_updates = _poll_once(data, poll_timeout=20, http_timeout=30)

            now = time.time()
            if had_updates or (now - last_save_ts) >= save_interval_sec:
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
    min-height: 100vh; color: #fff;
    background: radial-gradient(circle at top, #5c0f15 0%, #160406 60%, #090203 100%);
    background-size: cover; background-position: center; overflow: hidden;
  }
  .topbar { display: flex; justify-content: space-between; align-items: center; padding: 10px 14px; background: linear-gradient(90deg, #7f1219, #49090d); border-bottom: 1px solid #d4a64a; }
  .brand { font-weight: 800; color: #ffd97d; font-size: 15px; }
  .user-box { display: flex; gap: 10px; align-items: center; font-size: 12px; }
  .pill { background: rgba(0,0,0,0.45); border: 1px solid #d4a64a; padding: 4px 9px; border-radius: 99px; }
  .wrap { padding: 14px; display: flex; flex-direction: column; align-items: center; gap: 12px; }
  .banner { width: 100%; max-width: 420px; text-align: center; background: linear-gradient(90deg, transparent, rgba(160,18,28,0.9), transparent); border-top: 1px solid #ffd97d; border-bottom: 1px solid #ffd97d; padding: 8px; font-weight: 900; font-size: 20px; letter-spacing: 1px; color: #ffe08a; }
  .table { width: 100%; max-width: 420px; background: rgba(58, 8, 12, 0.88); border: 2px solid #e0b253; border-radius: 22px; padding: 14px 12px; box-shadow: 0 0 28px rgba(255, 196, 70, 0.25); }
  .session-row { display: flex; justify-content: space-between; align-items: center; font-size: 12px; color: #ffd97d; margin-bottom: 10px; }
  .grid { display: grid; grid-template-columns: 1fr 120px 1fr; align-items: center; gap: 8px; }
  .side { text-align: center; }
  .side h2 { font-size: 24px; font-weight: 900; margin-bottom: 4px; }
  .tai h2 { color: #ffe28c; text-shadow: 0 0 8px #ffb700; }
  .xiu h2 { color: #d8eeff; text-shadow: 0 0 8px #4da6ff; }
  .pool { font-size: 14px; font-weight: 700; color: #ffcc55; margin-bottom: 8px; }
  .bet-btn { width: 100%; padding: 8px 0; border-radius: 99px; border: 1px solid #ffd97d; background: linear-gradient(180deg, #a81c24, #5c0a10); color: #fff; font-weight: 800; font-size: 13px; }
  .bet-btn.active { background: linear-gradient(180deg, #f3c14b, #b87c11); color: #1b0505; }
  .bowl-wrap { position: relative; width: 120px; height: 120px; margin: 0 auto; }
  .plate { position: absolute; inset: 0; border-radius: 50%; background: radial-gradient(circle, #2a1808 45%, #120802 100%); border: 4px solid #e0b253; box-shadow: inset 0 0 18px #000; }
  .dice-box { position: relative; width: 100%; height: 100%; }
  .die { position: absolute; width: 38px; height: 38px; border-radius: 9px; background: linear-gradient(145deg, #fff6c2 0%, #f5cf5e 40%, #c88e1d 100%); border: 1.5px solid #fff3b0; box-shadow: 0 3px 6px rgba(0,0,0,0.65), inset 0 1px 2px rgba(255,255,255,0.9); display: grid; grid-template-columns: repeat(3, 1fr); grid-template-rows: repeat(3, 1fr); padding: 5px; gap: 1px; align-items: center; justify-items: center; }
  .die:nth-child(1) { top: 14px; left: 12px; transform: rotate(-16deg); }
  .die:nth-child(2) { top: 14px; right: 12px; transform: rotate(12deg); }
  .die:nth-child(3) { bottom: 10px; left: 37px; transform: rotate(-6deg); }
  .pip { width: 7px; height: 7px; border-radius: 50%; background: radial-gradient(circle at 30% 30%, #4a2a00, #160a00); box-shadow: inset 0 1px 1px rgba(255,255,255,0.25); }
  .pip.red { background: radial-gradient(circle at 30% 30%, #e62e2e, #7a0000); }
  .bowl { position: absolute; inset: 2px; border-radius: 50%; background: radial-gradient(circle at 35% 30%, #ffffff 0%, #f2f2f2 55%, #dcdcdc 100%); border: 6px solid #e6d5b3; box-shadow: 0 6px 14px rgba(0,0,0,0.6), inset 0 0 0 2px #c8a252, inset 0 0 12px rgba(0,0,0,0.18); display: flex; align-items: center; justify-content: center; color: #2b1300; font-weight: 900; font-size: 24px; cursor: not-allowed; touch-action: none; user-select: none; transition: transform 0.25s ease-out, opacity 0.25s ease-out; }
  .bowl.can-open { cursor: grab; }
  .bowl.tossed { opacity: 0; pointer-events: none; transform: translate(220px, -180px) rotate(45deg) scale(0.7); }
  .result-popup { position: fixed; top: 42%; left: 50%; transform: translate(-50%, -50%) scale(0.8); padding: 14px 26px; border-radius: 16px; font-size: 28px; font-weight: 900; text-align: center; z-index: 999; pointer-events: none; opacity: 0; transition: all 0.25s ease-out; text-shadow: 0 2px 10px rgba(0,0,0,0.85); }
  .result-popup.show { opacity: 1; transform: translate(-50%, -50%) scale(1); }
  .result-popup.win { color: #7dff8b; background: rgba(10, 48, 18, 0.92); border: 2px solid #59e368; box-shadow: 0 0 25px rgba(89,227,104,0.45); }
  .result-popup.lose { color: #ff7a7a; background: rgba(64, 10, 14, 0.92); border: 2px solid #ff4d4d; box-shadow: 0 0 25px rgba(255,77,77,0.45); }
  .hint { text-align: center; margin-top: 8px; font-size: 12px; color: #ffe08a; background: rgba(12, 34, 72, 0.8); padding: 5px; border-radius: 8px; }
  .controls { width: 100%; max-width: 420px; background: rgba(0,0,0,0.5); border: 1px solid #8a6928; border-radius: 14px; padding: 10px; }
  .limits { font-size: 11px; color: #ffd97d; margin-bottom: 6px; text-align: center; }
  .input-row { display: flex; gap: 8px; margin-bottom: 8px; }
  input { flex: 1; padding: 9px 10px; border-radius: 8px; border: 1px solid #d4a64a; background: #1c080a; color: #fff; font-weight: 700; }
  .chips { display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px; }
  .chip { padding: 7px 0; border-radius: 8px; border: 1px solid #d4a64a; background: #3b0d12; color: #ffe08a; font-weight: 700; font-size: 12px; }
  .submit-btn { width: 100%; margin-top: 8px; padding: 10px; border-radius: 10px; border: none; background: linear-gradient(180deg, #ffd463, #c48715); color: #1b0505; font-weight: 900; font-size: 15px; }
  .msg { text-align: center; font-size: 12px; min-height: 16px; margin-top: 6px; color: #9effa9; }
  .cau-strip { margin-top: 8px; padding: 6px 10px; border-radius: 999px; background: rgba(14, 6, 8, 0.85); border: 1px solid #d4a64a; display: flex; align-items: center; justify-content: center; gap: 5px; min-height: 26px; }
  .cau-dot { width: 12px; height: 12px; border-radius: 50%; display: inline-block; box-shadow: inset 0 1px 2px rgba(255,255,255,0.45), 0 1px 2px rgba(0,0,0,0.7); }
  .cau-dot.tai { background: radial-gradient(circle at 35% 30%, #4b4b4b, #0d0d0d); border: 1px solid #ffd97d; }
  .cau-dot.xiu { background: radial-gradient(circle at 35% 30%, #ffffff, #d9d9d9); border: 1px solid #b88b2d; }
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
    <div class="banner">TÀI XỈU TRANH BÁ</div>
    <div class="table">
      <div class="session-row">
        <span>Phiên #<b id="sessionId">228081</b></span>
        <span>⏱ <b id="timer">50</b>s</span>
      </div>
      <div class="grid">
        <div class="side tai">
          <h2>TÀI</h2>
          <div class="pool" id="poolTai">0</div>
          <button class="bet-btn active" id="btnTai" onclick="pickSide('TAI')">CƯỢC</button>
        </div>
        <div class="bowl-wrap">
          <div class="plate"><div class="dice-box" id="diceResult"></div></div>
          <div class="bowl" id="bowl">50</div>
        </div>
        <div class="side xiu">
          <h2>XỈU</h2>
          <div class="pool" id="poolXiu">0</div>
          <button class="bet-btn" id="btnXiu" onclick="pickSide('XIU')">CƯỢC</button>
        </div>
      </div>
      <div class="hint" id="hintText">Đang trong thời gian đặt cược (50s)...</div>
      <div class="cau-strip" id="cauStrip" title="Thống kê cầu (⚫ Tài / ⚪ Xỉu)"></div>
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
  <div class="result-popup" id="resultPopup"></div>
<script>
const tg = window.Telegram && window.Telegram.WebApp ? window.Telegram.WebApp : null;
if (tg) tg.expand();
const tgUser = (tg && tg.initDataUnsafe && tg.initDataUnsafe.user) ? tg.initDataUnsafe.user : { id: 0, first_name: "Khách" };
let side = "TAI";
document.getElementById("playerName").textContent = tgUser.first_name || tgUser.username || "Người chơi";
const PIP_MAP = {
  1: [4],
  2: [0, 8],
  3: [0, 4, 8],
  4: [0, 2, 6, 8],
  5: [0, 2, 4, 6, 8],
  6: [0, 2, 3, 5, 6, 8]
};
function renderDice(vals) {
  const box = document.getElementById("diceResult");
  if (!box) return;
  box.innerHTML = (vals || [1, 2, 3]).slice(0, 3).map(v => {
    const n = Math.min(6, Math.max(1, parseInt(v, 10) || 1));
    const pips = PIP_MAP[n] || [4];
    const redCls = (n === 1 || n === 4) ? " red" : "";
    let cells = "";
    for (let i = 0; i < 9; i++) {
      cells += pips.includes(i) ? `<span class="pip${redCls}"></span>` : `<span></span>`;
    }
    return `<div class="die">${cells}</div>`;
  }).join("");
}
renderDice([
  Math.floor(Math.random() * 6) + 1,
  Math.floor(Math.random() * 6) + 1,
  Math.floor(Math.random() * 6) + 1
]);
function fmt(n) { return Number(n || 0).toLocaleString("vi-VN"); }
function pickSide(s) {
  side = s;
  document.getElementById("btnTai").classList.toggle("active", s === "TAI");
  document.getElementById("btnXiu").classList.toggle("active", s === "XIU");
}
function setAmt(v) { document.getElementById("betAmount").value = v; }
let currentPhase = "betting";
let lastResultKey = "";
let bowlTossedSession = null;
let currentSessionId = null;

function showResultPopup(delta) {
  const pop = document.getElementById("resultPopup");
  if (!pop || !delta) return;
  const isWin = delta > 0;
  pop.className = "result-popup show " + (isWin ? "win" : "lose");
  pop.textContent = (isWin ? "+" : "-") + fmt(Math.abs(delta));
  setTimeout(() => { pop.classList.remove("show"); }, 3500);
}

async function refreshState() {
  try {
    const r = await fetch(`/api/state?uid=${tgUser.id || 0}`);
    const d = await r.json();
    const isNewSession = (currentSessionId !== null && d.session_id !== currentSessionId);
    currentSessionId = d.session_id;
    currentPhase = d.phase || "betting";

    document.getElementById("sessionId").textContent = d.session_id;
    document.getElementById("timer").textContent = d.remaining;
    document.getElementById("poolTai").textContent = fmt(d.total_tai);
    document.getElementById("poolXiu").textContent = fmt(d.total_xiu);
    document.getElementById("playerBalance").textContent = fmt(d.balance);
    renderDice(d.last_dice || [1, 2, 3]);
    const cauEl = document.getElementById("cauStrip");
    if (cauEl) {
      const list = Array.isArray(d.cau_history) ? d.cau_history : [];
      cauEl.innerHTML = list.length
        ? list.map(k => `<span class="cau-dot ${k === 'T' ? 'tai' : 'xiu'}" title="${k === 'T' ? 'Tài' : 'Xỉu'}"></span>`).join("")
        : `<span style="font-size:11px;color:#ffd97d;">Chưa có cầu</span>`;
    }

    const hint = document.getElementById("hintText");
    const submitBtn = document.querySelector(".submit-btn");

    if (currentPhase === "betting") {
      if (isNewSession || bowlTossedSession !== null) {
        bowlTossedSession = null;
        bowl.classList.remove("tossed");
        bowl.style.transform = "translate(0, 0)";
      }
      bowl.classList.remove("can-open");
      bowl.textContent = d.remaining;
      hint.textContent = `Đang đặt cược — còn ${d.remaining}s (chưa được nặn)`;
      if (submitBtn) submitBtn.disabled = false;
    } else if (currentPhase === "cai_window") {
      bowl.classList.add("can-open");
      bowl.textContent = d.remaining > 0 ? `NẶN ${d.remaining}s` : "MỞ";
      hint.textContent = `Xin mời nặn! Còn ${d.remaining}s để kéo mở bát.`;
      if (submitBtn) submitBtn.disabled = true;
      if (d.last_result && d.last_result.session && d.last_result.delta) {
        const key = `${d.last_result.session}_${d.last_result.delta}`;
        if (key !== lastResultKey) {
          lastResultKey = key;
          showResultPopup(d.last_result.delta);
        }
      }
    } else {
      bowl.classList.remove("can-open");
      bowl.textContent = "MỞ";
      hint.textContent = "Đang chờ phiên mới...";
      if (submitBtn) submitBtn.disabled = true;
    }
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
const bowl = document.getElementById("bowl");
let dragging = false, startX = 0, startY = 0, curDx = 0, curDy = 0;
bowl.addEventListener("pointerdown", e => {
  if (currentPhase !== "cai_window" || bowl.classList.contains("tossed")) return;
  dragging = true; startX = e.clientX; startY = e.clientY; curDx = 0; curDy = 0;
  bowl.style.transition = "none";
  bowl.setPointerCapture(e.pointerId);
});
bowl.addEventListener("pointermove", e => {
  if (!dragging) return;
  curDx = e.clientX - startX;
  curDy = e.clientY - startY;
  bowl.style.transform = `translate(${curDx}px, ${curDy}px)`;
});
bowl.addEventListener("pointerup", () => {
  if (!dragging) return;
  dragging = false;
  bowl.style.transition = "transform 0.25s ease-out, opacity 0.25s ease-out";
  if (Math.hypot(curDx, curDy) >= 55) {
    bowlTossedSession = currentSessionId;
    bowl.classList.add("tossed");
    const dirX = curDx >= 0 ? 260 : -260;
    const dirY = curDy >= 0 ? 160 : -160;
    bowl.style.transform = `translate(${dirX}px, ${dirY}px) rotate(${dirX > 0 ? 45 : -45}deg) scale(0.7)`;
  } else {
    bowl.style.transform = "translate(0, 0)";
  }
});
setInterval(refreshState, 1000);
refreshState();
</script>
</body>
</html>
"""

def _get_tranh_ba_play_url() -> str:
    if TX_TRANH_BA_PLAY_URL:
        return TX_TRANH_BA_PLAY_URL
    pub = (os.environ.get("PUBLIC_URL") or os.environ.get("RENDER_EXTERNAL_URL") or "").strip().rstrip("/")
    return f"{pub}/webapp" if pub else ""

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
            qs = urllib.parse.parse_qs(parsed.query)
            uid = (qs.get("uid") or ["0"])[0]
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
            self._send_json(200, {
                "session_id": tx.get("session", 228081),
                "remaining": rem,
                "phase": phase,
                "total_tai": total_tai,
                "total_xiu": total_xiu,
                "last_dice": last_hist.get("dice", [1, 2, 3]),
                "cau_history": [
                    ("T" if h.get("total", 0) >= 11 else "X")
                    for h in (tx.get("history") or [])[-12:]
                ],
                "last_result": user.get("last_tx_result") if isinstance(user, dict) else None,
                "balance": int(user.get("balance", 0)) if isinstance(user, dict) else 0,
            })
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

    def do_HEAD(self):
        self.send_response(200)
        self.send_header("Content-type", "text/plain; charset=utf-8")
        self.end_headers()

    def log_message(self, format, *args):
        return


def _start_web_server() -> None:
    port = int(os.environ.get("PORT", "10000"))
    server = HTTPServer(("0.0.0.0", port), _HealthHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "tick":
        run_once_poll()
    else:
        _start_web_server()
        run_forever()
