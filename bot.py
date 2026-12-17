
import os
import random
import time
from datetime import datetime

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip() or "9063036837:AAH8ACBYGgpUv--AfPGWcWUhBE_v2aLamc4"
TELEGRAM_API = f"https://api.telegram.org/bot{BOT_TOKEN}"

GROUP_CHAT_ID = int(os.getenv("GROUP_CHAT_ID", "0").strip() or "0")
MANUAL_GROUP_CHAT_ID = -1006041498179
TX_GROUP_ID = MANUAL_GROUP_CHAT_ID or GROUP_CHAT_ID

_ENV_ADMIN_IDS = {
    x.strip()
    for x in os.getenv("ADMIN_IDS", "").split(",")
    if x.strip().isdigit()
}
MANUAL_ADMIN_IDS: set[str] = {
    # Dán ID Telegram của admin vào đây, ví dụ: "123456789"
}
ADMIN_IDS: set[str] = 9218860164 or _ENV_ADMIN_IDS


def is_admin(user_obj: dict | None) -> bool:
    if not isinstance(user_obj, dict):
        return False
    uid = str(user_obj.get("id", "")).strip()
    return bool(uid and uid in ADMIN_IDS)


GROUP_LINK = "https://t.me/chatmu88"
CODE_CHANNEL_LINK = "https://t.me/chatmu88"
SUPPORT_LINK = "https://t.me/chatmu88"
REF_BOT_USERNAME = "mu88game_bot"
TX_BRAND_HEADER = "Mu88 - Săn Game"

NEWBIE_MAX_BET = 10_000
NEWBIE_EXIT_DEPOSIT = 50_000

MIN_WITHDRAW = 100_000
MAX_WITHDRAW = 50_000_000

TX_MIN_BET = 1_000
TX_MAX_BET = 3_000_000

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
def handle_mua_code(data: dict, chat_id, uid: str, user: dict, args: list[str]) -> None:
    ensure_user_fields(user)
    if not args:
        send_message(
            chat_id,
            "🎟 <b>MUA GIFTCODE</b>\n"
            "• Cú pháp: <code>mua code [số tiền]</code> hoặc <code>/muacode [số tiền]</code>\n"
            "• Ví dụ: <code>mua code 20000</code>",
        )
        return
    raw_amt = args[0].replace(".", "").replace(",", "").strip()
    if not raw_amt.isdigit() or int(raw_amt) < 1_000:
        send_message(chat_id, "❌ Mệnh giá giftcode tối thiểu là <b>1.000đ</b>.")
        return
    price = int(raw_amt)
    bal = int(user.get("balance", 0))
    if bal < price:
        send_message(chat_id, f"❌ Số dư không đủ để mua code <b>{_fmt_vnd(price)}</b>! Hiện có: <b>{_fmt_dot(bal)}</b>.")
        return

    user["balance"] = bal - price
    codes = data.setdefault("giftcodes", {})
    while True:
        code_str = "MU88-" + "".join(random.choices("ABCDEFGHJKLMNPQRSTUVWXYZ23456789", k=8))
        if code_str not in codes:
            break

    codes[code_str] = {
        "code": code_str,
        "amount": price,
        "max_uses": 1,
        "used_by": [],
        "created_by": uid,
        "created_at": datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S"),
    }
    save_data(data)
    send_message(
        chat_id,
        f"🎟 <b>Mua Giftcode thành công!</b>\n"
        f"• Mã code: <code>{code_str}</code>\n"
        f"• Giá trị: <b>{_fmt_vnd(price)}</b>\n"
        f"• Số dư còn lại: <b>{_fmt_dot(user['balance'])}</b>\n\n"
        f"💡 Nhập bằng: <code>nhap code {code_str}</code> hoặc <code>/giftcode {code_str}</code>",
    )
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
            send_message(chat_id, f"❌ Số dư tối thiểu để rút là <b>{_fmt_dot(MIN_WITHDRAW)}</b>.")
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
    user["balance"] = bal - deduct
    user["withdraw_target"] = 0
    user["withdraw_wagered"] = 0

    withdraws = data.setdefault("withdraws", {})
    while True:
        suffix = "".join(random.choices("0123456789ABCDEF", k=7))
        code = f"RUT{uid}{suffix}"[-13:]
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
        f"✅ Đã tạo lệnh rút <code>{code}</code>\n"
        f"• Tiền trừ: <b>{_fmt_dot(deduct)}</b> | Phí (1%): <b>{_fmt_dot(fee)}</b>\n"
        f"• Thực nhận: <b>{_fmt_dot(receive)}</b> — <b>Chờ duyệt</b>",
    )
