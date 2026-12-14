import os
import json
import time
import random
import string
import urllib.parse
import urllib.request
from datetime import datetime, timezone, timedelta

BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
API_BASE = f"https://api.telegram.org/bot{BOT_TOKEN}" if BOT_TOKEN else ""
DATA_FILE = os.environ.get("DATA_FILE", "data.json")

GROUP_CHAT_ID = os.environ.get("GROUP_CHAT_ID", "").strip()
ADMIN_IDS = {
    x.strip()
    for x in os.environ.get("ADMIN_IDS", "").split(",")
    if x.strip()
}
REF_BOT_USERNAME = os.environ.get("REF_BOT_USERNAME", "").strip().lstrip("@")

BANK_BIN = os.environ.get("BANK_BIN", "970432").strip()
BANK_NAME = os.environ.get("BANK_NAME", "VPB").strip()
BANK_ACCOUNT = os.environ.get("BANK_ACCOUNT", "AGBSPFZGJS5E867XRUQ").strip()
BANK_HOLDER = os.environ.get("BANK_HOLDER", "NGUYEN DUY KHANH").strip()

DEPOSIT_COOLDOWN_SEC = int(os.environ.get("DEPOSIT_COOLDOWN_SEC", "180"))
ROUND_DURATION_SEC = int(os.environ.get("ROUND_DURATION_SEC", "60"))
CAI_WINDOW_SEC = int(os.environ.get("CAI_WINDOW_SEC", "15"))

BANK_BIN_MAP = {
    "VPB": "970432", "VPBANK": "970432",
    "VCB": "970436", "VIETCOMBANK": "970436",
    "TCB": "970407", "TECHCOMBANK": "970407",
    "MB": "970422", "MBB": "970422", "MBBANK": "970422",
    "ACB": "970416",
    "BIDV": "970418",
    "ICB": "970415", "VTB": "970415", "VIETINBANK": "970415",
    "TPB": "970423", "TPBANK": "970423",
    "STB": "970403", "SACOMBANK": "970403",
    "VIB": "970441",
    "SHB": "970443",
    "MSB": "970426",
    "OCB": "970448",
    "HDB": "970437", "HDBANK": "970437",
}
def _default_data() -> dict:
    return {
        "users": {},
        "orders": {},
        "giftcodes": {},
        "bank_config": {
            "bin": BANK_BIN,
            "name": BANK_NAME,
            "account": BANK_ACCOUNT,
            "holder": BANK_HOLDER,
        },
        "deposit_cooldown_sec": DEPOSIT_COOLDOWN_SEC,
        "group_nap_to_bot": True,
        "maintenance": False,
        "maintenance_reason": "Hệ thống đang bảo trì nâng cấp, vui lòng quay lại sau.",
        "tx": {
            "phase": "idle",
            "session_id": 228396,
            "round_start_ts": 0,
            "cai_end_ts": 0,
            "announced_marks": [],
            "bets": {},
            "history": [],
            "rig_mode": None,
        },
    }


def load_data() -> dict:
    global BANK_BIN, BANK_NAME, BANK_ACCOUNT, BANK_HOLDER, DEPOSIT_COOLDOWN_SEC
    if not os.path.exists(DATA_FILE):
        d = _default_data()
        save_data(d)
        return d
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            d = json.load(f)
        if not isinstance(d, dict):
            d = _default_data()
    except Exception:
        d = _default_data()

    d.setdefault("users", {})
    d.setdefault("orders", {})
    d.setdefault("giftcodes", {})

    bc = d.get("bank_config")
    if isinstance(bc, dict):
        if bc.get("bin"):
            BANK_BIN = str(bc["bin"]).strip()
        if bc.get("name"):
            BANK_NAME = str(bc["name"]).strip()
        if bc.get("account"):
            BANK_ACCOUNT = str(bc["account"]).strip()
        if bc.get("holder"):
            BANK_HOLDER = str(bc["holder"]).strip()

    if isinstance(d.get("deposit_cooldown_sec"), int):
        DEPOSIT_COOLDOWN_SEC = max(0, d["deposit_cooldown_sec"])

    d.setdefault("group_nap_to_bot", True)
    d.setdefault("maintenance", False)
    d.setdefault("maintenance_reason", "Hệ thống đang bảo trì nâng cấp, vui lòng quay lại sau.")
    d.setdefault("tx", _default_data()["tx"])
    return d


