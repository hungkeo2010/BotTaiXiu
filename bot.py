from collections import deque
import base64
import html
import json
import os
import random
import re
import secrets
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
STAGING_CHAT_ID = os.environ.get("STAGING_CHAT_ID", "").strip()  # ID kênh/nhóm nháp riêng của Admin để tung ngầm khi ép

GROUP_LINK = "https://t.me/chatmu88"
BCR_GROUP_LINK = "https://t.me/mu88bcrchat"
HISTORY_CHANNEL_LINK = "https://t.me/mu88lichsu"
CODE_CHANNEL_LINK = "https://t.me/chatmu88"
SUPPORT_LINK = "https://t.me/phatonline1"
REF_BOT_USERNAME = "mu88room_bot"
TX_BRAND_HEADER = "Mu88 - Săn Game"
TX_TRANH_BA_PLAY_URL = os.environ.get("TX_TRANH_BA_PLAY_URL", "").strip()
BG_IMAGE_URL = os.environ.get("BG_IMAGE_URL", "").strip()
FAN_KEYWORD = "Fan MU88"
FAN_REWARD_AMOUNT = 30_000
FAN_REQUIRED_DAYS = 7

# Event mốc 100 tin nhắn hợp lệ -> tặng code riêng qua ngày
MILESTONE_MSG_COUNT = 100
MILESTONE_CODE_REWARD = 10_000

# Rút USDT ERC20 config
ERC20_ADDR_RE = re.compile(r"^0x[a-fA-F0-9]{40}$")
USDT_MIN_USD = 10
WITHDRAW_TIMEOUT_MIN = 15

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

# ==================== BẢNG ICON MẶC ĐỊNH (GIỮ NGUYÊN, KHÔNG XÓA) ====================
DEFAULT_ICONS = {
    # Tài khoản & thống kê
    "id": "✔️",
    "balance": "💰",
    "safe": "🔐",
    "vip": "👑",
    "status": "🔓",
    "stats": "📈",
    "date": "📅",
    "win": "•",
    "loss": "•",
    # Menu chính & nút bấm
    "games": "🎲",
    "account": "👤",
    "deposit": "💳",
    "withdraw": "💸",
    "ref": "🤝",
    "top": "🔥",
    "event": "🏆",
    "cmd": "📖",
    "code_channel": "🎁",
}

TX_BCR_DEFAULT_ICONS = {
    # Tài Xỉu
    "tx_round": "🎲",
    "tx_bet_open": "🟢",
    "tx_bet_close": "🛑",
    "tx_tai": "🔵",
    "tx_xiu": "🔴",
    "tx_dice": "🎯",
    "tx_win": "🏆",
    "tx_lose": "💔",
    "tx_refund": "♻️",
    "tx_history": "📊",
    # Baccarat
    "bcr_room": "🎴",
    "bcr_player": "🔵",
    "bcr_banker": "🔴",
    "bcr_tie": "🟡",
    "bcr_cards": "🃏",
    "bcr_win": "👑",
    "bcr_lose": "📉",
}


def get_icon(data: dict, key: str) -> str:
    custom = data.get("custom_icons") or {}
    val = custom.get(key)
    if val:
        return str(val)
    return DEFAULT_ICONS.get(key, "🔹")


def get_tx_bcr_icon(data: dict, key: str) -> str:
    custom = data.get("custom_icons") or {}
    if custom.get(key):
        return str(custom[key])
    if key in TX_BCR_DEFAULT_ICONS:
        return TX_BCR_DEFAULT_ICONS[key]
    return DEFAULT_ICONS.get(key, "🔹")


def is_valid_erc20(addr: str) -> bool:
    return bool(ERC20_ADDR_RE.match((addr or "").strip()))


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


def _has_valid_staging_chat() -> bool:
    return bool(STAGING_CHAT_ID and str(STAGING_CHAT_ID).strip() not in ("", "0"))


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
    if not _has_valid_history_channel() or not BOT_TOKEN:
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
        "users": {},
        "deposits": {},
        "withdraws": {},
        "giftcodes": {},
        "custom_icons": {},
        "milestone_code_sent": {},
        "last_milestone_settle_day": "",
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


def load_data() -> dict:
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
    d.setdefault("custom_icons", {})
    d.setdefault("milestone_code_sent", {})
    d.setdefault("last_milestone_settle_day", "")
    d.setdefault("deposit_maintenance", False)
    d.setdefault("deposit_bank", {
        "bin": BANK_BIN,
        "bank_name": BANK_NAME,
        "account": BANK_ACCOUNT,
        "holder": BANK_HOLDER,
    })
    d.setdefault("tx", {})
    d.setdefault("bcr", {})
    return d


def save_data(data: dict) -> None:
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
    if not BOT_TOKEN:
        return None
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


def delete_message_safe(chat_id, message_id: int | None) -> None:
    if not BOT_TOKEN or not message_id:
        return
    try:
        requests.post(
            f"{BASE_URL}/deleteMessage",
            json={"chat_id": chat_id, "message_id": int(message_id)},
            timeout=10,
        )
    except Exception:
        pass


def pin_chat_message(chat_id, message_id: int | None) -> None:
    if not BOT_TOKEN or not message_id:
        return
    try:
        requests.post(
            f"{BASE_URL}/pinChatMessage",
            json={"chat_id": chat_id, "message_id": int(message_id), "disable_notification": False},
            timeout=15,
        )
    except Exception:
        pass