def handle_broadcast_admin(data: dict, chat_id, user_obj: dict, args: list[str]) -> None:
    if not is_admin(user_obj):
        return
    if not args:
        send_message(
            chat_id,
            "❌ Cú pháp: <code>/tb [nội dung thông báo]</code>\n"
            "Ví dụ: <code>/tb Chào mừng đến với Mu88 - Săn Game!</code>",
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


ADMIN_COMMANDS_LIST = (
    "/duyet", "/tuchoi", "/duyetrut", "/tuchoirut",
    "/taocode", "/taonhieucode", "/taocodehangloat", "/listcode", "/xoacode",
    "/themvong", "/resetvong",
    "/khoatanthu", "/mokhoatanthu", "/themtanthu",
    "/chinhxx", "/checkid",
    "/cong", "/tru", "/setbalance",
    "/tb", "/thongbao", "/tbrieng", "/pm",
    "/baotrinap",
)
    if cmd in ("/tbrieng", "/pm"):
        if len(args) < 2:
            send_message(
                chat_id,
                f"❌ Cú pháp: <code>{cmd} [user_id] [nội dung thông báo]</code>\n"
                f"Ví dụ: <code>{cmd} 9271907778 Bạn đã nhận được quà từ Admin!</code>",
            )
            return True
        target_id = args[0].strip()
        private_msg = " ".join(args[1:]).strip()
        if not target_id.isdigit() or not private_msg:
            send_message(chat_id, "❌ Vui lòng nhập đúng <code>user_id</code> số và nội dung thông báo.")
            return True
        res = send_message(int(target_id), f"📩 <b>THÔNG BÁO RIÊNG TỪ ADMIN</b>\n\n{private_msg}")
        if res is not None:
            send_message(chat_id, f"✅ Đã gửi thông báo riêng tới ID <code>{target_id}</code>.")
        else:
            send_message(chat_id, f"❌ Không gửi được tới ID <code>{target_id}</code>.")
        return True

    if cmd in ("/taonhieucode", "/taocodehangloat"):
        if len(args) < 2:
            send_message(
                chat_id,
                "❌ Cú pháp: <code>/taonhieucode [số_lượng] [tiền] [số_lượt=1]</code>\n"
                "Ví dụ: <code>/taonhieucode 20 10000 1</code>",
            )
            return True
        if not args[0].strip().isdigit() or not (1 <= int(args[0].strip()) <= 100):
            send_message(chat_id, "❌ Số lượng mã tạo mỗi lần phải từ <b>1</b> đến <b>100</b>.")
            return True
        count = int(args[0].strip())
        raw_amt = args[1].replace(".", "").replace(",", "").strip()
        if not raw_amt.isdigit() or int(raw_amt) <= 0:
            send_message(chat_id, "❌ Số tiền giftcode không hợp lệ.")
            return True
        amt = int(raw_amt)
        max_uses = 1
        if len(args) >= 3 and args[2].strip().isdigit() and int(args[2].strip()) > 0:
            max_uses = int(args[2].strip())

        created_list = []
        now_str = datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S")
        for _ in range(count):
            while True:
                code_str = "MU88-" + "".join(random.choices("ABCDEFGHJKLMNPQRSTUVWXYZ23456789", k=8))
                if code_str not in giftcodes:
                    break
            giftcodes[code_str] = {
                "code": code_str,
                "amount": amt,
                "max_uses": max_uses,
                "used_by": [],
                "created_by": str(user_obj.get("id", "")),
                "created_at": now_str,
            }
            created_list.append(f"<code>{code_str}</code>")
        save_data(data)
        header = (
            f"✅ <b>Đã tạo {count} Giftcode khác nhau thành công!</b>\n"
            f"• Giá trị mỗi mã: <b>{_fmt_vnd(amt)}</b> | Số lượt/mã: <b>{max_uses}</b>\n\n"
        )
        for i in range(0, len(created_list), 40):
            prefix = header if i == 0 else ""
            send_message(chat_id, prefix + "\n".join(created_list[i:i + 40]))
        return True

    if cmd == "/khoatanthu":
        if not args:
            send_message(chat_id, "❌ Cú pháp: <code>/khoatanthu [user_id]</code>")
            return True
        target_id = args[0].strip()
        target_user = users.get(target_id)
        if not isinstance(target_user, dict):
            send_message(chat_id, f"❌ Không tìm thấy người dùng có ID <code>{target_id}</code>.")
            return True
        ensure_user_fields(target_user)
        target_user["tan_thu_unlocked"] = False
        save_data(data)
        send_message(chat_id, f"🔒 Đã khoá trạng thái Tân Thủ cho ID <code>{target_id}</code>.")
        return True
def send_account_menu(chat_id, uid: str, user: dict) -> None:
    ensure_user_fields(user)
    now_str = datetime.now(VN_TZ).strftime("%d/%m/%Y")

    cur_dep = int(user.get("total_deposit", 0))
    if cur_dep < NEWBIE_EXIT_DEPOSIT:
        remain_dep = max(0, NEWBIE_EXIT_DEPOSIT - cur_dep)
        tan_thu_status = (
            f"🟢 <b>Tân Thủ</b> (cược max <b>{_fmt_dot(NEWBIE_MAX_BET)}</b>, nạp thêm <b>{_fmt_dot(remain_dep)}</b> để thoát)"
        )
    else:
        tan_thu_status = "⚪ <b>Đã thoát Tân Thủ</b>"

    unlocked = bool(user.get("tan_thu_unlocked", True))
    lock_status = "🔓 <b>Đã Mở Khoá Tân Thủ</b>" if unlocked else "🔒 Đang khoá Tân Thủ"

    text = (
        f"✔️ ID: <code>{uid}</code>\n"
        f"👑 Số dư: <b>{_fmt_dot(user.get('balance', 0))}</b>\n"
        f"👑 Cấp VIP: <b>{user.get('vip_level', 'VIP 1 (Bạc)')}</b>\n"
        f"🌱 Trạng thái: {tan_thu_status}\n"
        f"🛡️ Quyền Tân Thủ: {lock_status}\n\n"
        f"📈 <b>THỐNG KÊ</b>\n"
        f"• Cược hôm nay: <b>{_fmt_dot(user.get('bet_today', 0))}</b>\n"
        f"• Cược tuần này: <b>{_fmt_dot(user.get('bet_week', 0))}</b>\n"
        f"• Tổng cược: <b>{_fmt_dot(user.get('total_bet', 0))}</b>\n"
        f"• Tổng nạp: <b>{_fmt_dot(user.get('total_deposit', 0))}</b>\n"
        f"• Tổng rút: <b>{_fmt_dot(user.get('total_withdraw', 0))}</b>\n\n"
        f"🗓 <b>{now_str}</b>\n"
        f"• Chuỗi thắng: <b>{int(user.get('win_streak', 0))}</b>\n"
        f"• Chuỗi thua: <b>{int(user.get('lose_streak', 0))}</b>"
    )
    markup = {
        "inline_keyboard": [
            [{"text": "📈 LS nạp", "callback_data": "acc:ls_nap"}, {"text": "📉 LS rút", "callback_data": "acc:ls_rut"}],
            [{"text": "🎮 LS chơi", "callback_data": "acc:ls_choi"}, {"text": "📊 Xem cầu", "callback_data": "acc:ls_tx"}],
            [{"text": "🎁 Nhập giftcode", "callback_data": "acc:nhap_code"}, {"text": "🎟 Mua giftcode", "callback_data": "acc:mua_code"}],
            [{"text": "🎀 Nhận thưởng", "callback_data": "acc:nhan_thuong"}, {"text": "💸 Chuyển tiền", "callback_data": "acc:chuyen_tien"}],
            [{"text": "👑 VIP", "callback_data": "acc:vip"}, {"text": "🔥 Fan cứng +30k", "callback_data": "acc:fan_cung"}],
            [{"text": "💎 Tích lũy nạp", "callback_data": "acc:tich_luy"}, {"text": "🔐 Két Sắt", "callback_data": "acc:ket_sat"}],
            [{"text": "🎧 Hỗ trợ", "url": SUPPORT_LINK}],
        ]
    }
    send_message_markup(chat_id, text, markup)
def apply_tx_bet_limits(chat_id, user: dict, amt: int) -> bool:
    max_allowed = NEWBIE_MAX_BET if is_tan_thu(user) else TX_MAX_BET
    if amt == -1 or amt < TX_MIN_BET:
        send_message(chat_id, f"❌ Cược tối thiểu là <b>{_fmt_dot(TX_MIN_BET)}</b>.")
        return False
    if amt > max_allowed:
        if is_tan_thu(user):
            send_message(
                chat_id,
                f"❌ Tài khoản <b>Tân Thủ</b> chỉ được cược tối đa <b>{_fmt_dot(NEWBIE_MAX_BET)}</b>/bên. Nạp đủ <b>{_fmt_vnd(NEWBIE_EXIT_DEPOSIT)}</b> để thoát Tân Thủ!",
            )
        else:
            send_message(
                chat_id,
                f"❌ Cược tối đa mỗi bên là <b>{_fmt_dot(TX_MAX_BET)}</b>, không được vượt quá!",
            )
        return False
    return True
def process_jackpot_30_percent(data: dict, chat_id, dice: list[int], total: int, verdict: str, bets: list[dict], winner_uids: list[str]) -> str:
    if dice not in ([1, 1, 1], [6, 6, 6]):
        return ""
    tx = ensure_tx(data)
    users = data.setdefault("users", {})
    jackpot_pool = int(tx.get("pot", 500_000))
    dice_code = " ".join(str(x) for x in dice)

    if winner_uids and jackpot_pool > 0:
        payout_pool = int(jackpot_pool * 0.30)
        share = payout_pool // len(winner_uids)
        actual_paid = share * len(winner_uids)

        win_bet_info: dict[str, str] = {}
        for bet in bets:
            b_uid = str(bet.get("uid", ""))
            if b_uid not in winner_uids or b_uid in win_bet_info:
                continue
            btype = str(bet.get("type", "")).upper()
            target = str(bet.get("target") or "").upper()
            stake = int(bet.get("amount", 0))
            won_this = (
                (btype == "T" and total >= 11)
                or (btype == "X" and total <= 10)
                or (btype == "C" and total % 2 == 0)
                or (btype == "L" and total % 2 == 1)
                or (btype == "XIEN" and target == "TC" and total >= 11 and total % 2 == 0)
                or (btype == "XIEN" and target == "TL" and total >= 11 and total % 2 == 1)
                or (btype == "XIEN" and target == "XC" and total <= 10 and total % 2 == 0)
                or (btype == "XIEN" and target == "XL" and total <= 10 and total % 2 == 1)
                or (btype == "D1" and target and dice[0] == int(target))
                or (btype == "D2" and len(target) == 2 and dice[0] == int(target[0]) and dice[1] == int(target[1]))
                or (btype == "D3" and target and total == int(target))
            )
            if won_this:
                side_name = {"T": "TÀI", "X": "XỈU", "C": "CHẴN", "L": "LẺ"}.get(btype, str(bet.get("label") or btype))
                win_bet_info[b_uid] = f"{side_name} {_fmt_dot(stake)}"

        rank_lines = []
        for idx, r_uid in enumerate(winner_uids, start=1):
            r_user = users.get(r_uid)
            if isinstance(r_user, dict):
                ensure_user_fields(r_user)
                r_user["balance"] = int(r_user.get("balance", 0)) + share
            bet_desc = win_bet_info.get(r_uid, verdict)
            rank_lines.append(f"{idx}. <code>{_mask_uid(r_uid)}</code> | {bet_desc} | +<b>{_fmt_dot(share)}</b>")

        tx["pot"] = max(0, jackpot_pool - actual_paid)
        send_message(
            chat_id,
            f"🔥 <b>Nổ hũ Vàng {dice_code}</b> 🔥\n"
            + "\n".join(rank_lines)
            + f"\n💰 Quỹ trả hũ: <b>{_fmt_dot(payout_pool)}</b>\n"
            f"🏆 Đã trả: <b>{_fmt_dot(actual_paid)}</b>\n"
            f"💎 Số tiền trong hũ còn lại: <b>{_fmt_dot(tx['pot'])}</b>",
        )
        return (
            f"\n\n💥🎰 <b>NỔ HŨ BÃO {dice_code}!</b> Đã chia 30% hũ (<b>{_fmt_dot(actual_paid)}</b>) cho <b>{len(winner_uids)}</b> người thắng."
        )

    tx["pot"] = jackpot_pool
    send_message(
        chat_id,
        f"🔥 <b>Nổ hũ Vàng {dice_code}</b> 🔥\n"
        f"• Không có người cược thắng ở phiên này\n"
        f"💰 Quỹ trả hũ: <b>0</b>\n"
        f"🏆 Đã trả: <b>0</b>\n"
        f"💎 Số tiền trong hũ còn lại: <b>{_fmt_dot(tx['pot'])}</b>",
    )
    return f"\n\n💥🎰 <b>NỔ HŨ BÃO {dice_code}!</b> Không có người cược thắng, giữ nguyên hũ <b>{_fmt_dot(tx['pot'])}</b>."
def handle_bridge_callback(cb_data: str, chat_id, data: dict) -> bool:
    if cb_data in ("acc:ls_choi", "acc:ls_tx"):
        tx = ensure_tx(data)
        hist = tx.get("history", [])
        if not hist:
            send_message(chat_id, "📊 <b>CẦU ROOM TX</b>\n• Chưa có dữ liệu cầu nào.")
            return True
        send_message(
            chat_id,
            f"📊 <b>CẦU 12 PHIÊN GẦN NHẤT:</b>\n{_build_12_chart(hist)}",
        )
        return True

    if cb_data == "tx:history":
        tx = ensure_tx(data)
        hist = tx.get("history", [])
        if not hist:
            send_message(chat_id, f"🎲 <b>{TX_BRAND_HEADER}</b>\n📊 Chưa có dữ liệu cầu nào.")
            return True
        send_message(
            chat_id,
            f"🎲 <b>{TX_BRAND_HEADER}</b>\n📊 <b>Cầu 12 phiên gần nhất:</b>\n\n{_build_12_chart(hist)}",
        )
        return True

    return False


def build_tx_result_markup() -> dict:
    bot_nap_link = f"https://t.me/{REF_BOT_USERNAME}?start=nap"
    bot_home_link = f"https://t.me/{REF_BOT_USERNAME}"
    return {
        "inline_keyboard": [
            [{"text": "Nạp tiền", "url": bot_nap_link}, {"text": "Vào bot Mu88 - Săn Game", "url": bot_home_link}]
        ]
    }
def run_bot_loop() -> None:
    data = load_data()
    last_save_ts = time.time()
    save_interval_sec = 5.0

    while True:
        try:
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
        except Exception:
            time.sleep(1.0)
if __name__ == "__main__":
    run_bot_loop()