def save_data(data: dict) -> None:
    tmp = f"{DATA_FILE}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, DATA_FILE)
def _api_post(method: str, payload: dict) -> dict:
    if not API_BASE:
        return {}
    url = f"{API_BASE}/{method}"
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return {}


def send_message(chat_id, text: str, reply_markup: dict | None = None, parse_mode: str = "HTML") -> dict:
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": parse_mode,
        "disable_web_page_preview": True,
    }
    if reply_markup:
        payload["reply_markup"] = reply_markup
    return _api_post("sendMessage", payload)


def answer_callback(callback_query_id: str, text: str = "", show_alert: bool = False) -> None:
    _api_post(
        "answerCallbackQuery",
        {
            "callback_query_id": callback_query_id,
            "text": text,
            "show_alert": show_alert,
        },
    )


def send_dice_value(chat_id, emoji: str = "🎲") -> int:
    res = _api_post("sendDice", {"chat_id": chat_id, "emoji": emoji})
    try:
        return int(res.get("result", {}).get("dice", {}).get("value", 0)) or random.randint(1, 6)
    except Exception:
        return random.randint(1, 6)


def fmt_money(n: int) -> str:
    return f"{int(n):,}".replace(",", ".") + "đ"


def is_admin(user_obj: dict | None) -> bool:
    if not user_obj:
        return False
    uid = str(user_obj.get("id", ""))
    return uid in ADMIN_IDS
def get_or_create_user(data: dict, user_obj: dict) -> dict:
    uid = str(user_obj.get("id", ""))
    users = data.setdefault("users", {})
    username = user_obj.get("username") or ""
    full_name = " ".join(
        x for x in [user_obj.get("first_name", ""), user_obj.get("last_name", "")] if x
    ).strip() or f"User{uid}"

    if uid not in users:
        users[uid] = {
            "id": uid,
            "username": username,
            "name": full_name,
            "balance": 0,
            "last_deposit_ts": 0,
            "created_at": int(time.time()),
        }
    else:
        users[uid]["username"] = username
        users[uid]["name"] = full_name
        users[uid].setdefault("balance", 0)
        users[uid].setdefault("last_deposit_ts", 0)
    return users[uid]


def main_reply_keyboard() -> dict:
    return {
        "keyboard": [
            [{"text": "🎲 Danh sách game"}, {"text": "👤 Tài Khoản"}],
            [{"text": "💳 Nạp Tiền"}, {"text": "💸 Rút Tiền"}],
            [{"text": "🤝 Giới Thiệu"}, {"text": "🔥 Đua top"}],
            [{"text": "🏆 Event"}, {"text": "📋 Lệnh"}],
        ],
        "resize_keyboard": True,
    }


def deposit_amount_keyboard() -> dict:
    return {
        "inline_keyboard": [
            [
                {"text": "50.000đ", "callback_data": "nap_50000"},
                {"text": "100.000đ", "callback_data": "nap_100000"},
                {"text": "200.000đ", "callback_data": "nap_200000"},
            ],
            [
                {"text": "500.000đ", "callback_data": "nap_500000"},
                {"text": "1.000.000đ", "callback_data": "nap_1000000"},
                {"text": "2.000.000đ", "callback_data": "nap_2000000"},
            ],
            [
                {"text": "5.000.000đ", "callback_data": "nap_5000000"},
                {"text": "10.000.000đ", "callback_data": "nap_10000000"},
                {"text": "20.000.000đ", "callback_data": "nap_20000000"},
            ],
        ]
    }