def send_message_markup(chat_id, text: str, reply_markup: dict) -> dict | None:
    if not BOT_TOKEN:
        return None
    try:
        r = requests.post(
            f"{BASE_URL}/sendMessage",
            json={
                "chat_id": chat_id, "text": text, "parse_mode": "HTML",
                "disable_web_page_preview": True, "reply_markup": reply_markup,
            },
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
        requests.post(
            f"{BASE_URL}/answerCallbackQuery",
            json={"callback_query_id": callback_id, "text": text, "show_alert": False},
            timeout=10,
        )
    except Exception:
        pass


def send_dice_full(chat_id, emoji: str = "🎲") -> tuple[int, int | None]:
    if BOT_TOKEN:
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
    if not user_obj or not ADMIN_ID:
        return False
    return str(user_obj.get("id", "")).strip() == str(ADMIN_ID).strip()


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
    user.setdefault("wd_flow", None)
    user.setdefault("erc20_wallet", "")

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
    if user.get("chat_stat_date") != today_str:
        user["chat_stat_date"] = today_str
        user["chat_msg_today"] = 0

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


# ==================== JOB TỰ ĐỘNG GỬI CODE RIÊNG MỐC 100 TIN QUA NGÀY ====================
def get_or_create_daily_milestone_code(data: dict, day_iso: str, uid: str) -> str:
    sent_map = data.setdefault("milestone_code_sent", {}).setdefault(day_iso, {})
    if uid in sent_map:
        return sent_map[uid]["code"]
    code = f"TT{day_iso.replace('-', '')[-4:]}-{secrets.token_hex(2).upper()}"
    data.setdefault("giftcodes", {})[code] = {
        "code": code,
        "amount": MILESTONE_CODE_REWARD,
        "wager_req": 0,
        "max_uses": 1,
        "used_by": [],
        "owner_id": uid,
        "day": day_iso,
        "type": "daily_100_msg",
        "created_at": datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S"),
    }
    sent_map[uid] = {"code": code, "sent_dm": False}
    return code


def tick_daily_milestone_scheduler(data: dict) -> None:
    now_vn = datetime.now(VN_TZ)
    day_iso = now_vn.strftime("%Y-%m-%d")
    if now_vn.hour == 23 and now_vn.minute >= 55:
        if data.get("last_milestone_settle_day") == day_iso:
            return
        users = data.get("users", {})
        sent_map = data.setdefault("milestone_code_sent", {}).setdefault(day_iso, {})
        for uid_str, u_info in users.items():
            if not isinstance(u_info, dict):
                continue
            ensure_user_fields(u_info)
            cnt = int(u_info.get("chat_msg_today", 0))
            if cnt < MILESTONE_MSG_COUNT:
                continue
            code = get_or_create_daily_milestone_code(data, day_iso, str(uid_str))
            if sent_map[str(uid_str)].get("sent_dm"):
                continue
            if str(uid_str).isdigit():
                res = send_message(
                    int(uid_str),
                    f"🎁 Chúc mừng bạn đạt mốc <b>{MILESTONE_MSG_COUNT} tin nhắn hợp lệ</b> ngày {day_iso} ({cnt} tin)!\n"
                    f"Code riêng của bạn ({_fmt_vnd(MILESTONE_CODE_REWARD)}): <code>{code}</code>\n"
                    f"Nhập lệnh: <code>/giftcode {code}</code>",
                )
                if res is not None:
                    sent_map[str(uid_str)]["sent_dm"] = True
            time.sleep(0.03)
        data["last_milestone_settle_day"] = day_iso
        save_data(data)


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
    send_message(GROUP_CHAT_ID, format_deposit_success_msg(amount, bonus, wager_target, balance, code))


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
            "code": code_str, "amount": unit_val, "wager_req": 0, "wager_mult": 0,
            "max_uses": 1, "used_by": [], "created_by": uid, "created_at": now_str,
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

    if gc.get("owner_id") and str(gc.get("owner_id")) != str(uid):
        send_message(chat_id, "❌ Mã giftcode riêng này chỉ dành cho người đạt mốc.")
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
            "❌ Cú pháp: <code>/taocode [mã] [tiền] [số_lượt=1] [vòng_cược=0]</code>",
        )
        return
    code_str = args[0].strip().upper()
    raw_amt = args[1].replace(".", "").replace(",", "").strip()
    if not raw_amt.isdigit() or int(raw_amt) <= 0:
        send_message(chat_id, "❌ Số tiền giftcode không hợp lệ.")
        return
    amt = int(raw_amt)
    max_uses = int(args[2].strip()) if (len(args) >= 3 and args[2].strip().isdigit() and int(args[2].strip()) > 0) else 1
    wager_req, wager_label = _parse_wager_req_token(args[3], amt) if len(args) >= 4 else (0, "Không có")

    codes = data.setdefault("giftcodes", {})
    codes[code_str] = {
        "code": code_str, "amount": amt, "wager_req": wager_req,
        "max_uses": max_uses, "used_by": [], "created_by": str(user_obj.get("id", "")),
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
        amt = bal if raw == "all" else (int(raw) if raw.isdigit() else -1)
        if amt <= 0 or amt > bal:
            send_message(chat_id, "❌ Số dư khả dụng không đủ để gửi vào két.")
            return
        user["balance"] = bal - amt
        user["safe_balance"] = safe_bal + amt
        save_data(data)
        send_message(chat_id, f"✅ Đã gửi <b>{_fmt_dot(amt)}</b> vào két!")
    else:
        amt = safe_bal if raw == "all" else (int(raw) if raw.isdigit() else -1)
        if amt <= 0 or amt > safe_bal:
            send_message(chat_id, "❌ Số dư trong két không đủ để rút.")
            return
        user["safe_balance"] = safe_bal - amt
        user["balance"] = bal + amt
        save_data(data)
        send_message(chat_id, f"✅ Đã rút <b>{_fmt_dot(amt)}</b> từ két về số dư!")


def handle_chuyen_tien(data: dict, chat_id, uid: str, user: dict, args: list[str]) -> None:
    ensure_user_fields(user)
    if len(args) < 2:
        send_message(chat_id, "💸 Cú pháp: <code>/chuyen [user_id_nhận] [số_tiền]</code> (phí 3%)")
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
    if amt < TRANSFER_MIN_AMOUNT or amt > TRANSFER_MAX_AMOUNT:
        send_message(chat_id, f"❌ Mức chuyển từ {_fmt_dot(TRANSFER_MIN_AMOUNT)} đến {_fmt_dot(TRANSFER_MAX_AMOUNT)}.")
        return
    fee = int(round(amt * TRANSFER_FEE_RATE))
    total_deduct = amt + fee
    bal = int(user.get("balance", 0))
    if bal < total_deduct:
        send_message(chat_id, "❌ Số dư không đủ.")
        return
    target_user = data.setdefault("users", {}).get(target_id)
    if not isinstance(target_user, dict):
        send_message(chat_id, f"❌ Không tìm thấy người nhận ID <code>{target_id}</code>.")
        return
    ensure_user_fields(target_user)
    user["balance"] = bal - total_deduct
    target_user["balance"] = int(target_user.get("balance", 0)) + amt
    save_data(data)
    send_message(chat_id, f"✅ Đã chuyển <b>{_fmt_vnd(amt)}</b> cho ID <code>{target_id}</code> (phí {_fmt_dot(fee)}).")


def send_vip_menu(chat_id, user: dict) -> None:
    ensure_user_fields(user)
    pts = float(user.get("vip_points", 0.0))
    pts_int = int(pts)
    vip_idx, vip_label, _, nxt_req, rate = _get_vip_info(pts)
    nxt_vip = min(9, vip_idx + 1)
    progress_line = (
        f"🚀 Điểm VIP: <b>{pts_int}</b> (Đã đạt cấp tối đa)"
        if vip_idx >= 9
        else f"🚀 Điểm VIP: <b>{pts_int}/{nxt_req}</b> up VIP {nxt_vip}"
    )
    text = (
        f"👑 Cấp VIP hiện tại: <b>{vip_label}</b>\n"
        f"{progress_line}\n"
        f"🖐 Số điểm VIP có thể đổi: <b>{pts_int}</b>\n\n"
        "❤️ <b>Cách đổi điểm VIP:</b> <code>/doidiemvip [số điểm]</code>"
    )
    send_message(chat_id, text)


def handle_doidiemvip(data: dict, chat_id, uid: str, user: dict, args: list[str]) -> None:
    ensure_user_fields(user)
    pts = float(user.get("vip_points", 0.0))
    vip_idx, vip_label, _, _, rate = _get_vip_info(pts)
    if vip_idx < 1:
        send_message(chat_id, "❌ Cần đạt tối thiểu <b>VIP 1</b> (10 điểm) để đổi điểm.")
        return
    if not args or not args[0].strip().isdigit():
        send_message(chat_id, "❌ Cú pháp: <code>/doidiemvip [số điểm]</code>")
        return
    req_pts = int(args[0].strip())
    if req_pts <= 0 or req_pts > int(pts):
        send_message(chat_id, f"❌ Bạn hiện có <b>{int(pts)}</b> điểm có thể đổi.")
        return
    reward = req_pts * rate
    user["vip_points"] = round(pts - req_pts, 2)
    user["balance"] = int(user.get("balance", 0)) + reward
    save_data(data)
    send_message(chat_id, f"✅ Đổi <b>{req_pts}</b> điểm VIP nhận +<b>{_fmt_vnd(reward)}</b>.")


def send_tich_luy_menu(data: dict, chat_id, uid: str, user: dict) -> None:
    ensure_user_fields(user)
    today_iso = _today_iso()
    dep_today = int(user.get("deposit_today", 0))
    bet_today = int(user.get("bet_today", 0))
    text = (
        f"🎯 <b>TÍCH LŨY NẠP, SĂN GIFTCODE ({today_iso})</b>\n"
        f"- Nạp hôm nay: <b>{_fmt_dot(dep_today)}</b>\n"
        f"- Cược hôm nay: <b>{_fmt_dot(bet_today)}</b>"
    )
    send_message_markup(chat_id, text, {"inline_keyboard": [[{"text": "🔄 Làm mới", "callback_data": "acc:tich_luy"}]]})


def handle_fan_cung_check(data: dict, chat_id, uid: str, user: dict, user_obj: dict | None = None) -> None:
    ensure_user_fields(user, user_obj)
    if user.get("fan_claimed"):
        send_message(chat_id, f"✅ Bạn đã nhận thưởng <b>Fan cứng {_fmt_dot(FAN_REWARD_AMOUNT)}đ</b> rồi.")
        return
    send_message(chat_id, f"📌 Đổi tên chứa <code>{FAN_KEYWORD}</code>, ảnh đại diện và bio chứa link bot để điểm danh.")


def send_account_menu(data: dict, chat_id, uid: str, user: dict) -> None:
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
        tan_thu_line = f"{get_icon(data, 'status')} Trạng thái: <b>Đã Mở Khoá Tân Thủ</b>"

    text = (
        f"{get_icon(data, 'id')} ID: <code>{uid}</code>\n"
        f"{get_icon(data, 'balance')} Số dư: <b>{_fmt_dot(user.get('balance', 0))}</b>\n"
        f"{get_icon(data, 'safe')} Két sắt: <b>{_fmt_dot(user.get('safe_balance', 0))}</b>\n"
        f"{get_icon(data, 'vip')} Cấp VIP: <b>{user.get('vip_level', '🥉 (Đồng)')}</b>\n"
        f"{tan_thu_line}\n\n"
        f"{get_icon(data, 'stats')} <b>THỐNG KÊ</b>\n"
        f"• Cược hôm nay: <b>{_fmt_dot(user.get('bet_today', 0))}</b>\n"
        f"• Cược tuần này: <b>{_fmt_dot(user.get('bet_week', 0))}</b>\n"
        f"• Tổng cược: <b>{_fmt_dot(user.get('total_bet', 0))}</b>\n"
        f"• Tổng nạp: <b>{_fmt_dot(user.get('total_deposit', 0))}</b>\n"
        f"• Tổng rút: <b>{_fmt_dot(user.get('total_withdraw', 0))}</b>\n"
        f"{get_icon(data, 'date')} <b>{now_str}</b>\n"
        f"{get_icon(data, 'win')} Chuỗi thắng: <b>{int(user.get('win_streak', 0))}</b>\n"
        f"{get_icon(data, 'loss')} Chuỗi thua: <b>{int(user.get('lose_streak', 0))}</b>"
    )
    markup = {
        "inline_keyboard": [
            [
                {"text": "📈 LS nạp", "callback_data": "acc:ls_nap"},
                {"text": "📉 LS rút", "callback_data": "acc:ls_rut"},
            ],
            [
                {"text": "🎁 Nhập giftcode", "callback_data": "acc:nhap_code"},
                {"text": "🛍 Mua giftcode", "callback_data": "acc:mua_code"},
            ],
            [
                {"text": "👑 VIP", "callback_data": "acc:vip"},
                {"text": "❄️ Két Sắt", "callback_data": "acc:ket_sat"},
            ],
            [{"text": "🎧 Hỗ trợ", "url": SUPPORT_LINK}],
        ]
    }
    send_message_markup(chat_id, text, markup)


def send_start_menu(data: dict, chat_id, uid: str, user: dict, chat_type: str = "private") -> None:
    ensure_user_fields(user)
    send_message(
        chat_id,
        f"{get_icon(data, 'id')} ID của bạn là <code>{uid}</code>\n\n"
        f"🏛 Tham gia <b>{TX_BRAND_HEADER}</b> để săn hũ và nhận giftcode hằng ngày {GROUP_LINK}",
    )
    send_message_markup(
        chat_id,
        "💨 Tham gia kênh thông báo để nhận code hàng ngày 🔽",
        {
            "inline_keyboard": [
                [{"text": f"{get_icon(data, 'code_channel')} KÊNH PHÁT CODE", "url": CODE_CHANNEL_LINK}],
                [{"text": "📜 Lịch sử phiên", "url": HISTORY_CHANNEL_LINK}],
            ]
        },
    )
    if _is_bcr_chat(chat_id, chat_type):
        return
    reply_keyboard = {
        "keyboard": [
            [{"text": f"{get_icon(data, 'games')} Danh sách game"}, {"text": f"{get_icon(data, 'account')} Tài Khoản"}],
            [{"text": f"{get_icon(data, 'deposit')} Nạp Tiền"}, {"text": f"{get_icon(data, 'withdraw')} Rút Tiền"}],
            [{"text": f"{get_icon(data, 'ref')} Giới Thiệu"}, {"text": f"{get_icon(data, 'top')} Đua top"}],
            [{"text": f"{get_icon(data, 'event')} Event"}, {"text": f"{get_icon(data, 'cmd')} Lệnh"}],
        ],
        "resize_keyboard": True,
        "is_persistent": True,
    }
    send_message_markup(
        chat_id,
        f"{get_icon(data, 'balance')} Số dư hiện tại: <b>{_fmt_dot(user.get('balance', 0))}</b> | {get_icon(data, 'vip')} VIP: <b>{_fmt_comma_dec(float(user.get('vip_points', 0.0)))}</b>",
        reply_keyboard,
    )


def send_game_list_menu(chat_id) -> None:
    game_keyboard = {
        "inline_keyboard": [
            [{"text": "🎉 Tài Xỉu Tranh Bá", "callback_data": "game:tx_tranh_ba"}],
            [{"text": "🔥 Tài Xỉu Săn Hũ", "callback_data": "game:tx_san_hu"}],
            [{"text": "🎴 Baccarat Room", "url": BCR_GROUP_LINK}],
            [{"text": "🎲 Xúc Xắc", "callback_data": "game:xuc_xac"}, {"text": "🦀 Bầu Cua", "callback_data": "game:bau_cua"}],
            [{"text": "🪙 Chẵn Lẻ Tele", "callback_data": "game:chan_le_tele"}, {"text": "🎰 Slot Tele", "callback_data": "game:slot_tele"}],
            [{"text": "⚽ Bóng Đá", "callback_data": "game:bong_da"}, {"text": "🏀 Bóng Rổ", "callback_data": "game:bong_ro"}],
            [{"text": "🎟 SOLO Xúc Xắc", "callback_data": "game:solo_xx"}, {"text": "✊ Kéo Búa Bao", "callback_data": "game:kbb"}],
            [{"text": "🏮 Lô Đề", "callback_data": "game:lo_de"}, {"text": "🕹 Slot JILI", "callback_data": "game:slot_jili"}],
            [{"text": "🃏 LIVE Casino", "callback_data": "game:live_casino"}, {"text": "🎮 Slot PG", "callback_data": "game:slot_pg"}],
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
        "• <code>LC/LP [tiền]</code> — Long Bảo Cái / Con\n\n"
        "<b>💰 TÀI KHOẢN &amp; KHÁC</b>\n"
        "• <code>/sd</code> | <code>/nap [tiền]</code> | <code>/rut [tiền]</code> | <code>/caidatbank</code>\n"
        "• <code>/chuyen [id] [tiền]</code> | <code>/ketgui</code> | <code>/ketrut</code>\n"
        "• <code>/doidiemvip [số điểm]</code> | <code>/baodanh</code> | <code>/ref</code> | <code>/bxh</code>"
    )
    if is_admin_user:
        help_text += (
            "\n\n<b>🛠 LỆNH ADMIN</b>\n"
            "• <code>/eptai [3 số tùy chọn]</code> | <code>/epxiu [3 số tùy chọn]</code> | <code>/tatep</code>\n"
            "• <code>/checkid [id]</code> — Xem toàn bộ thông tin người chơi\n"
            "• <code>/seticon [key] [icon]</code> | <code>/reseticon [key|all]</code>\n"
            "• <code>/seticontxbcr [key] [icon]</code> | <code>/reseticontxbcr [key|all]</code>"
        )
    send_message(chat_id, help_text)


BANK_BIN_MAP = {
    "VCB": "970436", "VIETCOMBANK": "970436",
    "MB": "970422", "MBBANK": "970422",
    "TCB": "970407", "TECHCOMBANK": "970407",
    "ACB": "970416", "BIDV": "970418",
    "VTB": "970415", "VIETINBANK": "970415", "CTG": "970415",
    "AGRIBANK": "970405", "VBA": "970405",
    "VPB": "970432", "VPBANK": "970432",
    "TPB": "970423", "TPBANK": "970423",
    "STB": "970403", "SACOMBANK": "970403",
    "HDB": "970437", "HDBANK": "970437",
    "VIB": "970441", "SHB": "970443", "MSB": "970426", "OCB": "970448",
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
    return {"bin": BANK_BIN, "bank_name": BANK_NAME, "account": BANK_ACCOUNT, "holder": BANK_HOLDER}


def build_vietqr_url(amount: int, memo: str, bank_info: dict | None = None) -> str:
    b = bank_info if isinstance(bank_info, dict) else {"bin": BANK_BIN, "account": BANK_ACCOUNT, "holder": BANK_HOLDER}
    return (
        f"https://img.vietqr.io/image/{b.get('bin', BANK_BIN)}-{b.get('account', BANK_ACCOUNT)}-compact2.png"
        f"?amount={int(amount)}&addInfo={urllib.parse.quote(memo)}&accountName={urllib.parse.quote(str(b.get('holder', BANK_HOLDER)).upper())}"
    )


def notify_admin_deposit(data: dict, dep: dict, bonus: int, total_receive: int) -> None:
    if not ADMIN_ID:
        return
    code = dep.get("code", "")
    text = (
        f"📥 <b>YÊU CẦU NẠP TIỀN MỚI</b>\n"
        f"• Mã đơn: <code>{code}</code>\n"
        f"• Người chơi: <b>{dep.get('name', 'Người chơi')}</b> (<code>{dep.get('uid', '')}</code>)\n"
        f"• Tiền nạp: <b>{_fmt_vnd(int(dep.get('amount', 0)))}</b> | KM: +<b>{_fmt_dot(bonus)}</b>\n"
        f"• Tổng cộng: <b>{_fmt_dot(total_receive)}</b>"
    )
    markup = {"inline_keyboard": [[{"text": "✅ Duyệt nạp", "callback_data": f"adm_dep:ok:{code}"}, {"text": "❌ Từ chối", "callback_data": f"adm_dep:no:{code}"}]]}
    send_message_markup(int(ADMIN_ID), text, markup)


def notify_admin_withdraw(data: dict, wd: dict) -> None:
    if not ADMIN_ID:
        return
    code = wd.get("code", "")
    method = wd.get("method", "BANK")
    if method == "USDT_ERC20":
        dest_line = f"• Ví USDT ERC20: <code>{html.escape(str(wd.get('erc20_wallet', '')))}</code>"
    else:
        bank = wd.get("bank") if isinstance(wd.get("bank"), dict) else {}
        dest_line = f"• Ngân hàng: <b>{bank.get('bank_name', '')}</b> | STK: <code>{bank.get('stk', '')}</code> | <b>{bank.get('holder', '')}</b>"
    text = (
        f"📤 <b>YÊU CẦU RÚT TIỀN MỚI ({method})</b>\n"
        f"• Mã đơn: <code>{code}</code>\n"
        f"• Người chơi: <b>{wd.get('name', 'Người chơi')}</b> (<code>{wd.get('uid', '')}</code>)\n"
        f"• Tiền trừ: <b>{_fmt_dot(int(wd.get('amount', 0)))}</b> | Phí: <b>{_fmt_dot(int(wd.get('fee', 0)))}</b>\n"
        f"• Thực nhận: <b>{_fmt_dot(int(wd.get('receive', 0)))}</b>\n"
        f"{dest_line}"
    )
    markup = {"inline_keyboard": [[{"text": "✅ Duyệt rút", "callback_data": f"adm_wd:ok:{code}"}, {"text": "❌ Từ chối", "callback_data": f"adm_wd:no:{code}"}]]}
    send_message_markup(int(ADMIN_ID), text, markup)


def create_deposit_order(data: dict, chat_id, user_obj: dict, amount: int) -> None:
    if is_deposit_maintenance(data) and not is_admin(user_obj):
        notify_deposit_maintenance(chat_id)
        return
    if amount < MIN_DEPOSIT or amount > MAX_DEPOSIT:
        send_message(chat_id, f"❌ Số tiền nạp phải từ {_fmt_vnd(MIN_DEPOSIT)} đến {_fmt_vnd(MAX_DEPOSIT)}.")
        return
    uid, user = ensure_user(data, user_obj)
    deposits = data.setdefault("deposits", {})
    while True:
        memo = f"NAP{uid}{''.join(random.choices('0123456789ABCDEF', k=8))}"[-14:]
        if memo not in deposits:
            break
    bonus = int(round(int(amount) * DEPOSIT_BONUS_RATE))
    total_receive = int(amount) + bonus
    user["last_deposit_ts"] = int(time.time())
    deposits[memo] = {
        "code": memo, "uid": uid, "name": user.get("name", "Người chơi"),
        "amount": int(amount), "bonus": bonus, "total_receive": total_receive,
        "status": "pending", "created_at": datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S"),
    }
    save_data(data)
    notify_admin_deposit(data, deposits[memo], bonus, total_receive)
    dep_bank = get_deposit_bank(data)
    caption = (
        f"📌 Lệnh nạp <b>{_fmt_vnd(amount)}</b> đã tạo.\n"
        f"🏦 {dep_bank['bank_name']} | <code>{dep_bank['account']}</code> | <b>{dep_bank['holder']}</b>\n"
        f"📝 Nội dung: <code>{memo}</code> | KM 4%: +<b>{_fmt_dot(bonus)}</b>"
    )
    qr_url = build_vietqr_url(amount, memo, dep_bank)
    try:
        resp = requests.post(
            f"{BASE_URL}/sendPhoto",
            json={"chat_id": chat_id, "photo": qr_url, "caption": caption, "parse_mode": "HTML"},
            timeout=20,
        )
        if resp.ok:
            return
    except Exception:
        pass
    send_message(chat_id, f"{caption}\n🔗 QR: {qr_url}")


def send_deposit_menu(chat_id, data: dict | None = None, user_obj: dict | None = None) -> None:
    if data is not None and is_deposit_maintenance(data) and not is_admin(user_obj):
        notify_deposit_maintenance(chat_id)
        return
    rows = [[{"text": _fmt_vnd(amt), "callback_data": f"nap:{amt}"} for amt in row] for row in DEPOSIT_PRESETS]
    rows.append([
        {"text": "💵 Nạp USD (USDT)", "callback_data": "nap_usd:menu"},
        {"text": "🎫 Nạp Thẻ Cào", "callback_data": "nap_card:menu"},
    ])
    send_message_markup(chat_id, "💳 <b>Chọn mệnh giá nạp tiền</b> (KM +4%)", {"inline_keyboard": rows})


def send_usd_deposit_menu(chat_id, uid: str, user: dict, data: dict | None = None, user_obj: dict | None = None) -> None:
    ensure_user_fields(user)
    caption = (
        f"💰 <b>USDT · {USDT_NETWORK}</b>\n"
        f"📌 Địa chỉ: <code>{USDT_ADDRESS}</code>\n"
        f"🐛 1 USDT = <b>{_fmt_dot(USDT_RATE)}</b>"
    )
    send_message(chat_id, caption)


def send_card_deposit_menu(chat_id, data: dict | None = None, user_obj: dict | None = None) -> None:
    markup = {
        "inline_keyboard": [
            [{"text": "Viettel", "callback_data": "nap_card_type:VIETTEL"}],
            [{"text": "Vinaphone", "callback_data": "nap_card_type:VINAPHONE"}],
            [{"text": "Mobifone", "callback_data": "nap_card_type:MOBIFONE"}],
            [{"text": "Garena", "callback_data": "nap_card_type:GARENA"}],
            [{"text": "Zing", "callback_data": "nap_card_type:ZING"}],
        ]
    }
    send_message_markup(chat_id, "💰 <b>Chọn loại thẻ cào</b>", markup)


def send_card_type_detail(chat_id, telco_key: str) -> None:
    info = CARD_TYPES.get(telco_key.upper())
    if not info:
        send_card_deposit_menu(chat_id)
        return
    rows = []
    row = []
    for amt, _, _ in CARD_AMOUNTS_FEE:
        row.append({"text": _fmt_dot(amt), "callback_data": f"nap_card_amt:{telco_key.upper()}:{amt}"})
        if len(row) == 3:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    send_message_markup(chat_id, f"{info['emoji']} <b>Thẻ cào {info['label']}</b> — chọn mệnh giá:", {"inline_keyboard": rows})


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
    info = CARD_TYPES.get(telco_key.strip().upper())
    if not info or face_val not in CARD_FEE_MAP:
        send_message(chat_id, "❌ Thẻ hoặc mệnh giá không hợp lệ.")
        return
    fee_rate, net_amount = CARD_FEE_MAP[face_val]
    uid, user = ensure_user(data, user_obj)
    user["card_state"] = None
    code = "CARD" + "".join(random.choices("0123456789ABCDEF", k=8))
    data.setdefault("deposits", {})[code] = {
        "code": code, "uid": uid, "name": user.get("name", "Người chơi"),
        "method": "CARD", "telco": info["label"], "face_value": face_val,
        "serial": serial, "pin": pin, "amount": net_amount, "bonus": 0,
        "total_receive": net_amount, "status": "pending",
        "created_at": datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S"),
    }
    save_data(data)
    send_message(chat_id, f"✅ Đã gửi thẻ chờ duyệt! Mã đơn: <code>{code}</code>")


# ==================== RÚT TIỀN (NGÂN HÀNG + VÍ USDT ERC20) ====================
def send_withdraw_menu(chat_id, uid: str, user: dict) -> None:
    ensure_user_fields(user)
    sync_tan_thu_status(user)
    bank = user.get("bank")
    if isinstance(bank, dict) and bank.get("stk"):
        b_name = bank.get("bank_name") or bank.get("bank_code") or ""
        bank_block = f"🏦 Ngân hàng: <b>{b_name}</b>\n💳 Số TK: <code>{bank.get('stk', '')}</code>\n👤 Chủ TK: <b>{bank.get('holder', '')}</b>"
    else:
        bank_block = "<i>Chưa cài đặt — bấm /caidatbank [stk] [tên ngân hàng] [tên chủ tk]</i>"

    target = int(user.get("withdraw_target", 0))
    wagered = int(user.get("withdraw_wagered", 0))
    cur_dep = int(user.get("total_deposit", 0))
    tan_thu_line = (
        f"🌱 Đang là <b>Tân Thủ</b>: cần nạp đủ <b>{_fmt_vnd(NEWBIE_EXIT_DEPOSIT)}</b> (đã nạp <b>{_fmt_dot(cur_dep)}</b>)\n"
        if is_tan_thu(user)
        else "🔓 <b>Đã Mở Khoá Tân Thủ</b>\n"
    )
    status_line = (
        "✅ <b>Bạn đã đủ điều kiện vòng cược để rút tiền.</b>"
        if (not is_tan_thu(user) and wagered >= target)
        else "⚠️ <b>Chưa đủ điều kiện vui lòng cược tiếp.</b>"
    )

    text = (
        "🧾 <b>THÔNG TIN RÚT TIỀN</b>\n\n"
        f"{bank_block}\n"
        "Để đổi STK bấm /caidatbank hoặc vui lòng liên hệ Admin.\n\n"
        "💲 <b>Rút tiền ngân hàng:</b>\n"
        "• <code>/rut [số tiền]</code> hoặc <code>/rutbank [số tiền]</code>\n\n"
        "💲 <b>Rút USDT:</b>\n"
        "Chọn <b>USDT ERC20</b> bên dưới, nhập địa chỉ ví nhận và số tiền VNĐ muốn rút.\n\n"
        "📋 <b>Điều kiện rút tiền:</b>\n"
        f"{tan_thu_line}"
        f"• Mốc cược cần đủ: <b>{_fmt_dot(target)}</b>\n"
        f"• Hiện đã cược: <b>{_fmt_dot(wagered)}</b>\n\n"
        f"{status_line}\n\n"
        f"💎 Rút tối thiểu: <b>{_fmt_dot(MIN_WITHDRAW)} đ</b>\n"
        f"💎 Rút tối đa: <b>{_fmt_dot(MAX_WITHDRAW)} đ</b>\n\n"
        "⚠️ Phí rút USDT áp dụng theo cấu hình admin.\n"
        f"💎 Rút USDT tối thiểu: <b>${USDT_MIN_USD} USDT</b> (tỷ giá tham khảo: <b>{_fmt_dot(USDT_RATE)} đ</b>)"
    )
    keyboard = {
        "inline_keyboard": [
            [{"text": "₮ USDT ERC20", "callback_data": "wd_erc20"}],
            [{"text": "🏦 Rút ngân hàng", "callback_data": "wd_bank"}],
        ]
    }
    send_message_markup(chat_id, text, keyboard)


def handle_withdraw_erc20_text(data: dict, chat_id, uid: str, user: dict, text: str) -> bool:
    flow = user.get("wd_flow")
    if not isinstance(flow, dict):
        return False

    now_ts = int(time.time())
    if now_ts > int(flow.get("expires_at", 0)):
        user["wd_flow"] = None
        save_data(data)
        send_message(chat_id, "⏳ Phiên rút USDT ERC20 đã hết hạn 15 phút. Vui lòng bấm Rút Tiền lại.")
        return True

    raw = (text or "").strip()
    if raw.lower() == "/huy":
        user["wd_flow"] = None
        save_data(data)
        send_message(chat_id, "✅ Đã hủy thao tác rút tiền USDT ERC20.")
        return True

    step = flow.get("step")
    if step == "wait_addr":
        if not is_valid_erc20(raw):
            send_message(chat_id, "❌ Địa chỉ ERC20 không hợp lệ (cần dạng 0x + 40 ký tự hex). Gửi /huy để hủy.")
            return True
        flow["addr"] = raw
        flow["step"] = "wait_amount"
        user["erc20_wallet"] = raw
        save_data(data)
        send_message(chat_id, "Nhập số tiền VNĐ muốn rút (VD: 300000). Gửi /huy để hủy.")
        return True

    if step == "wait_amount":
        digits = re.sub(r"[^\d]", "", raw)
        amount = int(digits) if digits else 0
        if amount < MIN_WITHDRAW or amount > MAX_WITHDRAW:
            send_message(chat_id, f"❌ Số tiền phải từ {_fmt_dot(MIN_WITHDRAW)} đ đến {_fmt_dot(MAX_WITHDRAW)} đ.")
            return True
        bal = int(user.get("balance", 0))
        if amount > bal:
            send_message(chat_id, f"❌ Số dư không đủ! Hiện có: <b>{_fmt_dot(bal)}</b>.")
            return True

        sync_tan_thu_status(user)
        if is_tan_thu(user):
            send_message(chat_id, f"❌ Tài khoản Tân Thủ cần nạp đủ {_fmt_vnd(NEWBIE_EXIT_DEPOSIT)} để rút.")
            return True
        if int(user.get("withdraw_wagered", 0)) < int(user.get("withdraw_target", 0)):
            send_message(chat_id, "❌ Bạn chưa đủ điều kiện vòng cược để rút tiền.")
            return True

        fee = int(amount * WITHDRAW_FEE_RATE)
        receive = amount - fee
        user["balance"] = bal - amount
        user["withdraw_target"] = 0
        user["withdraw_wagered"] = 0
        addr = flow.get("addr", "")
        user["wd_flow"] = None

        code = f"WD{datetime.now(VN_TZ).strftime('%y%m%d%H%M%S')}{random.randint(100,999)}"
        wd = {
            "code": code, "uid": uid, "name": user.get("name", "Người chơi"),
            "method": "USDT_ERC20", "erc20_wallet": addr,
            "amount": amount, "fee": fee, "receive": receive,
            "status": "pending", "created_at": datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S"),
        }
        data.setdefault("withdraws", {})[code] = wd
        save_data(data)
        notify_admin_withdraw(data, wd)
        send_message(
            chat_id,
            f"✅ <b>Đã tạo yêu cầu rút USDT ERC20</b>\n"
            f"• Mã đơn: <code>{code}</code>\n"
            f"• Ví nhận: <code>{html.escape(addr)}</code>\n"
            f"• Số tiền rút: <b>{_fmt_dot(amount)} đ</b> (Thực nhận ~<b>{_fmt_dot(receive)} đ</b>)",
        )
        return True

    return False


def handle_caidatbank(data: dict, chat_id, uid: str, user: dict, args: list[str]) -> None:
    ensure_user_fields(user)
    if user.get("bank_locked") or (isinstance(user.get("bank"), dict) and user["bank"].get("stk")):
        send_message(chat_id, "❌ Mỗi tài khoản chỉ được cài đặt ngân hàng 1 lần duy nhất.")
        return
    if len(args) < 3:
        send_message(chat_id, "❌ Dùng: <code>/caidatbank [stk] [tên ngân hàng] [tên chủ tk]</code>")
        return
    stk = args[0].strip()
    bank_name = args[1].strip().upper()
    holder = " ".join(args[2:]).strip().upper()
    user["bank"] = {"stk": stk, "bank_code": bank_name, "bank_name": bank_name, "holder": holder}
    user["bank_locked"] = True
    save_data(data)
    send_message(chat_id, f"✅ Đã lưu STK: <b>{bank_name}</b> | <code>{stk}</code> | <b>{holder}</b>")


def handle_rut(data: dict, chat_id, uid: str, user: dict, args: list[str]) -> None:
    ensure_user_fields(user)
    if not args:
        send_withdraw_menu(chat_id, uid, user)
        return
    bank = user.get("bank")
    if not isinstance(bank, dict) or not bank.get("stk"):
        send_message(chat_id, "❌ Bạn chưa cài đặt STK! Dùng <code>/caidatbank [stk] [tên ngân hàng] [tên chủ tk]</code>.")
        return
    sync_tan_thu_status(user)
    if is_tan_thu(user):
        send_message(chat_id, f"❌ Tài khoản Tân Thủ cần nạp đủ {_fmt_vnd(NEWBIE_EXIT_DEPOSIT)} để rút.")
        return
    if int(user.get("withdraw_wagered", 0)) < int(user.get("withdraw_target", 0)):
        send_message(chat_id, "❌ Chưa đủ điều kiện vòng cược.")
        return
    bal = int(user.get("balance", 0))
    raw = args[0].strip().lower().replace(".", "").replace(",", "")
    deduct = min(bal, MAX_WITHDRAW) if raw == "all" else (int(raw) if raw.isdigit() else 0)
    if deduct < MIN_WITHDRAW or deduct > MAX_WITHDRAW or deduct > bal:
        send_message(chat_id, f"❌ Số tiền rút không hợp lệ (hạn mức {_fmt_dot(MIN_WITHDRAW)} - {_fmt_dot(MAX_WITHDRAW)}).")
        return
    fee = int(deduct * WITHDRAW_FEE_RATE)
    receive = deduct - fee
    user["balance"] = bal - deduct
    user["withdraw_target"] = 0
    user["withdraw_wagered"] = 0
    code = f"WD{datetime.now(VN_TZ).strftime('%y%m%d%H%M%S')}{random.randint(100,999)}"
    wd = {
        "code": code, "uid": uid, "name": user.get("name", "Người chơi"),
        "method": "BANK", "amount": deduct, "fee": fee, "receive": receive,
        "bank": bank, "status": "pending",
        "created_at": datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S"),
    }
    data.setdefault("withdraws", {})[code] = wd
    save_data(data)
    notify_admin_withdraw(data, wd)
    send_message(chat_id, format_withdraw_submitted_msg(uid, user["balance"], receive, deduct, fee, bank, code))


# ==================== CHECK ID ĐẦY ĐỦ THÔNG TIN ====================
def format_user_full_info(data: dict, target_id: str) -> str:
    users = data.get("users", {})
    u = users.get(target_id)
    if not isinstance(u, dict):
        return f"❌ Không tìm thấy người chơi ID <code>{target_id}</code> trong hệ thống."
    ensure_user_fields(u)
    full_name = html.escape(str(u.get("name") or "Không rõ"))
    uname = str(u.get("username") or "Không có")
    bank = u.get("bank") if isinstance(u.get("bank"), dict) else {}
    bank_str = (
        f"{html.escape(str(bank.get('bank_name', '')))} | <code>{html.escape(str(bank.get('stk', '')))}</code> | {html.escape(str(bank.get('holder', '')))}"
        if bank.get("stk")
        else "Chưa cài đặt"
    )
    erc20 = html.escape(str(u.get("erc20_wallet") or "Chưa lưu"))
    return (
        f"👤 <b>THÔNG TIN NGƯỜI CHƠI</b>\n"
        f"• ID: <code>{target_id}</code>\n"
        f"• Tên: <b>{full_name}</b>\n"
        f"• Username: {html.escape(uname)}\n\n"
        f"💰 <b>TÀI CHÍNH</b>\n"
        f"• Số dư ví chính: <b>{_fmt_dot(u.get('balance', 0))} đ</b>\n"
        f"• Két sắt: <b>{_fmt_dot(u.get('safe_balance', 0))} đ</b>\n"
        f"• Cấp VIP: <b>{u.get('vip_level', '')}</b> ({float(u.get('vip_points', 0)):.2f} điểm)\n"
        f"• Tổng nạp: <b>{_fmt_dot(u.get('total_deposit', 0))} đ</b>\n"
        f"• Tổng rút: <b>{_fmt_dot(u.get('total_withdraw', 0))} đ</b>\n"
        f"• Tổng cược: <b>{_fmt_dot(u.get('total_bet', 0))} đ</b>\n"
        f"• Cược hôm nay: <b>{_fmt_dot(u.get('bet_today', 0))} đ</b>\n\n"
        f"🎯 <b>VÒNG CƯỢC & THANH TOÁN</b>\n"
        f"• Mốc vòng cược: <b>{_fmt_dot(u.get('withdraw_target', 0))} đ</b> | Đã cược: <b>{_fmt_dot(u.get('withdraw_wagered', 0))} đ</b>\n"
        f"• Ngân hàng: {bank_str}\n"
        f"• Ví USDT ERC20: <code>{erc20}</code>\n\n"
        f"📊 <b>TƯƠNG TÁC & GIỚI THIỆU</b>\n"
        f"• Tin nhắn hôm nay: <b>{int(u.get('chat_msg_today', 0))} tin</b>\n"
        f"• Người giới thiệu: <code>{u.get('referrer_id') or 'Không có'}</code>\n"
        f"• Số người đã mời: <b>{len(u.get('referrals', []))}</b>"
    )


# ==================== ÉP TÀI / ÉP XỈU (/eptai, /epxiu, /tatep) ====================
def _parse_dice_triple(args: list[str]) -> tuple[int, int, int] | None:
    if not args:
        return None
    raw = re.sub(r"[^1-6]", "", args[0])
    if len(raw) != 3 or raw != args[0].strip():
        return None
    return (int(raw[0]), int(raw[1]), int(raw[2]))


def _is_valid_side_dice(side: str, dice: tuple[int, int, int]) -> bool:
    total = sum(dice)
    if side == "T":
        return 11 <= total <= 17
    if side == "X":
        return 4 <= total <= 10
    return False


def handle_force_tx_cmd(data: dict, chat_id, chat_type: str, user_obj: dict, side: str, args: list[str]) -> None:
    if not is_admin(user_obj) or chat_type != "private":
        return
    tx = ensure_tx(data)
    dice = _parse_dice_triple(args)
    if args and dice is None:
        send_message(chat_id, "❌ Bộ xúc xắc phải gồm 3 chữ số từ 1–6 (VD: <code>/eptai 665</code> hoặc <code>/epxiu 123</code>).")
        return

    side_name = "TÀI" if side == "T" else "XỈU"
    if dice is not None and not _is_valid_side_dice(side, dice):
        range_txt = "11–17" if side == "T" else "4–10"
        send_message(
            chat_id,
            f"❌ Bộ {dice[0]}-{dice[1]}-{dice[2]} (tổng {sum(dice)}) không phải {side_name}. "
            f"Hãy nhập 3 xúc xắc tổng {range_txt}.",
        )
        return

    cur = tx.get("rig_mode")
    if dice is None:
        if isinstance(cur, dict) and cur.get("type") == "side" and cur.get("side") == side:
            tx["rig_mode"] = None
            msg = f"✅ Đã tắt ép {side_name}, phiên tới quay về ngẫu nhiên."
        else:
            tx["rig_mode"] = {"type": "side", "side": side}
            msg = f"✅ Đã bật ép phiên tới: <b>{side_name}</b> (100% đúng cửa, tự reset sau 1 phiên)."
    else:
        tx["rig_mode"] = {"type": "dice", "side": side, "dice": list(dice)}
        msg = f"✅ Đã bật ép phiên tới: <b>{side_name}</b> — xúc xắc <code>{dice[0]}-{dice[1]}-{dice[2]}</code> (tự reset sau 1 phiên)."

    save_data(data)
    send_message(chat_id, msg)


def handle_tatep_cmd(data: dict, chat_id, chat_type: str, user_obj: dict) -> None:
    if not is_admin(user_obj) or chat_type != "private":
        return
    tx = ensure_tx(data)
    prev = tx.get("rig_mode")
    tx["rig_mode"] = None
    save_data(data)
    if isinstance(prev, dict):
        s_txt = prev.get("side") or prev.get("dice")
        msg = f"✅ Đã tắt ép ({s_txt}), phiên tiếp theo quay về ngẫu nhiên."
    else:
        msg = "ℹ️ Hiện không bật ép kết quả, phiên tiếp theo vẫn ngẫu nhiên."
    send_message(chat_id, msg)


def handle_admin_commands(data: dict, chat_id, chat_type: str, user_obj: dict, cmd: str, args: list[str]) -> bool:
    admin_cmds = (
        "/duyet", "/tuchoi", "/duyetrut", "/tuchoirut",
        "/taocode", "/xoacode", "/listcode",
        "/chinhxx", "/eptai", "/epxiu", "/tatep",
        "/checkid", "/cong", "/tru", "/setbalance",
        "/gostk", "/xoastk", "/bomhu", "/conghu",
        "/baotrinap", "/seticon", "/reseticon",
        "/seticontxbcr", "/reseticontxbcr",
    )
    if cmd not in admin_cmds:
        return False
    if not is_admin(user_obj):
        return True

    if cmd == "/eptai":
        handle_force_tx_cmd(data, chat_id, chat_type, user_obj, "T", args)
        return True
    if cmd == "/epxiu":
        handle_force_tx_cmd(data, chat_id, chat_type, user_obj, "X", args)
        return True
    if cmd == "/tatep":
        handle_tatep_cmd(data, chat_id, chat_type, user_obj)
        return True

    # Sửa icon chung (giữ mặc định cũ)
    if cmd == "/seticon" and chat_type == "private":
        custom = data.setdefault("custom_icons", {})
        if not args:
            lines = ["🎨 <b>DANH SÁCH ICON (giữ mặc định cũ)</b>"]
            for k, old_v in DEFAULT_ICONS.items():
                cur_v = custom.get(k)
                lines.append(f"• <code>{k}</code>: {cur_v + ' (đang sửa, cũ: ' + old_v + ')' if cur_v else old_v + ' (mặc định)'}")
            lines.append("\nDùng: <code>/seticon &lt;key&gt; &lt;icon&gt;</code> | <code>/reseticon &lt;key|all&gt;</code>")
            send_message(chat_id, "\n".join(lines))
            return True
        if len(args) < 2:
            send_message(chat_id, "Cách dùng: /seticon <key> <icon>")
            return True
        key = args[0].strip().lower()
        if key not in DEFAULT_ICONS:
            send_message(chat_id, "❌ Key icon không tồn tại. Gõ /seticon để xem danh sách.")
            return True
        custom[key] = " ".join(args[1:]).strip()
        save_data(data)
        send_message(chat_id, f"✅ Đã cập nhật <code>{key}</code> → {custom[key]} (cũ: {DEFAULT_ICONS[key]}).")
        return True

    if cmd == "/reseticon" and chat_type == "private":
        if not args:
            send_message(chat_id, "Cách dùng: /reseticon <key|all>")
            return True
        target = args[0].strip().lower()
        custom = data.setdefault("custom_icons", {})
        if target == "all":
            for k in DEFAULT_ICONS:
                custom.pop(k, None)
            save_data(data)
            send_message(chat_id, "✅ Đã khôi phục toàn bộ icon chung về mặc định cũ.")
        elif target in DEFAULT_ICONS:
            custom.pop(target, None)
            save_data(data)
            send_message(chat_id, f"✅ Đã khôi phục <code>{target}</code> về {DEFAULT_ICONS[target]}.")
        return True

    # Sửa icon Tài Xỉu & Baccarat (giữ mặc định cũ)
    if cmd == "/seticontxbcr" and chat_type == "private":
        custom = data.setdefault("custom_icons", {})
        if not args:
            lines = ["🎲 <b>ICON TÀI XỈU & BACCARAT (giữ nguyên mặc định)</b>"]
            for k, old_v in TX_BCR_DEFAULT_ICONS.items():
                cur_v = custom.get(k)
                lines.append(f"• <code>{k}</code>: {cur_v + ' (đang sửa, cũ: ' + old_v + ')' if cur_v else old_v + ' (mặc định)'}")
            lines.append("\nSửa: <code>/seticontxbcr &lt;key&gt; &lt;icon&gt;</code> | <code>/reseticontxbcr &lt;key|all&gt;</code>")
            send_message(chat_id, "\n".join(lines))
            return True
        if len(args) < 2:
            send_message(chat_id, "Cách dùng: /seticontxbcr <key> <icon>")
            return True
        key = args[0].strip().lower()
        if key not in TX_BCR_DEFAULT_ICONS:
            send_message(chat_id, "❌ Key không thuộc Tài Xỉu / Baccarat.")
            return True
        custom[key] = " ".join(args[1:]).strip()
        save_data(data)
        send_message(chat_id, f"✅ Đã lưu <code>{key}</code> → {custom[key]} (cũ: {TX_BCR_DEFAULT_ICONS[key]}).")
        return True

    if cmd == "/reseticontxbcr" and chat_type == "private":
        if not args:
            send_message(chat_id, "Cách dùng: /reseticontxbcr <key|all>")
            return True
        target = args[0].strip().lower()
        custom = data.setdefault("custom_icons", {})
        if target == "all":
            for k in TX_BCR_DEFAULT_ICONS:
                custom.pop(k, None)
            save_data(data)
            send_message(chat_id, "✅ Đã khôi phục toàn bộ icon Tài Xỉu & Baccarat về mặc định cũ.")
        elif target in TX_BCR_DEFAULT_ICONS:
            custom.pop(target, None)
            save_data(data)
            send_message(chat_id, f"✅ Đã khôi phục <code>{target}</code> về {TX_BCR_DEFAULT_ICONS[target]}.")
        return True

    if cmd == "/checkid":
        if not args or not args[0].strip().isdigit():
            send_message(chat_id, "Cách dùng: /checkid <ID người chơi>")
            return True
        send_message(chat_id, format_user_full_info(data, args[0].strip()))
        return True

    users = data.setdefault("users", {})
    if cmd == "/taocode":
        handle_tao_code(data, chat_id, user_obj, args)
        return True
    if cmd in ("/cong", "/tru", "/setbalance") and len(args) >= 2:
        t_id = args[0].strip()
        raw_amt = args[1].replace(".", "").replace(",", "").strip()
        if t_id in users and raw_amt.isdigit():
            amt = int(raw_amt)
            u = users[t_id]
            ensure_user_fields(u)
            if cmd == "/cong":
                u["balance"] = int(u.get("balance", 0)) + amt
            elif cmd == "/tru":
                u["balance"] = max(0, int(u.get("balance", 0)) - amt)
            else:
                u["balance"] = amt
            save_data(data)
            send_message(chat_id, f"✅ Số dư mới của <code>{t_id}</code>: <b>{_fmt_dot(u['balance'])}</b>")
        return True

    if cmd in ("/duyet", "/tuchoi") and args:
        code = args[0].strip().upper()
        dep = data.setdefault("deposits", {}).get(code)
        if not isinstance(dep, dict) or dep.get("status") != "pending":
            send_message(chat_id, "❌ Không tìm thấy đơn nạp chờ duyệt.")
            return True
        t_u = users.get(str(dep.get("uid")))
        if cmd == "/duyet":
            dep["status"] = "approved"
            amt = int(dep.get("amount", 0))
            bonus = int(dep.get("bonus", round(amt * DEPOSIT_BONUS_RATE)))
            if isinstance(t_u, dict):
                ensure_user_fields(t_u)
                t_u["balance"] = int(t_u.get("balance", 0)) + amt + bonus
                apply_deposit_wager_req(t_u, amt)
                send_message(dep["uid"], format_deposit_success_msg(amt, bonus, int(t_u["withdraw_target"]), int(t_u["balance"]), code))
            save_data(data)
            send_message(chat_id, f"✅ Đã duyệt nạp <code>{code}</code>.")
        else:
            dep["status"] = "rejected"
            save_data(data)
            send_message(chat_id, f"🚫 Đã từ chối nạp <code>{code}</code>.")
        return True

    if cmd in ("/duyetrut", "/tuchoirut") and args:
        code = args[0].strip().upper()
        wd = data.setdefault("withdraws", {}).get(code)
        if not isinstance(wd, dict) or wd.get("status") != "pending":
            send_message(chat_id, "❌ Không tìm thấy đơn rút chờ duyệt.")
            return True
        wd_uid = str(wd.get("uid"))
        t_u = users.get(wd_uid)
        amt = int(wd.get("amount", 0))
        if cmd == "/duyetrut":
            wd["status"] = "approved"
            if isinstance(t_u, dict):
                ensure_user_fields(t_u)
                t_u["total_withdraw"] = int(t_u.get("total_withdraw", 0)) + amt
            save_data(data)
            send_message(chat_id, f"✅ Đã duyệt rút <code>{code}</code>.")
        else:
            wd["status"] = "rejected"
            if isinstance(t_u, dict):
                ensure_user_fields(t_u)
                t_u["balance"] = int(t_u.get("balance", 0)) + amt
            save_data(data)
            send_message(chat_id, f"🚫 Đã từ chối rút <code>{code}</code> và hoàn tiền.")
        return True

    return False


def send_top_menu(data: dict, chat_id, uid: str, user: dict) -> None:
    ensure_user_fields(user)
    send_message(chat_id, f"🔥 <b>TOP CƯỢC NGÀY {_today_dmy()}</b>")


def send_top_deposit_menu(data: dict, chat_id) -> None:
    send_message(chat_id, "💎 <b>BXH TỔNG NẠP</b>")


def send_top_withdraw_menu(data: dict, chat_id) -> None:
    send_message(chat_id, "💸 <b>BXH TỔNG RÚT</b>")


def send_referral_menu(chat_id, uid: str, user: dict) -> None:
    ensure_user_fields(user)
    invite_link = f"https://t.me/{REF_BOT_USERNAME}?start={uid}"
    send_message(chat_id, f"<b>GIỚI THIỆU BẠN</b>\n➡️ Link mời: <code>{invite_link}</code>")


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
    send_message(
        chat_id,
        "🏆 <b>TOP TƯƠNG TÁC HÔM NAY</b>\n"
        f"📌 Đạt mốc <b>{MILESTONE_MSG_COUNT} tin nhắn hợp lệ/ngày</b> sẽ được tự động gửi code riêng qua DM.\n\n"
        + "\n".join(rank_lines)
        + f"\n\n🐒 Số tin nhắn hợp lệ hôm nay của bạn: <b>{my_cnt} tin</b>",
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
        val_float = float(num_str.replace(",", "."))
        return int(round(val_float * (1_000 if unit == "k" else 1_000_000)))
    cleaned = raw.replace(".", "").replace(",", "")
    return int(cleaned) if cleaned.isdigit() else None


def _roll_dice_with_motion(chat_id, session_id: int, tx: dict, dice_delay: float = 1.4, retry_delay: float = 2.0, max_attempts: int = 20) -> list[int]:
    rig_mode = tx.get("rig_mode")
    side = None
    target_dice = None
    if isinstance(rig_mode, dict):
        side = rig_mode.get("side")
        if rig_mode.get("type") == "dice" and isinstance(rig_mode.get("dice"), list):
            target_dice = [int(x) for x in rig_mode["dice"]]

    # Không ép: tung chậm 3 viên bình thường tại nhóm chính
    if side not in ("T", "X"):
        d1 = send_dice_value(chat_id, "🎲")
        time.sleep(dice_delay)
        d2 = send_dice_value(chat_id, "🎲")
        time.sleep(dice_delay)
        d3 = send_dice_value(chat_id, "🎲")
        return [d1, d2, d3]

    # Có ép: tung ngầm ở STAGING_CHAT_ID để không lộ viên lệch ra nhóm chính
    tx["rig_mode"] = None
    if _has_valid_staging_chat():
        for attempt in range(max_attempts):
            vals = []
            mids = []
            for i in range(3):
                v, mid = send_dice_full(STAGING_CHAT_ID, "🎲")
                vals.append(v)
                mids.append(mid)
                if i < 2:
                    time.sleep(dice_delay)
            for mid in mids:
                delete_message_safe(STAGING_CHAT_ID, mid)
            total = sum(vals)
            ok_side = (side == "T" and 11 <= total <= 17) or (side == "X" and 4 <= total <= 10)
            ok_exact = (target_dice is None) or (vals == target_dice)
            if ok_side and ok_exact:
                return vals
            if attempt < max_attempts - 1:
                time.sleep(retry_delay)

    # Fallback đúng cửa 100% (không lộ viên lệch)
    if target_dice and len(target_dice) == 3:
        return target_dice
    while True:
        cand = [random.randint(1, 6), random.randint(1, 6), random.randint(1, 6)]
        if (side == "T" and 11 <= sum(cand) <= 17) or (side == "X" and 4 <= sum(cand) <= 10):
            return cand


def start_new_tx_round(data: dict, chat_id) -> None:
    set_group_chat_locked(chat_id, False)
    tx = ensure_tx(data)
    tx["phase"] = "betting"
    tx["round_start_ts"] = int(time.time())
    tx["announced_marks"] = []
    tx["bets"] = []
    tx["cai"] = None
    tx["lucky_number"] = None
    tx["lucky_reward"] = 0
    tx["lucky_claimed_by"] = []
    save_data(data)
    send_message(
        chat_id,
        f"{get_tx_bcr_icon(data, 'tx_round')} <b>{TX_BRAND_HEADER}</b>\n"
        f"{get_tx_bcr_icon(data, 'tx_bet_open')} <b>Xin mời đặt cược phiên XX #{tx['session']}</b> ({ROUND_DURATION_SEC}s)",
    )


def settle_tx_and_open_cai(data: dict, chat_id) -> None:
    set_group_chat_locked(chat_id, True)
    tx = ensure_tx(data)
    session_id = int(tx["session"])
    bets = tx.get("bets", [])

    send_message(
        chat_id,
        f"🔒 <b>Đã khóa chat nhóm để mở bát phiên #{session_id}!</b>\n"
        f"{get_tx_bcr_icon(data, 'tx_bet_close')} <b>Bắt đầu tung XX phiên #{session_id}</b>",
    )
    dice = _roll_dice_with_motion(chat_id, session_id, tx)
    total = sum(dice)
    verdict = "TÀI" if total >= 11 else "XỈU"
    parity = "LẺ" if (total % 2 == 1) else "CHẴN"
    dice_str = " ".join(str(d) for d in dice)
    publish_history_only(session_id, dice)

    users = data.setdefault("users", {})
    for bet in bets:
        u_info = users.get(str(bet.get("uid", "")))
        if not isinstance(u_info, dict):
            continue
        stake = int(bet.get("amount", 0))
        btype = bet.get("type")
        won = (btype == "T" and total >= 11) or (btype == "X" and total <= 10) or (btype == "C" and total % 2 == 0) or (btype == "L" and total % 2 == 1)
        if won:
            u_info["balance"] = int(u_info.get("balance", 0)) + int(round(stake * 1.9))
            u_info["win_streak"] = int(u_info.get("win_streak", 0)) + 1
            u_info["lose_streak"] = 0
        else:
            u_info["lose_streak"] = int(u_info.get("lose_streak", 0)) + 1
            u_info["win_streak"] = 0

    tx.setdefault("history", []).append({"session": session_id, "dice": dice, "total": total, "verdict": verdict, "parity": parity})
    tx["history"] = tx["history"][-30:]
    tx["session"] = session_id + 1
    tx["bets"] = []
    tx["phase"] = "cai_window"
    tx["cai_end_ts"] = int(time.time()) + CAI_WINDOW_SEC
    save_data(data)

    send_message(
        chat_id,
        f"{get_tx_bcr_icon(data, 'tx_dice')} <b>Kết quả XX phiên #{session_id}</b>\n"
        f"<b>{dice_str} ➡️ {verdict} {parity}</b> (Tổng: <b>{total}</b>)",
    )


def handle_tx_bet(data: dict, chat_id, uid: str, user: dict, text: str, chat_type: str = "private", reply_to_msg_id: int | None = None) -> bool:
    parts = text.strip().split()
    if len(parts) < 2:
        return False
    head = parts[0].upper()
    if head not in BASIC_ALIASES and head not in XIEN_ALIASES and head not in ("D1", "D2", "D3"):
        return False
    tx = ensure_tx(data)
    if tx.get("phase") != "betting":
        send_message(chat_id, "Hiện chưa có phiên mở cược.", reply_to_message_id=reply_to_msg_id)
        return True
    ensure_user_fields(user)
    bal = int(user.get("balance", 0))
    amt = _parse_tx_amount(parts[1], bal, NEWBIE_MAX_BET if is_tan_thu(user) else TX_MAX_BET)
    if amt is None or amt < TX_MIN_BET or bal < amt:
        return False
    user["balance"] = bal - amt
    record_wager(user, amt)
    btype = BASIC_ALIASES[head][0] if head in BASIC_ALIASES else head
    tx["bets"].append({"uid": uid, "type": btype, "amount": amt, "label": head})
    save_data(data)
    send_message(chat_id, f"✅ Đặt thành công {head} · <b>{_fmt_dot(amt)}</b>", reply_to_message_id=reply_to_msg_id)
    return True


def start_new_bcr_round(data: dict, chat_id) -> None:
    set_group_chat_locked(chat_id, False)
    bcr = ensure_bcr(data)
    bcr["phase"] = "betting"
    bcr["round_start_ts"] = int(time.time())
    bcr["bets"] = []
    save_data(data)
    send_message(chat_id, f"{get_tx_bcr_icon(data, 'bcr_room')} <b>Bắt đầu nhận cược Baccarat • Phiên #{bcr['session']}</b>")


def settle_bcr_round(data: dict, chat_id) -> None:
    set_group_chat_locked(chat_id, True)
    bcr = ensure_bcr(data)
    sess = int(bcr["session"])
    c_pts = sum(send_dice_value(chat_id, "🎲") for _ in range(3)) % 10
    b_pts = sum(send_dice_value(chat_id, "🎲") for _ in range(3)) % 10
    winner = "Cái" if b_pts > c_pts else ("Con" if c_pts > b_pts else "Hòa")
    bcr["session"] = sess + 1
    bcr["bets"] = []
    bcr["phase"] = "idle"
    save_data(data)
    send_message(chat_id, f"🎉 <b>Kết quả BCR #{sess}</b>: Con {c_pts} · Cái {b_pts} → <b>{winner}</b>")


def handle_bcr_bet(data: dict, chat_id, uid: str, user: dict, text: str, reply_to_msg_id: int | None = None) -> bool:
    return False


def tick_tx_scheduler(data: dict) -> None:
    if not _has_valid_group_chat():
        return
    tx = ensure_tx(data)
    now_ts = int(time.time())
    phase = tx.get("phase", "idle")
    if phase == "idle":
        start_new_tx_round(data, GROUP_CHAT_ID)
    elif phase == "betting" and (now_ts - int(tx.get("round_start_ts", now_ts))) >= ROUND_DURATION_SEC:
        settle_tx_and_open_cai(data, GROUP_CHAT_ID)
    elif phase == "cai_window" and now_ts >= int(tx.get("cai_end_ts", 0)):
        start_new_tx_round(data, GROUP_CHAT_ID)


def tick_bcr_scheduler(data: dict) -> None:
    if not _has_valid_bcr_chat():
        return
    bcr = ensure_bcr(data)
    now_ts = int(time.time())
    if bcr.get("phase") == "idle":
        start_new_bcr_round(data, BCR_GROUP_CHAT_ID)
    elif bcr.get("phase") == "betting" and (now_ts - int(bcr.get("round_start_ts", now_ts))) >= BCR_ROUND_DURATION_SEC:
        settle_bcr_round(data, BCR_GROUP_CHAT_ID)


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

    if cb_data == "wd_erc20":
        exp = int(time.time()) + WITHDRAW_TIMEOUT_MIN * 60
        user["wd_flow"] = {"step": "wait_addr", "expires_at": exp}
        save_data(data)
        send_message(chat_id, f"Nhập địa chỉ ví nhận USDT mạng ERC20 trong vòng {WITHDRAW_TIMEOUT_MIN} phút. Gửi /huy để hủy.")
        return

    if cb_data == "wd_bank":
        send_message(chat_id, "🏦 Dùng lệnh <code>/rut [số tiền]</code> hoặc <code>/rut all</code> để rút về ngân hàng đã cài đặt.")
        return

    if cb_data.startswith("nap:"):
        raw_amt = cb_data.split(":", 1)[1]
        if raw_amt.isdigit():
            create_deposit_order(data, chat_id, from_user, int(raw_amt))
        return
    if cb_data == "nap_usd:menu":
        send_usd_deposit_menu(chat_id, uid, user, data, from_user)
        return
    if cb_data == "nap_card:menu":
        send_card_deposit_menu(chat_id, data, from_user)
        return
    if cb_data.startswith("nap_card_type:"):
        send_card_type_detail(chat_id, cb_data.split(":", 1)[1])
        return
    if cb_data.startswith("game:"):
        gkey = cb_data.split(":", 1)[1]
        if gkey == "tx_san_hu":
            send_message_markup(chat_id, TX_SAN_HU_TEXT, {"inline_keyboard": [[{"text": "Chơi Ngay", "url": GROUP_LINK}]]})
        elif gkey in GAME_GUIDES:
            send_message(chat_id, GAME_GUIDES[gkey])
        return
    if cb_data == "acc:vip":
        send_vip_menu(chat_id, user)
    elif cb_data == "acc:ket_sat":
        handle_ket_sat(data, chat_id, uid, user, "gui", [])
    elif cb_data == "acc:menu":
        send_account_menu(data, chat_id, uid, user)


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

    # Ưu tiên bắt luồng nhập ví USDT ERC20 trong DM
    if chat_type == "private" and handle_withdraw_erc20_text(data, chat_id, uid, user, text):
        return

    record_group_interaction(data, chat_type, uid, user, text, user_obj)
    lower = text.lower()

    if "danh sách game" in lower:
        send_game_list_menu(chat_id)
        return
    if "tài khoản" in lower:
        send_account_menu(data, chat_id, uid, user)
        return
    if "nạp tiền" in lower:
        send_deposit_menu(chat_id, data, user_obj)
        return
    if "rút tiền" in lower:
        send_withdraw_menu(chat_id, uid, user)
        return
    if "giới thiệu" in lower:
        send_referral_menu(chat_id, uid, user)
        return
    if "đua top" in lower:
        send_top_menu(data, chat_id, uid, user)
        return
    if lower in ("event", "🏆 event") or lower.endswith("event"):
        send_event_interaction_menu(data, chat_id, uid, user, user_obj)
        return
    if "lệnh" in lower and len(lower) <= 10:
        send_help(chat_id, is_admin(user_obj))
        return

    if text.startswith("/"):
        parts = text.split()
        cmd = parts[0].lower().split("@")[0]
        args = parts[1:]

        if handle_admin_commands(data, chat_id, chat_type, user_obj, cmd, args):
            return

        if cmd == "/start":
            send_start_menu(data, chat_id, uid, user, chat_type)
            return
        if cmd in ("/help", "/menu"):
            send_help(chat_id, is_admin(user_obj))
            return
        if cmd == "/sd":
            send_message(chat_id, f"👍 Ví Mu88：<b>{_fmt_dot(user.get('balance', 0))}</b>", reply_to_message_id=msg_id)
            return
        if cmd in ("/rut", "/rutbank"):
            handle_rut(data, chat_id, uid, user, args)
            return
        if cmd == "/caidatbank":
            handle_caidatbank(data, chat_id, uid, user, args)
            return
        if cmd == "/nap":
            if not args:
                send_deposit_menu(chat_id, data, user_obj)
            elif args[0].replace(".", "").isdigit():
                create_deposit_order(data, chat_id, user_obj, int(args[0].replace(".", "")))
            return
        if cmd in ("/giftcode", "/nhapcode", "/code"):
            handle_nhap_code(data, chat_id, uid, user, args)
            return
        if cmd == "/muagift":
            handle_mua_gift(data, chat_id, uid, user, args)
            return
        if cmd == "/doidiemvip":
            handle_doidiemvip(data, chat_id, uid, user, args)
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
        if cmd == "/tanthu":
            handle_nhan_tanthu(data, chat_id, uid, user)
            return
        if cmd == "/baodanh":
            handle_fan_cung_check(data, chat_id, uid, user, user_obj)
            return
        if cmd == "/ref":
            send_referral_menu(chat_id, uid, user)
            return
        if cmd == "/bxh":
            send_top_menu(data, chat_id, uid, user)
            return
        if cmd == "/bxhn":
            send_top_deposit_menu(data, chat_id)
            return
        if cmd == "/bxhr":
            send_top_withdraw_menu(data, chat_id)
            return
        return

    handle_tx_bet(data, chat_id, uid, user, text, chat_type=chat_type, reply_to_msg_id=msg_id)


def _poll_once(data: dict, poll_timeout: int = 20, http_timeout: int = 30) -> bool:
    changed = False
    offset = int(data.get("last_update_id", 0)) + 1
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
            print("UPD_ERR:", repr(e))
    return changed


def run_forever() -> None:
    data = load_data()
    print(f"BOT_STARTED: users={len(data.get('users', {}))}")
    last_save_ts = time.time()
    while True:
        try:
            tick_tx_scheduler(data)
            tick_bcr_scheduler(data)
            tick_daily_milestone_scheduler(data)
            had_updates = _poll_once(data, poll_timeout=20, http_timeout=30)
            if had_updates or (time.time() - last_save_ts) >= 5.0:
                save_data(data)
                last_save_ts = time.time()
            if not had_updates:
                time.sleep(0.2)
        except KeyboardInterrupt:
            save_data(data)
            break
        except Exception as e:
            print("LOOP_ERR:", repr(e))
            time.sleep(1.0)


class _HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"OK")

    def log_message(self, format, *args):
        return


def _start_web_server() -> None:
    port = int(os.environ.get("PORT", "10000"))
    server = HTTPServer(("0.0.0.0", port), _HealthHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()


if __name__ == "__main__":
    _start_web_server()
    run_forever()