def build_vietqr_url(amount: int, content: str) -> str:
    acc_encoded = urllib.parse.quote(BANK_ACCOUNT)
    holder_encoded = urllib.parse.quote(BANK_HOLDER)
    info_encoded = urllib.parse.quote(content)
    return (
        f"https://img.vietqr.io/image/{BANK_BIN}-{acc_encoded}-compact2.png"
        f"?amount={int(amount)}&addInfo={info_encoded}&accountName={holder_encoded}"
    )


def group_deposit_redirect_markup() -> dict:
    bot_user = REF_BOT_USERNAME or "bot"
    url = f"https://t.me/{bot_user}?start=nap"
    return {
        "inline_keyboard": [
            [{"text": "💸 Nạp tiền tại đây", "url": url}]
        ]
    }


def create_deposit_order(data: dict, user_obj: dict, amount: int) -> str:
    u = get_or_create_user(data, user_obj)
    now_ts = int(time.time())
    last_ts = int(u.get("last_deposit_ts", 0))
    remain = DEPOSIT_COOLDOWN_SEC - (now_ts - last_ts)
    if remain > 0:
        mins, secs = divmod(remain, 60)
        time_str = f"{mins} phút {secs} giây" if mins else f"{secs} giây"
        return f"⏳ Bạn vui lòng chờ <b>{time_str}</b> trước khi tạo lệnh nạp tiếp theo."

    u["last_deposit_ts"] = now_ts
    order_code = "".join(random.choices(string.ascii_uppercase + string.digits, k=12))
    bonus = int(amount * 0.04)
    total_recv = amount + bonus
    qr_url = build_vietqr_url(amount, order_code)

    data.setdefault("orders", {})[order_code] = {
        "code": order_code,
        "uid": u["id"],
        "amount": amount,
        "bonus": bonus,
        "total_recv": total_recv,
        "status": "pending",
        "created_at": now_ts,
    }
    save_data(data)

    support_markup = None
    if REF_BOT_USERNAME:
        support_markup = {
            "inline_keyboard": [
                [{"text": "🛟 Hỗ trợ", "url": f"https://t.me/{REF_BOT_USERNAME}"}]
            ]
        }

    return (
        f"🔗 Link mã QR: {qr_url}\n\n"
        f"📌 <b>Lệnh nạp {fmt_money(amount)} đã tạo.</b>\n\n"
        f"🏦 Ngân hàng: <b>{BANK_NAME}</b>\n"
        f"💳 Số TK: <code>{BANK_ACCOUNT}</code>\n"
        f"👤 Chủ TK: <b>{BANK_HOLDER}</b>\n"
        f"💵 Số tiền: <b>{int(amount):,}</b>\n"
        f"🎁 KM nạp (4%): +{int(bonus):,} (Tổng nhận: {int(total_recv):,})\n"
        f"📝 Nội dung nạp: <code>{order_code}</code>\n"
        f"⏳ Hiệu lực: 10 phút\n\n"
        f"✅ Sau khi chuyển khoản thành công 3p chưa nhận được tiền liên hệ hỗ trợ bên dưới.",
        support_markup,
    )
def handle_admin_system_commands(data: dict, chat_id, user_obj: dict, cmd: str, args: list[str]) -> bool:
    global BANK_BIN, BANK_NAME, BANK_ACCOUNT, BANK_HOLDER

    if cmd not in ("/setbank", "/checkbank", "/baotri"):
        return False
    if not is_admin(user_obj):
        return True

    if cmd == "/checkbank":
        send_message(
            chat_id,
            "🏦 <b>THÔNG TIN BANK NẠP HIỆN TẠI</b>\n"
            f"• Ngân hàng: <b>{BANK_NAME}</b> (BIN: <code>{BANK_BIN}</code>)\n"
            f"• Số TK: <code>{BANK_ACCOUNT}</code>\n"
            f"• Chủ TK: <b>{BANK_HOLDER}</b>",
        )
        return True

    if cmd == "/setbank":
        if len(args) < 3:
            send_message(
                chat_id,
                "❌ Cú pháp: <code>/setbank [ngân_hàng] [stk] [chủ_tk]</code>\n"
                "• VD: <code>/setbank VPB AGBSPFZGJS5E867XRUQ NGUYEN DUY KHANH</code>\n"
                "• Kèm BIN: <code>/setbank VPB|970432 123456 NGUYEN VAN A</code>",
            )
            return True

        raw_bank = args[0].strip().upper()
        if "|" in raw_bank:
            b_name, b_bin = [x.strip() for x in raw_bank.split("|", 1)]
        else:
            b_name = raw_bank
            b_bin = BANK_BIN_MAP.get(b_name, BANK_BIN)

        b_stk = args[1].strip()
        b_holder = " ".join(args[2:]).strip().upper()

        BANK_BIN = b_bin
        BANK_NAME = b_name
        BANK_ACCOUNT = b_stk
        BANK_HOLDER = b_holder
        data["bank_config"] = {
            "bin": BANK_BIN,
            "name": BANK_NAME,
            "account": BANK_ACCOUNT,
            "holder": BANK_HOLDER,
        }
        save_data(data)
        send_message(
            chat_id,
            "✅ <b>Đã cập nhật Bank nạp tiền thành công!</b>\n"
            f"• Ngân hàng: <b>{BANK_NAME}</b> (BIN: <code>{BANK_BIN}</code>)\n"
            f"• Số TK: <code>{BANK_ACCOUNT}</code>\n"
            f"• Chủ TK: <b>{BANK_HOLDER}</b>",
        )
        return True

    if cmd == "/baotri":
        if not args:
            status = "🔴 ĐANG BẬT" if data.get("maintenance") else "🟢 ĐANG TẮT"
            reason = data.get("maintenance_reason", "")
            send_message(
                chat_id,
                f"🛠 <b>TRẠNG THÁI BẢO TRÌ: {status}</b>\n"
                f"• Lý do: <i>{reason}</i>\n\n"
                "• Bật: <code>/baotri on [lý_do]</code>\n"
                "• Tắt: <code>/baotri off</code>",
            )
            return True

        mode = args[0].strip().lower()
        if mode in ("on", "bat", "1"):
            reason = " ".join(args[1:]).strip() or "Hệ thống đang bảo trì nâng cấp, vui lòng quay lại sau."
            data["maintenance"] = True
            data["maintenance_reason"] = reason
            save_data(data)
            send_message(chat_id, f"🔴 <b>Đã BẬT bảo trì!</b>\n• Lý do: <i>{reason}</i>")
            if GROUP_CHAT_ID:
                send_message(GROUP_CHAT_ID, f"🛠 <b>THÔNG BÁO BẢO TRÌ</b>\n{reason}")
            return True

        if mode in ("off", "tat", "0"):
            data["maintenance"] = False
            save_data(data)
            send_message(chat_id, "🟢 <b>Đã TẮT bảo trì!</b> Hệ thống hoạt động bình thường.")
            if GROUP_CHAT_ID:
                send_message(GROUP_CHAT_ID, "✅ <b>Hệ thống đã bảo trì xong!</b> Mời anh em tiếp tục đặt cược.")
            return True

        send_message(chat_id, "❌ Cú pháp: <code>/baotri on [lý_do]</code> hoặc <code>/baotri off</code>")
        return True

    return False


def handle_admin_commands(data: dict, chat_id, user_obj: dict, cmd: str, args: list[str]) -> bool:
    if handle_admin_system_commands(data, chat_id, user_obj, cmd, args):
        return True
    if not is_admin(user_obj):
        return False

    if cmd == "/duyet" and args:
        code = args[0].strip().upper()
        order = data.get("orders", {}).get(code)
        if not order or order.get("status") != "pending":
            send_message(chat_id, "❌ Không tìm thấy đơn chờ duyệt.")
            return True
        order["status"] = "approved"
        uid = order["uid"]
        u = data.get("users", {}).get(uid)
        if u:
            u["balance"] = int(u.get("balance", 0)) + int(order.get("total_recv", order["amount"]))
            send_message(uid, f"✅ Đơn nạp <code>{code}</code> đã được duyệt! Bạn nhận <b>{fmt_money(order['total_recv'])}</b>.")
        save_data(data)
        send_message(chat_id, f"✅ Đã duyệt đơn <code>{code}</code>.")
        return True

    if cmd in ("/cong", "/tru") and len(args) >= 2:
        uid = args[0].strip()
        try:
            amt = int(args[1].strip())
        except ValueError:
            send_message(chat_id, "❌ Số tiền không hợp lệ.")
            return True
        u = data.get("users", {}).get(uid)
        if not u:
            send_message(chat_id, "❌ Không tìm thấy người dùng.")
            return True
        if cmd == "/cong":
            u["balance"] = int(u.get("balance", 0)) + amt
        else:
            u["balance"] = max(0, int(u.get("balance", 0)) - amt)
        save_data(data)
        send_message(chat_id, f"✅ Số dư của <code>{uid}</code>: <b>{fmt_money(u['balance'])}</b>.")
        return True

    return False
def _parse_bet_amount(raw: str) -> int:
    s = raw.strip().lower().replace(".", "").replace(",", "")
    if s.endswith("k"):
        return int(float(s[:-1]) * 1000)
    if s.endswith("m"):
        return int(float(s[:-1]) * 1000000)
    return int(s)


def place_tx_bet(data: dict, user_obj: dict, choice: str, amount: int) -> str:
    tx = data.setdefault("tx", {})
    if tx.get("phase") != "betting":
        return "⛔ Hiện tại đang đóng cược hoặc chờ phiên mới."
    if amount <= 0:
        return "❌ Số tiền cược phải lớn hơn 0."

    u = get_or_create_user(data, user_obj)
    bal = int(u.get("balance", 0))
    if bal < amount:
        return f"❌ Số dư không đủ (hiện có {fmt_money(bal)})."

    u["balance"] = bal - amount
    bets = tx.setdefault("bets", {})
    uid = u["id"]
    user_bets = bets.setdefault(uid, {"name": u["name"], "TAI": 0, "XIU": 0, "CHAN": 0, "LE": 0})
    user_bets[choice] = int(user_bets.get(choice, 0)) + amount
    save_data(data)
    return f"✅ Đã đặt <b>{fmt_money(amount)}</b> vào <b>{choice}</b> (Phiên #{tx.get('session_id')})."


def start_new_tx_round(data: dict, target_chat_id: str) -> None:
    if not target_chat_id:
        return
    tx = data.setdefault("tx", {})
    tx["session_id"] = int(tx.get("session_id", 228396)) + 1
    tx["phase"] = "betting"
    tx["round_start_ts"] = int(time.time())
    tx["cai_end_ts"] = 0
    tx["announced_marks"] = []
    tx["bets"] = {}
    save_data(data)

    send_message(
        target_chat_id,
        f"🎲 <b>KK88 TRI ÂN - TUNG XX</b>\n"
        f"🟢 Bắt đầu phiên <b>#{tx['session_id']}</b> ({ROUND_DURATION_SEC}s)\n"
        f"• Cú pháp: <code>tai 10k</code> / <code>xiu 10k</code> / <code>chan 10k</code> / <code>le 10k</code>",
        reply_markup=group_deposit_redirect_markup() if data.get("group_nap_to_bot", True) else None,
    )
def _pick_rigged_dice(rig_mode: dict | None) -> list[int] | None:
    if not isinstance(rig_mode, dict):
        return None
    dice = rig_mode.get("dice")
    if isinstance(dice, list) and len(dice) == 3 and all(isinstance(x, int) and 1 <= x <= 6 for x in dice):
        return dice
    return None


def _roll_dice_with_motion(chat_id, session_id: int, rig_mode: dict | None) -> list[int]:
    rigged = _pick_rigged_dice(rig_mode)
    if rigged:
        return rigged
    return [
        send_dice_value(chat_id, "🎲"),
        send_dice_value(chat_id, "🎲"),
        send_dice_value(chat_id, "🎲"),
    ]


def settle_tx_and_open_cai(data: dict, target_chat_id: str) -> None:
    tx = data.setdefault("tx", {})
    sid = tx.get("session_id", 0)
    bets = tx.get("bets", {})

    tot_tai = sum(int(v.get("TAI", 0)) for v in bets.values())
    tot_xiu = sum(int(v.get("XIU", 0)) for v in bets.values())
    tot_chan = sum(int(v.get("CHAN", 0)) for v in bets.values())
    tot_le = sum(int(v.get("LE", 0)) for v in bets.values())

    if target_chat_id:
        send_message(
            target_chat_id,
            f"🎲 <b>KK88 TRI ÂN - TUNG XX</b>\n"
            f"🔴 Hết thời gian đặt cược phiên <b>#{sid}</b>\n"
            f"🔵 TÀI: {fmt_money(tot_tai)}\n"
            f"🔴 XỈU: {fmt_money(tot_xiu)}\n"
            f"⚪ CHẴN: {fmt_money(tot_chan)}\n"
            f"⚫ LẺ: {fmt_money(tot_le)}\n\n"
            f"💥 Bắt đầu tung XX phiên <b>#{sid}</b> — KK88 TRI ÂN - TUNG XX",
        )

    d1, d2, d3 = _roll_dice_with_motion(target_chat_id, sid, tx.get("rig_mode"))
    tx["rig_mode"] = None

    total = d1 + d2 + d3
    is_triple = (d1 == d2 == d3)
    res_tx = "BÃO" if is_triple else ("TÀI" if total >= 11 else "XỈU")
    res_cl = "CHẴN" if total % 2 == 0 else "LẺ"

    users = data.get("users", {})
    for uid, b in bets.items():
        u = users.get(uid)
        if not u:
            continue
        win_amt = 0
        if not is_triple:
            if res_tx == "TÀI" and b.get("TAI", 0) > 0:
                win_amt += int(b["TAI"] * 1.95)
            if res_tx == "XỈU" and b.get("XIU", 0) > 0:
                win_amt += int(b["XIU"] * 1.95)
        if res_cl == "CHẴN" and b.get("CHAN", 0) > 0:
            win_amt += int(b["CHAN"] * 1.95)
        if res_cl == "LẺ" and b.get("LE", 0) > 0:
            win_amt += int(b["LE"] * 1.95)
        if win_amt > 0:
            u["balance"] = int(u.get("balance", 0)) + win_amt

    tx.setdefault("history", []).append({"session_id": sid, "dice": [d1, d2, d3], "total": total, "res": res_tx})
    tx["history"] = tx["history"][-30:]
    tx["phase"] = "cai_window"
    tx["cai_end_ts"] = int(time.time()) + CAI_WINDOW_SEC
    save_data(data)

    if target_chat_id:
        send_message(
            target_chat_id,
            f"🎯 Kết quả phiên <b>#{sid}</b>: <b>[{d1} - {d2} - {d3}]</b> = <b>{total}</b> ({res_tx} • {res_cl})",
        )
def _send_tx_countdown_mark(data: dict, target_chat_id: str, mark: int) -> None:
    if not target_chat_id:
        return
    tx = data.get("tx", {})
    bets = tx.get("bets", {})
    tot_tai = sum(int(v.get("TAI", 0)) for v in bets.values())
    tot_xiu = sum(int(v.get("XIU", 0)) for v in bets.values())
    tot_chan = sum(int(v.get("CHAN", 0)) for v in bets.values())
    tot_le = sum(int(v.get("LE", 0)) for v in bets.values())

    send_message(
        target_chat_id,
        f"🐸 Còn <b>{mark} giây</b> phiên <b>#{tx.get('session_id')}</b>\n"
        f"🔵 TÀI: {fmt_money(tot_tai)}\n"
        f"🔴 XỈU: {fmt_money(tot_xiu)}\n\n"
        f"⚪ CHẴN: {fmt_money(tot_chan)}\n"
        f"⚫ LẺ: {fmt_money(tot_le)}",
        reply_markup=group_deposit_redirect_markup() if data.get("group_nap_to_bot", True) else None,
    )


def tick_tx_scheduler(data: dict) -> None:
    if not GROUP_CHAT_ID:
        return
    tx = data.setdefault("tx", {})
    phase = tx.get("phase", "idle")
    now_ts = int(time.time())

    if phase == "idle":
        if not data.get("maintenance"):
            start_new_tx_round(data, GROUP_CHAT_ID)
    elif phase == "betting":
        start_ts = int(tx.get("round_start_ts", 0))
        if start_ts > 0:
            elapsed = now_ts - start_ts
            announced = tx.setdefault("announced_marks", [])
            for mark in (40, 20, 10):
                trigger_at = ROUND_DURATION_SEC - mark
                if trigger_at >= 0 and elapsed >= trigger_at and mark not in announced:
                    announced.append(mark)
                    _send_tx_countdown_mark(data, GROUP_CHAT_ID, mark)
            if elapsed >= ROUND_DURATION_SEC:
                settle_tx_and_open_cai(data, GROUP_CHAT_ID)
    elif phase == "cai_window":
        end_ts = int(tx.get("cai_end_ts", 0))
        if end_ts > 0 and now_ts >= end_ts:
            if data.get("maintenance"):
                tx["phase"] = "idle"
                save_data(data)
            else:
                start_new_tx_round(data, GROUP_CHAT_ID)
def handle_message(msg: dict, data: dict) -> None:
    text = (msg.get("text") or "").strip()
    if not text:
        return

    chat = msg.get("chat") or {}
    chat_id = chat.get("id")
    chat_type = chat.get("type", "private")
    user_obj = msg.get("from") or {}

    if data.get("maintenance") and not is_admin(user_obj):
        reason = data.get("maintenance_reason", "Hệ thống đang bảo trì nâng cấp, vui lòng quay lại sau.")
        if chat_type == "private" or text.startswith("/"):
            send_message(chat_id, f"🛠 <b>HỆ THỐNG ĐANG BẢO TRÌ</b>\n{reason}")
        return

    u = get_or_create_user(data, user_obj)

    if text.startswith("/"):
        parts = text.split()
        cmd = parts[0].split("@")[0].lower()
        args = parts[1:]

        if cmd == "/start":
            start_arg = (args[0].lower() if args else "")
            if start_arg == "nap" and chat_type == "private":
                send_message(chat_id, "💳 <b>CHỌN MỆNH GIÁ NẠP TIỀN</b>", reply_markup=deposit_amount_keyboard())
                return
            send_message(
                chat_id,
                f"👋 Chào <b>{u['name']}</b>! Số dư hiện tại: <b>{fmt_money(u['balance'])}</b>.",
                reply_markup=main_reply_keyboard() if chat_type == "private" else None,
            )
            return

        if handle_admin_commands(data, chat_id, user_obj, cmd, args):
            return

    if chat_type == "private":
        if text == "💳 Nạp Tiền":
            send_message(chat_id, "💳 <b>CHỌN MỆNH GIÁ NẠP TIỀN</b>", reply_markup=deposit_amount_keyboard())
            return
        if text == "👤 Tài Khoản":
            send_message(
                chat_id,
                f"👤 <b>THÔNG TIN TÀI KHOẢN</b>\n"
                f"• ID: <code>{u['id']}</code>\n"
                f"• Tên: <b>{u['name']}</b>\n"
                f"• Số dư: <b>{fmt_money(u['balance'])}</b>",
            )
            return

    parts = text.split()
    if len(parts) >= 2:
        tag = parts[0].lower()
        choice_map = {"tai": "TAI", "tài": "TAI", "xiu": "XIU", "xỉu": "XIU", "chan": "CHAN", "chẵn": "CHAN", "le": "LE", "lẻ": "LE"}
        if tag in choice_map:
            try:
                amt = _parse_bet_amount(parts[1])
            except Exception:
                return
            res_msg = place_tx_bet(data, user_obj, choice_map[tag], amt)
            send_message(chat_id, res_msg)


def handle_callback(cq: dict, data: dict) -> None:
    cq_id = cq.get("id", "")
    from_user = cq.get("from") or {}
    msg = cq.get("message") or {}
    chat = msg.get("chat") or {}
    chat_id = chat.get("id")
    chat_type = chat.get("type", "private")
    cb_data = cq.get("data") or ""

    if not chat_id:
        answer_callback(cq_id)
        return

    if data.get("maintenance") and not is_admin(from_user):
        reason = data.get("maintenance_reason", "Hệ thống đang bảo trì nâng cấp, vui lòng quay lại sau.")
        answer_callback(cq_id, "Hệ thống đang bảo trì", show_alert=False)
        send_message(chat_id, f"🛠 <b>HỆ THỐNG ĐANG BẢO TRÌ</b>\n{reason}")
        return

    if cb_data.startswith("nap_"):
        if chat_type != "private" and data.get("group_nap_to_bot", True):
            answer_callback(cq_id, "Vui lòng vào chat riêng với bot để nạp tiền", show_alert=True)
            send_message(chat_id, "💸 Nhấn nút bên dưới để nạp tiền riêng với bot:", reply_markup=group_deposit_redirect_markup())
            return

        try:
            amount = int(cb_data.split("_", 1)[1])
        except ValueError:
            answer_callback(cq_id)
            return

        out = create_deposit_order(data, from_user, amount)
        answer_callback(cq_id)
        if isinstance(out, tuple):
            send_message(chat_id, out[0], reply_markup=out[1])
        else:
            send_message(chat_id, out)
        return

    answer_callback(cq_id)
def _get_updates(offset: int | None, timeout: int = 20) -> list[dict]:
    if not API_BASE:
        return []
    params = {"timeout": timeout}
    if offset is not None:
        params["offset"] = offset
    url = f"{API_BASE}/getUpdates?{urllib.parse.urlencode(params)}"
    try:
        with urllib.request.urlopen(url, timeout=timeout + 10) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
            if payload.get("ok"):
                return payload.get("result") or []
    except Exception:
        pass
    return []


def run_once(data: dict, offset: int | None) -> int | None:
    tick_tx_scheduler(data)
    updates = _get_updates(offset, timeout=2)
    for upd in updates:
        uid_val = upd.get("update_id")
        if isinstance(uid_val, int):
            offset = uid_val + 1
        if "message" in upd:
            handle_message(upd["message"], data)
        elif "callback_query" in upd:
            handle_callback(upd["callback_query"], data)
    return offset


def run_forever() -> None:
    data = load_data()
    offset: int | None = None
    while True:
        offset = run_once(data, offset)
        time.sleep(1)


if __name__ == "__main__":
    import sys

    mode = (sys.argv[1].strip().lower() if len(sys.argv) > 1 else "forever")
    if mode in ("once", "tick"):
        d = load_data()
        run_once(d, None)
    else:
        run_forever()
