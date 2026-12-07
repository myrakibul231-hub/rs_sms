"""
OTP / Number Bot - single file version (app.py)
Requirements: requests, firebase-admin, urllib3, beautifulsoup4, pyotp
"""
import json
import copy
import os
import firebase_admin
from firebase_admin import credentials, firestore
import re
from datetime import datetime
import requests
from requests.adapters import HTTPAdapter
import time
import threading
from concurrent.futures import ThreadPoolExecutor, TimeoutError as _FTimeout
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from collections import Counter
from firebase_admin import firestore
import html as _html
from concurrent.futures import ThreadPoolExecutor as _TPE
import html
import uuid
import random
import pyotp
from requests.adapters import HTTPAdapter as _HTTPAdapter
import traceback
from concurrent.futures import ThreadPoolExecutor


# ======================================================================
#  CONFIG
# ======================================================================
# ==========================================
# Configuration (Token & Owner ID)
# ==========================================
TOKEN = os.environ.get("TOKEN") or "8631080640:AAGot-y5lV-t0WsGr66SudSD2gzoQse9Pi0"
BASE_URL = f"https://api.telegram.org/bot{TOKEN}"
FILE_URL = f"https://api.telegram.org/file/bot{TOKEN}/"

OWNER_ID = 8294522264
BOT_USERNAME = ""
DB_FILE = "bot_data.json"

# Panel API Base URLs
STEX_BASE_URL = "https://api.2oo9.cloud/MXS47FLFX0U/tness/@public/api"
VOLTX_BASE_URL = "https://api.2oo9.cloud/MXS47FLFX0U/tnevs/@public/api"
ZENEX_BASE_URL = "https://api.zenexnetwork.com"
ZEBRA_BASE_URL = "https://api.zebrasms.com/api/v1/publicapi"

# ==========================================
# Firebase Setup
# ==========================================
# Railway Variables e FIREBASE_CREDENTIALS set korle seta use hobe (recommended)
firebase_credentials_json = os.environ.get("FIREBASE_CREDENTIALS") or r"""
{
  "type": "service_account",
  "project_id": "rdx-sms-39661",
  "private_key_id": "71406d07420b26ec96ade8b9da9795b54a09ec25",
  "private_key": "-----BEGIN PRIVATE KEY-----\nMIIEvgIBADANBgkqhkiG9w0BAQEFAASCBKgwggSkAgEAAoIBAQDbW4J9B049SSJ6\nfYs7yQBYydCKlpIbmFHyFMbBelSIFMldzywBNgyuperYcf1ZDslsuou/bbmKRMf7\nvstXo0GXNTGHIZr4cPhoydUmALwiazI7+WWQgGprivOqU+cHxbRGlOch9YkiXKFR\n8hpIAb8cl8djnZz3w5pgPMmdgO+5b8EwJSuv/r427ekPfvBU239/nzHocmOa+X/e\na2dj/xHGTaAsKSNYJ4afHSmAx5Yh+JsjInTwTm9fYtDHN4JXujV8gR0ZI4XOd9mk\nTBELzHBegwDrfDHW64NJ1jGBpYcPOyZP/UiJZ/xQSm1NF4loUJToQwZ2OHacq3wy\nodPKLnvbAgMBAAECggEAJDT/HWcSzX/gXoqRbF1Zns41C2MeG8rxH725Lt9jy5Bu\nynqzP0HuJvfBA1gRYt1Tdwx1m7PfT8jZn56XDtCmN3Cyy6TK4R44iodiFONDKoU6\nJfcdAhSIPFcTsDYoKLrD7nCOlCbkq1TR1eZZ2y/anTwaT8GI0sapGSB/gO1y5E8V\nO7smgrZ2UoppVy0MUngjBNlnm8W+Omu7h+ns/uPiuX8ibfcBMn9AMHvBGoQ6IBpP\nQifdm3s4qglgKvGZXpw7UVD+W7RnAu87cZOGV9tKDLaPTNhTdmDsIkr2oX9cB7X6\n6E2gpkCzWm8qgPwFZNyBUMlMV2e8r3stHRPhNQxbUQKBgQDx1x1sdjqXZnGiNAuO\ni/uxc7FYaVMbzTqss23Sgoly4qp9uJo/7kUILw9LfCGnij4VP+fspUqjAlmaqXdn\n+dxtWQSSqIL3owfHEvXNazdjO5bN68eG2z5j+sPq62NbDAAjpycHMzuc3Yc9uK3o\nIRiQOa8qK0Wi+RoSztFPJ2NNSwKBgQDoM2e0S6VixUAuccCE7WQPGl3k7DkWaQPG\naKnbDYbz6+9u9YqsDGhmYFd57lLsIrFwVEx8+Qe/ORlkxthLHMKy0KN3Vlo6h0Ds\nFJ8Mg3JxZQd8LKSst7lSTXi/n9TTUzUUVLGlYn6kmGPQ4RZ5Cb0Vm4xF0thRwh+O\nLvtVdfJBsQKBgA2qIPB68a6STENk+24vfKY3KkMbmGWOwAz4CnGFjKygIBAAeT65\ngM8Ika2rMt+bkQx0Uu9tG32AaX2yq5uFY64OBJMg0F2bqZnW+WqE71k9CbVS6DA3\nfRv7FEzWxgNj9zIMhMkEXQ7s+XJEWBcwn4muqLYSQdoGhzGe2/bD+/lnAoGBAM6j\nQHywfQPC6fTrAhrJb6wJGNnqZntNBTECX3YzOY/EvRUPqlKl0BqbTf2SW3UNAr8m\nJdNpgr1nwPNwCXf+pj2fcnl2/WDskJgHWes25xeGgvy8defGsENP8k8Fm85cU/Y9\n0MGPP4iWnO18AhXA1uZtwI06r4tCp/ZOVRiel/JhAoGBALuZquMMjmFLrwRyprgQ\n0Amjesaf4+FhCMpYmej+mx2ZaRZ3Kgs5T+vzfbjyMrFY6JuLmfXVoyZcS5tBDTL2\nz17jCZQhrEmStu7Yl6zwvjXtysZ4ZRQu4KWahNEP5Fa7mF3ihWERlW3V1vcyq/8E\nob396Wc4g/ioGuZsFNX++ucN\n-----END PRIVATE KEY-----\n",
  "client_email": "firebase-adminsdk-fbsvc@rdx-sms-39661.iam.gserviceaccount.com",
  "client_id": "110533968485583929238",
  "auth_uri": "https://accounts.google.com/o/oauth2/auth",
  "token_uri": "https://oauth2.googleapis.com/token",
  "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
  "client_x509_cert_url": "https://www.googleapis.com/robot/v1/metadata/x509/firebase-adminsdk-fbsvc%40rdx-sms-39661.iam.gserviceaccount.com",
  "universe_domain": "googleapis.com"
}
"""

try:
    cred_dict = json.loads(firebase_credentials_json)
    cred = credentials.Certificate(cred_dict)
    firebase_admin.initialize_app(cred)
    db = firestore.client()
    print(f"✅ Firebase Connected! (Full Sync Enabled) project={cred_dict.get('project_id')}")
except Exception as e:
    print(f"❌ Firebase Error: {e}")
    db = None


# ======================================================================
#  EMOJIS
# ======================================================================
# ==========================================
# Premium Emoji Database
# ==========================================
PEM = {
    "ok": '<tg-emoji emoji-id="6215041273309434461">✅</tg-emoji>',
    "no": '<tg-emoji emoji-id="6206110936789423908">❌</tg-emoji>',
    "warn": '<tg-emoji emoji-id="6206077285720659346">⚠️</tg-emoji>',
    "admin": '<tg-emoji emoji-id="6224537252727364146">📊</tg-emoji>',
    "user": '<tg-emoji emoji-id="6307589808424228455">👤</tg-emoji>',
    "file": '<tg-emoji emoji-id="5800835941543186089">📁</tg-emoji>',
    "rocket": '<tg-emoji emoji-id="5188481279963715781">🚀</tg-emoji>',
    "graph": '<tg-emoji emoji-id="6206343625232619150">📊</tg-emoji>',
    "money": '<tg-emoji emoji-id="6170375743734817047">💸</tg-emoji>',
    "gift": '<tg-emoji emoji-id="6169973554407285878">🎁</tg-emoji>',
    "msg": '<tg-emoji emoji-id="6170018561369583643">💬</tg-emoji>',
    "gear": '<tg-emoji emoji-id="5341715473882955310">⚙️</tg-emoji>',
    "link": '<tg-emoji emoji-id="6170144133328414061">🔗</tg-emoji>',
    "trash": '<tg-emoji emoji-id="5775903905498010383">🗑</tg-emoji>',
    "upload": '<tg-emoji emoji-id="6046627337821231012">📤</tg-emoji>',
    "world": '<tg-emoji emoji-id="5375177250553487549">🌐</tg-emoji>',
    "lock": '<tg-emoji emoji-id="5352888345972187597">🔐</tg-emoji>',
    "phone": '<tg-emoji emoji-id="5197269100878907942">📱</tg-emoji>',
    "num": '<tg-emoji emoji-id="5190806721286657692">🔢</tg-emoji>',
    "pin": '<tg-emoji emoji-id="6170452357361442411">📍</tg-emoji>',
    "star": '<tg-emoji emoji-id="6224060236479600711">✨</tg-emoji>',
    "hi": '<tg-emoji emoji-id="5199885118214255386">👋</tg-emoji>'
}

GLOBAL_BODY_EMOJIS = {
    "➖": "6170414278181397227", "🚫": "6170473406996160824", "😒": "6170118028517187553",
    "🖥": "6170247775184232577", "🌐": "6170462480599358632", "🌟": "6170016890627302393",
    "🕓": "6170346993223739212", "⌛": "6170088779789901724", "💬": "6170018561369583643",
    "🔐": "6170445197650960977", "🍏": "6169961648757941769", "❔": "6170116838811247135",
    "⚠️": "6170363752186128772", "🔥": "6170233558842482964", "💸": "6170375743734817047",
    "🥚": "6170305125882536870", "👨‍⚖": "6170162455658897329", "🐁": "6170247775184232577",
    "🧻": "6170300053526158329", "⚗": "6170247775184232577", "🛴": "6170247775184232577",
    "📊": "6170307874661606527", "🔢": "6170237755025530933", "👤": "6170037192937710571",
    "📁": "6170029178528735972", "🚀": "6170041032638473025", "💎": "6170391794027602592",
    "📍": "6169989518800724866", "👋": "6170260350848474739", "✅": "6170351859421684453",
    "1️⃣": "6170095973860123461", "2️⃣": "6169981298233319856", "3️⃣": "6170275924399889537",
    "4️⃣": "6170380322169953911", "5️⃣": "6170310563311134546", "6️⃣": "6169948368719061246",
    "7️⃣": "6170004684330247691", "8️⃣": "6170004684330247691", "9️⃣": "6169967197855687258",
    "🔤": "6170121370001745635", "📣": "6170002150299542446", "📤": "6170480364843181323",
    "✨": "6170118831676072322", "🔹": "6170305125882536870", "🎙": "6169949171877945461",
    "💴": "6170034920900011245", "📅": "6170076062391738761", "📴": "6170407629572023922",
    "✏️": "6170073176173716185", "📱": "6170032945215054536", "🔗": "6170330762542325503",
    "❌": "6170209558565233298", "⚙️": "6169946238415282157", "🫂": "6170331093254809380",
    "➕": "6170076281435071205", "🗑": "6170207484096029598", "🎁": "6169973554407285878",
    "⛔️": "5417959462738606697", "🏢": "6169992602587242222", "💳": "6170218006765905352",
    "📝": "6170399752602002753", "🛡": "6170094522161177006", "🤝": "6170278020343931445",
    "💰": "6170444261348090306", "👀": "6170183874660802880", "🕹": "6170089058962776765",
    "🟢": "6170021069630480745", "🧪": "6170074013692338587", "🎨": "6170038678996399869",
    "📂": "6170029178528735972", "🌍": "6170356979022700944", "📌": "6169989518800724866",
    "📢": "6170002150299542446", "🆔": "6169941093044461843", "📈": "6170343544364998890",
    "🔔": "6170056872477860782", "🏦": "6170361909645156512", "🧾": "6170065458117485547",
    "👨‍⚖️": "6170162455658897329", "🔍": "6170439820351907260", "↘️": "6170077896342773779",
    "🔑": "6170443982175216273", "🔽": "6170053934720229383", "🤕": "6170452894232355345",
    "💣": "5388632425314140043", "🎟️": "6170032945215054536", "🍍": "6170385123943391899",
    "🪄": "5217838029971927876", "💖": "6169974151407739127", "♥️": "6170278114833212600",
    "☄️": "6170404567260341871",
}


LANG_MAP = {
    "#EN": "English", "#BN": "Bengali", "#AR": "Arabic", "#HI": "Hindi", 
    "#PA": "Punjabi", "#GU": "Gujarati", "#OR": "Odia", "#TA": "Tamil", 
    "#TE": "Telugu", "#KN": "Kannada", "#ML": "Malayalam", "#SI": "Sinhala", 
    "#TH": "Thai", "#LO": "Lao", "#BO": "Tibetan", "#MY": "Burmese", 
    "#AM": "Amharic", "#KM": "Khmer", "#KA": "Georgian", "#HY": "Armenian", 
    "#HE": "Hebrew", "#EL": "Greek", "#RU": "Russian", "#ZH": "Chinese", 
    "#JA": "Japanese", "#KO": "Korean", "#ID": "Indonesian", "#MS": "Malay", 
    "#VN": "Vietnamese", "#TL": "Filipino", "#ES": "Spanish", "#PT": "Portuguese", 
    "#FR": "French", "#DE": "German", "#IT": "Italian", "#PL": "Polish", 
    "#TR": "Turkish", "#NL": "Dutch", "#SV": "Swedish", "#DA": "Danish", 
    "#NO": "Norwegian", "#FI": "Finnish", "#CS": "Czech", "#SK": "Slovak", 
    "#HU": "Hungarian", "#RO": "Romanian", "#HR": "Croatian", "#BG": "Bulgarian", 
    "#UK": "Ukrainian", "#SW": "Swahili", "#AF": "Afrikaans"
}

SERVICE_SMS_KEYWORDS = {
    "whatsapp": ["whatsapp", "whatsa", "whatsap", "whats", "whatsapp business", "whatsapp me", "whatsapp code", "whatsap", "واتساب", "واتساپ", "واٹس ایپ", "व्हाट्सएप", "वाट्सएप", "वॉट्सऐप", "व्हाट्सप्प", "হোয়াটসঅ্যাপ", "হোটসঅ্যাপ", "ватсап", "уотсап", "вотсап", "ватс апп", "వాట్సాప్", "വാട്‌സ്ആപ്പ്", "வாட்ஸ்அப்", "ವಾಟ್ಸಾಪ್", "વોટ્સએપ", "ਵਟਸਐਪ", "ହ୍ଵାଟସ୍ ଆପ୍", "වට්ස්ඇප්", "วอตส์แอปป์", "วอทส์แอพ", "ဝက်စ်အက်ပ်", "វ៉តសាប់", "ວອດແອັບ", "ワッツアップ", "왓츠앱", "whatsapp的", "whatsapp验证码", "וואטסאפ", "γουάτσαπ", "ዋትስአፕ", "ვოთ្សაფი", "վոթսափ"],
    "facebook": ["facebook", "fb", "meta", "fbook", "fb code", "facebook code", "فيسبوك", "فيس بوك"],
    "instagram": ["instagram", "insta", "ig", "ig code", "instagram code", "انستغرام", "انستقرام"],
    "telegram": ["telegram", "tg", "tele", "telegram code", "tg code", "t.me", "تيليجرام", "تليجرام"],
    "tiktok": ["tiktok", "tik tok", "tikvideo", "tiktok code", "tik code", "تيك توك"],
    "snapchat": ["snapchat", "snap", "snap code", "سناب شات"],
    "twitter": ["twitter", "x.com", "x code", "twitter code", "تويتر"],
    "discord": ["discord", "discord code", "ديسكورد"],
    "viber": ["viber", "viber code", "فايبر"],
    "line": ["line", "line code", "line verification", "لاين"],
    "wechat": ["wechat", "we chat", "wechat code", "وي تشات"],
    "signal": ["signal", "signal code", "سيجنال"],
    "linkedin": ["linkedin", "linked in", "لينكد إن"],
    "imo": ["imo", "imo code", "imo verification", "ايمو"],
    "kakaotalk": ["kakao", "kakaotalk", "كاكاو"],
    "qq": ["qq", "tencent qq"],
    "vk": ["vk", "vkontakte"],
    "google": ["google", "gmail", "youtube", "g-", "google voice", "جوجل", "غوغل"],
    "microsoft": ["microsoft", "ms", "outlook", "live.com", "hotmail"],
    "apple": ["apple", "icloud", "itunes", "apple id", "reg-resp"],
    "yahoo": ["yahoo", "yahoo code", "ymail"],
    "protonmail": ["proton", "protonmail"],
    "binance": ["binance", "bnb", "binances"],
    "coinbase": ["coinbase"],
    "okx": ["okx", "okex"],
    "kucoin": ["kucoin"],
    "bybit": ["bybit"],
    "huobi": ["huobi", "htx"],
    "mexc": ["mexc"],
    "trustwallet": ["trust wallet", "trustwallet"],
    "bkash": ["bkash", "b-kash", "bkash code"],
    "nagad": ["nagad", "nagad code"],
    "rocket": ["rocket", "dutch bangla"],
    "upay": ["upay", "upay code"],
    "paypal": ["paypal", "pay pal"],
    "paytm": ["paytm"],
    "cashapp": ["cash app", "cashapp"],
    "wise": ["wise", "transferwise"],
    "amazon": ["amazon", "amzn", "amazon code"],
    "ebay": ["ebay"],
    "aliexpress": ["aliexpress", "ali express"],
    "alibaba": ["alibaba"],
    "daraz": ["daraz", "daraz code"],
    "foodpanda": ["foodpanda", "food panda"],
    "uber": ["uber", "uber code", "uber verification", "uber eats"],
    "pathao": ["pathao", "pathao ride"],
    "netflix": ["netflix", "netflix code"],
    "spotify": ["spotify", "spotify code"],
    "steam": ["steam", "steam guard"],
    "epicgames": ["epic games", "epicgames"],
    "roblox": ["roblox", "roblox code"],
    "riotgames": ["riot", "riot games", "valorant", "league of legends"],
    "garena": ["garena", "free fire", "freefire"],
    "playstation": ["playstation", "psn"],
    "1xbet": ["1xbet", "1x bet"],
    "melbet": ["melbet", "melbet code"],
    "linebet": ["linebet"],
    "bet365": ["bet365"],
    "megapari": ["megapari"],
    "tinder": ["tinder", "tinder code"],
    "bumble": ["bumble"],
    "badoo": ["badoo"]
}


# ======================================================================
#  MESSAGES
# ======================================================================
DEFAULT_CUSTOM_MESSAGES = {
    "start": {"text": "╔═══════════╗\n       📊 NUMBER BOT\n╚═══════════╝\n🚀 Welcome to Number & OTP Service\n━━━━━━━━━━━━\n✅ Choose an option below\nto continue using the bot.\n━━━━━━━━━━━━\n💎 Premium OTP Service", "buttons": []},
    "get_number": {"text": f"{PEM['pin']} Select a service:", "buttons": []},
    "select_country": {"text": f"📌 Select a country for {{service}}:", "buttons": []},
    "search_number": {"text": "╔═══════════╗\n     🔍 <b>SEARCH NUMBER</b>\n╚═══════════╝\n✅ Enter 3 to 9 digits  \nto search for a number.\n━━━━━━━━━━━━━\n📝 Example:\n➥ 880\n➥ 9227373\n━━━━━━━━━━━━━\n🔍 Fast Number Lookup System", "buttons": []},
    "traffic": {"text": f"{PEM['graph']} <b>Traffic Overview</b>\n\n{PEM['ok']} Available Numbers: {{avail}}\n{PEM['rocket']} Assigned Numbers: {{assigned}}", "buttons": []},
    "refer": {"text": f"➖➖➖➖➖➖➖\n« {PEM['gift']} REFER & EARN »\n➖➖➖➖➖➖➖\n{PEM['link']} YOUR LINK:\n<code>{{ref_link}}</code>\n➖➖➖➖➖➖➖\n{PEM['user']} TOTAL REFERS: <b>{{total_ref}}</b>\n➖➖➖➖➖➖➖\n{PEM['money']} PER REFER: <b>{{ref_reward}} TK</b>\n➖➖➖➖➖➖➖", "buttons": []},
    "withdrawal": {"text": "➖➖➖➖➖➖➖\n《 😒 WITHDRAWAL 》\n➖➖➖➖➖➖➖\n👋 Total Otp: {total_otp}\n➖➖➖➖➖➖➖\n🫂 Total Reffer :{total_ref}\n➖➖➖➖➖➖➖\n📅 BALANCE: {bal}৳\n➖➖➖➖➖➖➖\n🔐 MINIMUM: {min_w} ৳\n➖➖➖➖➖➖➖\nSELECT METHOD:", "buttons": []},
    "support": {"text": f"{PEM['msg']} Contact us for any help:", "buttons": []}
}


# ======================================================================
#  SETTINGS
# ======================================================================
bot_settings = {
    "admins": [OWNER_ID],
    "panels": [],
    "fw_groups": [],
    "otp_link": "https://t.me/rs_pro_otp_19rs",
    "withdraw_on": True,
    "min_withdraw": 3000.0,
    "otp_reward": 0.1,
    "refer_reward": 0.2,
    "cooldown": 2,
    "num_req": 3,
    "num_share": 1,
    "support_link": "http://t.me/itz_rakib19s",
    "w_methods": ["bKash", "Nagad"],
    "w_group": "",

    "emoji_mode": "premium",
    "direct_country": False,
    "menu_off": [],
    "num_expire_min": 10,
    "table_all": True,
    "admin_perms": {},
    "team_apps": {},
    "ta_on": True,
    "ta_tg": "",
    "ta_wa": "",
    "ref_levels": [[0, 1.0], [10, 1.25], [30, 1.5], [100, 2.0]],
    "hide_rate": False,
    "fj_on": False,
    "fj_channels": [],
    "stex_keys": [],
    "voltx_keys": [],
    "zenex_keys": [],
    "zebra_keys": [],
    "search_countries": [],
    "stex_services": {},
    "voltx_services": {},
    "zenex_services": {},
    "zebra_services": {},
    "zebra_search_countries": [],
    "premium_flags": {
        "1": {"char": "🇺🇸", "iso": "US", "name": "United States", "id": "5913463998522592692"},
        "880": {"char": "🇧🇩", "iso": "BD", "name": "Bangladesh", "id": "5911365056594973179"},
        "91": {"char": "🇮🇳", "iso": "IN", "name": "India", "id": "5913754823643107921"},
        "92": {"char": "🇵🇰", "iso": "PK", "name": "Pakistan", "id": "5913705895375672082"},
        "44": {"char": "🇬🇧", "iso": "GB", "name": "United Kingdom", "id": "5913443365499703513"}
    },
    "premium_apps": {
        "FACEBOOK": {"char": "🚫", "id": "6206479019781661858", "name": "Facebook"},
        "WHATSAPP": {"char": "🚫", "id": "6206396595064285217", "name": "WhatsApp"}
 
    },
    "custom_messages": DEFAULT_CUSTOM_MESSAGES.copy()
}

FS_KEYS = [
    "admin_perms", "team_apps", "ta_on", "ta_tg", "ta_wa", "table_all", "num_expire_min", "ref_levels", "menu_off", "emoji_mode", "direct_country", "hide_rate", "admins", "panels", "fw_groups", "otp_link", "withdraw_on",
    "min_withdraw", "otp_reward", "refer_reward", "cooldown",
    "num_req", "num_share", "support_link", "w_methods", "w_group",
    "stex_keys", "voltx_keys", "search_countries", "stex_services", "voltx_services",
    "fj_on", "fj_channels", "voltx_auto", "stex_auto", "zenex_auto", "zebra_auto",
    "zenex_keys", "zenex_services", "zenex_search_countries",
    "zebra_keys", "zebra_services", "zebra_search_countries",
    "mk_keys", "mk_services", "mk_search_countries", "mk_auto",
    "scar_keys", "scar_services", "scar_search_countries", "scar_auto",
    "custom_messages", "premium_apps", "premium_flags"
]

# ==========================================
# Global Runtime Variables
# ==========================================
number_batches = {}
used_numbers_list = []
stex_assigned_numbers = {}
voltx_assigned_numbers = {}
zenex_assigned_numbers = {}
zebra_assigned_numbers = {}
mk_assigned_numbers = {}
scar_assigned_numbers = {}
total_uploaded_stats = 0
pending_broadcasts = {}
num_cc_map = {}  # national/full digits -> full number (with calling code)
total_assigned_stats = 0
processed_otps = set()
recent_traffic = []
user_banned_cache = {}
panel_sessions = {}
user_states = {}
temp_data = {}
user_cooldowns = {}
pending_withdrawals = {}
user_active_sessions = {}
assigned_number_rates = {}
assigned_no_reward = {}
otp_log = []
all_known_users = set()
user_cache = {}


# ======================================================================
#  TEXT UTILS
# ======================================================================
def get_flag_info_from_num(num):
    clean = num.replace("+", "").replace(" ", "")
    sorted_codes = sorted(bot_settings.get("premium_flags", {}).keys(), key=len, reverse=True)
    for code in sorted_codes:
        if clean.startswith(code):
            data = bot_settings["premium_flags"][code]
            return data["char"], data.get("iso", "XX"), data.get("id")
    return "🌍", "XX", None


def get_flag_and_code(num):
    char, iso, _ = get_flag_info_from_num(num)
    return char, iso


def get_calling_code(num):
    clean = str(num).replace("+", "").replace(" ", "")
    sorted_codes = sorted(bot_settings.get("premium_flags", {}).keys(), key=len, reverse=True)
    for code in sorted_codes:
        if clean.startswith(code):
            return code
    return clean[:3]


def get_flag_info_html(num_or_iso, return_full_name=False):
    if len(num_or_iso) == 2:
        for code, data in bot_settings.get("premium_flags", {}).items():
            if data.get("iso") == num_or_iso:
                eid = data.get("id")
                char = data.get("char")
                name = data.get("name", num_or_iso)
                if return_full_name: return name
                if eid: return f'<tg-emoji emoji-id="{eid}">{char}</tg-emoji>'
                return char
        if return_full_name: return num_or_iso
        return "🌍"

    char, _, eid = get_flag_info_from_num(num_or_iso)
    if return_full_name:
        for code, data in bot_settings.get("premium_flags", {}).items():
            clean = num_or_iso.replace("+", "").replace(" ", "")
            if clean.startswith(code): return data.get("name", num_or_iso)
        return num_or_iso

    if eid:
        return f'<tg-emoji emoji-id="{eid}">{char}</tg-emoji>'
    return char


def mask_number(num):
    clean = num.replace("+", "").replace(" ", "")
    if len(clean) > 6: return f"{clean[:3]}∞{clean[-3:]}"
    elif len(clean) > 2: return f"{clean[:1]}∞{clean[-1:]}"
    return clean


def extract_otp_code(text):
    clean_text = re.sub(r'[\u200B-\u200D\uFEFF]', '', str(text))

    multi_part = re.search(r'(\d{3}[-\s]+\d{3})|(\d{2}[-\s]+\d{2}[-\s]+\d{2})', clean_text)
    if multi_part:
        return multi_part.group(0).replace(" ", "")

    otp_keywords = ['code', 'is', 'otp', 'pin', 'verification', 'auth', 'কোড', 'رمز', 'your code']
    keywords_pattern = '|'.join(otp_keywords)
    keyword_match = re.search(rf'(?:{keywords_pattern})\s*(?:is|:|-|=)?\s*([a-z0-9]{{4,10}})', clean_text, re.I)
    if keyword_match and keyword_match.group(1).isdigit():
        return keyword_match.group(1)

    keyword_match_rev = re.search(rf'([a-z0-9]{{4,10}})\s*(?:is your|is the|কোড)', clean_text, re.I)
    if keyword_match_rev and keyword_match_rev.group(1).isdigit():
        return keyword_match_rev.group(1)

    g_match = re.search(r'G-(\d{6})', clean_text, re.IGNORECASE)
    if g_match: return g_match.group(1)

    digit_matches = re.findall(r'(?<!\d)\d{4,8}(?!\d)', clean_text)
    if digit_matches: return digit_matches[0]

    return None


def detect_service(text):
    text_lower = str(text).lower()
    for service_key, keywords in SERVICE_SMS_KEYWORDS.items():
        for kw in keywords:
            if kw in text_lower:
                return service_key.upper()
    return None


def _extract_bracket_app(raw):
    """'[rednote] Your code...' -> 'REDNOTE'"""
    m = re.match(r'^\s*[\[\(【《<#]\s*([A-Za-z0-9][A-Za-z0-9 ._&-]{1,24}?)\s*[\]\)】》>]', str(raw))
    return m.group(1).strip().upper() if m else ""


def _kw_in(kw, m):
    kw = kw.lower()
    if len(kw) <= 3 and kw.isascii():
        return re.search(r'(?<![a-z0-9])' + re.escape(kw) + r'(?![a-z0-9])', m) is not None
    return kw in m


def get_service_info_html(service_text, msg_text=""):
    s = str(service_text).upper().strip()
    raw = str(msg_text).strip()
    m = raw.lower()
    apps = bot_settings.get("premium_apps", {})

    detected_service = ""
    bracket = _extract_bracket_app(raw)
    if bracket:
        detected_service = bracket
    elif m:
        for service_key, keywords in SERVICE_SMS_KEYWORDS.items():
            if any(_kw_in(kw, m) for kw in keywords):
                detected_service = service_key.upper()
                break
    if not detected_service:
        detected_service = s
    if not detected_service:
        return "Message", "💬"

    clean_s = re.sub(r'[^\w\s]', '', detected_service).strip()

    for app_name, data in apps.items():
        if not app_name: continue
        if app_name == detected_service or app_name == clean_s or app_name in detected_service or detected_service in app_name:
            full_name = data.get("name", app_name.title())
            char = data.get("char", "📱")
            eid = data.get("id")
            if eid: return full_name, f'<tg-emoji emoji-id="{eid}">{char}</tg-emoji>'
            return full_name, char

    if len(detected_service) > 20:
        return "Message", "💬"

    return detected_service.title(), "📱"


def detect_language(text):
    if not text: return "#EN"
    text_str = str(text)

    if any('\u0600' <= c <= '\u06ff' for c in text_str): return "#AR"
    if any('\u0980' <= c <= '\u09ff' for c in text_str): return "#BN"
    if any('\u0900' <= c <= '\u097f' for c in text_str): return "#HI"
    if any('\u0a00' <= c <= '\u0a7f' for c in text_str): return "#PA"
    if any('\u0a80' <= c <= '\u0aff' for c in text_str): return "#GU"
    if any('\u0b00' <= c <= '\u0b7f' for c in text_str): return "#OR"
    if any('\u0b80' <= c <= '\u0bff' for c in text_str): return "#TA"
    if any('\u0c00' <= c <= '\u0c7f' for c in text_str): return "#TE"
    if any('\u0c80' <= c <= '\u0cff' for c in text_str): return "#KN"
    if any('\u0d00' <= c <= '\u0d7f' for c in text_str): return "#ML"
    if any('\u0d80' <= c <= '\u0dff' for c in text_str): return "#SI"
    if any('\u0e00' <= c <= '\u0e7f' for c in text_str): return "#TH"
    if any('\u0e80' <= c <= '\u0eff' for c in text_str): return "#LO"
    if any('\u0f00' <= c <= '\u0fff' for c in text_str): return "#BO"
    if any('\u1000' <= c <= '\u109f' for c in text_str): return "#MY"
    if any('\u1200' <= c <= '\u137f' for c in text_str): return "#AM"
    if any('\u1780' <= c <= '\u17ff' for c in text_str): return "#KM"
    if any('\u10a0' <= c <= '\u10ff' for c in text_str): return "#KA"
    if any('\u0530' <= c <= '\u058f' for c in text_str): return "#HY"
    if any('\u0590' <= c <= '\u05ff' for c in text_str): return "#HE"
    if any('\u0370' <= c <= '\u03ff' for c in text_str): return "#EL"
    if any('\u0400' <= c <= '\u04ff' for c in text_str): return "#RU"
    if any('\u4e00' <= c <= '\u9fff' for c in text_str): return "#ZH"
    if any('\u3040' <= c <= '\u309f' or '\u30a0' <= c <= '\u30ff' for c in text_str): return "#JA"
    if any('\uac00' <= c <= '\ud7af' for c in text_str): return "#KO"

    text_lower = text_str.lower()
    if any(w in text_lower for w in ["kode verifikasi", "jangan bagikan", "rahasia"]): return "#ID"
    if any(w in text_lower for w in ["kod pengesahan", "jangan kongsi"]): return "#MS"
    if any(w in text_lower for w in ["mã của bạn", "không chia sẻ", "mã xác minh"]): return "#VN"
    if any(w in text_lower for w in ["ang iyong code", "huwag ibahagi"]): return "#TL"
    if any(w in text_lower for w in ["código", "tu código", "verificación", "no compartas"]): return "#ES"
    if any(w in text_lower for w in ["seu código", "código de verificação", "não compartilhe"]): return "#PT"
    if any(w in text_lower for w in ["code secret", "ne partagez pas", "votre code"]): return "#FR"
    if any(w in text_lower for w in ["dein code", "bestätigungscode", "nicht teilen"]): return "#DE"
    if any(w in text_lower for w in ["il tuo codice", "codice di verifica", "non condividere"]): return "#IT"
    if any(w in text_lower for w in ["twój kod", "nie udostępniaj", "kod weryfikacyjny"]): return "#PL"
    if any(w in text_lower for w in ["doğrulama kodu", "paylaşmayın", "onay kodu"]): return "#TR"
    if any(w in text_lower for w in ["jouw code", "verificatiecode", "niet delen"]): return "#NL"
    if any(w in text_lower for w in ["din kod", "verifieringskod", "dela inte"]): return "#SV"
    if any(w in text_lower for w in ["bekræftelseskode", "del ikke"]): return "#DA"
    if any(w in text_lower for w in ["bekreftelseskode", "ikke del"]): return "#NO"
    if any(w in text_lower for w in ["vahvistuskoodi", "älä jaa"]): return "#FI"
    if any(w in text_lower for w in ["váš kód", "ověřovací kód", "nesdílejte"]): return "#CS"
    if any(w in text_lower for w in ["overovací kód", "nezdieľajte"]): return "#SK"
    if any(w in text_lower for w in ["ellenőrző kód", "ne oszd meg"]): return "#HU"
    if any(w in text_lower for w in ["codul tău", "codul de verificare", "nu partaja"]): return "#RO"
    if any(w in text_lower for w in ["kontrolni kod", "kod za potvrdu", "ne delite"]): return "#HR"
    if any(w in text_lower for w in ["код за потвърждение", "не споделяйте"]): return "#BG"
    if any(w in text_lower for w in ["ваш код", "код підтвердження"]): return "#UK"
    if any(w in text_lower for w in ["msimbo wako", "usishiriki"]): return "#SW"
    if any(w in text_lower for w in ["verifikasiekode", "moenie deel nie"]): return "#AF"

    return "#EN"


def parse_chat_id(text):
    text = text.strip()
    if text.startswith("-100") or (text.startswith("-") and text[1:].isdigit()):
        return text
    if "t.me/" in text:
        parts = text.split("/")
        username = parts[-1]
        if username: return "@" + username if not username.startswith("@") else username
    if text.startswith("@"):
        return text
    return "@" + text


# ======================================================================
#  TELEGRAM API
# ======================================================================
tg_session = requests.Session()
# default pool is only 10 connections; with many threads, requests queue up and the bot feels slow
tg_session.mount("https://", HTTPAdapter(pool_connections=20, pool_maxsize=200))
tg_session.mount("http://", HTTPAdapter(pool_connections=20, pool_maxsize=200))


def to_bold(text):
    """Convert ASCII letters/digits to Unicode bold so button labels look bold."""
    out = []
    for ch in str(text):
        o = ord(ch)
        if 'A' <= ch <= 'Z': out.append(chr(0x1D5D4 + o - 65))
        elif 'a' <= ch <= 'z': out.append(chr(0x1D5EE + o - 97))
        elif '0' <= ch <= '9': out.append(chr(0x1D7EC + o - 48))
        else: out.append(ch)
    return "".join(out)


def bold_markup(rm):
    """Make every button label bold. copy_text / url / callback_data are NOT touched,
    so pressing a copy button still copies the normal text."""
    try:
        if isinstance(rm, dict) and "inline_keyboard" in rm:
            for row in rm["inline_keyboard"]:
                for btn in row:
                    if isinstance(btn, dict) and "text" in btn:
                        btn["text"] = to_bold(btn["text"])
    except Exception:
        pass
    return rm


def bold_html(text):
    """Wrap all plain text of an HTML message in <b>…</b>. Text inside <code>/<pre>/<b>/<tg-emoji> is left alone
    (Telegram can't nest bold inside code), so copy-able codes stay normal."""
    if not text or "<b>" in str(text) and False:
        return text
    toks = re.split(r'(<[^>]+>)', str(text))
    out, skip = [], 0
    for t in toks:
        if t.startswith('<') and t.endswith('>'):
            low = t.lower()
            if re.match(r'<(code|pre|b|strong|tg-emoji)\b', low): skip += 1
            elif re.match(r'</(code|pre|b|strong|tg-emoji)>', low): skip = max(0, skip - 1)
            out.append(t)
        elif skip == 0 and t.strip():
            lead = t[:len(t) - len(t.lstrip())]
            trail = t[len(t.rstrip()):]
            out.append(f"{lead}<b>{t.strip()}</b>{trail}")
        else:
            out.append(t)
    return "".join(out)


_ICON_KEYWORDS = [
    ("back", "🔙"), ("cancel", "❌"), ("change number", "🔄"), ("otp group", "💬"), ("remove cc", "➖"),
    ("add cc", "➕"), ("full sms", "📩"), ("upload", "📤"), ("broadcast", "📢"), ("withdraw", "💸"),
    ("balance", "💰"), ("refer", "🎁"), ("support", "🛟"), ("number", "📱"), ("traffic", "📊"),
    ("admin", "👤"), ("user", "👤"), ("panel", "🖥"), ("control", "⚙️"), ("setting", "⚙️"),
    ("subscription", "💎"), ("premium", "✨"), ("join", "🔗"), ("test", "🧪"), ("menu", "📋"),
    ("allow", "✅"), ("deny", "❌"), ("delete", "🗑"), ("add", "➕"), ("search", "🔍"), ("country", "🌍"),
    ("service", "🛠"), ("key", "🔑"), ("on", "✅"), ("off", "❌"),
]
_emoji_id_cache = {}


def _emoji_for_id(eid, btn_text=""):
    if not _emoji_id_cache:
        import re as _re
        for v in PEM.values():
            m = _re.search(r'emoji-id="(\d+)">(.*?)</tg-emoji>', v)
            if m: _emoji_id_cache[m.group(1)] = m.group(2)
        for ch, i in GLOBAL_BODY_EMOJIS.items():
            _emoji_id_cache.setdefault(str(i), ch)
    for d in list(bot_settings.get("premium_flags", {}).values()) + list(bot_settings.get("premium_apps", {}).values()):
        if d.get("id") and d.get("char"): _emoji_id_cache.setdefault(str(d["id"]), d["char"])
    if str(eid) in _emoji_id_cache: return _emoji_id_cache[str(eid)]
    low = str(btn_text).lower()
    for kw, ch in _ICON_KEYWORDS:
        if kw in low: return ch
    return ""


def strip_premium_text(text):
    """<tg-emoji ...>😀</tg-emoji> -> 😀"""
    return re.sub(r'<tg-emoji[^>]*>(.*?)</tg-emoji>', r'\1', str(text), flags=re.S)


def strip_premium_markup(rm):
    """Remove custom-emoji icons from buttons and put a normal emoji in front of the label instead."""
    try:
        if isinstance(rm, dict) and "inline_keyboard" in rm:
            for row in rm["inline_keyboard"]:
                for btn in row:
                    if isinstance(btn, dict) and "icon_custom_emoji_id" in btn:
                        eid = btn.pop("icon_custom_emoji_id")
                        ch = _emoji_for_id(eid, btn.get("text", ""))
                        if ch and not str(btn.get("text", "")).startswith(ch):
                            btn["text"] = f"{ch} {btn.get('text', '')}"
    except Exception:
        pass
    return rm


def premium_off():
    return bot_settings.get("emoji_mode", "premium") == "normal"


def api_call(method, payload=None, timeout=15):
    url = f"{BASE_URL}/{method}"
    name = method.split("?")[0]
    if isinstance(payload, dict) and "reply_markup" in payload:
        filter_admin_markup(payload.get("chat_id"), payload["reply_markup"])
    if isinstance(payload, dict):
        try: translate_payload(payload)
        except Exception as e: print(f"translate error: {e}")
    if isinstance(payload, dict) and premium_off() and isinstance(payload.get("rich_message"), dict):
        _h = payload["rich_message"].get("html")
        if isinstance(_h, str): payload["rich_message"]["html"] = strip_premium_text(_h)
    if isinstance(payload, dict) and premium_off():
        for _k in ("text", "caption"):
            if isinstance(payload.get(_k), str):
                payload[_k] = strip_premium_text(payload[_k])
        if "reply_markup" in payload:
            strip_premium_markup(payload["reply_markup"])
    if isinstance(payload, dict) and "reply_markup" in payload:
        bold_markup(payload["reply_markup"])
    if isinstance(payload, dict) and payload.get("parse_mode") == "HTML":
        for _k in ("text", "caption"):
            if isinstance(payload.get(_k), str):
                payload[_k] = bold_html(payload[_k])
    try:
        res = tg_session.post(url, json=payload, timeout=timeout)
        data = res.json()
        if isinstance(data, dict) and data.get("ok") is False:
            print(f"❌ API {name} failed [{data.get('error_code')}]: {data.get('description')}")
        return data
    except Exception as e:
        print(f"❌ API {name} exception: {type(e).__name__}: {e}")
        return {}


# ======================================================================
#  RICH MESSAGE (table design) — sendRichMessage with automatic fallback
# ======================================================================
RICH_MARK = "\x00RICH\x00"
FB_MARK = "\x00FB\x00"
number_country = {}   # last-9-digits of a number -> country name chosen at upload


def rich_pack(html_text, fallback_text):
    return RICH_MARK + html_text + FB_MARK + fallback_text


def _emo(key):
    if key == "lang": return "🅰"
    return PEM.get(key, "▫️")


def rich_table(title_html, rows):
    trs = "".join(f"<tr><td>{e} <b>{lab}</b></td><td>{val}</td></tr>" for e, lab, val in rows)
    return f"<h2>{title_html}</h2><table bordered>{trs}</table>"


def _clean_digits(n):
    return re.sub(r"\D", "", str(n))


def rate_for_number(num):
    c = _clean_digits(num)
    for rn, rv in assigned_number_rates.items():
        r = _clean_digits(rn)
        if r == c or (len(r) >= 8 and c.endswith(r[-8:])) or (len(c) >= 8 and r.endswith(c[-8:])):
            return rv
    return bot_settings.get("otp_reward", 0.0)


def _norm_app(x):
    return re.sub(r"[^a-z0-9]", "", str(x).lower())


def parse_app_list(text):
    """'TikTok, Facebook' -> ['TIKTOK', 'FACEBOOK']. '-' / none / skip -> []."""
    t = (text or "").strip()
    if t.lower() in ("", "-", "none", "skip", "no", "0", "off", "clear"):
        return []
    out = []
    for a in re.split(r"[,\n;|]+", t):
        a = a.strip().upper()
        if a and a not in out: out.append(a)
    return out


def _set_no_reward(num, batch):
    """Remember which apps give NO reward for this assigned number (copied from its upload file)."""
    apps = (batch or {}).get("no_reward_apps") or []
    key = str(num)
    if apps: assigned_no_reward[key] = list(apps)
    else: assigned_no_reward.pop(key, None)


def reward_blocked(num, app_name="", msg_text=""):
    """True when the OTP's app is on this number's no-reward list (OTP is still delivered, only reward is skipped)."""
    c = _clean_digits(num)
    apps = None
    for rn, lst in assigned_no_reward.items():
        r = _clean_digits(rn)
        if r == c or (len(r) >= 8 and len(c) >= 8 and r[-8:] == c[-8:]):
            apps = lst; break
    if not apps: return False
    hay_app = _norm_app(re.sub(r"<[^>]+>", "", str(app_name)))
    hay_msg = _norm_app(msg_text)
    for a in apps:
        k = _norm_app(a)
        if not k: continue
        if (hay_app and (k in hay_app or (len(hay_app) >= 3 and hay_app in k))) or k in hay_msg:
            return True
    return False


def build_number_wait_text(app_emoji_html, app_full_name, rate_val, minutes=120, hide_rate=False):
    """Professional 'number assigned' card (rich table). Replaces the old WAITING FOR SMS text."""
    name = html.escape(re.sub(r"<[^>]+>", "", str(app_full_name)))
    rows = [(PEM["gear"], "SERVICE", f"{app_emoji_html} <b>{name}</b>")]
    if not hide_rate:
        rows.append((PEM["money"], "OTP REWARD", f"<b>{rate_val} Tk</b>"))
    rows.append((PEM["lock"], "VALIDITY", f"<b>{minutes} minutes</b>"))
    rows.append((PEM["msg"], "STATUS", "<b>Waiting for SMS...</b>"))
    rich_html = f"<h2>{PEM['phone']} NUMBER ASSIGNED</h2>" + rich_table_rows(rows)
    fb = (f"📱 <b>NUMBER ASSIGNED</b>\n━━━━━━━━━━━━━━━\n🛠 Service: <b>{name}</b>\n"
          + ("" if hide_rate else f"💰 OTP Reward: <b>{rate_val} Tk</b>\n")
          + f"⏱ Validity: <b>{minutes} minutes</b>\n📩 Status: <b>Waiting for SMS...</b>\n━━━━━━━━━━━━━━━")
    return rich_pack(rich_html, fb)


def rich_table_rows(rows):
    trs = "".join(f"<tr><td>{e} <b>{lab}</b></td><td>{val}</td></tr>" for e, lab, val in rows)
    return f"<table bordered>{trs}</table>"


def log_otp(owner_id, num, app_name):
    """Keep the latest 100 delivered OTPs (user, number, app) for the admin 'Last 25 OTPs' view."""
    try:
        otp_log.append({"uid": int(owner_id), "num": "+" + _clean_digits(num),
                        "app": re.sub(r"<[^>]+>", "", str(app_name)), "t": int(time.time())})
        del otp_log[:-100]
    except Exception:
        pass


def build_last_otps_text(limit=25):
    items = list(reversed(otp_log))[:limit]
    if not items:
        return rich_pack(f"<h2>{PEM['graph']} LAST OTPs</h2><p><b>No OTP received yet.</b></p>", "📊 LAST OTPs\n\nNo OTP received yet.")
    trs, plain = "", []
    for n, it in enumerate(items, 1):
        uid, app = it["uid"], html.escape(it["app"])
        trs += (f"<tr><td><b>{n}</b></td><td><a href=\"tg://user?id={uid}\">{uid}</a></td>"
                f"<td>{html.escape(it['num'])}</td><td><b>{app}</b></td></tr>")
        plain.append(f"{n}. <a href=\"tg://user?id={uid}\">{uid}</a> | {html.escape(it['num'])} | {app}")
    head = "<tr><td><b>#</b></td><td><b>USER</b></td><td><b>NUMBER</b></td><td><b>APP</b></td></tr>"
    rich_html = f"<h2>{PEM['graph']} LAST {len(items)} OTPs</h2><table bordered>{head}{trs}</table>"
    return rich_pack(rich_html, f"📊 <b>LAST {len(items)} OTPs</b>\n━━━━━━━━━━━━━━━\n" + "\n".join(plain))


def upload_name_for_number(num, iso=""):
    c = _clean_digits(num)
    if c[-9:] in number_country: return number_country[c[-9:]]
    for b in number_batches.values():
        for n in b["numbers"]:
            nn = _clean_digits(n["num"])
            if nn == c or (len(nn) >= 8 and nn[-8:] == c[-8:]):
                return b.get("country", "")
    return _country_name(iso) if iso else ""


def mask_x(num):
    c = _clean_digits(num)
    return f"+{c[:4]}XXX{c[-4:]}" if len(c) > 8 else f"+{c}"


def group_keyboard(msg_text, fw=None):
    kb = [[{"text": "FULL SMS", "icon_custom_emoji_id": "6170410167897695557", "copy_text": {"text": msg_text}, "style": "primary"}]]
    styles = ["danger", "success", "primary"]
    temp_row = []
    for i, btn in enumerate((fw or {}).get("buttons", [])):
        b_obj = {"text": btn["text"], "url": btn["url"], "style": styles[i % 3]}
        if "icon_custom_emoji_id" in btn: b_obj["icon_custom_emoji_id"] = btn["icon_custom_emoji_id"]
        temp_row.append(b_obj)
        if len(temp_row) == 2:
            kb.append(temp_row); temp_row = []
    if temp_row: kb.append(temp_row)
    return kb


def _rich_title(app_emo, app_name):
    return f"{app_emo} {html.escape(str(app_name).upper())} · OTP · ⚙ RCV"


def build_group_text(display_num, iso, prem_app_html, lang_name, msg_text, service=None, otp=None):
    """OTP group post: masked number, country, code, language, rate, upload name. No OTP button."""
    app_full_name, app_emo = get_service_info_html(service or "", msg_text)
    otp = otp or extract_otp_code(msg_text) or "CODE"
    rows = [
        (_emo("phone"), "NUMBER", html.escape(mask_x(display_num))),
        (_emo("world"), "COUNTRY", f"{get_flag_info_html(iso)} {html.escape(_country_name(iso))}"),
        (_emo("lock"), "CODE", html.escape(str(otp))),
        (_emo("lang"), "LANGUAGE", html.escape(_lang_tag(lang_name))),
        (_emo("money"), "OTP RATE", ("0 Tk" if reward_blocked(display_num, app_full_name, msg_text) else f"{rate_for_number(display_num)} Tk")),
        (_emo("file"), "UPLOAD", html.escape(str(upload_name_for_number(display_num, iso)))),
    ]
    fb = build_group_text_plain(display_num, iso, prem_app_html, lang_name, msg_text)
    return rich_pack(rich_table(_rich_title(app_emo, app_full_name), rows), fb)


def build_inbox_text(display_num, iso, app_full_name, lang_name, otp=None, reward=None):
    """Inbox post: same style, shorter. Full number, country, code, balance (when added)."""
    _, app_emo = get_service_info_html(app_full_name, "")
    clean = "+" + _clean_digits(display_num)
    rows = [
        (_emo("phone"), "NUMBER", html.escape(clean)),
        (_emo("world"), "COUNTRY", f"{get_flag_info_html(iso)} {html.escape(_country_name(iso))}"),
        (_emo("lock"), "CODE", html.escape(str(otp if otp is not None else ""))),
    ]
    if reward:
        rows.append((_emo("money"), "BALANCE", f"+{reward} Tk"))
    fb = build_inbox_text_plain(display_num, iso, app_full_name, lang_name, otp)
    return rich_pack(rich_table(_rich_title(app_emo, app_full_name), rows), fb)


# ======================================================================
#  AUTO TABLE: turns "Label: value" style messages into the rich table look
# ======================================================================
_BALANCE_TAGS = ("code", "i", "u", "s", "a", "tg-emoji", "tg-spoiler", "em", "ins", "del", "strike")


def _strip_tags(x):
    return re.sub(r"<[^>]+>", "", x)


def _balanced(x):
    stack = []
    for m in re.finditer(r"<(/?)([a-zA-Z0-9-]+)[^>]*>", x):
        closing, name = m.group(1), m.group(2).lower()
        if name not in _BALANCE_TAGS: continue
        if closing:
            if not stack or stack[-1] != name: return False
            stack.pop()
        else:
            stack.append(name)
    return not stack


def _upper_html(x):
    parts = re.split(r"(<[^>]+>|&[a-zA-Z]+;|&#\d+;)", x)
    return "".join(p if (p.startswith("<") or p.startswith("&")) else p.upper() for p in parts)


def _kv_split(line):
    in_tag = False
    for i, ch in enumerate(line):
        if ch == "<": in_tag = True
        elif ch == ">": in_tag = False
        elif not in_tag and ch in ":：":
            key = re.sub(r"^[\s•▪◦\-\*·►➤→▫️◆]+", "", line[:i]).strip()
            val = line[i + 1:].strip()
            kp = html.unescape(_strip_tags(key)).strip()
            if not (1 <= len(kp) <= 32) or not any(c.isalpha() for c in kp): return None
            if kp.lower() in ("http", "https") or not val or val.startswith("//"): return None
            if len(kp.split()) > 4: return None
            if not (_balanced(key) and _balanced(val)): return None
            return key, val
    return None


def auto_rich(text):
    """Return rich HTML (table look) for a normal message, or None if it doesn't fit the pattern."""
    if not isinstance(text, str) or len(text) > 3500: return None
    if "<pre" in text or "<blockquote" in text or text.startswith(RICH_MARK): return None
    t = re.sub(r"</?(b|strong)>", "", text)
    deco = re.compile(r"^[\s━─═▬_=\-•·★*~▪◆]{3,}$")
    items = []
    for ln in t.split("\n"):
        ln = ln.strip()
        if not ln or deco.match(_strip_tags(ln)): continue
        kv = _kv_split(ln)
        items.append(("kv", kv[0], kv[1]) if kv else ("p", ln))
    if sum(1 for i in items if i[0] == "kv") < 2: return None
    out, idx = [], 0
    if len(items) > 1 and items[0][0] == "p" and items[1][0] == "kv" and len(_strip_tags(items[0][1])) <= 70 and _balanced(items[0][1]):
        out.append(f"<h2>{items[0][1]}</h2>")
        idx = 1
    rows = []
    def flush():
        if rows:
            out.append("<table bordered>" + "".join(rows) + "</table>")
            rows.clear()
    for it in items[idx:]:
        if it[0] == "kv":
            rows.append(f"<tr><td><b>{_upper_html(it[1])}</b></td><td>{it[2]}</td></tr>")
        else:
            flush()
            out.append(f"<p>{bold_html(it[1])}</p>" if _balanced(it[1]) else f"<p>{html.escape(_strip_tags(it[1]))}</p>")
    flush()
    return "".join(out)


def _is_dm(chat_id):
    try: return int(chat_id) > 0
    except Exception: return False


def _maybe_table(chat_id, text, parse_mode):
    if parse_mode != "HTML" or not bot_settings.get("table_all", True) or not _is_dm(chat_id): return text
    if not isinstance(text, str) or text.startswith(RICH_MARK): return text
    try:
        c = auto_rich(text)
    except Exception as e:
        print(f"auto_rich error: {e}")
        return text
    return rich_pack(c, text) if c else text


def _rich_call(method, payload):
    """Try the rich method up to 3 times on rate-limit / server errors. 400 = content problem -> log it."""
    res = {}
    for _ in range(3):
        res = api_call(method, copy.deepcopy(payload))
        if isinstance(res, dict) and res.get("ok"): return res
        code = res.get("error_code") if isinstance(res, dict) else None
        if code == 429:
            time.sleep(min(int((res.get("parameters") or {}).get("retry_after", 1)), 40) + 0.5)
        elif code and code >= 500:
            time.sleep(1)
        else:
            if code == 400:
                print(f"⚠️ RICH 400 → fallback. html={str(payload.get('rich_message', {}).get('html', ''))[:600]}")
            break
    return res


def _split_rich(text):
    h, fb = text[len(RICH_MARK):].split(FB_MARK, 1)
    return h, fb


def send_message(chat_id, text, reply_markup=None, parse_mode="HTML"):
    text = _maybe_table(chat_id, text, parse_mode)
    if isinstance(text, str) and text.startswith(RICH_MARK):
        h, fb = _split_rich(text)
        p = {"chat_id": chat_id, "rich_message": {"html": h}}
        if reply_markup: p["reply_markup"] = copy.deepcopy(reply_markup)
        res = _rich_call("sendRichMessage", p)
        if isinstance(res, dict) and res.get("ok"): return res
        if isinstance(res, dict) and res.get("error_code") == 429:
            return res          # rate limit: a fallback would only add more load
        print(f"rich send failed, using fallback: {res}")
        text = fb
    payload = {"chat_id": chat_id, "text": text, "parse_mode": parse_mode, "disable_web_page_preview": True}
    if reply_markup: payload["reply_markup"] = reply_markup
    res = {}
    for _ in range(3):
        res = api_call("sendMessage", copy.deepcopy(payload))
        if isinstance(res, dict) and res.get("error_code") == 429:
            time.sleep(min(int((res.get("parameters") or {}).get("retry_after", 1)), 40) + 0.5)
            continue
        break
    return res


def send_photo(chat_id, photo_url_or_file_id, caption="", reply_markup=None, parse_mode="HTML"):
    payload = {"chat_id": chat_id, "photo": photo_url_or_file_id, "caption": caption, "parse_mode": parse_mode}
    if reply_markup: payload["reply_markup"] = reply_markup
    return api_call("sendPhoto", payload)


def edit_message(chat_id, message_id, text, reply_markup=None, parse_mode="HTML"):
    orig_text = text
    text = _maybe_table(chat_id, text, parse_mode)
    res = {}
    if isinstance(text, str) and text.startswith(RICH_MARK):
        h, fb = _split_rich(text)
        p = {"chat_id": chat_id, "message_id": message_id, "rich_message": {"html": h}}
        if reply_markup: p["reply_markup"] = copy.deepcopy(reply_markup)
        res = _rich_call("editMessageText", p)
        if isinstance(res, dict) and res.get("ok"): return res
        if isinstance(res, dict) and "not modified" in str(res.get("description", "")).lower(): return res
        text = fb
    payload = {"chat_id": chat_id, "message_id": message_id, "text": text, "parse_mode": parse_mode, "disable_web_page_preview": True}
    if reply_markup: payload["reply_markup"] = copy.deepcopy(reply_markup)
    res = api_call("editMessageText", payload)
    if isinstance(res, dict) and res.get("ok") is False and res.get("error_code") == 400:
        desc = str(res.get("description", "")).lower()
        if "not modified" not in desc:
            # rich <-> plain messages can't always be edited into each other: replace the message instead
            api_call("deleteMessage", {"chat_id": chat_id, "message_id": message_id})
            return send_message(chat_id, orig_text, reply_markup, parse_mode)
    return res


def edit_reply_markup(chat_id, message_id, reply_markup):
    payload = {"chat_id": chat_id, "message_id": message_id}
    if reply_markup: payload["reply_markup"] = reply_markup
    return api_call("editMessageReplyMarkup", payload)


def delete_message(chat_id, message_id):
    return api_call("deleteMessage", {"chat_id": chat_id, "message_id": message_id})


def answer_callback(callback_id, text="", show_alert=False):
    api_call("answerCallbackQuery", {"callback_query_id": callback_id, "text": text, "show_alert": show_alert})


def send_document(chat_id, filename, text_content):
    url = f"{BASE_URL}/sendDocument"
    files = {'document': (filename, text_content)}
    data = {'chat_id': chat_id}
    try:
        requests.post(url, data=data, files=files)
    except:
        pass


def render_body_text(text):
    if not text: return str(text)
    parts = re.split(r'(<tg-emoji.*?</tg-emoji>)', str(text))
    for i in range(len(parts)):
        if not parts[i].startswith('<tg-emoji'):
            for normal_emj, prem_id in GLOBAL_BODY_EMOJIS.items():
                if normal_emj in parts[i]:
                    parts[i] = parts[i].replace(normal_emj, f'<tg-emoji emoji-id="{prem_id}">{normal_emj}</tg-emoji>')
    return "".join(parts)


def extract_premium_html(msg):
    text = msg.get("text", msg.get("caption", ""))
    entities = msg.get("entities", msg.get("caption_entities", []))
    if not entities: return text
    try:
        b_text = text.encode('utf-16-le')
        c_entities = [e for e in entities if e.get("type") == "custom_emoji"]
        c_entities.sort(key=lambda x: x["offset"], reverse=True)
        for ent in c_entities:
            offset = ent["offset"] * 2
            length = ent["length"] * 2
            eid = ent["custom_emoji_id"]
            emoji_char = b_text[offset:offset + length].decode('utf-16-le')
            html_tag = f'<tg-emoji emoji-id="{eid}">{emoji_char}</tg-emoji>'
            replacement = html_tag.encode('utf-16-le')
            b_text = b_text[:offset] + replacement + b_text[offset + length:]
        return b_text.decode('utf-16-le')
    except:
        return text


def broadcast_copymessage(from_chat_id, msg_id):
    _sm = send_message

    success = 0
    failed = 0
    users = list(all_known_users)

    b_session = requests.Session()
    url = f"{BASE_URL}/copyMessage"

    for user_id in users:
        payload = {"chat_id": user_id, "from_chat_id": from_chat_id, "message_id": msg_id}
        try:
            res = b_session.post(url, json=payload, timeout=5).json()
            if res.get("ok"): success += 1
            else: failed += 1
        except:
            failed += 1
        time.sleep(0.035)

    _sm(from_chat_id, render_body_text(f"📢 <b>Broadcast Completed!</b>\n✅ Success: {success}\n❌ Failed: {failed}\n👥 Total Sent: {len(users)}"))


# ======================================================================
#  HELPERS
# ======================================================================
def is_admin(user_id):
    return user_id in bot_settings["admins"] or user_id == OWNER_ID


def check_force_join(user_id):
    if not bot_settings["fj_on"] or not bot_settings["fj_channels"]: return True
    if is_admin(user_id): return True
    for ch in bot_settings["fj_channels"]:
        res = api_call("getChatMember", {"chat_id": ch, "user_id": user_id})
        if res.get("ok") and res["result"]["status"] not in ["left", "kicked"]: continue
        else: return False
    return True


def send_force_join_msg(chat_id):
    kb = []
    for ch in bot_settings["fj_channels"]:
        url = f"https://t.me/{ch.replace('@', '')}" if ch.startswith("@") else ch
        kb.append([{"text": f"Join Channel", "icon_custom_emoji_id": "5789428375261023681", "url": url, "style": "primary"}])
    kb.append([{"text": "Check Joined", "icon_custom_emoji_id": "5352694861990501856", "callback_data": "check_fj", "style": "success"}])
    send_message(chat_id, render_body_text(f"{PEM['warn']} <b>Please join our channels to use the bot!</b>"), reply_markup={"inline_keyboard": kb})


# ======================================================================
#  DATABASE
# ======================================================================
try:
    from firebase_admin import firestore
except:
    firestore = None


# ==========================================
# Firestore timeout helper
# Firestore response na dile bot jeno atke na thake (reply bondho na hoy)
# ==========================================
_fs_pool = ThreadPoolExecutor(max_workers=64)
_fs_down_until = 0.0   # Firestore fail korle kichu khon ar try korbe na (bot jeno druto reply dey)


def fs_call(fn, timeout=8, default=None, label="Firestore"):
    global _fs_down_until
    import time as _time
    if _time.time() < _fs_down_until:
        return default  # Firestore down, sathe sathe default return
    fut = _fs_pool.submit(fn)
    try:
        return fut.result(timeout=timeout)
    except _FTimeout:
        _fs_down_until = _time.time() + 60
        print(f"⏱️ {label} timed out after {timeout}s -> Firestore 60s skip kora hobe (key/database check koro)")
        return default
    except Exception as e:
        _fs_down_until = _time.time() + 60
        print(f"❌ {label} error: {type(e).__name__}: {e}")
        return default


def load_db():
    global total_assigned_stats, total_uploaded_stats
    loaded_from_local = False

    # ১. Local DB লোড
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding='utf-8') as f:
                data = json.load(f)
                saved_settings = data.get("bot_settings", {})
                for key, val in saved_settings.items():
                    if key == "custom_messages":
                        for m_key, m_val in val.items():
                            bot_settings["custom_messages"][m_key] = m_val
                    else:
                        bot_settings[key] = val

                for m_key, m_val in DEFAULT_CUSTOM_MESSAGES.items():
                    if m_key not in bot_settings["custom_messages"]:
                        bot_settings["custom_messages"][m_key] = m_val

                number_batches.update(data.get("number_batches", {}))
                used_numbers_list.extend(data.get("used_numbers_list", []))
                total_uploaded_stats = data.get("total_uploaded_stats", 0)
                total_assigned_stats = data.get("total_assigned_stats", 0)
                recent_traffic.extend(data.get("recent_traffic", []))
                stex_assigned_numbers.update(data.get("stex_assigned_numbers", {}))
                voltx_assigned_numbers.update(data.get("voltx_assigned_numbers", {}))
                zenex_assigned_numbers.update(data.get("zenex_assigned_numbers", {}))
                zebra_assigned_numbers.update(data.get("zebra_assigned_numbers", {}))
                
                if "mk_assigned_numbers" in globals(): mk_assigned_numbers.update(data.get("mk_assigned_numbers", {}))
                if "scar_assigned_numbers" in globals(): scar_assigned_numbers.update(data.get("scar_assigned_numbers", {}))
                
                processed_otps.update(data.get("processed_otps", []))
                assigned_number_rates.update(data.get("assigned_number_rates", {}))
                assigned_no_reward.update(data.get("assigned_no_reward", {}))
                otp_log.extend(data.get("otp_log", []))
                loaded_from_local = True
            print("✅ Local DB Loaded (Will be updated by Firebase if available)")
        except Exception as e:
            print(f"❌ Error loading local DB: {e}")

    # ২. Firestore Sync (FIREBASE ALWAYS WINS)
    if db:
        def _fs_load():
            doc = db.collection('settings').document('bot_config').get()
            if doc.exists:
                fs_data = doc.to_dict()
                for k in FS_KEYS:
                    if k in fs_data:
                        if isinstance(fs_data[k], dict) and isinstance(bot_settings.get(k), dict):
                            bot_settings[k].update(fs_data[k])
                        else:
                            bot_settings[k] = fs_data[k]
                print("✅ Config Synced with Firestore (Firebase Overrode Local)!")
            else:
                fs_data = {k: bot_settings[k] for k in FS_KEYS if k in bot_settings}
                db.collection('settings').document('bot_config').set(fs_data)
                print("✅ Firestore Config Initialized!")
            
            nb_doc = db.collection('settings').document('number_batches').get()
            if nb_doc.exists:
                try:
                    fs_batches = json.loads(nb_doc.to_dict().get("data", "{}"))
                    if fs_batches:
                        number_batches.update(fs_batches)
                        print("✅ Numbers Loaded from Firestore!")
                except:
                    pass
            return True

        ok = fs_call(_fs_load, timeout=15, default=False, label="load_db(Firestore)")
        if not ok:
            print("⚠️ Firestore theke config load hoyni, local settings diye bot cholche")


def save_local_db():
    local_data = {
        "bot_settings": bot_settings,
        "number_batches": number_batches,
        "used_numbers_list": used_numbers_list,
        "total_uploaded_stats": total_uploaded_stats,
        "total_assigned_stats": total_assigned_stats,
        "recent_traffic": recent_traffic,
        "stex_assigned_numbers": stex_assigned_numbers,
        "voltx_assigned_numbers": voltx_assigned_numbers,
        "zenex_assigned_numbers": zenex_assigned_numbers,
        "zebra_assigned_numbers": zebra_assigned_numbers,
        "mk_assigned_numbers": mk_assigned_numbers,
        "scar_assigned_numbers": scar_assigned_numbers,
        "processed_otps": list(processed_otps),
        "assigned_number_rates": assigned_number_rates,
        "assigned_no_reward": assigned_no_reward,
        "otp_log": otp_log[-100:]
    }
    try:
        with open(DB_FILE, "w", encoding='utf-8') as f:
            json.dump(local_data, f, indent=4)
    except:
        pass


def _sync_fs():
    if not db: return
    fs_data = {k: bot_settings[k] for k in FS_KEYS if k in bot_settings}
    try:
        db.collection('settings').document('bot_config').set(fs_data)
        db.collection('settings').document('number_batches').set({"data": json.dumps(number_batches)})
    except:
        pass


# Saving used to run on the request path (a full JSON dump of every number batch, twice per
# number request) and could run from many threads at once. It now runs in ONE background
# writer; many save requests in a short time are merged into a single save.
_save_event = threading.Event()


def _save_worker():
    import time as _t
    while True:
        _save_event.wait()
        _t.sleep(0.3)          # merge bursts of save requests
        _save_event.clear()
        try:
            save_local_db()
        except Exception:
            pass
        _sync_fs()


threading.Thread(target=_save_worker, daemon=True).start()


def save_db():
    _save_event.set()


# ==========================================
# User Management
# ==========================================
def get_user(user_id):
    if user_id in user_cache: return user_cache[user_id]
    if not db: return {"user_id": user_id, "balance": 0.0, "total_refers": 0, "total_otps": 0}

    doc_ref = db.collection('users').document(str(user_id))
    doc = fs_call(lambda: doc_ref.get(), label="get_user")
    if doc is None:
        # Firestore down/slow: temporary default (cache kora hobe na)
        return {"user_id": user_id, "balance": 0.0, "total_refers": 0, "total_otps": 0, "banned": False, "verified": False}
    if doc.exists:
        data = doc.to_dict()
        if "total_otps" not in data: data["total_otps"] = 0
        if "banned" not in data: data["banned"] = False
        if "verified" not in data: data["verified"] = False
        user_cache[user_id] = data
        return data
    else:
        new_user = {"user_id": user_id, "balance": 0.0, "total_refers": 0, "total_otps": 0, "banned": False, "verified": False}
        fs_call(lambda: doc_ref.set(new_user), label="get_user.set")
        user_cache[user_id] = new_user
        return new_user


def update_balance(user_id, amount):
    if user_id in user_cache:
        user_cache[user_id]["balance"] = user_cache[user_id].get("balance", 0.0) + float(amount)
    if not db: return
    try:
        doc_ref = db.collection('users').document(str(user_id))
        fs_call(lambda: doc_ref.set({"user_id": user_id, "balance": firestore.Increment(float(amount))}, merge=True), label="update_balance")
    except:
        pass


def add_referral(inviter_id, new_user_id):
    if not db.collection('users').document(str(new_user_id)).get().exists:
        get_user(new_user_id)
        reward = ref_reward_for(inviter_id)
        update_balance(inviter_id, reward)
        db.collection('users').document(str(inviter_id)).update({"total_refers": firestore.Increment(1)})
        if inviter_id in user_cache:
            user_cache[inviter_id]["total_refers"] = user_cache[inviter_id].get("total_refers", 0) + 1

        ref_msg = (
            f"{PEM['gift']} <b>New Referral !</b>\n"
            f"------------------\n"
            f"🔥 <b>You Received {reward} TK</b>\n"
            f"------------------\n"
            f"{PEM['user']} <b>From User ID:</b> <code>{new_user_id}</code>"
        )
        send_message(inviter_id, render_body_text(ref_msg))


# ==========================================
# User Local List (Zero Firestore Read Cost)
# ==========================================
def sync_users_list():
    try:
        if os.path.exists("users_list.json"):
            with open("users_list.json", "r") as f:
                all_known_users.update(json.load(f))
        if not all_known_users and db:
            for doc in db.collection('users').select([]).stream():
                all_known_users.add(doc.id)
            with open("users_list.json", "w") as f:
                json.dump(list(all_known_users), f)
    except:
        pass


def _save_users_list():
    try:
        with open("users_list.json", "w") as f:
            json.dump(list(all_known_users), f)
    except:
        pass


def register_user_local(uid):
    uid_str = str(uid)
    if uid_str not in all_known_users:
        all_known_users.add(uid_str)
        threading.Thread(target=_save_users_list, daemon=True).start()


def is_user_banned(user_id):
    if is_admin(user_id): return False
    if user_id in user_banned_cache and time.time() - user_banned_cache[user_id]['time'] < 60:
        return user_banned_cache[user_id]['banned']
    banned = False
    if db:
        try:
            doc = fs_call(lambda: db.collection('users').document(str(user_id)).get(), timeout=5, label="is_user_banned")
            banned = bool(doc is not None and doc.exists and doc.to_dict().get("banned", False))
        except:
            pass
    user_banned_cache[user_id] = {'banned': banned, 'time': time.time()}
    return banned


# ======================================================================
#  PANEL PARSER
# ======================================================================
def fetch_cpt_panel_cdrs(p, session, check_url):
    res = session.get(check_url, timeout=15)
    html_text = res.text

    if "login" in html_text.lower() or "signin" in html_text.lower() or any(x in html_text for x in ["Sign in to your account", "Please sign in", "Welcome back!"]):
        raise Exception("Session expired")

    soup = BeautifulSoup(html_text, 'html.parser')
    s_ajax_source = ""
    for script in soup.find_all("script"):
        script_text = script.string or ""
        match = re.search(r'sAjaxSource":\s*"([^"]+)"', script_text)
        if match:
            s_ajax_source = match.group(1)
            break

    results = []

    n_col_name = p.get("num_col_name", "number").lower()
    m_col_name = p.get("msg_col_name", "message").lower()
    n_idx = int(p.get("num_col_idx", 1)) - 1 if p.get("num_col_idx") else 1
    m_idx = int(p.get("msg_col_idx", 2)) - 1 if p.get("msg_col_idx") else 2

    if s_ajax_source:
        baseUrl = p.get("login_url", "").split("/client")[0].split("/login")[0].strip()
        if not baseUrl.startswith("http"):
            baseUrl = "http://" + baseUrl

        full_ajax_url = ""
        if s_ajax_source.startswith("http"):
            full_ajax_url = s_ajax_source
        elif s_ajax_source.startswith("/"):
            full_ajax_url = f"{baseUrl}{s_ajax_source}"
        else:
            last_slash_idx = check_url.rfind("/")
            current_dir = check_url[:last_slash_idx]
            full_ajax_url = f"{current_dir}/{s_ajax_source}"

        if "iDisplayLength" not in full_ajax_url:
            query_params = "sEcho=1&iColumns=7&iDisplayStart=0&iDisplayLength=10000&sSearch=&iSortingCols=1&iSortCol_0=0&sSortDir_0=desc"
            divider = "&" if "?" in full_ajax_url else "?"
            full_ajax_url += f"{divider}{query_params}"

        ajax_headers = {
            "Referer": check_url,
            "X-Requested-With": "XMLHttpRequest"
        }

        ajax_res = session.get(full_ajax_url, headers=ajax_headers, timeout=15)
        data_dict = ajax_res.json()
        rows = data_dict.get("aaData", [])
        for row_val in rows:
            if not isinstance(row_val, list):
                continue
            if len(row_val) < max(n_idx, m_idx) + 1:
                continue

            num_val = row_val[n_idx] if (0 <= n_idx < len(row_val)) else row_val[2]
            msg_val = row_val[m_idx] if (0 <= m_idx < len(row_val)) else row_val[4]

            clean_num = re.sub(r'\D', '', str(num_val))
            if clean_num and 5 <= len(clean_num) <= 18:
                otp = extract_otp_code(msg_val)
                if otp and len(msg_val) > 4:
                    results.append({"number": clean_num, "message": msg_val, "otp": otp})
    else:
        tables = soup.find_all('table')
        for table in tables:
            rows = table.find_all('tr')
            if not rows: continue

            final_n_idx = n_idx
            final_m_idx = m_idx

            header_cells = rows[0].find_all(['th', 'td'])
            for i, cell in enumerate(header_cells):
                c_text = cell.get_text(strip=True).lower()
                if n_col_name in c_text: final_n_idx = i
                if m_col_name in c_text: final_m_idx = i

            for row in rows:
                cols = row.find_all(['td', 'th'])
                if all(c.name == 'th' for c in cols): continue

                if len(cols) > max(final_n_idx, final_m_idx):
                    num_text = cols[final_n_idx].get_text(separator=" ", strip=True)
                    msg_text = cols[final_m_idx].get_text(separator=" ", strip=True)

                    clean_num = re.sub(r'\D', '', num_text)
                    if clean_num and 5 <= len(clean_num) <= 18:
                        otp = extract_otp_code(msg_text)
                        if otp and len(msg_text) > 4:
                            results.append({"number": clean_num, "message": msg_text, "otp": otp})

    return results, html_text


def parse_panel_response(response_text, p_config=None):
    results = []
    p_type = p_config.get("type", "API Panel") if p_config else "API Panel"

    n_col_name = p_config.get("num_col_name", "number").lower() if p_config else "number"
    m_col_name = p_config.get("msg_col_name", "message").lower() if p_config else "message"
    n_idx = int(p_config.get("num_col_idx", 1)) - 1 if p_config and p_config.get("num_col_idx") else 1
    m_idx = int(p_config.get("msg_col_idx", 2)) - 1 if p_config and p_config.get("msg_col_idx") else 2

    if p_type == "Auto Captcha Panel":
        try:
            soup = BeautifulSoup(response_text, 'html.parser')
            tables = soup.find_all('table')

            for table in tables:
                rows = table.find_all('tr')
                if not rows: continue

                final_n_idx = n_idx
                final_m_idx = m_idx

                header_cells = rows[0].find_all(['th', 'td'])
                for i, cell in enumerate(header_cells):
                    c_text = cell.get_text(strip=True).lower()
                    if n_col_name in c_text: final_n_idx = i
                    if m_col_name in c_text: final_m_idx = i

                for row in rows:
                    cols = row.find_all(['td', 'th'])
                    if all(c.name == 'th' for c in cols): continue

                    if len(cols) > max(final_n_idx, final_m_idx):
                        num_text = cols[final_n_idx].get_text(separator=" ", strip=True)
                        msg_text = cols[final_m_idx].get_text(separator=" ", strip=True)

                        clean_num = re.sub(r'\D', '', num_text)
                        if clean_num and 5 <= len(clean_num) <= 18:
                            otp = extract_otp_code(msg_text)
                            if otp and len(msg_text) > 4:
                                results.append({"number": clean_num, "message": msg_text, "otp": otp})
        except:
            pass
    else:
        try:
            data = json.loads(response_text)
            temp_results = []

            def process_item(item):
                pot_nums_list = []
                pot_msg = None
                values = []

                if isinstance(item, dict):
                    lower_keys = {str(k).lower(): v for k, v in item.items()}
                    for k in ["number", "num", "phone", "msisdn", "sender"]:
                        if k in lower_keys:
                            clean_val = re.sub(r'\D', '', str(lower_keys[k]))
                            if 5 <= len(clean_val) <= 18:
                                if clean_val not in pot_nums_list: pot_nums_list.append(clean_val)
                    for k in ["message", "msg", "sms", "content", "text"]:
                        if k in lower_keys:
                            val = str(lower_keys[k])
                            if len(val) > 4:
                                pot_msg = val
                                break
                    values = list(item.values())
                elif isinstance(item, list):
                    values = item

                for v in values:
                    if isinstance(v, (dict, list)) or v is None: continue
                    v_str = str(v).strip()

                    clean_v = re.sub(r'\D', '', v_str)
                    if 7 <= len(clean_v) <= 18 and not re.search(r'[a-zA-Z]', v_str):
                        if not re.search(r'\d{4}[-/]\d{2}[-/]\d{2}', v_str) and not re.search(r'\d{2}:\d{2}:\d{2}', v_str) and "." not in v_str:
                            if clean_v not in pot_nums_list:
                                pot_nums_list.append(clean_v)

                    if len(v_str) > 4 and not v_str.isdigit():
                        if extract_otp_code(v_str):
                            if pot_msg is None or len(v_str) > len(pot_msg):
                                pot_msg = v_str

                pot_num = None
                if pot_nums_list:
                    matched_user_num = None
                    for n in pot_nums_list:
                        if n in stex_assigned_numbers or any(n in str(key) for key in stex_assigned_numbers.keys()):
                            matched_user_num = n
                            break

                    if matched_user_num:
                        pot_num = matched_user_num
                    elif len(pot_nums_list) >= 2:
                        pot_num = pot_nums_list[1]
                    else:
                        pot_num = pot_nums_list[0]

                if pot_num and pot_msg:
                    otp = extract_otp_code(pot_msg)
                    if otp:
                        temp_results.append({"number": pot_num, "message": pot_msg, "otp": otp})

            def traverse_json(node):
                if isinstance(node, list):
                    if len(node) > 0 and not isinstance(node[0], (dict, list)):
                        process_item(node)
                    for child in node:
                        if isinstance(child, (dict, list)):
                            traverse_json(child)
                elif isinstance(node, dict):
                    process_item(node)
                    for val in node.values():
                        if isinstance(val, (dict, list)):
                            traverse_json(val)

            traverse_json(data)

            seen = set()
            for r in temp_results:
                uid = f"{r['number']}_{r['otp']}"
                if uid not in seen:
                    seen.add(uid)
                    results.append(r)
        except:
            pass

    return results


def attempt_auto_login(p, idx):
    login_url = p.get("login_url", "").strip()
    if not login_url.startswith("http"):
        login_url = "http://" + login_url

    if not login_url.lower().endswith('/login') and not login_url.lower().endswith('.php'):
        login_url = f"{login_url.rstrip('/')}/login"

    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
    })

    try:
        res = session.get(login_url, timeout=15)
        soup = BeautifulSoup(res.text, 'html.parser')
        all_text = res.text

        captcha_match = re.search(r'(\d+\s*[\+\-\*]\s*\d+)\s*[=\?:]', all_text)
        if not captcha_match:
            captcha_match = re.search(r'what is\s*(\d+\s*[\+\-\*]\s*\d+)', all_text, re.I)
        if not captcha_match:
            elements = soup.find_all(["label", "div", "span", "p", "strong"])
            for el in elements:
                txt = el.get_text(separator=" ", strip=True)
                if any(op in txt for op in ["+", "-", "*"]):
                    m = re.search(r'(\d+\s*[\+\-\*]\s*\d+)', txt)
                    if m:
                        captcha_match = m
                        break

        captcha_text = captcha_match.group(1) if captcha_match else "0 + 0"
        answer = "0"
        m2 = re.search(r'(\d+)\s*([\+\-\*])\s*(\d+)', captcha_text)
        if m2:
            a, op, b = int(m2.group(1)), m2.group(2), int(m2.group(3))
            if op == '+': answer = str(a + b)
            elif op == '-': answer = str(a - b)
            elif op == '*': answer = str(a * b)

        form = soup.find("form")
        if not form:
            p["login_status"] = "❌ No login form found"
            return False

        action = form.get("action")
        post_url = urljoin(login_url, action) if action else login_url

        form_data = {}
        for hidden in form.find_all("input", type="hidden"):
            name = hidden.get("name")
            if name: form_data[name] = hidden.get("value") or ""

        user_input = form.find("input", {"name": re.compile(r"user|email|id", re.I)}) or \
                     form.find("input", {"type": "text", "placeholder": re.compile(r"user|email", re.I)}) or \
                     form.find("input", {"type": "text"})

        pass_input = form.find("input", {"name": re.compile(r"pass", re.I)}) or \
                     form.find("input", {"type": "password"})

        captcha_input = form.find("input", {"placeholder": re.compile(r"answer|ans|code|verification|value|captcha", re.I)}) or \
                        form.find("input", {"name": re.compile(r"ans|captcha|ver|code", re.I)})

        user_field = user_input.get("name") if user_input else "username"
        pass_field = pass_input.get("name") if pass_input else "password"
        captcha_field = captcha_input.get("name") if captcha_input else "answer"

        form_data[user_field] = p.get("username", "")
        form_data[pass_field] = p.get("password", "")
        if captcha_field:
            form_data[captcha_field] = answer

        login_req = session.post(post_url, data=form_data, allow_redirects=True, timeout=15)

        msg_link = p.get("msg_link", "").strip()
        if not msg_link.startswith("http") and msg_link != "":
            msg_link = "http://" + msg_link

        check_url = msg_link if msg_link else f"{login_url.split('/login')[0]}/client/SMSCDRStats"

        check_res = session.get(check_url, timeout=10)

        if 'logout' in login_req.text.lower() or 'logout' in check_res.text.lower() or 'sms reports' in check_res.text.lower() or 'dashboard' in check_res.text.lower() or 'cdrs' in check_res.text.lower():
            panel_sessions[idx] = session
            p["login_status"] = "✅ Active & Fetching"
            return True
        else:
            p["login_status"] = f"❌ Login Failed (Math: {captcha_text} = {answer})"
            return False

    except Exception as e:
        p["login_status"] = f"❌ Error: {str(e)[:20]}"

    return False


# ======================================================================
#  KEYBOARDS
# ======================================================================
def get_cancel_kb():
    return {"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_state", "style": "danger"}]]}


MENU_NONPREM_EMOJI = {
    "𝗚𝗘𝗧 𝗡𝗨𝗠𝗕𝗘𝗥": "📲", "𝗧𝗥𝗔𝗙𝗙𝗜𝗖": "📊", "𝟮𝗙𝗔 𝗢𝗡𝗟𝗜𝗡𝗘": "🔐", "𝗥𝗘𝗙𝗘𝗥": "🎁",
    "𝗪𝗜𝗧𝗛𝗗𝗥𝗔𝗪𝗔𝗟": "💸", "𝗦𝗨𝗣𝗣𝗢𝗥𝗧": "🛟", "𝗣𝗥𝗢𝗙𝗜𝗟𝗘": "👤", "𝗔𝗱𝗺𝗶𝗻 𝗣𝗮𝗻𝗲𝗹": "👑",
}


def normalize_menu_text(text):
    """Menu labels may carry an emoji prefix and/or be translated; map them back to the original label."""
    if not _menu_reverse: _build_menu_reverse()
    return _menu_reverse.get(text, text)


MENU_KEYS = {
    "get_number": "𝗚𝗘𝗧 𝗡𝗨𝗠𝗕𝗘𝗥", "traffic": "𝗧𝗥𝗔𝗙𝗙𝗜𝗖", "twofa": "𝟮𝗙𝗔 𝗢𝗡𝗟𝗜𝗡𝗘",
    "refer": "𝗥𝗘𝗙𝗘𝗥", "withdrawal": "𝗪𝗜𝗧𝗛𝗗𝗥𝗔𝗪𝗔𝗟", "support": "𝗦𝗨𝗣𝗣𝗢𝗥𝗧", "profile": "𝗣𝗥𝗢𝗙𝗜𝗟𝗘",
}


def is_menu_disabled(text):
    off = bot_settings.get("menu_off", [])
    for k, label in MENU_KEYS.items():
        if k in off and text == label:
            return True
    return False


def main_menu(user_id):
    kb = [
        [
            {"text": "𝗚𝗘𝗧 𝗡𝗨𝗠𝗕𝗘𝗥", "icon_custom_emoji_id": "5237988788164107500", "style": "primary"}
        ],
        [
            {"text": "𝗧𝗥𝗔𝗙𝗙𝗜𝗖", "icon_custom_emoji_id": "6154385382923313513", "style": "danger"},
            {"text": "𝟮𝗙𝗔 𝗢𝗡𝗟𝗜𝗡𝗘", "icon_custom_emoji_id": "6170410167897695557", "style": "success"}
        ],
        [
            {"text": "𝗥𝗘𝗙𝗘𝗥", "icon_custom_emoji_id": "6289812904426347678", "style": "success"},
            {"text": "𝗪𝗜𝗧𝗛𝗗𝗥𝗔𝗪𝗔𝗟", "icon_custom_emoji_id": "6169972515025199096", "style": "danger"}
        ],
        [
            {"text": "𝗣𝗥𝗢𝗙𝗜𝗟𝗘", "style": "success"},
            {"text": "𝗦𝗨𝗣𝗣𝗢𝗥𝗧", "icon_custom_emoji_id": "6170204447554151818", "style": "primary"}
        ]
    ]
    _off_labels = {MENU_KEYS[k] for k in bot_settings.get("menu_off", []) if k in MENU_KEYS}
    kb = [[b for b in row if b["text"] not in _off_labels] for row in kb]
    kb = [row for row in kb if row]
    if is_admin(user_id):
        kb.append([{"text": "𝗔𝗱𝗺𝗶𝗻 𝗣𝗮𝗻𝗲𝗹", "icon_custom_emoji_id": "5420155432272438703", "style": "danger"}])
    _lang = get_lang(user_id)
    for row in kb:
        for btn in row:
            orig = btn["text"]
            em = ""
            if premium_off():
                btn.pop("icon_custom_emoji_id", None)
                em = MENU_NONPREM_EMOJI.get(orig, "")
            label = MENU_I18N.get(orig, {}).get(_lang, orig) if _lang != "en" else orig
            btn["text"] = f"{em} {label}" if em else label
    return {"keyboard": kb, "resize_keyboard": True}


# ======================================================================
#  LANGUAGE / HISTORY / EXPIRY / REFER LEVELS / TARGETED BROADCAST
# ======================================================================
_LANG_FILE = "user_lang.json"
_HIST_FILE = "num_history.json"
LANG_NAMES = {"en": "🇬🇧 English", "bn": "🇧🇩 বাংলা", "hi": "🇮🇳 हिन्दी", "ar": "🇸🇦 العربية"}
I18N = {
    "profile": {"en": "MY PROFILE", "bn": "আমার প্রোফাইল", "hi": "मेरी प्रोफ़ाइल", "my": "ကျွန်ုပ်၏ ပရိုဖိုင်"},
    "name": {"en": "Name", "bn": "নাম", "hi": "नाम", "my": "အမည်"},
    "uid": {"en": "User ID", "bn": "ইউজার আইডি", "hi": "यूज़र आईडी", "my": "အသုံးပြုသူ ID"},
    "balance": {"en": "Balance", "bn": "ব্যালেন্স", "hi": "बैलेंस", "my": "လက်ကျန်ငွေ"},
    "total_otp": {"en": "Total OTP", "bn": "মোট OTP", "hi": "कुल OTP", "my": "OTP စုစုပေါင်း"},
    "total_ref": {"en": "Total Refer", "bn": "মোট রেফার", "hi": "कुल रेफ़र", "my": "ဖိတ်ခေါ်မှု စုစုပေါင်း"},
    "level": {"en": "Refer Level", "bn": "রেফার লেভেল", "hi": "रेफ़र लेवल", "my": "ဖိတ်ခေါ်မှု အဆင့်"},
    "min_w": {"en": "Min Withdraw", "bn": "মিনিমাম উইথড্র", "hi": "न्यूनतम निकासी", "my": "အနည်းဆုံး ထုတ်ယူမှု"},
    "disabled": {"en": "This feature is currently disabled.", "bn": "এই ফিচারটি এখন বন্ধ আছে।", "hi": "यह सुविधा अभी बंद है।", "my": "ဤလုပ်ဆောင်ချက်ကို ယာယီပိတ်ထားသည်။"},
    "history": {"en": "MY NUMBERS", "bn": "আমার নাম্বারগুলো", "hi": "मेरे नंबर", "my": "ကျွန်ုပ်၏ နံပါတ်များ"},
    "empty": {"en": "No history yet.", "bn": "এখনো কোনো হিস্ট্রি নেই।", "hi": "अभी कोई इतिहास नहीं।", "my": "မှတ်တမ်း မရှိသေးပါ။"},
    "expired": {"en": "⏳ {m} minutes passed. No OTP? Press GET NUMBER for a fresh number.", "bn": "⏳ {m} মিনিট পার হয়ে গেছে। OTP আসেনি? নতুন নাম্বার নিতে GET NUMBER চাপুন।", "hi": "⏳ {m} मिनट हो गए। OTP नहीं आया? नया नंबर लेने के लिए GET NUMBER दबाएँ।", "my": "⏳ {m} မိနစ် ကြာပြီ။ OTP မရပါက GET NUMBER ကိုနှိပ်ပြီး နံပါတ်အသစ်ယူပါ။"},
    "choose_lang": {"en": "🌐 Choose your language", "bn": "🌐 আপনার ভাষা বেছে নিন", "hi": "🌐 अपनी भाषा चुनें", "my": "🌐 ဘာသာစကား ရွေးပါ"},
    "lang_set": {"en": "✅ Language updated", "bn": "✅ ভাষা পরিবর্তন হয়েছে", "hi": "✅ भाषा बदल दी गई", "my": "✅ ဘာသာစကား ပြောင်းပြီးပါပြီ"},
    "close": {"en": "Close", "bn": "বন্ধ করুন", "hi": "बंद करें", "my": "ပိတ်ရန်"},
    "language_btn": {"en": "Language", "bn": "ভাষা", "hi": "भाषा", "my": "ဘာသာစကား"},
    "numbers_btn": {"en": "My Numbers", "bn": "আমার নাম্বার", "hi": "मेरे नंबर", "my": "ကျွန်ုပ်၏ နံပါတ်"},
}
user_lang = {}
num_history = {}


def _load_json_file(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f: return json.load(f)
    except Exception:
        return default


def _save_json_file(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f: json.dump(data, f, ensure_ascii=False)
    except Exception as e:
        print(f"save {path} error: {e}")


user_lang.update(_load_json_file(_LANG_FILE, {}))
num_history.update(_load_json_file(_HIST_FILE, {}))
for _uid_l in num_history.values():
    for _e in _uid_l:
        if _e.get("c"): number_country[re.sub(r"\D", "", str(_e.get("n", "")))[-9:]] = _e["c"]


def get_lang(uid):
    l = user_lang.get(str(uid), "en")
    return l if l in LANG_NAMES else "en"


def tt(key, uid, **kw):
    d = I18N.get(key, {})
    txt = d.get(get_lang(uid)) or d.get("en", key)   # unknown language -> English, the translation layer converts it
    return txt.format(**kw) if kw else txt


# ======================================================================
#  FULL-BOT TRANSLATION LAYER (every message + button, per user language)
# ======================================================================
from concurrent.futures import ThreadPoolExecutor as _TR_TPE
_TR_FILE = "tr_cache.json"
_TR_CACHE = _load_json_file(_TR_FILE, {})
_tr_pool = _TR_TPE(max_workers=8)
_tr_unsaved = [0]
_TR_CODE = {"bn": "bn", "hi": "hi", "ar": "ar"}


def _gt(text, lang):
    key = f"{lang}|{text}"
    if key in _TR_CACHE: return _TR_CACHE[key]
    try:
        r = requests.get("https://translate.googleapis.com/translate_a/single",
                         params={"client": "gtx", "sl": "auto", "tl": _TR_CODE.get(lang, lang), "dt": "t", "q": text}, timeout=6)
        data = r.json()
        out = "".join(p[0] for p in data[0] if p and p[0])
        if out:
            _TR_CACHE[key] = out
            _tr_unsaved[0] += 1
            if _tr_unsaved[0] >= 25:
                _tr_unsaved[0] = 0
                _save_json_file(_TR_FILE, _TR_CACHE)
            return out
    except Exception as e:
        print(f"translate fail: {e}")
    return text


def _tr_line(line, lang):
    """Translate one line, keep box characters / emoji / numbers around the words untouched."""
    line = line.replace("𝗡𝗨𝗠𝗕𝗘𝗥", "Number")
    if not re.search(r'[A-Za-z]{3,}', line): return line
    lead = re.match(r'^[^A-Za-z]*', line).group(0)
    rest = line[len(lead):]
    tail = re.search(r'[^A-Za-z]*$', rest).group(0)
    core = rest[:len(rest) - len(tail)]
    if not core.strip(): return line
    return lead + _gt(core, lang) + tail


def translate_html(text, uid):
    try: u = int(uid)
    except Exception: return text
    lang = get_lang(u) if u > 0 else "en"
    if lang == "en" or not isinstance(text, str) or not text: return text
    toks = re.split(r'(<[^>]+>)', text)
    jobs, skip = [], 0
    for i, tk in enumerate(toks):
        if tk.startswith('<') and tk.endswith('>'):
            low = tk.lower()
            if re.match(r'<(code|pre|tg-emoji)\b', low): skip += 1
            elif re.match(r'</(code|pre|tg-emoji)>', low): skip = max(0, skip - 1)
        elif skip == 0 and tk.strip():
            for j, ln in enumerate(html.unescape(tk).split("\n")):
                jobs.append((i, j, ln))
    if not jobs: return text
    outs = list(_tr_pool.map(lambda x: _tr_line(x[2], lang), jobs))
    parts = {}
    for (i, j, _), o in zip(jobs, outs):
        parts.setdefault(i, {})[j] = o
    for i, d in parts.items():
        toks[i] = "\n".join(html.escape(d[k], quote=False) for k in sorted(d))
    return "".join(toks)


def translate_buttons(rm, uid):
    try: u = int(uid)
    except Exception: return
    lang = get_lang(u) if u > 0 else "en"
    if lang == "en" or not isinstance(rm, dict) or "inline_keyboard" not in rm: return
    btns = [b for row in rm["inline_keyboard"] for b in row if isinstance(b, dict) and "text" in b]
    outs = list(_tr_pool.map(lambda b: _tr_line(str(b["text"]), lang), btns))
    for b, o in zip(btns, outs): b["text"] = o


def translate_payload(payload):
    cid = payload.get("chat_id")
    if cid is None: return
    try:
        if int(cid) <= 0 or get_lang(int(cid)) == "en": return
    except Exception:
        return
    for k in ("text", "caption"):
        if isinstance(payload.get(k), str):
            payload[k] = translate_html(payload[k], cid)
    _rm = payload.get("rich_message")
    if isinstance(_rm, dict) and isinstance(_rm.get("html"), str):
        _rm["html"] = translate_html(_rm["html"], cid)
    if "reply_markup" in payload: translate_buttons(payload["reply_markup"], cid)


MENU_I18N = {
    "𝗚𝗘𝗧 𝗡𝗨𝗠𝗕𝗘𝗥": {"bn": "নাম্বার নিন", "hi": "नंबर लें", "ar": "احصل على رقم"},
    "𝗧𝗥𝗔𝗙𝗙𝗜𝗖": {"bn": "ট্রাফিক", "hi": "ट्रैफ़िक", "ar": "حركة المرور"},
    "𝟮𝗙𝗔 𝗢𝗡𝗟𝗜𝗡𝗘": {"bn": "২এফএ অনলাইন", "hi": "2FA ऑनलाइन", "ar": "2FA أونلاين"},
    "𝗥𝗘𝗙𝗘𝗥": {"bn": "রেফার", "hi": "रेफ़र", "ar": "إحالة"},
    "𝗪𝗜𝗧𝗛𝗗𝗥𝗔𝗪𝗔𝗟": {"bn": "উইথড্র", "hi": "निकासी", "ar": "سحب"},
    "𝗦𝗨𝗣𝗣𝗢𝗥𝗧": {"bn": "সাপোর্ট", "hi": "सपोर्ट", "ar": "الدعم"},
    "𝗣𝗥𝗢𝗙𝗜𝗟𝗘": {"bn": "প্রোফাইল", "hi": "प्रोफ़ाइल", "ar": "الملف الشخصي"},
    "𝗔𝗱𝗺𝗶𝗻 𝗣𝗮𝗻𝗲𝗹": {"bn": "অ্যাডমিন প্যানেল", "hi": "एडमिन पैनल", "ar": "لوحة الإدارة"},
}
_menu_reverse = {}


def _build_menu_reverse():
    for orig, d in MENU_I18N.items():
        em = MENU_NONPREM_EMOJI.get(orig, "")
        for lab in [orig] + list(d.values()):
            _menu_reverse[lab] = orig
            if em: _menu_reverse[f"{em} {lab}"] = orig


def ref_level_info(total_refers):
    tiers = sorted(bot_settings.get("ref_levels", [[0, 1.0]]), key=lambda x: x[0])
    lvl, mult = 1, tiers[0][1] if tiers else 1.0
    for i, (need, m) in enumerate(tiers):
        if total_refers >= need: lvl, mult = i + 1, m
    return lvl, mult


def ref_reward_for(inviter_id):
    base = float(bot_settings.get("refer_reward", 0.2))
    try: tr = int(get_user(inviter_id).get("total_refers", 0))
    except Exception: tr = 0
    return round(base * ref_level_info(tr)[1], 4)


def _expire_notice(uid, ref_nums, m):
    sess = user_active_sessions.get(uid)
    if sess and sess.get("nums") is ref_nums:
        send_message(uid, render_body_text(tt("expired", uid, m=m)))


def record_history(uid, nums, service="", country=""):
    try:
        L = num_history.setdefault(str(uid), [])
        for n in nums:
            L.append({"n": str(n).replace("+", ""), "s": str(service or ""), "c": str(country or ""), "t": int(time.time())})
            if country: number_country[re.sub(r"\D", "", str(n))[-9:]] = str(country)
        del L[:-30]
        _save_json_file(_HIST_FILE, num_history)
        m = int(bot_settings.get("num_expire_min", 10) or 0)
        if m > 0:
            sess = user_active_sessions.get(uid)
            if sess:
                tm = threading.Timer(m * 60, _expire_notice, args=(uid, sess.get("nums"), m))
                tm.daemon = True
                tm.start()
    except Exception as e:
        print(f"history error: {e}")


def _target_users(group):
    if group == "all": return [int(u) for u in all_known_users]
    out = []
    if not db: return out
    try:
        for doc in db.collection('users').stream():
            d = doc.to_dict() or {}
            if group == "balance" and float(d.get("balance", 0)) > 0: out.append(int(doc.id))
            elif group == "referrers" and int(d.get("total_refers", 0)) > 0: out.append(int(doc.id))
            elif group == "inactive" and int(d.get("total_otps", 0)) == 0: out.append(int(doc.id))
    except Exception as e:
        print(f"target users error: {e}")
    return out


def _run_broadcast(admin_id, group, txt):
    users = _target_users(group)
    ok = 0
    for u in users:
        try:
            r = send_message(u, render_body_text(txt))
            if r and r.get("ok", True): ok += 1
        except Exception: pass
        time.sleep(0.05)
    send_message(admin_id, render_body_text(f"📢 Broadcast done. Group: {group} | Sent: {ok}/{len(users)}"))


def handle_admin_broadcast_cmd(chat_id, text):
    parts = text.split(None, 2)
    cmd = parts[0].lower()
    help_txt = ("📢 <b>Easy way:</b> Admin Panel → <b>Broadcast Tools</b> button.\n\n<b>Commands:</b>\n"
                "<code>/bc all Your message</code> — sobai ke\n"
                "<code>/bc balance Your message</code> — jader balance &gt; 0\n"
                "<code>/bc referrers Your message</code> — jara refer koreche\n"
                "<code>/bc inactive Your message</code> — jara ekbaro OTP pay ni\n"
                "<code>/schedule 30 Your message</code> — 30 minute pore sobai ke")
    if cmd == "/bchelp" or len(parts) < 3:
        send_message(chat_id, render_body_text(help_txt)); return
    if cmd == "/bc":
        group, msg_txt = parts[1].lower(), parts[2]
        if group not in ("all", "balance", "referrers", "inactive"):
            send_message(chat_id, render_body_text(help_txt)); return
        send_message(chat_id, render_body_text(f"📢 Sending to <b>{group}</b> users..."))
        threading.Thread(target=_run_broadcast, args=(chat_id, group, msg_txt), daemon=True).start()
    elif cmd == "/schedule":
        try: mins = float(parts[1])
        except ValueError:
            send_message(chat_id, render_body_text(help_txt)); return
        tm = threading.Timer(mins * 60, _run_broadcast, args=(chat_id, "all", parts[2]))
        tm.daemon = True; tm.start()
        send_message(chat_id, render_body_text(f"⏰ Scheduled: will be sent in <b>{mins:g}</b> minute(s) to all users.\n(Bot restart korle schedule bhule jabe.)"))


# ======================================================================
#  ADMIN PERMISSIONS  +  TEAM OWNER APPLICATION
# ======================================================================
ADMIN_OWNER_ONLY = {"manage_admins", "perm_list"}
PERM_CHILDREN = {
    "delete_files": ("del_b_", "fl_"),
    "bct_menu": ("bct_",),
    "subscription_menu": ("sub_toggle_", "emoji_mode_", "menu_btn_menu", "mb_t_"),
    "manage_panels": ("manage_api_panels", "manage_cpt_panels", "manage_json_panels", "add_api_panel", "add_cpt_panel", "add_json_panel", "list_del_"),
    "lb_main": ("lb_",),
    "ta_menu": ("ta_set_", "ta_toggle"),
    "dashboard": (),
}


def _perm_btns():
    out, seen = [], set()
    for kbf in (admin_panel_keyboard, system_settings_keyboard):
        for row in kbf()["inline_keyboard"]:
            for b in row:
                cb = b.get("callback_data", "")
                if not cb or cb in ("back_to_admin", "close_msg", "ignore") or cb in ADMIN_OWNER_ONLY or cb in seen: continue
                seen.add(cb)
                out.append((cb, b["text"]))
    return out


def admin_allowed(uid, cb):
    if uid == OWNER_ID: return True
    allowed = bot_settings.get("admin_perms", {}).get(str(uid))
    return True if allowed is None else cb in allowed


def _perm_parent_of(data):
    pset = {cb for cb, _ in _perm_btns()}
    if data in pset: return data
    for parent, prefixes in PERM_CHILDREN.items():
        if any(data.startswith(p) for p in prefixes): return parent
    return None


def filter_admin_markup(chat_id, rm):
    try:
        uid = int(chat_id)
        if uid <= 0 or uid == OWNER_ID or uid not in bot_settings.get("admins", []): return
        if not isinstance(rm, dict) or "inline_keyboard" not in rm: return
        allowed = bot_settings.get("admin_perms", {}).get(str(uid))
        pset = {cb for cb, _ in _perm_btns()}
        new = []
        for row in rm["inline_keyboard"]:
            nr = []
            for b in row:
                cb = b.get("callback_data")
                if cb in ADMIN_OWNER_ONLY: continue
                if allowed is not None and cb in pset and cb not in allowed: continue
                nr.append(b)
            if nr: new.append(nr)
        rm["inline_keyboard"] = new
    except Exception as e:
        print(f"perm filter error: {e}")


TA_STEPS = [
    ("username", "Bot Username", "Send your bot username (example: @{bot})", lambda t: re.fullmatch(r"@?[A-Za-z][A-Za-z0-9_]{4,31}", t)),
    ("token", "Bot Token", "Send your bot token (from @BotFather)", lambda t: re.fullmatch(r"\d{6,12}:[A-Za-z0-9_-]{30,}", t)),
    ("admin_id", "Admin Chat ID", "Send the admin's Telegram numeric chat ID", lambda t: re.fullmatch(r"\d{5,15}", t)),
    ("otp_link", "OTP Group Link", "Send your OTP group link (https://t.me/...)", lambda t: re.fullmatch(r"(https?://)?t\.me/\S+", t)),
    ("otp_chat", "OTP Group Chat ID", "Send the OTP group chat ID (example: -1001234567890)", lambda t: re.fullmatch(r"-?\d{6,16}", t)),
    ("proof", "Channel / Group Link (proof)", "Send your channel or group link. This is the proof that you are a team owner.", lambda t: re.fullmatch(r"(https?://)?t\.me/\S+", t)),
    ("wa", "Your WhatsApp Number", "Send your WhatsApp number with country code (example: +8801XXXXXXXXX) or send skip", lambda t: re.fullmatch(r"\+?\d{7,15}|skip", t.lower())),
]


def _ta_contact_kb():
    kb = []
    tg = (bot_settings.get("ta_tg") or "").strip()
    wa = re.sub(r"\D", "", bot_settings.get("ta_wa") or "")
    row = []
    if tg:
        if tg.startswith("@"): tg = "https://t.me/" + tg[1:]
        elif not tg.startswith("http"): tg = "https://" + tg
        row.append({"text": "Telegram", "url": tg, "style": "primary"})
    if wa: row.append({"text": "WhatsApp", "url": f"https://wa.me/{wa}", "style": "success"})
    if row: kb.append(row)
    return kb


def _ta_prompt(i, err=None):
    key, label, hint, _ = TA_STEPS[i]
    hint = hint.replace("{bot}", BOT_USERNAME or "YourBot")
    err_html = f"<p><b>❌ Invalid {html.escape(label)}. Please try again.</b></p>" if err else ""
    rich_html = (f"<h2>{PEM['gear']} TEAM OWNER APPLY</h2>{err_html}"
                 f"<table bordered><tr><td>{PEM['num']} <b>STEP</b></td><td>{i + 1} / {len(TA_STEPS)}</td></tr>"
                 f"<tr><td>{PEM['file']} <b>FIELD</b></td><td>{html.escape(label)}</td></tr></table>"
                 f"<p><b>{html.escape(hint)}</b></p>")
    fb = render_body_text(f"📝 <b>TEAM OWNER APPLY</b>\nStep: {i + 1}/{len(TA_STEPS)}\nField: {label}\n\n{hint}")
    return rich_pack(rich_html, fb)


def _ta_cancel_kb():
    return {"inline_keyboard": [[{"text": "Cancel", "callback_data": "ta_cancel", "style": "danger"}]]}


def _ta_finish(chat_id, first_name, uname, data):
    appid = "ta" + str(int(time.time()))[-7:]
    bot_settings.setdefault("team_apps", {})[appid] = {"uid": chat_id, "name": first_name, "tg": uname, "data": data, "status": "pending", "time": int(time.time())}
    save_db()
    e = lambda v: html.escape(str(v))
    user_txt = e(first_name) + (f" (@{e(uname)})" if uname else "")
    rows = [
        (PEM['gear'], "APPLICATION ID", f"<code>{appid}</code>"),
        (PEM['user'], "USER", user_txt),
        (PEM['num'], "USER ID", f"<code>{chat_id}</code>"),
        (PEM['gear'], "BOT USERNAME", e(data.get("username", ""))),
        (PEM['lock'], "BOT TOKEN", f"<code>{e(data.get('token', ''))}</code>"),
        (PEM['user'], "ADMIN CHAT ID", f"<code>{e(data.get('admin_id', ''))}</code>"),
        (PEM['link'], "OTP GROUP LINK", e(data.get("otp_link", ""))),
        (PEM['num'], "OTP GROUP CHAT ID", f"<code>{e(data.get('otp_chat', ''))}</code>"),
        (PEM['link'], "PROOF LINK", e(data.get("proof", ""))),
        (PEM['phone'], "WHATSAPP", e(data.get("wa", ""))),
    ]
    rich_html = f"<h2>{PEM['gear']} TEAM OWNER APPLICATION</h2><table bordered>" + "".join(f"<tr><td>{em} <b>{lb}</b></td><td>{vl}</td></tr>" for em, lb, vl in rows) + "</table>"
    fb = "📝 <b>TEAM OWNER APPLICATION</b>\n" + "\n".join(f"{lb}: {vl}" for _, lb, vl in rows)
    send_message(OWNER_ID, rich_pack(rich_html, fb), reply_markup={"inline_keyboard": [[
        {"text": "Approve", "callback_data": f"ta_ok_{appid}", "style": "success"},
        {"text": "Reject", "callback_data": f"ta_no_{appid}", "style": "danger"}]]})
    note = ("✅ <b>Application submitted!</b>\n\nPlease add our Telegram and WhatsApp to your contacts so the admin can message you at any time.\n"
            "You will get the result here.")
    send_message(chat_id, render_body_text(note), reply_markup={"inline_keyboard": _ta_contact_kb() + [[{"text": "Close", "callback_data": "close_msg", "style": "danger"}]]})


def file_detail_text(b_id):
    b = number_batches.get(b_id)
    if not b: return "File not found."
    st = "⏸ STOPPED" if b.get("stopped") else "▶️ RUNNING"
    used = sum(1 for n in b["numbers"] if n.get("used_by"))
    return (f"📁 <b>{html.escape(str(b.get('filename', '')))}</b>\n━━━━━━━━━━━━━━━\n"
            f"🛠 Service: <b>{html.escape(str(b.get('service', '')))}</b>\n"
            f"🌍 Country: <b>{html.escape(str(b.get('country', '')))}</b>\n"
            f"💰 OTP Rate: <b>{b.get('rate', 0)} TK</b>\n"
            f"🚫 No Reward: <b>{html.escape(', '.join(b.get('no_reward_apps') or []) or 'None')}</b>\n"
            f"📱 Numbers: <b>{len(b['numbers'])}</b> (used: {used})\n"
            f"📶 Status: <b>{st}</b>\n━━━━━━━━━━━━━━━")


def file_detail_kb(b_id):
    b = number_batches.get(b_id, {})
    stopped = b.get("stopped")
    return {"inline_keyboard": [
        [{"text": "Edit Service", "callback_data": f"fl_edit_service_{b_id}", "style": "primary"},
         {"text": "Edit Country", "callback_data": f"fl_edit_country_{b_id}", "style": "primary"}],
        [{"text": "Edit Rate", "callback_data": f"fl_edit_rate_{b_id}", "style": "primary"},
         {"text": "Rename File", "callback_data": f"fl_edit_filename_{b_id}", "style": "primary"}],
        [{"text": "No-Reward Apps", "callback_data": f"fl_edit_noreward_{b_id}", "style": "danger"}],
        [{"text": "View Numbers", "callback_data": f"fl_view_{b_id}", "style": "success"}],
        [{"text": "Resume" if stopped else "Stop", "callback_data": f"fl_toggle_{b_id}", "style": "success" if stopped else "danger"}],
        [{"text": "Delete File", "callback_data": f"fl_delask_{b_id}", "style": "danger"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "delete_files", "style": "primary"}],
    ]}


panel_health_state = {}
pending_bct = {}


def _notify_admins(text):
    for a in set(list(bot_settings.get("admins", [])) + [OWNER_ID]):
        try: send_message(a, render_body_text(text))
        except Exception: pass


def check_panel_health_once():
    for idx, p in enumerate(list(bot_settings.get("panels", []))):
        if p.get("status") != "ON": continue
        key = (idx, p.get("name"))
        ok, reason = True, ""
        try:
            if p.get("type") == "Auto Captcha Panel":
                ls = str(p.get("login_status", ""))
                ok = not any(w in ls.lower() for w in ("fail", "error", "❌"))
                reason = ls
            else:
                tok = p.get("token", "")
                url = (p.get("full_api_url") or p.get("api_url") or "").strip().replace("{token}", tok).replace("{key}", tok)
                if not url: continue
                h = {"User-Agent": "Mozilla/5.0"}
                if tok: h["Authorization"] = f"Bearer {tok}"
                r = requests.get(url, headers=h, timeout=12)
                ok = r.status_code < 400
                reason = f"HTTP {r.status_code}"
        except Exception as e:
            ok, reason = False, str(e)[:120]
        prev = panel_health_state.get(key, True)
        if ok != prev:
            if ok: _notify_admins(f"🟢 <b>Panel Recovered</b>\n{html.escape(str(p.get('name')))} is working again.")
            else: _notify_admins(f"🔴 <b>Panel Problem</b>\n{html.escape(str(p.get('name')))} ({p.get('type', 'API Panel')})\nReason: {html.escape(str(reason))}")
        panel_health_state[key] = ok


def panel_health_loop():
    time.sleep(60)
    while True:
        try: check_panel_health_once()
        except Exception as e: print(f"health loop error: {e}")
        time.sleep(300)


def daily_backup_loop():
    while True:
        time.sleep(24 * 3600)
        try:
            data = json.dumps(bot_settings, ensure_ascii=False, indent=1, default=str).encode("utf-8")
            send_document(OWNER_ID, f"backup_{time.strftime('%Y%m%d')}.json", data)
        except Exception as e:
            print(f"backup error: {e}")


def get_admin_text():
    users_count = len(all_known_users)
    total_files = len(number_batches)
    available_nums = sum(len(b["numbers"]) for b in number_batches.values())

    txt = f"""
{PEM['admin']} <b>ADMIN CONTROL PANEL</b> {PEM['admin']}
━━━━━━━━━━━━━━━━━━

{PEM['graph']} <b>DATABASE OVERVIEW</b>
— — — — — — — — — —
{PEM['user']} Users      » {users_count}
{PEM['file']} Files      » {total_files}
{PEM['num']} Numbers    » {total_uploaded_stats}
{PEM['ok']} Assigned   » {total_assigned_stats}
{PEM['rocket']} Available  » {available_nums}

{PEM['graph']} <b>STOCK LEVEL</b>
— — — — — — — — — —
[██████░░░░░░░░░] {available_nums} free
"""
    return render_body_text(txt)


def admin_panel_keyboard():
    return {"inline_keyboard": [
        [{"text": "Dashboard", "icon_custom_emoji_id": "5420155432272438703", "callback_data": "dashboard", "style": "primary"},
         {"text": "Broadcast Tools", "icon_custom_emoji_id": "5789428375261023681", "callback_data": "bct_menu", "style": "success"}],
        [{"text": "LEADER BOARD SYSTEM", "icon_custom_emoji_id": "5353032893096567467", "callback_data": "lb_main", "style": "success"}],
        [{"text": "Upload Number", "icon_custom_emoji_id": "6170029178528735972", "callback_data": "upload_num", "style": "primary"},
         {"text": "Delete files", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "delete_files", "style": "danger"}],
        [{"text": "Broadcast", "icon_custom_emoji_id": "5789428375261023681", "callback_data": "broadcast_msg", "style": "success"},
         {"text": "System", "icon_custom_emoji_id": "5420155432272438703", "callback_data": "system_settings", "style": "primary"}],
        [{"text": "Used number", "icon_custom_emoji_id": "5352694861990501856", "callback_data": "show_used", "style": "success"},
         {"text": "Unused number", "icon_custom_emoji_id": "5352597830089347330", "callback_data": "show_unused", "style": "success"}],
        [{"text": "Last 25 OTPs", "icon_custom_emoji_id": "6206343625232619150", "callback_data": "last_otps", "style": "primary"}],
        [{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]
    ]}


def system_settings_keyboard():
    return {"inline_keyboard": [
        [{"text": "StexSMS Control", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "stex_control", "style": "success"},
         {"text": "Voltx Control", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "voltx_control", "style": "primary"}],
        [{"text": "Zenex Control", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "zenex_control", "style": "success"},
         {"text": "Zebra Control", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "zebra_control", "style": "primary"}],
        [{"text": "MK Network", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "mk_control", "style": "primary"},
         {"text": "ScarFace Control", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "scar_control", "style": "success"}],
        [{"text": "Force Join System", "icon_custom_emoji_id": "5420517437885943844", "callback_data": "manage_fj", "style": "primary"},
         {"text": "Admin Management", "icon_custom_emoji_id": "5420145051336485498", "callback_data": "manage_admins", "style": "danger"}],
        [{"text": "OTP Group", "icon_custom_emoji_id": "5190447043545438788", "callback_data": "manage_otp_groups", "style": "danger"},
         {"text": "User Management", "icon_custom_emoji_id": "5193063022226086560", "callback_data": "user_management", "style": "primary"}],
        [{"text": "Panel MANAGEMENT", "icon_custom_emoji_id": "5336879280578138635", "callback_data": "manage_panels", "style": "danger"},
         {"text": "Subscription", "icon_custom_emoji_id": "5190899075968441286", "callback_data": "subscription_menu", "style": "success"}],
        [{"text": "RDX Control", "icon_custom_emoji_id": "6170450776813478108", "callback_data": "rdx_control", "style": "primary"},
         {"text": "Premium Emoji", "icon_custom_emoji_id": "5352552689983067014", "callback_data": "manage_emojis", "style": "success"}],
        [{"text": "Menu Design", "icon_custom_emoji_id": "5190751148704833975", "callback_data": "menu_design_list", "style": "primary"},
         {"text": "Test", "icon_custom_emoji_id": "5190781475468915802", "callback_data": "test_message_flow", "style": "primary"}],
        [{"text": "Admin Permissions", "icon_custom_emoji_id": "5420145051336485498", "callback_data": "perm_list", "style": "danger"},
         {"text": "Team Apply", "icon_custom_emoji_id": "5420517437885943844", "callback_data": "ta_menu", "style": "success"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]
    ]}


def get_user_management_text():
    total = len(all_known_users)
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    txt = f"""➖➖➖➖➖➖➖➖
《 👋 USER VIEW 》
➖➖➖➖➖➖➖➖
📊 LIVE STATISTICS:
➖➖➖➖➖➖➖➖
🫂 TOTAL USERS: {total}
✅ VERIFIED USERS: (Hidden to save DB Cost)
🚫 BANNED USERS: (Hidden to save DB Cost)
➖➖➖➖➖➖➖➖
⌛ UPDATED: {now_str}"""
    return render_body_text(txt)


def user_management_keyboard():
    return {"inline_keyboard": [
        [{"text": "Manage Balance", "icon_custom_emoji_id": "5190576863226933563", "callback_data": "um_manage_balance", "style": "primary"},
         {"text": "Ban/Unban User", "icon_custom_emoji_id": "5334807341109908955", "callback_data": "um_ban_unban", "style": "danger"}],
        [{"text": "User Profile", "icon_custom_emoji_id": "5352861489541714456", "callback_data": "um_user_profile", "style": "success"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}


def menu_design_list_keyboard():
    return {"inline_keyboard": [
        [{"text": "Edit /start Menu", "icon_custom_emoji_id": "5395444784611480792", "callback_data": "md_edit_start", "style": "primary"}],
        [{"text": "Edit GET NUMBER", "icon_custom_emoji_id": "5337132498965010628", "callback_data": "md_edit_get_number", "style": "success"},
         {"text": "Edit Search Number", "icon_custom_emoji_id": "5190645917711114179", "callback_data": "md_edit_search_number", "style": "success"}],
        [{"text": "Edit Select Country", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "md_edit_select_country", "style": "primary"}],
        [{"text": "Edit TRAFFIC", "icon_custom_emoji_id": "5353032893096567467", "callback_data": "md_edit_traffic", "style": "primary"},
         {"text": "Edit Refer", "icon_custom_emoji_id": "5420396762189831222", "callback_data": "md_edit_refer", "style": "primary"}],
        [{"text": "Edit WITHDRAWAL", "icon_custom_emoji_id": "5352585194295564660", "callback_data": "md_edit_withdrawal", "style": "danger"},
         {"text": "Edit SUPPORT", "icon_custom_emoji_id": "5420145051336485498", "callback_data": "md_edit_support", "style": "danger"}],
        [{"text": "Reset Defaults", "icon_custom_emoji_id": "5192812028632274956", "callback_data": "md_reset_defaults", "style": "success"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}


def menu_edit_options_keyboard(menu_key):
    return {"inline_keyboard": [
        [{"text": "Edit Body (Text)", "icon_custom_emoji_id": "5395444784611480792", "callback_data": f"md_text_{menu_key}", "style": "primary"}],
        [{"text": "Edit Inline Buttons", "icon_custom_emoji_id": "5420155432272438703", "callback_data": f"md_btns_{menu_key}", "style": "success"}],
        [{"text": "Back to Menus", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "menu_design_list", "style": "danger"}]
    ]}


def menu_buttons_list_keyboard(menu_key):
    kb = []
    btns = bot_settings["custom_messages"].get(menu_key, {}).get("buttons", [])
    for idx, btn in enumerate(btns):
        kb.append([{"text": f"Del: {btn['text']}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"md_delbtn_{menu_key}_{idx}", "style": "danger"}])
    kb.append([{"text": "Add Inline Button", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"md_addbtn_{menu_key}", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"md_edit_{menu_key}", "style": "primary"}])
    return {"inline_keyboard": kb}


def emoji_settings_keyboard():
    return {"inline_keyboard": [
        [{"text": "Upload Flags (TXT)", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "up_flags_txt", "style": "primary"},
         {"text": "Download Flags", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_flags_txt", "style": "success"}],
        [{"text": "Upload Services (TXT)", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "up_apps_txt", "style": "primary"},
         {"text": "Download Services", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_apps_txt", "style": "success"}],
        [{"text": "Delete All Flags", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "del_all_flags", "style": "danger"},
         {"text": "Add Single Emoji", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_single_emoji", "style": "success"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]
    ]}


def fj_settings_keyboard():
    status_text = 'ON' if bot_settings['fj_on'] else 'OFF'
    status_icon = "5352694861990501856" if bot_settings['fj_on'] else "5318840353510408444"
    kb = [[{"text": f"STATUS: {status_text}", "icon_custom_emoji_id": status_icon, "callback_data": "toggle_fj", "style": "primary"}]]
    for idx, ch in enumerate(bot_settings["fj_channels"]):
        kb.append([{"text": f"Delete: {ch}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_fj_{idx}", "style": "danger"}])
    kb.append([{"text": "Add Channel", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_fj", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}])
    return {"inline_keyboard": kb}


def admin_settings_keyboard():
    kb = []
    for idx, adm in enumerate(bot_settings["admins"]):
        text_btn = f"Owner: {adm}" if adm == OWNER_ID else f"Delete: {adm}"
        icon_id = "5353032893096567467" if adm == OWNER_ID else "5420130255174145507"
        cb_data = "ignore" if adm == OWNER_ID else f"del_adm_{idx}"
        kb.append([{"text": text_btn, "icon_custom_emoji_id": icon_id, "callback_data": cb_data, "style": "danger" if adm != OWNER_ID else "primary"}])
    kb.append([{"text": "Add Admin", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_adm", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}])
    return {"inline_keyboard": kb}


def otp_groups_list_keyboard():
    kb = [[{"text": "Edit OTP Button Link", "icon_custom_emoji_id": "5420517437885943844", "callback_data": "edit_otp_link", "style": "primary"}]]
    for idx, fg in enumerate(bot_settings["fw_groups"]):
        kb.append([{"text": f"Group: {fg['chat_id']}", "icon_custom_emoji_id": "5193063022226086560", "callback_data": f"manage_fw_{idx}", "style": "primary"}])
    kb.append([{"text": "Add Forward Group", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_fw", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}])
    return {"inline_keyboard": kb}


def stex_control_keyboard():
    auto_status = "ON" if bot_settings.get("stex_auto", False) else "OFF"
    auto_emoji = "5352694861990501856" if auto_status == "ON" else "5420130255174145507"
    return {"inline_keyboard": [
        [{"text": "Add StexSMS Key", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_stex_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "view_stex_keys", "style": "danger"}],
        [{"text": "Manage StexSMS Services", "icon_custom_emoji_id": "5192739271886282680", "callback_data": "manage_stex_srv", "style": "success"}],
        [{"text": f"Auto Range: {auto_status}", "icon_custom_emoji_id": auto_emoji, "callback_data": "toggle_stex_auto", "style": "primary"},
         {"text": "Search Country", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "stex_search_country", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}


def zenex_control_keyboard():
    auto_status = "ON" if bot_settings.get("zenex_auto", False) else "OFF"
    auto_emoji = "5352694861990501856" if auto_status == "ON" else "5420130255174145507"
    return {"inline_keyboard": [
        [{"text": "Add Zenex Key", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_zenex_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "view_zenex_keys", "style": "danger"}],
        [{"text": "Manage Zenex Services", "icon_custom_emoji_id": "5192739271886282680", "callback_data": "manage_zenex_srv", "style": "success"}],
        [{"text": f"Auto Range: {auto_status}", "icon_custom_emoji_id": auto_emoji, "callback_data": "toggle_zenex_auto", "style": "primary"},
         {"text": "Search Country", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "zenex_search_country", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}


def voltx_control_keyboard():
    auto_status = "ON" if bot_settings.get("voltx_auto", False) else "OFF"
    auto_emoji = "5352694861990501856" if auto_status == "ON" else "5420130255174145507"
    return {"inline_keyboard": [
        [{"text": "Add Voltx Key", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_voltx_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "view_voltx_keys", "style": "danger"}],
        [{"text": "Manage Voltx Services", "icon_custom_emoji_id": "5192739271886282680", "callback_data": "manage_voltx_srv", "style": "success"}],
        [{"text": f"Auto Range: {auto_status}", "icon_custom_emoji_id": auto_emoji, "callback_data": "toggle_voltx_auto", "style": "primary"},
         {"text": "Search Country", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "voltx_search_country", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}


def zebra_control_keyboard():
    auto_status = "ON" if bot_settings.get("zebra_auto", False) else "OFF"
    auto_emoji = "5352694861990501856" if auto_status == "ON" else "5420130255174145507"
    return {"inline_keyboard": [
        [{"text": "Add Zebra Key", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_zebra_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "view_zebra_keys", "style": "danger"}],
        [{"text": "Manage Zebra Services", "icon_custom_emoji_id": "5192739271886282680", "callback_data": "manage_zebra_srv", "style": "success"}],
        [{"text": f"Auto Range: {auto_status}", "icon_custom_emoji_id": auto_emoji, "callback_data": "toggle_zebra_auto", "style": "primary"},
         {"text": "Search Country", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "zebra_search_country", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}

def mk_control_keyboard():
    auto_status = "ON" if bot_settings.get("mk_auto", False) else "OFF"
    auto_emoji = "5352694861990501856" if auto_status == "ON" else "5420130255174145507"
    return {"inline_keyboard": [
        [{"text": "Add MK Key", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_mk_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "view_mk_keys", "style": "danger"}],
        [{"text": "Manage MK Services", "icon_custom_emoji_id": "5192739271886282680", "callback_data": "manage_mk_srv", "style": "success"}],
        [{"text": f"Auto Range: {auto_status}", "icon_custom_emoji_id": auto_emoji, "callback_data": "toggle_mk_auto", "style": "primary"},
         {"text": "Search Country", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "mk_search_country", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}

def scar_control_keyboard():
    auto_status = "ON" if bot_settings.get("scar_auto", False) else "OFF"
    auto_emoji = "5352694861990501856" if auto_status == "ON" else "5420130255174145507"
    return {"inline_keyboard": [
        [{"text": "Add ScarFace Key", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_scar_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "view_scar_keys", "style": "danger"}],
        [{"text": "Manage ScarFace Services", "icon_custom_emoji_id": "5192739271886282680", "callback_data": "manage_scar_srv", "style": "success"}],
        [{"text": f"Auto Range: {auto_status}", "icon_custom_emoji_id": auto_emoji, "callback_data": "toggle_scar_auto", "style": "primary"},
         {"text": "Search Country", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "scar_search_country", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}

def specific_fw_group_keyboard(idx):
    group = bot_settings["fw_groups"][idx]
    kb = []
    for b_idx, btn in enumerate(group.get("buttons", [])):
        kb.append([{"text": f"Del: {btn['text']}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_fwbtn_{idx}_{b_idx}", "style": "danger"}])

    kb.append([{"text": "Add Inline Button", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"add_fwbtn_{idx}", "style": "success"}])
    kb.append([{"text": "Delete Entire Group", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"del_fw_{idx}", "style": "danger"}])
    kb.append([{"text": "Back to Groups", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_otp_groups", "style": "primary"}])
    return {"inline_keyboard": kb}


def rdx_control_keyboard():
    w_status = "ON" if bot_settings["withdraw_on"] else "OFF"
    sup_status = "ON" if bot_settings.get("support_link") else "OFF"
    grp_status = "ON" if bot_settings.get("w_group") else "OFF"
    return {"inline_keyboard": [
        [{"text": f"WITHDRAW: {w_status}", "icon_custom_emoji_id": "5348469219761626211", "callback_data": "rdx_toggle_w", "style": "primary"}],
        [{"text": f"MIN WITHDRAW: {bot_settings['min_withdraw']}", "icon_custom_emoji_id": "5352877703043258544", "callback_data": "rdx_min_w", "style": "success"},
         {"text": f"OTP REWARD: {bot_settings['otp_reward']}", "icon_custom_emoji_id": "5190576863226933563", "callback_data": "rdx_otp_r", "style": "primary"}],
        [{"text": f"REFER REWARD: {bot_settings['refer_reward']}", "icon_custom_emoji_id": "5420396762189831222", "callback_data": "rdx_ref_r", "style": "success"},
         {"text": f"COOLDOWN: {bot_settings['cooldown']}s", "icon_custom_emoji_id": "5337172996211648018", "callback_data": "rdx_cool", "style": "primary"}],
        [{"text": f"NUM/REQ: {bot_settings['num_req']}", "icon_custom_emoji_id": "5337132498965010628", "callback_data": "rdx_num_req", "style": "success"},
         {"text": f"NUM/SHARE: {bot_settings['num_share']}", "icon_custom_emoji_id": "5352862640592949843", "callback_data": "rdx_num_share", "style": "primary"}],
        [{"text": f"SUPPORT LINK: {sup_status}", "icon_custom_emoji_id": "5420145051336485498", "callback_data": "rdx_sup_link", "style": "success"},
         {"text": "W. METHODS", "icon_custom_emoji_id": "5190899075968441286", "callback_data": "manage_w_methods", "style": "primary"}],
        [{"text": f"W. GROUP: {grp_status}", "icon_custom_emoji_id": "5420517437885943844", "callback_data": "rdx_w_group", "style": "success"},
         {"text": "BACK", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]
    ]}


def w_methods_keyboard():
    kb = []
    for idx, m in enumerate(bot_settings["w_methods"]):
        kb.append([{"text": f"Delete: {m}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_wm_{idx}", "style": "danger"}])
    kb.append([{"text": "Add Method", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_wm", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "rdx_control", "style": "primary"}])
    return {"inline_keyboard": kb}


def typed_panels_list_keyboard(p_type):
    kb = []
    for idx, p in enumerate(bot_settings["panels"]):
        if p.get("type", "API Panel") != p_type: continue
        action_text = f"Turn OFF {p['name']}" if p['status'] == 'ON' else f"Turn ON {p['name']}"
        action_icon = "5318840353510408444" if p['status'] == 'ON' else "5192812028632274956"
        icon_id = "5420155432272438703"
        kb.append([
            {"text": action_text, "icon_custom_emoji_id": action_icon, "callback_data": f"tog_pnl_{idx}", "style": "danger" if p['status'] == 'ON' else "success"},
            {"text": f"{p['name']}", "icon_custom_emoji_id": icon_id, "callback_data": f"conf_pnl_{idx}", "style": "primary"}
        ])
    add_cb = {"API Panel": "add_api_panel", "JSON Panel": "add_json_panel"}.get(p_type, "add_cpt_panel")
    _k = {"API Panel": "api", "JSON Panel": "json"}.get(p_type, "cpt")
    kb.append([{"text": "Add New Provider", "icon_custom_emoji_id": "5420323438508155202", "callback_data": add_cb, "style": "success"}])
    kb.append([{"text": "Delete Provider", "icon_custom_emoji_id": "5336944168944047463", "callback_data": f"list_del_{_k}", "style": "danger"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_panels", "style": "primary"}])
    return {"inline_keyboard": kb}


def panel_config_keyboard(idx):
    p = bot_settings["panels"][idx]

    kb = []
    action_text = "Turn OFF" if p['status'] == 'ON' else "Turn ON"
    action_icon = "5318840353510408444" if p['status'] == 'ON' else "5192812028632274956"
    kb.append([{"text": action_text, "icon_custom_emoji_id": action_icon, "callback_data": f"tog_pnl_{idx}", "style": "danger" if p['status'] == 'ON' else "success"}])

    if p["type"] != "Auto Captcha Panel":
        rec_count_text = "All (Unlimited)" if p.get('records', 0) == 0 else str(p.get('records'))
        kb.append([{"text": "Set API URL", "icon_custom_emoji_id": "5420517437885943844", "callback_data": f"set_p_api_{idx}", "style": "primary"}])
        kb.append([{"text": "Set Token", "icon_custom_emoji_id": "5353022963132174959", "callback_data": f"set_p_tok_{idx}", "style": "primary"}])
        kb.append([{"text": "🌐 Full API (URL+Token)", "icon_custom_emoji_id": "5420517437885943844", "callback_data": f"set_p_fapi_{idx}", "style": "primary"}])
        kb.append([{"text": f"Set Records Count: {rec_count_text}", "icon_custom_emoji_id": "5192739271886282680", "callback_data": f"set_p_rec_{idx}", "style": "primary"}])

    kb.append([{"text": "Test Connection", "icon_custom_emoji_id": "5352694861990501856", "callback_data": f"test_p_conn_{idx}", "style": "success"}])

    back_data = {"API Panel": "manage_api_panels", "JSON Panel": "manage_json_panels"}.get(p.get("type", "API Panel"), "manage_cpt_panels")
    kb.append([{"text": "Back to Providers", "icon_custom_emoji_id": "5267490665117275176", "callback_data": back_data, "style": "danger"}])
    return {"inline_keyboard": kb}


def _traffic_level(count):
    if count >= 15: return "🔥", "HIGH"
    if count >= 5: return "🔋", "MEDIUM"
    return "🪫", "LOW"


def build_traffic_ui():
    """Live traffic dashboard: App | Country | Traffic (last 30 minutes) as a rich table."""
    now = time.time()
    stats = {}
    for t in recent_traffic:
        if now - t.get("time", 0) > 1800: continue
        srv = t.get("service", "Unknown")
        iso = t.get("iso", "XX")
        if iso == "XX":
            raw = str(t.get("real_range", t.get("number", ""))).replace("X", "").replace("x", "").replace("+", "")
            iso = f"Code: +{raw[:3]}" if raw else "XX"
        stats[(srv, iso)] = stats.get((srv, iso), 0) + 1

    rows_html, rows_plain = [], []
    for (srv, iso), cnt in sorted(stats.items(), key=lambda x: x[1], reverse=True)[:10]:
        app_name, app_emo = get_service_info_html(srv)
        if iso.startswith("Code:"):
            c_name, flag_html = f"Unknown ({iso})", "🌍"
        else:
            c_name, flag_html = _country_name(iso), get_flag_info_html(iso)
        lvl_emo, lvl = _traffic_level(cnt)
        rows_html.append(f"<tr><td>{app_emo} <b>{html.escape(str(app_name))}</b></td>"
                         f"<td>{flag_html} <b>{html.escape(str(c_name))}</b></td>"
                         f"<td>{lvl_emo} <b>{lvl} {cnt}</b></td></tr>")
        rows_plain.append(f"{app_emo} {html.escape(str(app_name))} | {html.escape(str(c_name))} | {lvl} {cnt}")

    stamp = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())
    title = f"{PEM['rocket']} LIVE TRAFFIC DASHBOARD"
    if rows_html:
        body = ("<table bordered><tr><th>App</th><th>Country</th><th>Traffic · 30m</th></tr>" + "".join(rows_html) + "</table>")
        plain_body = "\n".join(rows_plain)
    else:
        body = "<p><b>No traffic in the last 30 minutes.</b></p>"
        plain_body = "No traffic in the last 30 minutes."
    rich_html = f"<h2>{title}</h2><hr/>{body}<p>Updated: {stamp}</p>"
    fallback = f"<b>{title}</b>\n\n{plain_body}\n\nUpdated: {stamp}"
    txt = rich_pack(rich_html, render_body_text(fallback))

    kb = [
        [{"text": "𝗥𝗲𝗳𝗿𝗲𝘀𝗵", "icon_custom_emoji_id": "5465368548702446780", "callback_data": "refresh_traffic", "style": "primary"}],
        [{"text": "𝗖𝗹𝗼𝘀𝗲", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}],
    ]
    return txt, {"inline_keyboard": kb}


# ======================================================================
#  LISTENERS
# ======================================================================
_group_pool = _TPE(max_workers=16)


def _country_name(iso):
    for code, fdata in bot_settings.get("premium_flags", {}).items():
        if fdata.get("iso") == iso:
            return fdata.get("name", iso)
    return iso


def _lang_tag(lang_name):
    return str(lang_name).upper()[:2] if lang_name else "EN"


def _design_text(number_shown, iso, app_full_name, lang_name, show_flag=True):
    country = _country_name(iso)
    flag = get_flag_info_html(iso) if show_flag else ""
    tag = _lang_tag(lang_name)
    text = (
        f"╔═══════★{tag}★══════╗\n"
        f"│ {app_full_name.upper()} ~ {country.upper()}{(" " + flag) if flag else ""}\n"
        f"│ \n"
        f"│ 𝗡𝗨𝗠𝗕𝗘𝗥 ~ {number_shown}\n"
        f"╚═════════════════╝"
    )
    return render_body_text(text)


def mask_group_number(num):
    """Group masking: 9596••1958 (first 4, last 4)."""
    clean = str(num).replace("+", "").replace(" ", "").replace("-", "")
    if len(clean) > 8: return f"{clean[:4]}••{clean[-4:]}"
    if len(clean) > 4: return f"{clean[:2]}••{clean[-2:]}"
    if len(clean) > 2: return f"{clean[:1]}••{clean[-1:]}"
    return clean


def build_group_text_plain(display_num, iso, prem_app_html, lang_name, msg_text):
    """Group post: masked number, OTP + FULL SMS are buttons."""
    app_full_name, _ = get_service_info_html("", msg_text)
    return _design_text(mask_group_number(display_num), iso, app_full_name, lang_name, show_flag=False)


def build_inbox_text_plain(display_num, iso, app_full_name, lang_name, otp=None):
    """Inbox post: same design but the FULL number is shown."""
    clean = str(display_num).replace("+", "").strip()
    return _design_text(clean, iso, app_full_name, lang_name)


def inbox_buttons(otp, msg_text):
    return [[
        {"text": str(otp), "copy_text": {"text": str(otp)}, "style": "success"},
        {"text": "FULL SMS", "icon_custom_emoji_id": "6170410167897695557", "copy_text": {"text": msg_text}, "style": "primary"},
    ]]


import queue as _queue
from collections import deque as _deque
_group_queues = {}
_group_qlock = threading.Lock()
GROUP_MAX_PER_MIN = 17


def _group_worker(chat_id, q):
    sent = _deque()
    while True:
        text, markup = q.get()
        try:
            now = time.time()
            while sent and now - sent[0] > 60: sent.popleft()
            if len(sent) >= GROUP_MAX_PER_MIN:
                time.sleep(max(0.2, 60 - (now - sent[0]) + 0.5))
            if sent and time.time() - sent[-1] < 0.7:
                time.sleep(0.7)
            send_message(chat_id, text, markup) if markup else send_message(chat_id, text)
            sent.append(time.time())
        except Exception as e:
            print(f"group worker error: {e}")


def enqueue_group_send(chat_id, text, markup=None):
    with _group_qlock:
        q = _group_queues.get(chat_id)
        if q is None:
            q = _queue.Queue()
            _group_queues[chat_id] = q
            threading.Thread(target=_group_worker, args=(chat_id, q), daemon=True).start()
    if q.qsize() > 400:
        print(f"group queue full for {chat_id}, dropping post")
        return
    q.put((text, markup))


def send_to_groups(text, otp, msg_text=""):
    """Send the OTP post to every forward group in parallel without OTP copy button."""
    styles = ["danger", "success", "primary"]
    for fw in bot_settings.get("fw_groups", []):
        kb = group_keyboard(msg_text or str(otp), fw)
        
        if kb:
            enqueue_group_send(fw["chat_id"], text, {"inline_keyboard": kb})
        else:
            enqueue_group_send(fw["chat_id"], text)



# =========================================================
# PANEL MONITOR THREAD
# =========================================================
def panel_monitor_thread():
    while True:
        try:
            for idx, p in enumerate(bot_settings.get("panels", [])):
                if p.get("status") == "ON":

                    if p.get("type") == "Auto Captcha Panel":
                        sess = panel_sessions.get(idx)

                        if not sess:
                            now = time.time()
                            if now - p.get("last_login_attempt", 0) < 30:
                                continue
                            p["last_login_attempt"] = now

                            success = attempt_auto_login(p, idx)
                            save_db()
                            if not success:
                                continue
                            sess = panel_sessions.get(idx)

                        try:
                            parsed_data, res_text = fetch_cpt_panel_cdrs(p, sess, p["msg_link"])
                            p["login_status"] = "✅ Active & Fetching"
                        except Exception:
                            p["login_status"] = "❌ Session Expired (Retrying...)"
                            del panel_sessions[idx]
                            save_db()
                            continue

                    elif p.get("api_url") or p.get("full_api_url"):
                        full_url = p.get("full_api_url", "").strip()
                        url = p.get("api_url", "").strip()
                        token = p.get("token", "").strip()
                        if not full_url and not url: continue

                        urls_to_try = []
                        if full_url:
                            urls_to_try.append(full_url)
                        else:
                            if "{token}" in url or "{key}" in url:
                                urls_to_try.append(url.replace("{token}", token).replace("{key}", token))
                            elif "token=" in url or "key=" in url:
                                urls_to_try.append(url)
                            else:
                                sep = '&' if '?' in url else '?'
                                urls_to_try.append(f"{url}{sep}token={token}")
                                urls_to_try.append(f"{url}{sep}key={token}&start=0")
                                urls_to_try.append(f"{url}{sep}key={token}")

                        parsed_data = []
                        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
                        
                        if token:
                            headers['Authorization'] = f"Bearer {token}"
                            
                        for try_url in urls_to_try:
                            try:
                                res = requests.get(try_url, headers=headers, timeout=10)
                                parsed_data = parse_panel_response(res.text, p)
                                if parsed_data:
                                    if not full_url and try_url != url and token:
                                        p["api_url"] = try_url.replace(token, "{token}")
                                        save_db()
                                    break
                            except:
                                continue
                        if not parsed_data: continue
                    else:
                        continue

                    if p.get("type") != "Auto Captcha Panel":
                        limit = p.get("records", 0)
                        if limit > 0: parsed_data = parsed_data[:limit]

                    _occ = {}  # same number + same code can legitimately arrive several times
                    for item in parsed_data:
                        num = item["number"]
                        otp = item["otp"]
                        msg_text = item["message"]
                        _n = _occ.get((num, otp), 0)
                        _occ[(num, otp)] = _n + 1
                        unique_id = f"{num}_{otp}" if _n == 0 else f"{num}_{otp}_{_n}"

                        if unique_id not in processed_otps:
                            processed_otps.add(unique_id)
                            if len(processed_otps) > 5000: processed_otps.clear()

                            char, iso = get_flag_and_code(num)
                            app_full_name, prem_app_html = get_service_info_html(p.get("name", "Panel"), msg_text)
                            current_time = time.time()

                            recent_traffic[:] = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                            recent_traffic.append({
                                "service": app_full_name,
                                "iso": iso,
                                "flag": char,
                                "number": num,
                                "time": current_time
                            })
                            save_local_db()

                            display_num = f"+{num}" if not str(num).startswith("+") else str(num)
                            masked = mask_number(display_num)
                            lang = detect_language(msg_text)

                            lang_name = LANG_MAP.get(lang, "English") if 'LANG_MAP' in globals() else lang.replace("#", "")
                            display_msg = build_group_text(display_num, iso, prem_app_html, lang_name, msg_text)

                            send_to_groups(display_msg, otp, msg_text)

                            owners = []
                            clean_api_num = str(num).replace("+", "").replace(" ", "").replace("-", "").strip()

                            matched_rate = None
                            for rate_n, rate_val in assigned_number_rates.items():
                                clean_rate_n = str(rate_n).replace("+", "").replace(" ", "").replace("-", "").strip()
                                if clean_rate_n == clean_api_num or (len(clean_rate_n) >= 8 and clean_rate_n.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(clean_rate_n[-8:])):
                                    matched_rate = rate_val
                                    break

                            for uid, session_data in user_active_sessions.items():
                                for act_num in session_data.get("nums", []):
                                    act_clean = str(act_num).replace("+", "").replace(" ", "").replace("-", "").strip()
                                    if act_clean == clean_api_num or (len(act_clean) >= 8 and act_clean.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(act_clean[-8:])):
                                        owners.append(uid)
                                        break

                            if not owners:
                                for stex_n, n_owner in stex_assigned_numbers.items():
                                    clean_stex = str(stex_n).replace("+", "").replace(" ", "").replace("-", "").strip()
                                    if clean_stex == clean_api_num or (len(clean_stex) >= 8 and clean_stex.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(clean_stex[-8:])):
                                        owners.append(n_owner)

                            owners = list(set(owners))
                            for owner_id in owners:
                                lang_name = LANG_MAP.get(lang, "English") if 'LANG_MAP' in globals() else lang.replace("#", "")
                                Country_name = iso
                                for code, fdata in bot_settings.get("premium_flags", {}).items():
                                    if fdata.get("iso") == iso:
                                        Country_name = fdata.get("name", iso)
                                        break
                                        
                                prem_flag_html = get_flag_info_html(iso)

                                inbox_raw_text = build_inbox_text(display_num, iso, app_full_name, lang_name, otp)
                                inbox_msg = inbox_raw_text
                                inbox_kb = inbox_buttons(otp, msg_text)

                                reward = float(matched_rate) if matched_rate is not None else float(bot_settings.get("otp_reward", 0.0))
                                if reward_blocked(display_num, app_full_name, msg_text): reward = 0.0
                                log_otp(owner_id, display_num, app_full_name)
                                if reward > 0:
                                    update_balance(owner_id, reward)
                                    inbox_msg = build_inbox_text(display_num, iso, app_full_name, lang_name, otp, reward=reward)

                                send_message(owner_id, inbox_msg, reply_markup={"inline_keyboard": inbox_kb})
                                if db:
                                    try:
                                        db.collection('users').document(str(owner_id)).update({"total_otps": firestore.Increment(1)})
                                        if owner_id in user_cache:
                                            user_cache[owner_id]["total_otps"] = user_cache[owner_id].get("total_otps", 0) + 1
                                    except:
                                        pass
        except Exception:
            pass
        time.sleep(5)


# =========================================================
# STEX GLOBAL SMS LISTENER (success-otp)
# =========================================================
def global_sms_listener():
    while True:
        try:
            stex_keys = bot_settings.get("stex_keys", [])
            for api_key in stex_keys:
                try:
                    headers = {"mauthapi": api_key}
                    res = requests.get(f"{STEX_BASE_URL}/success-otp", headers=headers, timeout=10)
                    resp_data = res.json()

                    if resp_data.get("meta", {}).get("code") == 200 and "data" in resp_data and "otps" in resp_data["data"]:
                        for item in resp_data["data"]["otps"]:
                            num = str(item.get("number", "")).replace("+", "")
                            msg_text = str(item.get("message", ""))
                            otp = extract_otp_code(msg_text) or "CODE"
                            otp_id = str(item.get("otp_id", otp))

                            app_name = "Stex Service"
                            detected_app = detect_service(msg_text)
                            if detected_app: app_name = detected_app

                            unique_id = f"STEX_{num}_{otp_id}"

                            if unique_id not in processed_otps and num:
                                processed_otps.add(unique_id)
                                if len(processed_otps) > 5000: processed_otps.clear()

                                char, iso = get_flag_and_code(num)
                                app_full_name, prem_app_html = get_service_info_html(app_name, msg_text)
                                current_time = time.time()

                                recent_traffic[:] = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                                recent_traffic.append({"service": app_full_name, "iso": iso, "flag": char, "number": num, "time": current_time})
                                save_local_db()

                                display_num = f"+{num}" if not str(num).startswith("+") else str(num)
                                masked = mask_number(display_num)
                                lang = detect_language(msg_text)

                                lang_name = LANG_MAP.get(lang, "English") if 'LANG_MAP' in globals() else lang.replace("#", "")
                                display_msg = build_group_text(display_num, iso, prem_app_html, lang_name, msg_text)

                                send_to_groups(display_msg, otp, msg_text)

                                owner_id = None
                                clean_api_num = str(num).replace("+", "").replace(" ", "").replace("-", "").strip()

                                for uid, session_data in user_active_sessions.items():
                                    for act_num in session_data.get("nums", []):
                                        act_clean = str(act_num).replace("+", "").replace(" ", "").replace("-", "").strip()
                                        if act_clean == clean_api_num or (len(act_clean) >= 8 and act_clean.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(act_clean[-8:])):
                                            owner_id = uid
                                            break
                                    if owner_id: break

                                if not owner_id:
                                    for stex_n, n_owner in stex_assigned_numbers.items():
                                        clean_stex = str(stex_n).replace("+", "").replace(" ", "").replace("-", "").strip()
                                        if clean_stex == clean_api_num or (len(clean_stex) >= 8 and clean_stex.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(clean_stex[-8:])):
                                            owner_id = n_owner
                                            break

                                if owner_id:
                                    lang_name = LANG_MAP.get(lang, "English") if 'LANG_MAP' in globals() else lang.replace("#", "")
                                    Country_name = iso
                                    for code, fdata in bot_settings.get("premium_flags", {}).items():
                                        if fdata.get("iso") == iso:
                                            Country_name = fdata.get("name", iso)
                                            break
                                            
                                    prem_flag_html = get_flag_info_html(iso)

                                    inbox_raw_text = build_inbox_text(display_num, iso, app_full_name, lang_name, otp)
                                    inbox_msg = inbox_raw_text
                                    inbox_kb = inbox_buttons(otp, msg_text)

                                    reward = float(assigned_number_rates.get(num, bot_settings.get("otp_reward", 0.0)))
                                    if reward_blocked(display_num, app_full_name, msg_text): reward = 0.0
                                    log_otp(owner_id, display_num, app_full_name)
                                    if reward > 0:
                                        update_balance(owner_id, reward)
                                        inbox_msg = build_inbox_text(display_num, iso, app_full_name, lang_name, otp, reward=reward)

                                    send_message(owner_id, inbox_msg, reply_markup={"inline_keyboard": inbox_kb})

                                    if db:
                                        try:
                                            db.collection('users').document(str(owner_id)).update({"total_otps": firestore.Increment(1)})
                                            if owner_id in user_cache:
                                                user_cache[owner_id]["total_otps"] = user_cache[owner_id].get("total_otps", 0) + 1
                                        except:
                                            pass
                except:
                    pass
        except:
            pass
        time.sleep(5)

# =========================================================
# ZEBRA SMS LISTENER (success-otp)
# =========================================================
def zebra_sms_listener():
    while True:
        try:
            zebra_keys = bot_settings.get("zebra_keys", [])
            for api_key in zebra_keys:
                try:
                    headers = {"MAuth": api_key}
                    res = requests.get(f"{ZEBRA_BASE_URL}/getupdate", headers=headers, timeout=10)
                    resp_data = res.json()

                    if resp_data.get("meta", {}).get("code") == 0 and "data" in resp_data and "rows" in resp_data["data"]:
                        _zocc = {}
                        for item in resp_data["data"]["rows"]:
                            at_ms = int(item.get("at_ms", 0) or 0)
                            # Old codes (e.g. after a restart) must not be re-processed / re-rewarded
                            if at_ms and (time.time() * 1000 - at_ms) > 15 * 60 * 1000:
                                continue

                            num = str(item.get("number", "")).replace("+", "")
                            msg_text = str(item.get("message", ""))
                            otp = extract_otp_code(msg_text) or "CODE"

                            app_name = str(item.get("sender", "")).strip() or "Zebra Service"
                            detected_app = detect_service(msg_text)
                            if detected_app: app_name = detected_app

                            _zn = _zocc.get((num, otp), 0)
                            _zocc[(num, otp)] = _zn + 1
                            unique_id = f"ZEBRA_{num}_{at_ms}_{otp}" if at_ms else f"ZEBRA_{num}_{otp}_{_zn}"

                            if unique_id not in processed_otps and num:
                                processed_otps.add(unique_id)
                                if len(processed_otps) > 5000: processed_otps.clear()

                                char, iso = get_flag_and_code(num)
                                app_full_name, prem_app_html = get_service_info_html(app_name, msg_text)
                                current_time = time.time()

                                recent_traffic[:] = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                                recent_traffic.append({"service": app_full_name, "iso": iso, "flag": char, "number": num, "time": current_time})
                                save_local_db()

                                display_num = f"+{num}" if not str(num).startswith("+") else str(num)
                                masked = mask_number(display_num)
                                lang = detect_language(msg_text)

                                lang_name = LANG_MAP.get(lang, "English") if 'LANG_MAP' in globals() else lang.replace("#", "")
                                display_msg = build_group_text(display_num, iso, prem_app_html, lang_name, msg_text)

                                send_to_groups(display_msg, otp, msg_text)

                                owner_id = None
                                clean_api_num = str(num).replace("+", "").replace(" ", "").replace("-", "").strip()

                                for uid, session_data in user_active_sessions.items():
                                    for act_num in session_data.get("nums", []):
                                        act_clean = str(act_num).replace("+", "").replace(" ", "").replace("-", "").strip()
                                        if act_clean == clean_api_num or (len(act_clean) >= 8 and act_clean.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(act_clean[-8:])):
                                            owner_id = uid
                                            break
                                    if owner_id: break

                                if not owner_id:
                                    for zbr_n, n_owner in zebra_assigned_numbers.items():
                                        clean_zbr = str(zbr_n).replace("+", "").replace(" ", "").replace("-", "").strip()
                                        if clean_zbr == clean_api_num or (len(clean_zbr) >= 8 and clean_zbr.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(clean_zbr[-8:])):
                                            owner_id = n_owner
                                            break

                                if owner_id:
                                    lang_name = LANG_MAP.get(lang, "English") if 'LANG_MAP' in globals() else lang.replace("#", "")
                                    Country_name = iso
                                    for code, fdata in bot_settings.get("premium_flags", {}).items():
                                        if fdata.get("iso") == iso:
                                            Country_name = fdata.get("name", iso)
                                            break
                                            
                                    prem_flag_html = get_flag_info_html(iso)

                                    inbox_raw_text = build_inbox_text(display_num, iso, app_full_name, lang_name, otp)
                                    inbox_msg = inbox_raw_text
                                    inbox_kb = inbox_buttons(otp, msg_text)

                                    reward = float(assigned_number_rates.get(num, bot_settings.get("otp_reward", 0.0)))
                                    if reward_blocked(display_num, app_full_name, msg_text): reward = 0.0
                                    log_otp(owner_id, display_num, app_full_name)
                                    if reward > 0:
                                        update_balance(owner_id, reward)
                                        inbox_msg = build_inbox_text(display_num, iso, app_full_name, lang_name, otp, reward=reward)

                                    send_message(owner_id, inbox_msg, reply_markup={"inline_keyboard": inbox_kb})

                                    if db:
                                        try:
                                            db.collection('users').document(str(owner_id)).update({"total_otps": firestore.Increment(1)})
                                            if owner_id in user_cache:
                                                user_cache[owner_id]["total_otps"] = user_cache[owner_id].get("total_otps", 0) + 1
                                        except:
                                            pass
                except:
                    pass
        except:
            pass
        time.sleep(2)


# =========================================================
# VOLTX SMS LISTENER
# =========================================================
def voltx_sms_listener():
    while True:
        try:
            voltx_keys = bot_settings.get("voltx_keys", [])
            for api_key in voltx_keys:
                try:
                    headers = {"mauthapi": api_key}
                    res = requests.get(f"{VOLTX_BASE_URL}/success-otp", headers=headers, timeout=10)
                    resp_data = res.json()

                    if resp_data.get("meta", {}).get("code") == 200 and "data" in resp_data and "otps" in resp_data["data"]:
                        for item in resp_data["data"]["otps"]:
                            num = str(item.get("number", "")).replace("+", "")
                            msg_text = str(item.get("message", ""))
                            otp = extract_otp_code(msg_text) or "CODE"
                            otp_id = str(item.get("otp_id", otp))

                            app_name = "Voltx Service"
                            detected_app = detect_service(msg_text)
                            if detected_app: app_name = detected_app

                            unique_id = f"VOLTX_{num}_{otp_id}"

                            if unique_id not in processed_otps and num:
                                processed_otps.add(unique_id)
                                if len(processed_otps) > 5000: processed_otps.clear()

                                char, iso = get_flag_and_code(num)
                                app_full_name, prem_app_html = get_service_info_html(app_name, msg_text)
                                current_time = time.time()

                                recent_traffic[:] = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                                recent_traffic.append({"service": app_full_name, "iso": iso, "flag": char, "number": num, "time": current_time})
                                save_local_db()

                                display_num = f"+{num}" if not str(num).startswith("+") else str(num)
                                masked = mask_number(display_num)
                                lang = detect_language(msg_text)

                                lang_name = LANG_MAP.get(lang, "English") if 'LANG_MAP' in globals() else lang.replace("#", "")
                                display_msg = build_group_text(display_num, iso, prem_app_html, lang_name, msg_text)

                                send_to_groups(display_msg, otp, msg_text)

                                owner_id = None
                                clean_api_num = str(num).replace("+", "").replace(" ", "").replace("-", "").strip()

                                for uid, session_data in user_active_sessions.items():
                                    for act_num in session_data.get("nums", []):
                                        act_clean = str(act_num).replace("+", "").replace(" ", "").replace("-", "").strip()
                                        if act_clean == clean_api_num or (len(act_clean) >= 8 and act_clean.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(act_clean[-8:])):
                                            owner_id = uid
                                            break
                                    if owner_id: break

                                if not owner_id:
                                    for vtx_n, n_owner in voltx_assigned_numbers.items():
                                        clean_vtx = str(vtx_n).replace("+", "").replace(" ", "").replace("-", "").strip()
                                        if clean_vtx == clean_api_num or (len(clean_vtx) >= 8 and clean_vtx.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(clean_vtx[-8:])):
                                            owner_id = n_owner
                                            break

                                if owner_id:
                                    lang_name = LANG_MAP.get(lang, "English") if 'LANG_MAP' in globals() else lang.replace("#", "")
                                    Country_name = iso
                                    for code, fdata in bot_settings.get("premium_flags", {}).items():
                                        if fdata.get("iso") == iso:
                                            Country_name = fdata.get("name", iso)
                                            break
                                            
                                    prem_flag_html = get_flag_info_html(iso)

                                    inbox_raw_text = build_inbox_text(display_num, iso, app_full_name, lang_name, otp)
                                    inbox_msg = inbox_raw_text
                                    inbox_kb = inbox_buttons(otp, msg_text)

                                    reward = float(assigned_number_rates.get(num, bot_settings.get("otp_reward", 0.0)))
                                    if reward_blocked(display_num, app_full_name, msg_text): reward = 0.0
                                    log_otp(owner_id, display_num, app_full_name)
                                    if reward > 0:
                                        update_balance(owner_id, reward)
                                        inbox_msg = build_inbox_text(display_num, iso, app_full_name, lang_name, otp, reward=reward)

                                    send_message(owner_id, inbox_msg, reply_markup={"inline_keyboard": inbox_kb})

                                    if db:
                                        try:
                                            db.collection('users').document(str(owner_id)).update({"total_otps": firestore.Increment(1)})
                                            if owner_id in user_cache:
                                                user_cache[owner_id]["total_otps"] = user_cache[owner_id].get("total_otps", 0) + 1
                                        except:
                                            pass
                except:
                    pass
        except:
            pass
        time.sleep(5)


# =========================================================
# ZENEX SMS LISTENER
# =========================================================
def zenex_sms_listener():
    while True:
        try:
            zenex_keys = bot_settings.get("zenex_keys", [])
            for api_key in zenex_keys:
                try:
                    headers = {"mapikey": api_key}
                    res = requests.get(f"{ZENEX_BASE_URL}/v1/numsuccess/info", headers=headers, timeout=10)
                    resp_data = res.json()

                    if resp_data.get("meta", {}).get("code") == 200 and "data" in resp_data and "otps" in resp_data["data"]:
                        for item in resp_data["data"]["otps"]:
                            num = str(item.get("number", "")).replace("+", "")
                            msg_text = str(item.get("otp", ""))
                            otp = extract_otp_code(msg_text) or "CODE"
                            otp_id = str(item.get("nid", otp))

                            app_name = "Zenex Service"
                            detected_app = detect_service(msg_text)
                            if detected_app: app_name = detected_app

                            unique_id = f"ZENEX_{num}_{otp_id}"

                            if unique_id not in processed_otps and num:
                                processed_otps.add(unique_id)
                                if len(processed_otps) > 5000: processed_otps.clear()

                                char, iso = get_flag_and_code(num)
                                app_full_name, prem_app_html = get_service_info_html(app_name, msg_text)
                                current_time = time.time()

                                recent_traffic[:] = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                                recent_traffic.append({"service": app_full_name, "iso": iso, "flag": char, "number": num, "time": current_time})
                                save_local_db()

                                display_num = f"+{num}" if not str(num).startswith("+") else str(num)
                                masked = mask_number(display_num)
                                lang = detect_language(msg_text)

                                lang_name = LANG_MAP.get(lang, "English") if 'LANG_MAP' in globals() else lang.replace("#", "")
                                display_msg = build_group_text(display_num, iso, prem_app_html, lang_name, msg_text)

                                send_to_groups(display_msg, otp, msg_text)

                                owner_id = None
                                clean_api_num = str(num).replace("+", "").replace(" ", "").replace("-", "").strip()

                                for uid, session_data in user_active_sessions.items():
                                    for act_num in session_data.get("nums", []):
                                        act_clean = str(act_num).replace("+", "").replace(" ", "").replace("-", "").strip()
                                        if act_clean == clean_api_num or (len(act_clean) >= 8 and act_clean.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(act_clean[-8:])):
                                            owner_id = uid
                                            break
                                    if owner_id: break

                                if not owner_id:
                                    for znx_n, n_owner in zenex_assigned_numbers.items():
                                        clean_znx = str(znx_n).replace("+", "").replace(" ", "").replace("-", "").strip()
                                        if clean_znx == clean_api_num or (len(clean_znx) >= 8 and clean_znx.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(clean_znx[-8:])):
                                            owner_id = n_owner
                                            break

                                if owner_id:
                                    lang_name = LANG_MAP.get(lang, "English") if 'LANG_MAP' in globals() else lang.replace("#", "")
                                    Country_name = iso
                                    for code, fdata in bot_settings.get("premium_flags", {}).items():
                                        if fdata.get("iso") == iso:
                                            Country_name = fdata.get("name", iso)
                                            break
                                            
                                    prem_flag_html = get_flag_info_html(iso)

                                    inbox_raw_text = build_inbox_text(display_num, iso, app_full_name, lang_name, otp)
                                    inbox_msg = inbox_raw_text
                                    inbox_kb = inbox_buttons(otp, msg_text)

                                    reward = float(assigned_number_rates.get(num, bot_settings.get("otp_reward", 0.0)))
                                    if reward_blocked(display_num, app_full_name, msg_text): reward = 0.0
                                    log_otp(owner_id, display_num, app_full_name)
                                    if reward > 0:
                                        update_balance(owner_id, reward)
                                        inbox_msg = build_inbox_text(display_num, iso, app_full_name, lang_name, otp, reward=reward)

                                    send_message(owner_id, inbox_msg, reply_markup={"inline_keyboard": inbox_kb})

                                    if db:
                                        try:
                                            db.collection('users').document(str(owner_id)).update({"total_otps": firestore.Increment(1)})
                                            if owner_id in user_cache:
                                                user_cache[owner_id]["total_otps"] = user_cache[owner_id].get("total_otps", 0) + 1
                                        except:
                                            pass
                except:
                    pass
        except:
            pass
        time.sleep(5)


# =========================================================
# STEX CONSOLE LISTENER (Traffic + Auto Range)
# =========================================================
def stex_console_listener():
    seen_console_hits = set()
    last_auto_update = time.time()

    while True:
        try:
            stex_keys = bot_settings.get("stex_keys", [])
            if stex_keys:
                api_key = stex_keys[0]
                headers = {"mauthapi": api_key}
                res = requests.get(f"{STEX_BASE_URL}/console", headers=headers, timeout=10)
                data = res.json()

                if data.get("meta", {}).get("code") == 200 and data.get("data", {}).get("hits"):
                    current_time = time.time()
                    new_hits = False

                    for hit in data["data"]["hits"]:
                        range_str = str(hit.get("range", "")).replace("X", "")
                        if len(range_str) > 9:
                            range_str = range_str[:9]
                        sid = str(hit.get("sid", "Unknown"))
                        msg = str(hit.get("message", ""))
                        hit_time = hit.get("time", current_time * 1000) / 1000.0

                        unique_hit = f"STEX_{range_str}_{sid}_{hit.get('time', 0)}"
                        if unique_hit not in seen_console_hits and range_str:
                            seen_console_hits.add(unique_hit)
                            if len(seen_console_hits) > 2000: seen_console_hits.clear()

                            char, iso = get_flag_and_code(range_str)
                            app_full_name, _ = get_service_info_html(sid, msg)

                            recent_traffic.append({
                                "service": app_full_name,
                                "iso": iso,
                                "flag": char,
                                "number": f"{range_str}XXX",
                                "time": hit_time,
                                "real_range": range_str
                            })
                            new_hits = True

                    if new_hits:
                        recent_traffic[:] = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                        save_local_db()

                    if bot_settings.get("stex_auto", False) and current_time - last_auto_update > 120:
                        last_auto_update = current_time
                        changed = False

                        if "stex_services" not in bot_settings: bot_settings["stex_services"] = {}
                        if "search_countries" not in bot_settings: bot_settings["search_countries"] = []

                        srv_counts = Counter(t["service"].upper() for t in recent_traffic if "real_range" in t)
                        top_srvs = [s for s, c in srv_counts.most_common(6)]

                        for srv in top_srvs:
                            if srv not in bot_settings["stex_services"]:
                                bot_settings["stex_services"][srv] = {}
                                changed = True

                            iso_counts = Counter(t["iso"] for t in recent_traffic if t.get("service", "").upper() == srv and "real_range" in t)
                            top_isos = [i for i, c in iso_counts.most_common(3)]

                            for iso in top_isos:
                                full_country_name = get_flag_info_html(iso, return_full_name=True).title()
                                if full_country_name not in bot_settings["stex_services"][srv]:
                                    bot_settings["stex_services"][srv][full_country_name] = []
                                    changed = True

                                rng_counts = Counter(t["real_range"] for t in recent_traffic if t.get("service", "").upper() == srv and t.get("iso") == iso and "real_range" in t)
                                top_rngs = [r for r, c in rng_counts.most_common(2)]

                                for rng in top_rngs:
                                    if rng not in bot_settings["stex_services"][srv][full_country_name]:
                                        bot_settings["stex_services"][srv][full_country_name].append(rng)
                                        changed = True

                                    country_code = rng[:3]
                                    if country_code not in bot_settings["search_countries"]:
                                        bot_settings["search_countries"].append(country_code)
                                        changed = True

                        services_to_remove = []
                        for srv, countries in list(bot_settings["stex_services"].items()):
                            srv_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and "real_range" in t and current_time - t.get("time", 0) <= 120)
                            if srv_hit < 1:
                                services_to_remove.append(srv)
                                continue

                            countries_to_remove = []
                            for country, ranges in list(countries.items()):
                                c_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and get_flag_info_html(t.get("iso"), return_full_name=True).title() == country and "real_range" in t and current_time - t.get("time", 0) <= 120)
                                if c_hit < 1:
                                    countries_to_remove.append(country)
                                    continue

                                ranges_to_remove = []
                                for rng in ranges:
                                    r_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and t.get("real_range") == rng and current_time - t.get("time", 0) <= 120)
                                    if r_hit < 1:
                                        ranges_to_remove.append(rng)

                                for r in ranges_to_remove:
                                    ranges.remove(r)
                                    changed = True

                            for c in countries_to_remove:
                                del bot_settings["stex_services"][srv][c]
                                changed = True

                        for s in services_to_remove:
                            del bot_settings["stex_services"][s]
                            changed = True

                        if changed:
                            save_db()
        except:
            pass
        time.sleep(10)


# =========================================================
# VOLTX CONSOLE LISTENER
# =========================================================
def voltx_console_listener():
    seen_console_hits = set()
    last_auto_update = time.time()

    while True:
        try:
            if not bot_settings.get("voltx_on", True):
                time.sleep(5)
                continue
            voltx_keys = bot_settings.get("voltx_keys", [])
            if voltx_keys:
                api_key = voltx_keys[0]
                headers = {"mauthapi": api_key}
                res = requests.get(f"{VOLTX_BASE_URL}/console", headers=headers, timeout=10)
                data = res.json()

                if data.get("meta", {}).get("code") == 200 and data.get("data", {}).get("hits"):
                    current_time = time.time()
                    new_hits = False

                    for hit in data["data"]["hits"]:
                        range_str = str(hit.get("range", "")).replace("X", "")
                        if len(range_str) > 9:
                            range_str = range_str[:9]
                        sid = str(hit.get("sid", "Unknown"))
                        msg = str(hit.get("message", ""))
                        hit_time = hit.get("time", current_time * 1000) / 1000.0

                        unique_hit = f"{range_str}_{sid}_{hit.get('time', 0)}"
                        if unique_hit not in seen_console_hits and range_str:
                            seen_console_hits.add(unique_hit)
                            if len(seen_console_hits) > 2000: seen_console_hits.clear()

                            char, iso = get_flag_and_code(range_str)
                            app_full_name, _ = get_service_info_html(sid, msg)

                            recent_traffic.append({
                                "service": app_full_name,
                                "iso": iso,
                                "flag": char,
                                "number": f"{range_str}XXX",
                                "time": hit_time,
                                "real_range": range_str
                            })
                            new_hits = True

                    if new_hits:
                        recent_traffic[:] = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                        save_local_db()

                    if bot_settings.get("voltx_auto", False) and current_time - last_auto_update > 120:
                        last_auto_update = current_time
                        changed = False

                        if "voltx_services" not in bot_settings: bot_settings["voltx_services"] = {}
                        if "voltx_search_countries" not in bot_settings: bot_settings["voltx_search_countries"] = []

                        srv_counts = Counter(t["service"].upper() for t in recent_traffic if "real_range" in t)
                        top_srvs = [s for s, c in srv_counts.most_common(6)]

                        for srv in top_srvs:
                            if srv not in bot_settings["voltx_services"]:
                                bot_settings["voltx_services"][srv] = {}
                                changed = True

                            iso_counts = Counter(t["iso"] for t in recent_traffic if t.get("service", "").upper() == srv and "real_range" in t)
                            top_isos = [i for i, c in iso_counts.most_common(3)]

                            for iso in top_isos:
                                full_country_name = get_flag_info_html(iso, return_full_name=True).title()
                                if full_country_name not in bot_settings["voltx_services"][srv]:
                                    bot_settings["voltx_services"][srv][full_country_name] = []
                                    changed = True

                                rng_counts = Counter(t["real_range"] for t in recent_traffic if t.get("service", "").upper() == srv and t.get("iso") == iso and "real_range" in t)
                                top_rngs = [r for r, c in rng_counts.most_common(2)]

                                for rng in top_rngs:
                                    if rng not in bot_settings["voltx_services"][srv][full_country_name]:
                                        bot_settings["voltx_services"][srv][full_country_name].append(rng)
                                        changed = True

                                    country_code = rng[:3]
                                    if country_code not in bot_settings["voltx_search_countries"]:
                                        bot_settings["voltx_search_countries"].append(country_code)
                                        changed = True

                        services_to_remove = []
                        for srv, countries in list(bot_settings["voltx_services"].items()):
                            srv_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and "real_range" in t and current_time - t.get("time", 0) <= 120)
                            if srv_hit < 1:
                                services_to_remove.append(srv)
                                continue

                            countries_to_remove = []
                            for country, ranges in list(countries.items()):
                                c_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and get_flag_info_html(t.get("iso"), return_full_name=True).title() == country and "real_range" in t and current_time - t.get("time", 0) <= 120)
                                if c_hit < 1:
                                    countries_to_remove.append(country)
                                    continue

                                ranges_to_remove = []
                                for rng in ranges:
                                    r_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and t.get("real_range") == rng and current_time - t.get("time", 0) <= 120)
                                    if r_hit < 1:
                                        ranges_to_remove.append(rng)

                                for r in ranges_to_remove:
                                    ranges.remove(r)
                                    changed = True

                            for c in countries_to_remove:
                                del bot_settings["voltx_services"][srv][c]
                                changed = True

                        for s in services_to_remove:
                            del bot_settings["voltx_services"][s]
                            changed = True

                        if changed:
                            save_db()
        except:
            pass
        time.sleep(10)

# =========================================================
# ZEBRA CONSOLE LISTENER
# =========================================================
def zebra_console_listener():
    last_auto_update = time.time()

    while True:
        try:
            if not bot_settings.get("zebra_on", True):
                time.sleep(5)
                continue
            zebra_keys = bot_settings.get("zebra_keys", [])
            if zebra_keys:
                api_key = zebra_keys[0]
                headers = {"MAuth": api_key}
                res = requests.get(f"{ZEBRA_BASE_URL}/liveaccess", headers=headers, timeout=10)
                data = res.json()

                # liveaccess is grouped by sender: rows[] -> {sender, count, ranges[]}
                if data.get("meta", {}).get("code") == 0 and (data.get("data") or {}).get("rows"):
                    current_time = time.time()

                    # One traffic entry per (sender, range), refreshed on every poll
                    fresh_keys = set()
                    fresh_entries = []
                    for row in data["data"]["rows"]:
                        sid = str(row.get("sender", "Unknown"))
                        app_full_name, _ = get_service_info_html(sid, "")
                        for rng_raw in row.get("ranges", []) or []:
                            range_str = str(rng_raw).upper().replace("X", "")
                            if len(range_str) > 9:
                                range_str = range_str[:9]
                            if not range_str:
                                continue

                            char, iso = get_flag_and_code(range_str)
                            fresh_keys.add((app_full_name, iso, range_str))
                            fresh_entries.append({
                                "service": app_full_name,
                                "iso": iso,
                                "flag": char,
                                "number": f"{range_str}XXX",
                                "time": current_time,
                                "real_range": range_str
                            })

                    recent_traffic[:] = [
                        t for t in recent_traffic
                        if current_time - t.get("time", 0) <= 3600
                        and (t.get("service"), t.get("iso"), t.get("real_range")) not in fresh_keys
                    ]
                    recent_traffic.extend(fresh_entries)
                    save_local_db()

                    if bot_settings.get("zebra_auto", False) and current_time - last_auto_update > 120:
                        last_auto_update = current_time
                        changed = False

                        if "zebra_services" not in bot_settings: bot_settings["zebra_services"] = {}
                        if "zebra_search_countries" not in bot_settings: bot_settings["zebra_search_countries"] = []

                        srv_counts = Counter(t["service"].upper() for t in recent_traffic if "real_range" in t)
                        top_srvs = [s for s, c in srv_counts.most_common(6)]

                        for srv in top_srvs:
                            if srv not in bot_settings["zebra_services"]:
                                bot_settings["zebra_services"][srv] = {}
                                changed = True

                            iso_counts = Counter(t["iso"] for t in recent_traffic if t.get("service", "").upper() == srv and "real_range" in t)
                            top_isos = [i for i, c in iso_counts.most_common(3)]

                            for iso in top_isos:
                                full_country_name = get_flag_info_html(iso, return_full_name=True).title()
                                if full_country_name not in bot_settings["zebra_services"][srv]:
                                    bot_settings["zebra_services"][srv][full_country_name] = []
                                    changed = True

                                rng_counts = Counter(t["real_range"] for t in recent_traffic if t.get("service", "").upper() == srv and t.get("iso") == iso and "real_range" in t)
                                top_rngs = [r for r, c in rng_counts.most_common(2)]

                                for rng in top_rngs:
                                    if rng not in bot_settings["zebra_services"][srv][full_country_name]:
                                        bot_settings["zebra_services"][srv][full_country_name].append(rng)
                                        changed = True

                                    country_code = rng[:3]
                                    if country_code not in bot_settings["zebra_search_countries"]:
                                        bot_settings["zebra_search_countries"].append(country_code)
                                        changed = True

                        services_to_remove = []
                        for srv, countries in list(bot_settings["zebra_services"].items()):
                            srv_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and "real_range" in t and current_time - t.get("time", 0) <= 120)
                            if srv_hit < 1:
                                services_to_remove.append(srv)
                                continue

                            countries_to_remove = []
                            for country, ranges in list(countries.items()):
                                c_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and get_flag_info_html(t.get("iso"), return_full_name=True).title() == country and "real_range" in t and current_time - t.get("time", 0) <= 120)
                                if c_hit < 1:
                                    countries_to_remove.append(country)
                                    continue

                                ranges_to_remove = []
                                for rng in ranges:
                                    r_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and t.get("real_range") == rng and current_time - t.get("time", 0) <= 120)
                                    if r_hit < 1:
                                        ranges_to_remove.append(rng)

                                for r in ranges_to_remove:
                                    ranges.remove(r)
                                    changed = True

                            for c in countries_to_remove:
                                del bot_settings["zebra_services"][srv][c]
                                changed = True

                        for s in services_to_remove:
                            del bot_settings["zebra_services"][s]
                            changed = True

                        if changed:
                            save_db()
        except:
            pass
        time.sleep(30)

# =========================================================
# MK NETWORK CONSOLE LISTENER (Auto Range)
# =========================================================
def mk_console_listener():
    last_auto_update = time.time()
    while True:
        try:
            if not bot_settings.get("mk_auto", False):
                time.sleep(10)
                continue
            mk_keys = bot_settings.get("mk_keys", [])
            if mk_keys:
                api_key = mk_keys[0]
                headers = {"mknetwork-key": api_key}
                res = requests.get("https://mknetworkbd.com/api/v3/public/access_list?limit=100", headers=headers, timeout=10)
                data = res.json()

                if data.get("meta", {}).get("code") == 200 and "data" in data and "items" in data["data"]:
                    current_time = time.time()
                    
                    if current_time - last_auto_update > 60:
                        last_auto_update = current_time
                        changed = False

                        if "mk_services" not in bot_settings: bot_settings["mk_services"] = {}
                        if "mk_search_countries" not in bot_settings: bot_settings["mk_search_countries"] = []

                        # MK Network API তে Service এর নাম থাকে না, তাই সব AVAILABLE নামে অ্যাড হবে
                        sid = "AVAILABLE" 
                        if sid not in bot_settings["mk_services"]:
                            bot_settings["mk_services"][sid] = {}
                            changed = True

                        for item in data["data"]["items"]:
                            rng = str(item.get("range", "")).replace("X", "").replace("x", "")
                            country_name = str(item.get("country", "Unknown")).title()
                            
                            if not rng: continue
                            
                            if country_name not in bot_settings["mk_services"][sid]:
                                bot_settings["mk_services"][sid][country_name] = []
                                changed = True
                            
                            if rng not in bot_settings["mk_services"][sid][country_name]:
                                bot_settings["mk_services"][sid][country_name].append(rng)
                                changed = True
                            
                            country_code = rng[:3]
                            if country_code not in bot_settings["mk_search_countries"]:
                                bot_settings["mk_search_countries"].append(country_code)
                                changed = True
                        
                        if changed:
                            save_db()
        except:
            pass
        time.sleep(60)

# =========================================================
# MK NETWORK RADAR LISTENER (Live Traffic)
# =========================================================
def mk_radar_listener():
    seen_radar_hits = set()
    while True:
        try:
            mk_keys = bot_settings.get("mk_keys", [])
            if mk_keys:
                api_key = mk_keys[0]
                headers = {"mknetwork-key": api_key}
                res = requests.get("https://mknetworkbd.com/api/v3/public/radar?limit=25", headers=headers, timeout=10)
                data = res.json()

                if data.get("meta", {}).get("code") == 200 and "data" in data and "feed" in data["data"]:
                    current_time = time.time()
                    new_hits = False
                    
                    for hit in data["data"]["feed"]:
                        country = hit.get("country", "Unknown")
                        masked_num = hit.get("number", "").replace("+", "")
                        hit_time = hit.get("time", "")
                        
                        unique_hit = f"MK_{country}_{masked_num}_{hit_time}"
                        if unique_hit not in seen_radar_hits and masked_num:
                            seen_radar_hits.add(unique_hit)
                            if len(seen_radar_hits) > 2000: seen_radar_hits.clear()

                            prefix_match = re.match(r'^(\d+)\*', masked_num)
                            range_str = prefix_match.group(1) if prefix_match else masked_num[:4]
                            
                            char, iso = get_flag_and_code(range_str)
                            app_full_name, _ = get_service_info_html("MK Network")

                            recent_traffic.append({
                                "service": app_full_name,
                                "iso": iso,
                                "flag": char,
                                "number": f"{range_str}XXX",
                                "time": current_time,
                                "real_range": range_str
                            })
                            new_hits = True

                    if new_hits:
                        recent_traffic[:] = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                        save_local_db()
        except:
            pass
        time.sleep(15)

# =========================================================
# SCARFACE SMS LISTENER (success-otp)
# =========================================================
def scar_sms_listener():
    while True:
        try:
            scar_keys = bot_settings.get("scar_keys", [])
            for api_key in scar_keys:
                try:
                    headers = {"X-API-Key": api_key}
                    res = requests.get("https://nexaotpservice.com/api/v1/success-otp", headers=headers, timeout=10)
                    resp_data = res.json()

                    if resp_data.get("meta", {}).get("code") == 200 and "data" in resp_data and "otps" in resp_data["data"]:
                        for item in resp_data["data"]["otps"]:
                            num = str(item.get("number", "")).replace("+", "")
                            msg_text = str(item.get("message", ""))
                            otp = extract_otp_code(msg_text) or str(item.get("otp", "CODE"))
                            otp_id = str(item.get("otp_id", otp))

                            app_name = str(item.get("service", "ScarFace Service"))
                            detected_app = detect_service(msg_text)
                            if detected_app: app_name = detected_app

                            unique_id = f"SCAR_{num}_{otp_id}"

                            if unique_id not in processed_otps and num:
                                processed_otps.add(unique_id)
                                if len(processed_otps) > 5000: processed_otps.clear()

                                char, iso = get_flag_and_code(num)
                                app_full_name, prem_app_html = get_service_info_html(app_name, msg_text)
                                current_time = time.time()

                                recent_traffic[:] = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                                recent_traffic.append({"service": app_full_name, "iso": iso, "flag": char, "number": num, "time": current_time})
                                save_local_db()

                                display_num = f"+{num}" if not str(num).startswith("+") else str(num)
                                masked = mask_number(display_num)
                                lang = detect_language(msg_text)

                                lang_name = LANG_MAP.get(lang, "English") if 'LANG_MAP' in globals() else lang.replace("#", "")
                                display_msg = build_group_text(display_num, iso, prem_app_html, lang_name, msg_text)

                                send_to_groups(display_msg, otp, msg_text)

                                owner_id = None
                                clean_api_num = str(num).replace("+", "").replace(" ", "").replace("-", "").strip()

                                for uid, session_data in user_active_sessions.items():
                                    for act_num in session_data.get("nums", []):
                                        act_clean = str(act_num).replace("+", "").replace(" ", "").replace("-", "").strip()
                                        if act_clean == clean_api_num or (len(act_clean) >= 8 and act_clean.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(act_clean[-8:])):
                                            owner_id = uid
                                            break
                                    if owner_id: break

                                if not owner_id:
                                    for scar_n, n_owner in scar_assigned_numbers.items():
                                        clean_scar = str(scar_n).replace("+", "").replace(" ", "").replace("-", "").strip()
                                        if clean_scar == clean_api_num or (len(clean_scar) >= 8 and clean_scar.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(clean_scar[-8:])):
                                            owner_id = n_owner
                                            break

                                if owner_id:
                                    lang_name = LANG_MAP.get(lang, "English") if 'LANG_MAP' in globals() else lang.replace("#", "")
                                    Country_name = iso
                                    for code, fdata in bot_settings.get("premium_flags", {}).items():
                                        if fdata.get("iso") == iso:
                                            Country_name = fdata.get("name", iso)
                                            break
                                            
                                    prem_flag_html = get_flag_info_html(iso)

                                    inbox_raw_text = build_inbox_text(display_num, iso, app_full_name, lang_name, otp)
                                    inbox_msg = inbox_raw_text
                                    inbox_kb = inbox_buttons(otp, msg_text)

                                    reward = float(assigned_number_rates.get(num, bot_settings.get("otp_reward", 0.0)))
                                    if reward_blocked(display_num, app_full_name, msg_text): reward = 0.0
                                    log_otp(owner_id, display_num, app_full_name)
                                    if reward > 0:
                                        update_balance(owner_id, reward)
                                        inbox_msg = build_inbox_text(display_num, iso, app_full_name, lang_name, otp, reward=reward)

                                    send_message(owner_id, inbox_msg, reply_markup={"inline_keyboard": inbox_kb})

                                    if db:
                                        try:
                                            db.collection('users').document(str(owner_id)).update({"total_otps": firestore.Increment(1)})
                                        except:
                                            pass
                except:
                    pass
        except:
            pass
        time.sleep(5)

# =========================================================
# SCARFACE CONSOLE LISTENER (Auto Range)
# =========================================================
def scar_console_listener():
    last_auto_update = time.time()
    while True:
        try:
            if not bot_settings.get("scar_auto", False):
                time.sleep(10)
                continue
            scar_keys = bot_settings.get("scar_keys", [])
            if scar_keys:
                api_key = scar_keys[0]
                headers = {"X-API-Key": api_key}
                res = requests.get("https://nexaotpservice.com/api/v1/liveaccess", headers=headers, timeout=10)
                data = res.json()

                if data.get("meta", {}).get("code") == 200 and "data" in data:
                    current_time = time.time()
                    
                    if current_time - last_auto_update > 60:
                        last_auto_update = current_time
                        changed = False

                        if "scar_services" not in bot_settings: bot_settings["scar_services"] = {}
                        if "scar_search_countries" not in bot_settings: bot_settings["scar_search_countries"] = []

                        for srv_data in data["data"].get("services", []):
                            sid = str(srv_data.get("sid", "UNKNOWN")).upper()
                            ranges = srv_data.get("ranges", [])
                            
                            if not ranges: continue
                            if sid not in bot_settings["scar_services"]:
                                bot_settings["scar_services"][sid] = {}
                                changed = True
                            
                            for rng in ranges:
                                rng = rng.replace("X", "").replace("x", "")
                                if not rng: continue
                                char, iso = get_flag_and_code(rng)
                                full_country_name = get_flag_info_html(iso, return_full_name=True).title()
                                
                                if full_country_name not in bot_settings["scar_services"][sid]:
                                    bot_settings["scar_services"][sid][full_country_name] = []
                                    changed = True
                                
                                if rng not in bot_settings["scar_services"][sid][full_country_name]:
                                    bot_settings["scar_services"][sid][full_country_name].append(rng)
                                    changed = True
                                
                                country_code = rng[:3]
                                if country_code not in bot_settings["scar_search_countries"]:
                                    bot_settings["scar_search_countries"].append(country_code)
                                    changed = True
                        if changed:
                            save_db()
        except:
            pass
        time.sleep(30)

# =========================================================
# ZENEX CONSOLE LISTENER
# =========================================================
def zenex_console_listener():
    last_auto_update = time.time()
    zenex_last_hits = {}

    while True:
        try:
            zenex_keys = bot_settings.get("zenex_keys", [])
            if zenex_keys:
                api_key = zenex_keys[0]
                headers = {"mapikey": api_key}
                res = requests.get(f"{ZENEX_BASE_URL}/v1/active-ranges", headers=headers, timeout=10)
                data = res.json()

                if data.get("success") and "data" in data and "active_ranges" in data["data"]:
                    current_time = time.time()
                    new_hits_added = False

                    for hit in data["data"]["active_ranges"]:
                        range_str = str(hit.get("range", "")).replace("X", "").replace("x", "")
                        sid = str(hit.get("service", "Unknown")).upper()
                        hits_count = int(hit.get("hits", 1))

                        if range_str:
                            char, iso = get_flag_and_code(range_str)
                            app_full_name, _ = get_service_info_html(sid, "")

                            range_key = f"{range_str}_{app_full_name}"
                            prev_hits = zenex_last_hits.get(range_key, 0)

                            if hits_count > prev_hits:
                                new_hits = hits_count - prev_hits
                            else:
                                new_hits = hits_count

                            zenex_last_hits[range_key] = hits_count
                            if new_hits > 150: new_hits = 150

                            for _ in range(new_hits):
                                recent_traffic.append({
                                    "service": app_full_name,
                                    "iso": iso,
                                    "flag": char,
                                    "number": f"{range_str}XXX",
                                    "time": current_time,
                                    "real_range": range_str,
                                    "source": "zenex"
                                })
                                new_hits_added = True

                    if new_hits_added:
                        recent_traffic[:] = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                        save_local_db()

                    if bot_settings.get("zenex_auto", False) and current_time - last_auto_update > 120:
                        last_auto_update = current_time
                        changed = False

                        if "zenex_services" not in bot_settings: bot_settings["zenex_services"] = {}
                        if "zenex_search_countries" not in bot_settings: bot_settings["zenex_search_countries"] = []

                        srv_counts = Counter(t["service"].upper() for t in recent_traffic if t.get("source") == "zenex" and "real_range" in t)
                        top_srvs = [s for s, c in srv_counts.most_common(6)]

                        for srv in top_srvs:
                            if srv not in bot_settings["zenex_services"]:
                                bot_settings["zenex_services"][srv] = {}
                                changed = True

                            iso_counts = Counter(t["iso"] for t in recent_traffic if t.get("service", "").upper() == srv and t.get("source") == "zenex" and "real_range" in t)
                            top_isos = [i for i, c in iso_counts.most_common(3)]

                            for iso in top_isos:
                                full_country_name = get_flag_info_html(iso, return_full_name=True).title()
                                if full_country_name not in bot_settings["zenex_services"][srv]:
                                    bot_settings["zenex_services"][srv][full_country_name] = []
                                    changed = True

                                rng_counts = Counter(t["real_range"] for t in recent_traffic if t.get("service", "").upper() == srv and t.get("iso") == iso and t.get("source") == "zenex" and "real_range" in t)
                                top_rngs = [r for r, c in rng_counts.most_common(2)]

                                for rng in top_rngs:
                                    if rng not in bot_settings["zenex_services"][srv][full_country_name]:
                                        bot_settings["zenex_services"][srv][full_country_name].append(rng)
                                        changed = True

                                    country_code = rng[:3]
                                    if country_code not in bot_settings["zenex_search_countries"]:
                                        bot_settings["zenex_search_countries"].append(country_code)
                                        changed = True

                        services_to_remove = []
                        for srv, countries in list(bot_settings["zenex_services"].items()):
                            srv_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and t.get("source") == "zenex" and "real_range" in t and current_time - t.get("time", 0) <= 120)
                            if srv_hit < 1:
                                services_to_remove.append(srv)
                                continue

                            countries_to_remove = []
                            for country, ranges in list(countries.items()):
                                c_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and get_flag_info_html(t.get("iso"), return_full_name=True).title() == country and t.get("source") == "zenex" and "real_range" in t and current_time - t.get("time", 0) <= 120)
                                if c_hit < 1:
                                    countries_to_remove.append(country)
                                    continue

                                ranges_to_remove = []
                                for rng in ranges:
                                    r_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and t.get("real_range") == rng and t.get("source") == "zenex" and current_time - t.get("time", 0) <= 120)
                                    if r_hit < 1:
                                        ranges_to_remove.append(rng)

                                for r in ranges_to_remove:
                                    ranges.remove(r)
                                    changed = True

                            for c in countries_to_remove:
                                del bot_settings["zenex_services"][srv][c]
                                changed = True

                        for s in services_to_remove:
                            del bot_settings["zenex_services"][s]
                            changed = True

                        if changed:
                            save_db()
        except:
            pass
        time.sleep(10)


# =========================================================
# POLL OTP WITH STATUS (optional, kept for API fallback)
# =========================================================
def poll_otp_with_status(number_id, num_str, owner_id, api_key):
    headers = {"X-API-Key": api_key}
    for _ in range(150):
        try:
            res = requests.get(f"{STEX_BASE_URL}/api/v1/numbers/{number_id}/sms", headers=headers, timeout=10)
            data = res.json()
            if data.get("success") and data.get("otp"):
                otp = str(data["otp"])
                msg_text = data.get("message", f"Your code is {otp}")

                extracted_otp = extract_otp_code(msg_text)
                if extracted_otp and len(extracted_otp) > len(otp):
                    otp = extracted_otp

                app_name = data.get("service", "StexSMS Service")
                detected_app = detect_service(msg_text)
                if detected_app:
                    app_name = detected_app

                unique_id = f"POLL_{number_id}_{otp}"
                if unique_id not in processed_otps:
                    processed_otps.add(unique_id)

                    char, iso = get_flag_and_code(num_str)
                    app_full_name, prem_app_html = get_service_info_html(app_name, msg_text)

                    current_time = time.time()
                    recent_traffic[:] = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                    recent_traffic.append({"service": app_full_name, "iso": iso, "flag": char, "number": num_str, "time": current_time})
                    save_local_db()

                    display_num = f"+{num_str}" if not str(num_str).startswith("+") else str(num_str)
                    masked = mask_number(display_num)
                    lang = detect_language(msg_text)

                    display_msg = build_group_text(display_num, iso, prem_app_html, LANG_MAP.get(lang, "English"), msg_text)

                    send_to_groups(display_msg, otp, msg_text)

                    lang_name = LANG_MAP.get(lang, "English") if 'LANG_MAP' in globals() else lang.replace("#", "")
                    Country_name = iso
                    for code, fdata in bot_settings.get("premium_flags", {}).items():
                        if fdata.get("iso") == iso:
                            Country_name = fdata.get("name", iso)
                            break
                            
                    prem_flag_html = get_flag_info_html(iso)

                    inbox_raw_text = build_inbox_text(display_num, iso, app_full_name, lang_name, otp)
                    inbox_msg = inbox_raw_text
                    inbox_kb = inbox_buttons(otp, msg_text)

                    reward = float(assigned_number_rates.get(num_str, bot_settings.get("otp_reward", 0.0)))
                    if reward_blocked(display_num, app_full_name, msg_text): reward = 0.0
                    log_otp(owner_id, display_num, app_full_name)
                    if reward > 0:
                        update_balance(owner_id, reward)
                        inbox_msg = build_inbox_text(display_num, iso, app_full_name, lang_name, otp, reward=reward)

                    send_message(owner_id, inbox_msg, reply_markup={"inline_keyboard": inbox_kb})

                    if db:
                        try:
                            db.collection('users').document(str(owner_id)).update({"total_otps": firestore.Increment(1)})
                        except:
                            pass
                break
        except:
            pass
        time.sleep(4)


# ======================================================================
#  ADMIN HANDLERS
# ======================================================================
def handle_admin_callback(call, chat_id, msg_id, data):
    """Returns True if handled, False otherwise."""

    # ---------------- ADMIN PANEL ----------------
    if data == "back_to_admin":
        if chat_id in user_states: del user_states[chat_id]
        edit_message(chat_id, msg_id, get_admin_text(), reply_markup=admin_panel_keyboard())
        return True

    if data == "system_settings":
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['gear']} <b>System Settings</b>\nManage advanced bot configurations below:"), reply_markup=system_settings_keyboard())
        return True

    # ---------------- SUBSCRIPTION / EMOJI MODE ----------------
    # ---------------- ADMIN PERMISSIONS (owner only) ----------------
    if data == "perm_list" or data.startswith("perm_"):
        if chat_id != OWNER_ID:
            answer_callback(call["id"], "Owner only", show_alert=True); return True
        admins = [a for a in bot_settings.get("admins", []) if a != OWNER_ID]
        btns = _perm_btns()
        if data == "perm_list":
            kb = [[{"text": f"Admin {a}", "callback_data": f"perm_a_{i}", "style": "primary"}] for i, a in enumerate(admins)]
            kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}])
            msg_t = "🔐 <b>ADMIN PERMISSIONS</b>\n\nSelect an admin to choose which admin buttons he can see and use." if admins else "🔐 <b>ADMIN PERMISSIONS</b>\n\nNo extra admins yet. Add one from Admin Management first."
            edit_message(chat_id, msg_id, render_body_text(msg_t), reply_markup={"inline_keyboard": kb})
            return True
        parts = data.split("_")
        try:
            if parts[1] == "t":
                ai, bi = int(parts[2]), int(parts[3]); uid = str(admins[ai])
                cur = bot_settings.setdefault("admin_perms", {}).get(uid)
                if cur is None: cur = [cb for cb, _ in btns]
                cb = btns[bi][0]
                if cb in cur: cur.remove(cb)
                else: cur.append(cb)
                bot_settings["admin_perms"][uid] = cur; save_db()
            elif parts[1] == "all":
                ai = int(parts[2]); uid = str(admins[ai])
                bot_settings.setdefault("admin_perms", {})[uid] = [cb for cb, _ in btns] if parts[3] == "1" else []
                save_db()
            else:
                ai = int(parts[2])
            adm = admins[ai]
        except Exception:
            answer_callback(call["id"], "Admin not found", show_alert=True); return True
        cur = bot_settings.get("admin_perms", {}).get(str(adm))
        kb, row = [], []
        for bi, (cb, label) in enumerate(btns):
            on = True if cur is None else cb in cur
            row.append({"text": f"{label}: " + ("ON" if on else "OFF"), "callback_data": f"perm_t_{ai}_{bi}", "style": "success" if on else "danger"})
            if len(row) == 2: kb.append(row); row = []
        if row: kb.append(row)
        kb.append([{"text": "All ON", "callback_data": f"perm_all_{ai}_1", "style": "success"}, {"text": "All OFF", "callback_data": f"perm_all_{ai}_0", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "perm_list", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"🔐 <b>Admin {adm}</b>\n\nON = he can see and use the button. OFF = hidden and blocked.\n(Admin Management and this page are always Owner only.)"), reply_markup={"inline_keyboard": kb})
        return True

    # ---------------- TEAM APPLY (admin side) ----------------
    if data == "ta_menu" or data in ("ta_toggle",):
        if data == "ta_toggle":
            bot_settings["ta_on"] = not bot_settings.get("ta_on", True); save_db()
        pend = sum(1 for a in bot_settings.get("team_apps", {}).values() if a.get("status") == "pending")
        kb = [
            [{"text": "Set Telegram Link", "callback_data": "ta_set_tg", "style": "primary"},
             {"text": "Set WhatsApp Number", "callback_data": "ta_set_wa", "style": "primary"}],
            [{"text": "Applications: " + ("ON" if bot_settings.get("ta_on", True) else "OFF"), "callback_data": "ta_toggle", "style": "success" if bot_settings.get("ta_on", True) else "danger"}],
            [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}],
        ]
        edit_message(chat_id, msg_id, render_body_text(
            f"📝 <b>TEAM OWNER APPLY</b>\nTelegram Link: {html.escape(bot_settings.get('ta_tg') or 'not set')}\nWhatsApp: {html.escape(bot_settings.get('ta_wa') or 'not set')}\nPending: {pend}"), reply_markup={"inline_keyboard": kb})
        return True

    if data in ("ta_set_tg", "ta_set_wa"):
        user_states[chat_id] = "wait_ta_tg" if data == "ta_set_tg" else "wait_ta_wa"
        temp_data[chat_id] = {"msg_id": msg_id}
        ask = "Send your Telegram link (https://t.me/yourname)" if data == "ta_set_tg" else "Send your WhatsApp number with country code (example: +8801XXXXXXXXX)"
        edit_message(chat_id, msg_id, render_body_text("✍️ " + ask), reply_markup={"inline_keyboard": [[{"text": "Cancel", "callback_data": "ta_menu", "style": "danger"}]]})
        return True

    if data.startswith("ta_ok_") or data.startswith("ta_no_"):
        if chat_id != OWNER_ID:
            answer_callback(call["id"], "Owner only", show_alert=True); return True
        appid = data[6:]
        app = bot_settings.get("team_apps", {}).get(appid)
        if not app or app.get("status") != "pending":
            answer_callback(call["id"], "Already handled or not found", show_alert=True); return True
        ok = data.startswith("ta_ok_")
        app["status"] = "approved" if ok else "rejected"; save_db()
        edit_reply_markup(chat_id, msg_id, {"inline_keyboard": [[{"text": "✅ Approved" if ok else "❌ Rejected", "callback_data": "ignore", "style": "success" if ok else "danger"}]]})
        if ok:
            send_message(app["uid"], render_body_text("✅ <b>Your Team Owner application is approved!</b>\n\nThe admin will contact you soon with your bot details. Please keep our Telegram and WhatsApp in your contacts."), reply_markup={"inline_keyboard": _ta_contact_kb() + [[{"text": "Close", "callback_data": "close_msg", "style": "danger"}]]})
        else:
            send_message(app["uid"], render_body_text("❌ <b>Your Team Owner application was rejected.</b>\n\nYou can contact the admin if you think this is a mistake."), reply_markup={"inline_keyboard": _ta_contact_kb() + [[{"text": "Close", "callback_data": "close_msg", "style": "danger"}]]})
        return True

    if data == "bct_menu":
        pending_bct.pop(chat_id, None)
        user_states.pop(chat_id, None)
        kb = [
            [{"text": "All Users", "callback_data": "bct_g_all", "style": "primary"},
             {"text": "Balance > 0", "callback_data": "bct_g_balance", "style": "success"}],
            [{"text": "Referrers", "callback_data": "bct_g_referrers", "style": "success"},
             {"text": "Inactive (no OTP yet)", "callback_data": "bct_g_inactive", "style": "danger"}],
            [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}],
        ]
        edit_message(chat_id, msg_id, render_body_text("📢 <b>BROADCAST TOOLS</b>\n\nKader message pathabe? Group select koro:"), reply_markup={"inline_keyboard": kb})
        return True

    if data.startswith("bct_g_"):
        group = data[len("bct_g_"):]
        if group in ("all", "balance", "referrers", "inactive"):
            user_states[chat_id] = "wait_bct_text"
            temp_data[chat_id] = {"group": group, "msg_id": msg_id}
            edit_message(chat_id, msg_id, render_body_text(f"✍️ <b>{group.upper()}</b> group er jonno message likho ar pathao:"),
                         reply_markup={"inline_keyboard": [[{"text": "Cancel", "callback_data": "bct_menu", "style": "danger"}]]})
        return True

    if data.startswith("bct_send_"):
        mins = int(data[len("bct_send_"):])
        pb = pending_bct.pop(chat_id, None)
        if not pb:
            answer_callback(call["id"], "Nothing pending.", show_alert=True); return True
        if mins == 0:
            threading.Thread(target=_run_broadcast, args=(chat_id, pb["group"], pb["text"]), daemon=True).start()
            note = "🚀 Sending now..."
        else:
            tm = threading.Timer(mins * 60, _run_broadcast, args=(chat_id, pb["group"], pb["text"]))
            tm.daemon = True; tm.start()
            note = f"⏰ Scheduled in {mins} minute(s). (Bot restart hole bhule jabe)"
        edit_message(chat_id, msg_id, render_body_text(f"{note}\nGroup: <b>{pb['group']}</b>"),
                     reply_markup={"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "bct_menu", "style": "primary"}]]})
        return True

    if data == "dashboard":
        now = time.time()
        panels = bot_settings.get("panels", [])
        on = [p for p in panels if p.get("status") == "ON"]
        lines = []
        for i, p in enumerate(panels):
            if p.get("status") != "ON": continue
            h = panel_health_state.get((i, p.get("name")), True)
            lines.append(f"{'🟢' if h else '🔴'} {html.escape(str(p.get('name', '')))} ({p.get('type', 'API Panel')})")
        top = {}
        for t in recent_traffic:
            if now - t.get("time", 0) <= 3600:
                top[t.get("service", "?")] = top.get(t.get("service", "?"), 0) + 1
        top_txt = "\n".join(f"• {k}: {v}" for k, v in sorted(top.items(), key=lambda x: -x[1])[:5]) or "• No traffic"
        avail = sum(len(b["numbers"]) for b in number_batches.values())
        dtxt = (f"📊 <b>DASHBOARD</b>\n━━━━━━━━━━━━━━━\n"
                f"👥 Users: {len(all_known_users)}\n"
                f"📱 Free numbers: {avail}\n"
                f"✅ Assigned: {total_assigned_stats}\n"
                f"💸 Pending withdraw: {len(pending_withdrawals)}\n"
                f"🖥 Panels ON: {len(on)}/{len(panels)}\n" + ("\n".join(lines) + "\n" if lines else "") +
                f"\n🔥 <b>Last 1 hour traffic</b>\n{top_txt}\n\n"
                f"✨ Emoji mode: {'Premium' if not premium_off() else 'Non-Premium'}\n"
                f"━━━━━━━━━━━━━━━")
        edit_message(chat_id, msg_id, render_body_text(dtxt), reply_markup={"inline_keyboard": [[{"text": "Refresh", "callback_data": "dashboard", "style": "success"}], [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]})
        return True

    if data == "menu_btn_menu" or data.startswith("mb_t_"):
        if data.startswith("mb_t_"):
            k = data[5:]
            off = bot_settings.setdefault("menu_off", [])
            if k in off: off.remove(k)
            elif k in MENU_KEYS: off.append(k)
            save_db()
        off = bot_settings.get("menu_off", [])
        kb = []
        for k, label in MENU_KEYS.items():
            on = k not in off
            kb.append([{"text": f"{label}: " + ("ON" if on else "OFF"), "callback_data": f"mb_t_{k}", "style": "success" if on else "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "subscription_menu", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("<b>《 MENU BUTTONS 》</b>\n\nUser menu te kon button thakbe ta ON/OFF koro.\n(User der notun keyboard /start dile update hobe)"), reply_markup={"inline_keyboard": kb})
        return True

    if data in ("subscription_menu", "emoji_mode_premium", "emoji_mode_normal", "sub_toggle_direct", "sub_toggle_rate", "sub_toggle_timer", "sub_toggle_table"):
        if data == "sub_toggle_table":
            bot_settings["table_all"] = not bot_settings.get("table_all", True)
            save_db()
        if data == "sub_toggle_timer":
            cyc = [5, 10, 15, 0]
            cur = int(bot_settings.get("num_expire_min", 10))
            bot_settings["num_expire_min"] = cyc[(cyc.index(cur) + 1) % 4] if cur in cyc else 10
            save_db()
        if data == "sub_toggle_direct": bot_settings["direct_country"] = not bot_settings.get("direct_country", False); save_db()
        if data == "sub_toggle_rate": bot_settings["hide_rate"] = not bot_settings.get("hide_rate", False); save_db()
        if data == "emoji_mode_premium": bot_settings["emoji_mode"] = "premium"; save_db()
        elif data == "emoji_mode_normal": bot_settings["emoji_mode"] = "normal"; save_db()
        is_prem = bot_settings.get("emoji_mode", "premium") != "normal"
        txt = ("<b>《 SUBSCRIPTION 》</b>\n\nTelegram Premium emoji mode choose koro:\n\n"
               f"Current: <b>{'PREMIUM' if is_prem else 'NON-PREMIUM'}</b>")
        kb = [
            [{"text": ("✅ " if is_prem else "") + "Premium ON", "callback_data": "emoji_mode_premium", "style": "success" if is_prem else "primary"}],
            [{"text": ("✅ " if not is_prem else "") + "Non-Premium ON", "callback_data": "emoji_mode_normal", "style": "success" if not is_prem else "primary"}],
            [{"text": "Direct Country: " + ("ON" if bot_settings.get("direct_country") else "OFF"), "callback_data": "sub_toggle_direct", "style": "success" if bot_settings.get("direct_country") else "danger"}],
            [{"text": "Hide OTP Rate: " + ("ON" if bot_settings.get("hide_rate") else "OFF"), "callback_data": "sub_toggle_rate", "style": "success" if bot_settings.get("hide_rate") else "danger"}],
            [{"text": "Table Design (All Messages): " + ("ON" if bot_settings.get("table_all", True) else "OFF"), "callback_data": "sub_toggle_table", "style": "success" if bot_settings.get("table_all", True) else "danger"}],
            [{"text": "Number Timer: " + (f"{bot_settings.get('num_expire_min', 10)} min" if bot_settings.get("num_expire_min", 10) else "OFF"), "callback_data": "sub_toggle_timer", "style": "primary"}],
            [{"text": "Menu Buttons ON/OFF", "callback_data": "menu_btn_menu", "style": "primary"}],
            [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}],
        ]
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})
        if data != "subscription_menu":
            answer_callback(call["id"], "✅ Updated", show_alert=False)
        return True

    if data == "dummy_alert":
        answer_callback(call["id"], "This feature will be added later!", show_alert=True)
        return True

    # ---------------- LEADERBOARD ----------------
    if data == "lb_main":
        txt = f"━━━━━━━━━━━━━━━\n《 {PEM['admin']} <b>LEADER BOARD MENU</b> 》\n━━━━━━━━━━━━━━━\n<i>Select a category to view the top performers or history.</i>\n━━━━━━━━━━━━━━━"
        kb = [
            [{"text": "Top Referrers", "icon_custom_emoji_id": "5420145051336485498", "callback_data": "lb_top_refs", "style": "primary"}],
            [{"text": "Top OTP Receivers", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "lb_top_otps", "style": "primary"}],
            [{"text": "Withdrawal History", "icon_custom_emoji_id": "5348469219761626211", "callback_data": "lb_w_history", "style": "success"}],
            [{"text": "Back to Admin", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]
        ]
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})
        return True

    if data.startswith("lb_"):
        sub = data.replace("lb_", "")
        edit_message(chat_id, msg_id, render_body_text("⌛ <i>Fetching Data...</i>"))

        num_map = {"1": "1️⃣", "2": "2️⃣", "3": "3️⃣", "4": "4️⃣", "5": "5️⃣", "6": "6️⃣", "7": "7️⃣", "8": "8️⃣", "9": "9️⃣", "0": "0️⃣"}
        def get_p_num(n): return "".join([num_map.get(c, c) for c in str(n)])

        try:
            if sub == "top_refs":
                title, field, limit, icon = "TOP 5 REFERRERS", "total_refers", 5, PEM.get('user', '👥')
                users = db.collection('users').order_by(field, direction="DESCENDING").limit(limit).stream()
                res_txt = ""
                count = 1
                for u in users:
                    d = u.to_dict()
                    if d.get(field, 0) > 0:
                        p = "└" if count == limit else "├"
                        res_txt += f"{p} {get_p_num(count)} <a href='tg://user?id={u.id}'>{u.id}</a> ➔ <b>{d.get(field,0)}</b>\n"
                        count += 1
                if not res_txt: res_txt = "└ <i>No data found.</i>\n"

            elif sub == "top_otps":
                title, field, limit, icon = "TOP 5 OTP RECEIVERS", "total_otps", 5, PEM.get('msg', '📩')
                users = db.collection('users').order_by(field, direction="DESCENDING").limit(limit).stream()
                res_txt = ""
                count = 1
                for u in users:
                    d = u.to_dict()
                    if d.get(field, 0) > 0:
                        p = "└" if count == limit else "├"
                        res_txt += f"{p} {get_p_num(count)} <a href='tg://user?id={u.id}'>{u.id}</a> ➔ <b>{d.get(field,0)}</b>\n"
                        count += 1
                if not res_txt: res_txt = "└ <i>No data found.</i>\n"

            elif sub == "w_history":
                title, limit, icon = "LAST 10 WITHDRAWALS", 10, PEM.get('money', '💸')
                ws = db.collection('withdrawals').order_by('timestamp', direction="DESCENDING").limit(limit).stream()
                res_txt = ""
                count = 1
                for w in ws:
                    d = w.to_dict()
                    s = str(d.get('status','Pending')).lower()
                    stat_icon = PEM.get('ok','✅') if s in ["approved","success"] else PEM.get('no','❌') if s=="rejected" else "⏳"
                    uid = d.get('user_id','User')
                    p = "└" if count == limit else "├"
                    res_txt += f"{p} {get_p_num(count)} <a href='tg://user?id={uid}'>{uid}</a> ➔ <b>{d.get('amount',0)}৳</b> {stat_icon}\n"
                    count += 1
                if not res_txt: res_txt = "└ <i>No history found.</i>\n"

            final_msg = f"━━━━━━━━━━━━━━━\n{icon} <b>{title}</b>\n━━━━━━━━━━━━━━━\n{res_txt}━━━━━━━━━━━━━━━"
            kb = [[{"text": "Refresh", "icon_custom_emoji_id": "5420155432272438703", "callback_data": data, "style": "success"}, {"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "lb_main", "style": "danger"}]]
            edit_message(chat_id, msg_id, render_body_text(final_msg), reply_markup={"inline_keyboard": kb})

        except Exception as e:
            edit_message(chat_id, msg_id, render_body_text(f"❌ Error: {e}"), reply_markup={"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "lb_main", "style": "danger"}]]})
        return True

    # ---------------- USER MANAGEMENT ----------------
    if data == "user_management":
        edit_message(chat_id, msg_id, get_user_management_text(), reply_markup=user_management_keyboard())
        return True

    if data == "um_manage_balance":
        user_states[chat_id] = "wait_for_um_bal_uid"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the User ID to Manage Balance:"), reply_markup=get_cancel_kb())
        return True

    if data == "um_ban_unban":
        user_states[chat_id] = "wait_for_um_ban_uid"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the User ID to Ban or Unban:"), reply_markup=get_cancel_kb())
        return True

    if data == "um_user_profile":
        user_states[chat_id] = "wait_for_um_prof_uid"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the User ID to View Profile:"), reply_markup=get_cancel_kb())
        return True

    # ---------------- MENU DESIGN ----------------
    if data == "menu_design_list":
        edit_message(chat_id, msg_id, render_body_text(f"🎨 <b>Menu Design Editor</b>\n\nSelect a menu block to edit its Body Text and Inline Buttons. You can use Premium Emojis too!"), reply_markup=menu_design_list_keyboard())
        return True

    if data == "md_reset_defaults":
        bot_settings["custom_messages"] = DEFAULT_CUSTOM_MESSAGES.copy()
        save_db()
        answer_callback(call["id"], "✅ Resetted to Premium Defaults!", show_alert=True)
        return True

    if data.startswith("md_edit_"):
        answer_callback(call["id"])
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        key = data.replace("md_edit_", "")
        cm_text = render_body_text(bot_settings["custom_messages"].get(key, {}).get("text", "..."))
        try:
            edit_message(chat_id, msg_id, render_body_text(f"🎨 <b>Editing: {key.upper()}</b>\n\nPreview of current Text:\n{cm_text}"), reply_markup=menu_edit_options_keyboard(key))
        except:
            pass
        return True

    if data.startswith("md_text_"):
        key = data.replace("md_text_", "")
        user_states[chat_id] = "wait_for_menu_text"
        temp_data[chat_id] = {"msg_id": msg_id, "menu_key": key}
        edit_message(chat_id, msg_id, render_body_text(f"📝 <b>Edit Body: {key.upper()}</b>\n\nSend the new text. You can use Premium Emojis directly here.\n(Use standard HTML like <b>bold</b>, <i>italic</i> for formatting)"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"md_edit_{key}", "style": "danger"}]]})
        return True

    if data.startswith("md_btns_"):
        answer_callback(call["id"])
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        key = data.replace("md_btns_", "")
        try:
            edit_message(chat_id, msg_id, render_body_text(f"⚙️ <b>Edit Inline Buttons: {key.upper()}</b>"), reply_markup=menu_buttons_list_keyboard(key))
        except:
            pass
        return True

    if data.startswith("md_addbtn_"):
        key = data.replace("md_addbtn_", "")
        user_states[chat_id] = "wait_for_menu_btn"
        temp_data[chat_id] = {"msg_id": msg_id, "menu_key": key}
        edit_message(chat_id, msg_id, render_body_text(f"➕ <b>Add Button: {key.upper()}</b>\n\nSend custom button in this format:\n<code>Button Text - https://link.com</code>\n\n<i>(Only normal Emojis supported here!)</i>"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"md_btns_{key}", "style": "danger"}]]})
        return True

    if data.startswith("md_delbtn_"):
        parts = data.split("_")
        key = parts[2]
        b_idx = int(parts[3])
        if b_idx < len(bot_settings["custom_messages"][key]["buttons"]):
            del bot_settings["custom_messages"][key]["buttons"][b_idx]
            save_db()
            answer_callback(call["id"], "✅ Button Deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text(f"⚙️ <b>Edit Inline Buttons: {key.upper()}</b>"), reply_markup=menu_buttons_list_keyboard(key))
        return True

    # ---------------- EMOJI MANAGEMENT ----------------
    if data == "manage_emojis":
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['star']} <b>Premium Emoji Management</b>\n\nUpload your TXT files or manually add them below:"), reply_markup=emoji_settings_keyboard())
        return True

    if data == "up_flags_txt":
        user_states[chat_id] = "wait_for_flag_txt"
        edit_message(chat_id, msg_id, render_body_text("📂 Please upload the <b>Flag Emojis</b> <code>.txt</code> file."), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_emojis", "style": "danger"}]]})
        return True

    if data == "up_apps_txt":
        user_states[chat_id] = "wait_for_app_txt"
        edit_message(chat_id, msg_id, render_body_text("📂 Please upload the <b>Service Apps</b> <code>.txt</code> file."), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_emojis", "style": "danger"}]]})
        return True

    if data == "add_single_emoji":
        user_states[chat_id] = "wait_for_emoji_extract"
        edit_message(chat_id, msg_id, render_body_text("📝 যেকোনো একটি Premium Emoji সেন্ড করুন (যেমন: 🇧🇩 বা 🚫):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_emojis", "style": "danger"}]]})
        return True

    if data == "dl_flags_txt":
        content = generate_emoji_txt("flags")
        if content:
            send_document(chat_id, "Flag_Emojis.txt", content)
            answer_callback(call["id"], "✅ Downloaded!")
        else:
            answer_callback(call["id"], "❌ No Flag Emojis found!", show_alert=True)
        return True

    if data == "dl_apps_txt":
        content = generate_emoji_txt("apps")
        if content:
            send_document(chat_id, "Service_Apps.txt", content)
            answer_callback(call["id"], "✅ Downloaded!")
        else:
            answer_callback(call["id"], "❌ No App Emojis found!", show_alert=True)
        return True

    if data == "del_all_flags":
        bot_settings["premium_flags"] = {}
        save_db()
        answer_callback(call["id"], "✅ All Premium Flags Deleted Successfully!", show_alert=True)
        return True

    # ---------------- BROADCAST + FILE OPS ----------------
    if data == "broadcast_msg":
        user_states[chat_id] = "wait_for_broadcast"
        edit_message(chat_id, msg_id, render_body_text("📢 <b>Broadcast Mode</b>\n\nSend the message you want to broadcast (Text, Photo, Video, File etc)."), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]})
        return True

    if data in ("bc_allow", "bc_deny"):
        pb = pending_broadcasts.pop(chat_id, None)
        if not pb:
            answer_callback(call["id"], "Nothing pending.", show_alert=False)
        elif data == "bc_allow":
            threading.Thread(target=pb["fn"], args=(pb["txt"],)).start()
            edit_message(chat_id, msg_id, render_body_text(f"{PEM['ok']} Broadcast started."))
        else:
            edit_message(chat_id, msg_id, render_body_text(f"{PEM['no']} Broadcast cancelled. Numbers stay in stock."))
        return True

    if data == "upload_num":
        user_states[chat_id] = "wait_for_txt"
        edit_message(chat_id, msg_id, render_body_text("📂 Please upload the numbers in a <b>.txt</b> file."), reply_markup={"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]})
        return True

    if data.startswith("fl_open_"):
        b_id = data[len("fl_open_"):]
        if b_id not in number_batches:
            answer_callback(call["id"], "File not found", show_alert=True); return True
        edit_message(chat_id, msg_id, render_body_text(file_detail_text(b_id)), reply_markup=file_detail_kb(b_id))
        return True

    if data.startswith("fl_toggle_"):
        b_id = data[len("fl_toggle_"):]
        if b_id in number_batches:
            number_batches[b_id]["stopped"] = not number_batches[b_id].get("stopped", False)
            save_db()
            edit_message(chat_id, msg_id, render_body_text(file_detail_text(b_id)), reply_markup=file_detail_kb(b_id))
            answer_callback(call["id"], "⏸ Stopped" if number_batches[b_id]["stopped"] else "▶️ Resumed", show_alert=False)
        return True

    if data.startswith("fl_view_"):
        b_id = data[len("fl_view_"):]
        b = number_batches.get(b_id)
        if b:
            lines = [n["num"] + ("  [used]" if n.get("used_by") else "") for n in b["numbers"]]
            send_document(chat_id, f"{b.get('filename', 'numbers')}.txt", ("\n".join(lines) or "empty").encode("utf-8"))
            answer_callback(call["id"], "📄 Sent", show_alert=False)
        return True

    if data.startswith("fl_delask_"):
        b_id = data[len("fl_delask_"):]
        edit_message(chat_id, msg_id, render_body_text("⚠️ <b>Delete this file permanently?</b>\n\n" + file_detail_text(b_id)),
                     reply_markup={"inline_keyboard": [[{"text": "Yes, Delete", "callback_data": f"del_b_{b_id}", "style": "danger"},
                                                        {"text": "No", "callback_data": f"fl_open_{b_id}", "style": "success"}]]})
        return True

    if data.startswith("fl_edit_"):
        _, _, field, b_id = data.split("_", 3)
        if b_id in number_batches and field in ("service", "country", "rate", "filename", "noreward"):
            user_states[chat_id] = "wait_fl_edit"
            temp_data[chat_id] = {"b_id": b_id, "field": field, "msg_id": msg_id}
            if field == "noreward":
                cur = ", ".join(number_batches[b_id].get("no_reward_apps") or []) or "None"
                hint = "\nExample: <code>TIKTOK, FACEBOOK</code>  (send <code>-</code> to clear)"
            else:
                cur = number_batches[b_id].get(field, ""); hint = ""
            edit_message(chat_id, msg_id, render_body_text(f"✏️ Send new <b>{'no-reward apps' if field == 'noreward' else field}</b>\nCurrent: <code>{html.escape(str(cur))}</code>{hint}"),
                         reply_markup={"inline_keyboard": [[{"text": "Cancel", "callback_data": f"fl_open_{b_id}", "style": "danger"}]]})
        return True

    if data == "delete_files":
        kb = []
        for b_id, b_data in number_batches.items():
            kb.append([{"text": f"{'⏸ ' if b_data.get('stopped') else ''}{b_data['filename']} ({len(b_data['numbers'])})", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"fl_open_{b_id}", "style": "primary"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "primary"}])
        txt = "📁 Select a file (view / edit / stop / delete):" if len(kb) > 1 else f"{PEM['no']} No files found."
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})
        return True

    if data.startswith("del_b_"):
        b_id = data.split("del_b_")[1]
        if b_id in number_batches:
            del number_batches[b_id]
            save_db()
            answer_callback(call["id"], "✅ File deleted!", show_alert=True)
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "delete_files", "id": call["id"]}, chat_id, msg_id, "delete_files")
        return True

    if data == "show_used":
        kb = {"inline_keyboard": [[{"text": "Download TXT", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_used", "style": "primary"}], [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]}
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['ok']} <b>Total Used Numbers:</b> {len(used_numbers_list)}"), reply_markup=kb)
        return True

    if data == "last_otps":
        kb = {"inline_keyboard": [[{"text": "Refresh", "callback_data": "last_otps", "style": "success"},
                                   {"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]}
        edit_message(chat_id, msg_id, build_last_otps_text(25), reply_markup=kb)
        answer_callback(call["id"], "")
        return True

    if data == "show_unused":
        unused_count = sum(len(b["numbers"]) for b in number_batches.values())
        kb = {"inline_keyboard": [[{"text": "Download TXT", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_unused", "style": "primary"}], [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]}
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['rocket']} <b>Total Unused Numbers:</b> {unused_count}"), reply_markup=kb)
        return True

    if data == "dl_used":
        if not used_numbers_list:
            answer_callback(call["id"], "❌ No used numbers found!", show_alert=True)
            return True
        content = "\n".join(used_numbers_list).encode('utf-8')
        send_document(chat_id, "used_numbers.txt", content)
        answer_callback(call["id"])
        return True

    if data == "dl_unused":
        unused_list = [n["num"] for b in number_batches.values() for n in b["numbers"]]
        if not unused_list:
            answer_callback(call["id"], "❌ No unused numbers found!", show_alert=True)
            return True
        content = "\n".join(unused_list).encode('utf-8')
        send_document(chat_id, "unused_numbers.txt", content)
        answer_callback(call["id"])
        return True

    # ---------------- TEST MESSAGE FLOW ----------------
    if data == "test_message_flow":
        user_states[chat_id] = "wait_for_test_service"
        temp_data[chat_id] = {}
        edit_message(chat_id, msg_id, render_body_text("🧪 <b>Test Mode</b>\n\n📝 Send the Service Name (e.g., IG):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]]})
        return True
        
    # ---------------- STEXSMS CONTROL ----------------
    if data == "stex_control":
        edit_message(chat_id, msg_id, render_body_text(f"🌐 <b>StexSMS Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('stex_keys', []))}\nManage your StexSMS API Keys below:"), reply_markup=stex_control_keyboard())
        return True

    if data == "toggle_stex_auto":
        bot_settings["stex_auto"] = not bot_settings.get("stex_auto", False)
        save_db()
        edit_message(chat_id, msg_id, render_body_text(f"🌐 <b>StexSMS Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('stex_keys', []))}\nManage your StexSMS API Keys below:"), reply_markup=stex_control_keyboard())
        answer_callback(call["id"], f"✅ Stex Auto Range is now {'ON' if bot_settings['stex_auto'] else 'OFF'}!", show_alert=False)
        return True

    if data == "add_stex_key":
        user_states[chat_id] = "wait_for_add_stex_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new StexSMS API Key (e.g. nxa_...):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "stex_control", "style": "danger"}]]})
        return True

    if data == "view_stex_keys":
        kb = []
        for idx, key in enumerate(bot_settings.get("stex_keys", [])):
            safe_name = key[:10] + "..." if len(key) > 10 else key
            kb.append([{"text": f"Delete {safe_name}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_nxa_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "stex_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 <b>Select StexSMS Key to Delete:</b>"), reply_markup={"inline_keyboard": kb})
        return True

    if data.startswith("del_nxa_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("stex_keys", [])):
            del bot_settings["stex_keys"][idx]
            save_db()
            answer_callback(call["id"], "✅ StexSMS Key Deleted!", show_alert=True)
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_stex_keys", "id": call["id"]}, chat_id, msg_id, "view_stex_keys")
        return True

    if data == "stex_search_country":
        kb = []
        for idx, c in enumerate(bot_settings.get("search_countries", [])):
            kb.append([{"text": f"Delete {c}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_sc_{idx}", "style": "danger"}])
        kb.append([{"text": "Add Country Code", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_search_country", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "stex_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🌍 <b>Allowed Search Countries:</b>\nOnly these country codes will be allowed in Search Number."), reply_markup={"inline_keyboard": kb})
        return True

    if data == "add_search_country":
        user_states[chat_id] = "wait_for_add_sc"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Country Code (e.g. 880 or 92):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "stex_search_country", "style": "danger"}]]})
        return True

    if data.startswith("del_sc_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("search_countries", [])):
            del bot_settings["search_countries"][idx]
            save_db()
            answer_callback(call["id"], "✅ Country Deleted!", show_alert=True)
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "stex_search_country", "id": call["id"]}, chat_id, msg_id, "stex_search_country")
        return True

    # ---------------- STEX SERVICES ----------------
    if data == "manage_stex_srv":
        kb = []
        srvs = bot_settings.get("stex_services", {})
        apps_db = bot_settings.get("premium_apps", {})
        for srv in srvs:
            emoji_id = "5257969839313526622"
            for app_key, app_data in apps_db.items():
                if srv.upper() == app_key or srv.upper() in app_key or app_key in srv.upper():
                    if "id" in app_data:
                        emoji_id = app_data["id"]
                        break
            kb.append([{"text": f"{srv}", "icon_custom_emoji_id": emoji_id, "callback_data": f"nx_srv_{srv}", "style": "primary"}])
        kb.append([{"text": "Add New Service", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "nx_add_srv", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "stex_control", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text("📦 <b>StexSMS Services Manager</b>\nManage your API-based dynamic services below:"), reply_markup={"inline_keyboard": kb})
        return True

    if data == "nx_add_srv":
        user_states[chat_id] = "wait_nx_srv_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Enter Service Name (e.g. TELEGRAM):"), reply_markup=get_cancel_kb())
        return True

    if data.startswith("nx_srv_"):
        srv = data.replace("nx_srv_", "")
        kb = []
        countries = bot_settings["stex_services"].get(srv, {})
        flags_db = bot_settings.get("premium_flags", {})
        for c in countries:
            emoji_id = "5780471598922337683"
            for flag_code, flag_data in flags_db.items():
                iso = flag_data.get("iso", "").upper()
                name = flag_data.get("name", "").upper()
                if c.upper() == iso or c.upper() == name or c.upper() in name or name in c.upper():
                    if "id" in flag_data:
                        emoji_id = flag_data["id"]
                        break
            kb.append([{"text": f"{c} ({len(countries[c])} Ranges)", "icon_custom_emoji_id": emoji_id, "callback_data": f"nx_cnt_{srv}_{c}", "style": "primary"}])
        kb.append([{"text": "Add Country", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"nx_add_cnt_{srv}", "style": "success"}])
        kb.append([{"text": "Delete Service", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"nx_del_srv_{srv}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_stex_srv", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📂 <b>Service: {srv}</b>\nManage countries for this service:"), reply_markup={"inline_keyboard": kb})
        return True

    if data.startswith("nx_add_cnt_"):
        srv = data.replace("nx_add_cnt_", "")
        user_states[chat_id] = "wait_nx_cnt_name"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv}
        edit_message(chat_id, msg_id, render_body_text(f"🌍 Enter Country Name for <b>{srv}</b> (e.g. BD, INDIA):"), reply_markup=get_cancel_kb())
        return True

    if data.startswith("nx_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        ranges = bot_settings["stex_services"][srv].get(cnt, [])
        kb = []
        row = []
        for r in ranges:
            row.append({"text": f"Delete {r}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"nx_dr_{srv}_{cnt}_{r}", "style": "danger"})
            if len(row) == 2:
                kb.append(row)
                row = []
        if row: kb.append(row)
        kb.append([{"text": "Add Range", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"nx_addr_{srv}_{cnt}", "style": "success"}])
        kb.append([{"text": "Delete Entire Country", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"nx_del_cnt_{srv}_{cnt}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"nx_srv_{srv}", "style": "primary"}])
        txt = f"📍 <b>Service: {srv} | Country: {cnt}</b>\n\n<b>Total Ranges:</b> {len(ranges)}\n<i>Click on a range below to delete it, or add a new one.</i>"
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})
        return True

    if data.startswith("nx_addr_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        user_states[chat_id] = "wait_nx_addr"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Send the new Range for <b>{cnt}</b> (e.g. 88017):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"nx_cnt_{srv}_{cnt}", "style": "danger"}]]})
        return True

    if data.startswith("nx_dr_"):
        parts = data.split("_")
        srv, cnt, rng = parts[2], parts[3], parts[4]
        if rng in bot_settings["stex_services"].get(srv, {}).get(cnt, []):
            bot_settings["stex_services"][srv][cnt].remove(rng)
            save_db()
            answer_callback(call["id"], f"✅ Range {rng} deleted!", show_alert=True)
        handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"nx_cnt_{srv}_{cnt}", "id": call["id"]}, chat_id, msg_id, f"nx_cnt_{srv}_{cnt}")
        return True

    if data.startswith("nx_del_srv_"):
        srv = data.replace("nx_del_srv_", "")
        if srv in bot_settings["stex_services"]: del bot_settings["stex_services"][srv]
        save_db()
        handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_stex_srv", "id": call["id"]}, chat_id, msg_id, "manage_stex_srv")
        return True

    if data.startswith("nx_del_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[3], parts[4]
        if cnt in bot_settings["stex_services"].get(srv, {}): del bot_settings["stex_services"][srv][cnt]
        save_db()
        handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"nx_srv_{srv}", "id": call["id"]}, chat_id, msg_id, f"nx_srv_{srv}")
        return True

    # ---------------- VOLTX CONTROL ----------------
    if data == "voltx_control":
        edit_message(chat_id, msg_id, render_body_text(f"⚡ <b>Voltx Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('voltx_keys', []))}\nManage your Voltx API Keys below:"), reply_markup=voltx_control_keyboard())
        return True

    if data == "toggle_voltx_auto":
        bot_settings["voltx_auto"] = not bot_settings.get("voltx_auto", False)
        save_db()
        edit_message(chat_id, msg_id, render_body_text(f"⚡ <b>Voltx Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('voltx_keys', []))}\nManage your Voltx API Keys below:"), reply_markup=voltx_control_keyboard())
        answer_callback(call["id"], f"✅ Voltx Auto Range is now {'ON' if bot_settings['voltx_auto'] else 'OFF'}!", show_alert=False)
        return True

    if data == "add_voltx_key":
        user_states[chat_id] = "wait_for_add_voltx_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new Voltx API Key:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "voltx_control", "style": "danger"}]]})
        return True

    if data == "view_voltx_keys":
        kb = []
        for idx, key in enumerate(bot_settings.get("voltx_keys", [])):
            safe_name = key[:10] + "..." if len(key) > 10 else key
            kb.append([{"text": f"Delete {safe_name}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_vtx_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "voltx_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 <b>Select Voltx Key to Delete:</b>"), reply_markup={"inline_keyboard": kb})
        return True

    if data.startswith("del_vtx_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("voltx_keys", [])):
            del bot_settings["voltx_keys"][idx]
            save_db()
            answer_callback(call["id"], "✅ Voltx Key Deleted!", show_alert=True)
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_voltx_keys", "id": call["id"]}, chat_id, msg_id, "view_voltx_keys")
        return True

    if data == "voltx_search_country":
        kb = []
        for idx, c in enumerate(bot_settings.get("voltx_search_countries", [])):
            kb.append([{"text": f"Delete {c}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_vsc_{idx}", "style": "danger"}])
        kb.append([{"text": "Add Country Code", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_voltx_search_country", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "voltx_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🌍 <b>Voltx Allowed Ranges:</b>\nOnly these ranges/codes will be allowed in Voltx Search Number."), reply_markup={"inline_keyboard": kb})
        return True

    if data == "add_voltx_search_country":
        user_states[chat_id] = "wait_for_add_vsc"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Voltx Range Code (e.g. 26134):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "voltx_search_country", "style": "danger"}]]})
        return True

    if data.startswith("del_vsc_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("voltx_search_countries", [])):
            del bot_settings["voltx_search_countries"][idx]
            save_db()
            answer_callback(call["id"], "✅ Voltx Range Deleted!", show_alert=True)
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "voltx_search_country", "id": call["id"]}, chat_id, msg_id, "voltx_search_country")
        return True

    # ---------------- VOLTX SERVICES ----------------
    if data == "manage_voltx_srv":
        kb = []
        srvs = bot_settings.get("voltx_services", {})
        apps_db = bot_settings.get("premium_apps", {})
        for srv in srvs:
            emoji_id = "5257969839313526622"
            for app_key, app_data in apps_db.items():
                if srv.upper() == app_key or srv.upper() in app_key or app_key in srv.upper():
                    if "id" in app_data: emoji_id = app_data["id"]; break
            kb.append([{"text": f"{srv}", "icon_custom_emoji_id": emoji_id, "callback_data": f"vx_srv_{srv}", "style": "primary"}])
        kb.append([{"text": "Add New Service", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "vx_add_srv", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "voltx_control", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text("⚡ <b>Voltx Services Manager</b>\nManage your API-based dynamic services below:"), reply_markup={"inline_keyboard": kb})
        return True

    if data == "vx_add_srv":
        user_states[chat_id] = "wait_vx_srv_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Enter Service Name (e.g. TELEGRAM):"), reply_markup=get_cancel_kb())
        return True

    if data.startswith("vx_srv_"):
        srv = data.replace("vx_srv_", "")
        kb = []
        countries = bot_settings["voltx_services"].get(srv, {})
        flags_db = bot_settings.get("premium_flags", {})
        for c in countries:
            emoji_id = "5780471598922337683"
            for flag_code, flag_data in flags_db.items():
                iso = flag_data.get("iso", "").upper()
                name = flag_data.get("name", "").upper()
                if c.upper() == iso or c.upper() == name or c.upper() in name or name in c.upper():
                    if "id" in flag_data: emoji_id = flag_data["id"]; break
            kb.append([{"text": f"{c} ({len(countries[c])} Ranges)", "icon_custom_emoji_id": emoji_id, "callback_data": f"vx_cnt_{srv}_{c}", "style": "primary"}])
        kb.append([{"text": "Add Country", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"vx_add_cnt_{srv}", "style": "success"}])
        kb.append([{"text": "Delete Service", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"vx_del_srv_{srv}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_voltx_srv", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📂 <b>Service: {srv}</b>\nManage countries for this service:"), reply_markup={"inline_keyboard": kb})
        return True

    if data.startswith("vx_add_cnt_"):
        srv = data.replace("vx_add_cnt_", "")
        user_states[chat_id] = "wait_vx_cnt_name"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv}
        edit_message(chat_id, msg_id, render_body_text(f"🌍 Enter Country Name for <b>{srv}</b> (e.g. BD, INDIA):"), reply_markup=get_cancel_kb())
        return True

    if data.startswith("vx_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        ranges = bot_settings["voltx_services"][srv].get(cnt, [])
        kb = []
        row = []
        for r in ranges:
            row.append({"text": f"Delete {r}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"vx_dr_{srv}_{cnt}_{r}", "style": "danger"})
            if len(row) == 2:
                kb.append(row); row = []
        if row: kb.append(row)
        kb.append([{"text": "Add Range", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"vx_addr_{srv}_{cnt}", "style": "success"}])
        kb.append([{"text": "Delete Entire Country", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"vx_del_cnt_{srv}_{cnt}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"vx_srv_{srv}", "style": "primary"}])
        txt = f"📍 <b>Service: {srv} | Country: {cnt}</b>\n\n<b>Total Ranges:</b> {len(ranges)}"
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})
        return True

    if data.startswith("vx_addr_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        user_states[chat_id] = "wait_vx_addr"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Send the new Range for <b>{cnt}</b> (e.g. 26134):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"vx_cnt_{srv}_{cnt}", "style": "danger"}]]})
        return True

    if data.startswith("vx_dr_"):
        parts = data.split("_")
        srv, cnt, rng = parts[2], parts[3], parts[4]
        if rng in bot_settings["voltx_services"].get(srv, {}).get(cnt, []):
            bot_settings["voltx_services"][srv][cnt].remove(rng)
            save_db()
            answer_callback(call["id"], f"✅ Range {rng} deleted!", show_alert=True)
        handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"vx_cnt_{srv}_{cnt}", "id": call["id"]}, chat_id, msg_id, f"vx_cnt_{srv}_{cnt}")
        return True

    if data.startswith("vx_del_srv_"):
        srv = data.replace("vx_del_srv_", "")
        if srv in bot_settings["voltx_services"]: del bot_settings["voltx_services"][srv]
        save_db()
        handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_voltx_srv", "id": call["id"]}, chat_id, msg_id, "manage_voltx_srv")
        return True

    if data.startswith("vx_del_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[3], parts[4]
        if cnt in bot_settings["voltx_services"].get(srv, {}): del bot_settings["voltx_services"][srv][cnt]
        save_db()
        handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"vx_srv_{srv}", "id": call["id"]}, chat_id, msg_id, f"vx_srv_{srv}")
        return True
    
    # ---------------- ZENEX CONTROL ----------------
    if data == "zenex_control":
        edit_message(chat_id, msg_id, render_body_text(f"💠 <b>Zenex Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('zenex_keys', []))}\nManage your Zenex API Keys below:"), reply_markup=zenex_control_keyboard())
        return True

    if data == "toggle_zenex_auto":
        bot_settings["zenex_auto"] = not bot_settings.get("zenex_auto", False)
        save_db()
        edit_message(chat_id, msg_id, render_body_text(f"💠 <b>Zenex Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('zenex_keys', []))}\nManage your Zenex API Keys below:"), reply_markup=zenex_control_keyboard())
        answer_callback(call["id"], f"✅ Zenex Auto Range is now {'ON' if bot_settings['zenex_auto'] else 'OFF'}!", show_alert=False)
        return True

    if data == "add_zenex_key":
        user_states[chat_id] = "wait_for_add_zenex_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new Zenex API Key:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zenex_control", "style": "danger"}]]})
        return True

    if data == "view_zenex_keys":
        kb = []
        for idx, key in enumerate(bot_settings.get("zenex_keys", [])):
            safe_name = key[:10] + "..." if len(key) > 10 else key
            kb.append([{"text": f"Delete {safe_name}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_znx_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zenex_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 <b>Select Zenex Key to Delete:</b>"), reply_markup={"inline_keyboard": kb})
        return True

    if data.startswith("del_znx_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("zenex_keys", [])):
            del bot_settings["zenex_keys"][idx]
            save_db()
            answer_callback(call["id"], "✅ Zenex Key Deleted!", show_alert=True)
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_zenex_keys", "id": call["id"]}, chat_id, msg_id, "view_zenex_keys")
        return True

    if data == "zenex_search_country":
        kb = []
        for idx, c in enumerate(bot_settings.get("zenex_search_countries", [])):
            kb.append([{"text": f"Delete {c}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_zsc_{idx}", "style": "danger"}])
        kb.append([{"text": "Add Country Code", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_zenex_search_country", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zenex_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🌍 <b>Zenex Allowed Ranges:</b>\nOnly these codes will be allowed in Zenex Search Number."), reply_markup={"inline_keyboard": kb})
        return True

    if data == "add_zenex_search_country":
        user_states[chat_id] = "wait_for_add_zsc"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Zenex Range Code (e.g. 447):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zenex_search_country", "style": "danger"}]]})
        return True

    if data.startswith("del_zsc_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("zenex_search_countries", [])):
            del bot_settings["zenex_search_countries"][idx]
            save_db()
            answer_callback(call["id"], "✅ Zenex Range Deleted!", show_alert=True)
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "zenex_search_country", "id": call["id"]}, chat_id, msg_id, "zenex_search_country")
        return True

    if data == "manage_zenex_srv":
        kb = []
        for srv in bot_settings.get("zenex_services", {}):
            kb.append([{"text": f"{srv}", "icon_custom_emoji_id": "5257969839313526622", "callback_data": f"zx_srv_{srv}", "style": "primary"}])
        kb.append([{"text": "Add New Service", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "zx_add_srv", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zenex_control", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text("💠 <b>Zenex Services Manager</b>\nManage your API-based manual services below:"), reply_markup={"inline_keyboard": kb})
        return True

    if data == "zx_add_srv":
        user_states[chat_id] = "wait_zx_srv_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Enter Service Name (e.g. TELEGRAM):"), reply_markup=get_cancel_kb())
        return True

    if data.startswith("zx_srv_"):
        srv = data.replace("zx_srv_", "")
        kb = []
        for c in bot_settings.get("zenex_services", {}).get(srv, {}):
            kb.append([{"text": f"{c} ({len(bot_settings['zenex_services'][srv][c])} Ranges)", "icon_custom_emoji_id": "5780471598922337683", "callback_data": f"zx_cnt_{srv}_{c}", "style": "primary"}])
        kb.append([{"text": "Add Country", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"zx_add_cnt_{srv}", "style": "success"}])
        kb.append([{"text": "Delete Service", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"zx_del_srv_{srv}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_zenex_srv", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📂 <b>Service: {srv}</b>\nManage countries for this service:"), reply_markup={"inline_keyboard": kb})
        return True

    if data.startswith("zx_add_cnt_"):
        srv = data.replace("zx_add_cnt_", "")
        user_states[chat_id] = "wait_zx_cnt_name"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv}
        edit_message(chat_id, msg_id, render_body_text(f"🌍 Enter Country Name for <b>{srv}</b> (e.g. UK, USA):"), reply_markup=get_cancel_kb())
        return True

    if data.startswith("zx_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        ranges = bot_settings["zenex_services"][srv].get(cnt, [])
        kb, row = [], []
        for r in ranges:
            row.append({"text": f"Delete {r}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"zx_dr_{srv}_{cnt}_{r}", "style": "danger"})
            if len(row) == 2: kb.append(row); row = []
        if row: kb.append(row)
        kb.append([{"text": "Add Range", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"zx_addr_{srv}_{cnt}", "style": "success"}])
        kb.append([{"text": "Delete Entire Country", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"zx_del_cnt_{srv}_{cnt}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"zx_srv_{srv}", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📍 <b>Service: {srv} | Country: {cnt}</b>\n\n<b>Total Ranges:</b> {len(ranges)}"), reply_markup={"inline_keyboard": kb})
        return True

    if data.startswith("zx_addr_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        user_states[chat_id] = "wait_zx_addr"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Send the new Range for <b>{cnt}</b> (e.g. 4473845XXX):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"zx_cnt_{srv}_{cnt}", "style": "danger"}]]})
        return True

    if data.startswith("zx_dr_"):
        parts = data.split("_")
        srv, cnt, rng = parts[2], parts[3], parts[4]
        if rng in bot_settings["zenex_services"].get(srv, {}).get(cnt, []):
            bot_settings["zenex_services"][srv][cnt].remove(rng)
            save_db()
            answer_callback(call["id"], f"✅ Range {rng} deleted!", show_alert=True)
        handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"zx_cnt_{srv}_{cnt}", "id": call["id"]}, chat_id, msg_id, f"zx_cnt_{srv}_{cnt}")
        return True

    if data.startswith("zx_del_srv_"):
        srv = data.replace("zx_del_srv_", "")
        if srv in bot_settings["zenex_services"]: del bot_settings["zenex_services"][srv]
        save_db()
        handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_zenex_srv", "id": call["id"]}, chat_id, msg_id, "manage_zenex_srv")
        return True

    if data.startswith("zx_del_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[3], parts[4]
        if cnt in bot_settings["zenex_services"].get(srv, {}): del bot_settings["zenex_services"][srv][cnt]
        save_db()
        handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"zx_srv_{srv}", "id": call["id"]}, chat_id, msg_id, f"zx_srv_{srv}")
        return True

    # ---------------- ZEBRA CONTROL ----------------
    if data == "zebra_control":
        edit_message(chat_id, msg_id, render_body_text(f"🦓 <b>Zebra Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('zebra_keys', []))}\nManage your Zebra API Keys below:"), reply_markup=zebra_control_keyboard())
        return True

    if data == "toggle_zebra_auto":
        bot_settings["zebra_auto"] = not bot_settings.get("zebra_auto", False)
        save_db()
        edit_message(chat_id, msg_id, render_body_text(f"🦓 <b>Zebra Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('zebra_keys', []))}\nManage your Zebra API Keys below:"), reply_markup=zebra_control_keyboard())
        answer_callback(call["id"], f"✅ Zebra Auto Range is now {'ON' if bot_settings['zebra_auto'] else 'OFF'}!", show_alert=False)
        return True

    if data == "add_zebra_key":
        user_states[chat_id] = "wait_for_add_zebra_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new Zebra API Key:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zebra_control", "style": "danger"}]]})
        return True

    if data == "view_zebra_keys":
        kb = []
        for idx, key in enumerate(bot_settings.get("zebra_keys", [])):
            safe_name = key[:10] + "..." if len(key) > 10 else key
            kb.append([{"text": f"Delete {safe_name}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_zbr_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zebra_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 <b>Select Zebra Key to Delete:</b>"), reply_markup={"inline_keyboard": kb})
        return True

    if data.startswith("del_zbr_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("zebra_keys", [])):
            del bot_settings["zebra_keys"][idx]
            save_db()
            answer_callback(call["id"], "✅ Zebra Key Deleted!", show_alert=True)
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_zebra_keys", "id": call["id"]}, chat_id, msg_id, "view_zebra_keys")
        return True

    if data == "zebra_search_country":
        kb = []
        for idx, c in enumerate(bot_settings.get("zebra_search_countries", [])):
            kb.append([{"text": f"Delete {c}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_msc_{idx}", "style": "danger"}])
        kb.append([{"text": "Add Country Code", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_zebra_search_country", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zebra_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🌍 <b>Zebra Allowed Ranges:</b>\nOnly these codes will be allowed in Zebra Search Number."), reply_markup={"inline_keyboard": kb})
        return True

    if data == "add_zebra_search_country":
        user_states[chat_id] = "wait_for_add_msc"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Zebra Range Code (e.g. 447):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zebra_search_country", "style": "danger"}]]})
        return True

    if data.startswith("del_msc_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("zebra_search_countries", [])):
            del bot_settings["zebra_search_countries"][idx]
            save_db()
            answer_callback(call["id"], "✅ Zebra Range Deleted!", show_alert=True)
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "zebra_search_country", "id": call["id"]}, chat_id, msg_id, "zebra_search_country")
        return True

    if data == "manage_zebra_srv":
        kb = []
        for srv in bot_settings.get("zebra_services", {}):
            kb.append([{"text": f"{srv}", "icon_custom_emoji_id": "5257969839313526622", "callback_data": f"zbr_srv_{srv}", "style": "primary"}])
        kb.append([{"text": "Add New Service", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "zbr_add_srv", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zebra_control", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text("🦓 <b>Zebra Services Manager</b>\nManage your API-based manual services below:"), reply_markup={"inline_keyboard": kb})
        return True

    if data == "zbr_add_srv":
        user_states[chat_id] = "wait_zbr_srv_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Enter Service Name (e.g. TELEGRAM):"), reply_markup=get_cancel_kb())
        return True

    if data.startswith("zbr_srv_"):
        srv = data.replace("zbr_srv_", "")
        kb = []
        for c in bot_settings.get("zebra_services", {}).get(srv, {}):
            kb.append([{"text": f"{c} ({len(bot_settings['zebra_services'][srv][c])} Ranges)", "icon_custom_emoji_id": "5780471598922337683", "callback_data": f"zbr_cnt_{srv}_{c}", "style": "primary"}])
        kb.append([{"text": "Add Country", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"zbr_add_cnt_{srv}", "style": "success"}])
        kb.append([{"text": "Delete Service", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"zbr_del_srv_{srv}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_zebra_srv", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📂 <b>Service: {srv}</b>\nManage countries for this service:"), reply_markup={"inline_keyboard": kb})
        return True

    if data.startswith("zbr_add_cnt_"):
        srv = data.replace("zbr_add_cnt_", "")
        user_states[chat_id] = "wait_zbr_cnt_name"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv}
        edit_message(chat_id, msg_id, render_body_text(f"🌍 Enter Country Name for <b>{srv}</b> (e.g. UK, USA):"), reply_markup=get_cancel_kb())
        return True

    if data.startswith("zbr_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        ranges = bot_settings["zebra_services"][srv].get(cnt, [])
        kb, row = [], []
        for r in ranges:
            row.append({"text": f"Delete {r}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"zbr_dr_{srv}_{cnt}_{r}", "style": "danger"})
            if len(row) == 2: kb.append(row); row = []
        if row: kb.append(row)
        kb.append([{"text": "Add Range", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"zbr_addr_{srv}_{cnt}", "style": "success"}])
        kb.append([{"text": "Delete Entire Country", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"zbr_del_cnt_{srv}_{cnt}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"zbr_srv_{srv}", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📍 <b>Service: {srv} | Country: {cnt}</b>\n\n<b>Total Ranges:</b> {len(ranges)}"), reply_markup={"inline_keyboard": kb})
        return True

    if data.startswith("zbr_addr_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        user_states[chat_id] = "wait_zbr_addr"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Send the new Range for <b>{cnt}</b> (e.g. 4473845XXX):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"zbr_cnt_{srv}_{cnt}", "style": "danger"}]]})
        return True

    if data.startswith("zbr_dr_"):
        parts = data.split("_")
        srv, cnt, rng = parts[2], parts[3], parts[4]
        if rng in bot_settings["zebra_services"].get(srv, {}).get(cnt, []):
            bot_settings["zebra_services"][srv][cnt].remove(rng)
            save_db()
            answer_callback(call["id"], f"✅ Range {rng} deleted!", show_alert=True)
        handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"zbr_cnt_{srv}_{cnt}", "id": call["id"]}, chat_id, msg_id, f"zbr_cnt_{srv}_{cnt}")
        return True

    if data.startswith("zbr_del_srv_"):
        srv = data.replace("zbr_del_srv_", "")
        if srv in bot_settings["zebra_services"]: del bot_settings["zebra_services"][srv]
        save_db()
        handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_zebra_srv", "id": call["id"]}, chat_id, msg_id, "manage_zebra_srv")
        return True

    if data.startswith("zbr_del_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[3], parts[4]
        if cnt in bot_settings["zebra_services"].get(srv, {}): del bot_settings["zebra_services"][srv][cnt]
        save_db()
        handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"zbr_srv_{srv}", "id": call["id"]}, chat_id, msg_id, f"zbr_srv_{srv}")
        return True

    # ---------------- MK NETWORK CONTROL ----------------
    if data == "mk_control":
        edit_message(chat_id, msg_id, render_body_text(f"🌍 <b>MK Network Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('mk_keys', []))}\nManage your MK Network API Keys below:"), reply_markup=mk_control_keyboard())
        return True

    if data == "toggle_mk_auto":
        bot_settings["mk_auto"] = not bot_settings.get("mk_auto", False)
        save_db()
        edit_message(chat_id, msg_id, render_body_text(f"🌍 <b>MK Network Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('mk_keys', []))}\nManage your MK Network API Keys below:"), reply_markup=mk_control_keyboard())
        answer_callback(call["id"], f"✅ MK Auto Range is now {'ON' if bot_settings['mk_auto'] else 'OFF'}!", show_alert=False)
        return True

    if data == "add_mk_key":
        user_states[chat_id] = "wait_for_add_mk_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new MK Network API Key:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "mk_control", "style": "danger"}]]})
        return True

    if data == "view_mk_keys":
        kb = []
        for idx, key in enumerate(bot_settings.get("mk_keys", [])):
            safe_name = key[:10] + "..." if len(key) > 10 else key
            kb.append([{"text": f"Delete {safe_name}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_mk_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "mk_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 <b>Select MK Key to Delete:</b>"), reply_markup={"inline_keyboard": kb})
        return True

    if data.startswith("del_mk_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("mk_keys", [])):
            del bot_settings["mk_keys"][idx]
            save_db()
            answer_callback(call["id"], "✅ MK Key Deleted!", show_alert=True)
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_mk_keys", "id": call["id"]}, chat_id, msg_id, "view_mk_keys")
        return True

    if data == "mk_search_country":
        kb = []
        for idx, c in enumerate(bot_settings.get("mk_search_countries", [])):
            kb.append([{"text": f"Delete {c}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_mksc_{idx}", "style": "danger"}])
        kb.append([{"text": "Add Country Code", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_mk_search_country", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "mk_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🌍 <b>MK Allowed Ranges:</b>\nOnly these codes will be allowed in MK Search Number."), reply_markup={"inline_keyboard": kb})
        return True

    if data == "add_mk_search_country":
        user_states[chat_id] = "wait_for_add_mksc"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the MK Range Code (e.g. 232):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "mk_search_country", "style": "danger"}]]})
        return True

    if data.startswith("del_mksc_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("mk_search_countries", [])):
            del bot_settings["mk_search_countries"][idx]
            save_db()
            answer_callback(call["id"], "✅ MK Range Deleted!", show_alert=True)
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "mk_search_country", "id": call["id"]}, chat_id, msg_id, "mk_search_country")
        return True

    if data == "manage_mk_srv":
        kb = []
        for srv in bot_settings.get("mk_services", {}):
            kb.append([{"text": f"{srv}", "icon_custom_emoji_id": "5257969839313526622", "callback_data": f"mk_srv_{srv}", "style": "primary"}])
        kb.append([{"text": "Add New Service", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "mk_add_srv", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "mk_control", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text("🌍 <b>MK Services Manager</b>\nManage your API-based manual services below:"), reply_markup={"inline_keyboard": kb})
        return True

    if data == "mk_add_srv":
        user_states[chat_id] = "wait_mk_srv_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Enter Service Name (e.g. WHATSAPP):"), reply_markup=get_cancel_kb())
        return True

    if data.startswith("mk_srv_"):
        srv = data.replace("mk_srv_", "")
        kb = []
        for c in bot_settings.get("mk_services", {}).get(srv, {}):
            kb.append([{"text": f"{c} ({len(bot_settings['mk_services'][srv][c])} Ranges)", "icon_custom_emoji_id": "5780471598922337683", "callback_data": f"mk_cnt_{srv}_{c}", "style": "primary"}])
        kb.append([{"text": "Add Country", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"mk_add_cnt_{srv}", "style": "success"}])
        kb.append([{"text": "Delete Service", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"mk_del_srv_{srv}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_mk_srv", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📂 <b>Service: {srv}</b>\nManage countries for this service:"), reply_markup={"inline_keyboard": kb})
        return True

    if data.startswith("mk_add_cnt_"):
        srv = data.replace("mk_add_cnt_", "")
        user_states[chat_id] = "wait_mk_cnt_name"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv}
        edit_message(chat_id, msg_id, render_body_text(f"🌍 Enter Country Name for <b>{srv}</b>:"), reply_markup=get_cancel_kb())
        return True

    if data.startswith("mk_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        ranges = bot_settings["mk_services"][srv].get(cnt, [])
        kb, row = [], []
        for r in ranges:
            row.append({"text": f"Delete {r}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"mk_dr_{srv}_{cnt}_{r}", "style": "danger"})
            if len(row) == 2: kb.append(row); row = []
        if row: kb.append(row)
        kb.append([{"text": "Add Range", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"mk_addr_{srv}_{cnt}", "style": "success"}])
        kb.append([{"text": "Delete Entire Country", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"mk_del_cnt_{srv}_{cnt}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"mk_srv_{srv}", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📍 <b>Service: {srv} | Country: {cnt}</b>\n\n<b>Total Ranges:</b> {len(ranges)}"), reply_markup={"inline_keyboard": kb})
        return True

    if data.startswith("mk_addr_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        user_states[chat_id] = "wait_mk_addr"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Send the new Range for <b>{cnt}</b> (e.g. 23276345XXX):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"mk_cnt_{srv}_{cnt}", "style": "danger"}]]})
        return True

    if data.startswith("mk_dr_"):
        parts = data.split("_")
        srv, cnt, rng = parts[2], parts[3], parts[4]
        if rng in bot_settings["mk_services"].get(srv, {}).get(cnt, []):
            bot_settings["mk_services"][srv][cnt].remove(rng)
            save_db()
            answer_callback(call["id"], f"✅ Range {rng} deleted!", show_alert=True)
        handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"mk_cnt_{srv}_{cnt}", "id": call["id"]}, chat_id, msg_id, f"mk_cnt_{srv}_{cnt}")
        return True

    if data.startswith("mk_del_srv_"):
        srv = data.replace("mk_del_srv_", "")
        if srv in bot_settings["mk_services"]: del bot_settings["mk_services"][srv]
        save_db()
        handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_mk_srv", "id": call["id"]}, chat_id, msg_id, "manage_mk_srv")
        return True

    if data.startswith("mk_del_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[3], parts[4]
        if cnt in bot_settings["mk_services"].get(srv, {}): del bot_settings["mk_services"][srv][cnt]
        save_db()
        handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"mk_srv_{srv}", "id": call["id"]}, chat_id, msg_id, f"mk_srv_{srv}")
        return True

    # ---------------- SCARFACE CONTROL ----------------
    if data == "scar_control":
        edit_message(chat_id, msg_id, render_body_text(f"🔪 <b>ScarFace Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('scar_keys', []))}\nManage your ScarFace API Keys below:"), reply_markup=scar_control_keyboard())
        return True

    if data == "toggle_scar_auto":
        bot_settings["scar_auto"] = not bot_settings.get("scar_auto", False)
        save_db()
        edit_message(chat_id, msg_id, render_body_text(f"🔪 <b>ScarFace Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('scar_keys', []))}\nManage your ScarFace API Keys below:"), reply_markup=scar_control_keyboard())
        answer_callback(call["id"], f"✅ ScarFace Auto Range is now {'ON' if bot_settings['scar_auto'] else 'OFF'}!", show_alert=False)
        return True

    if data == "add_scar_key":
        user_states[chat_id] = "wait_for_add_scar_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new ScarFace API Key:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "scar_control", "style": "danger"}]]})
        return True

    if data == "view_scar_keys":
        kb = []
        for idx, key in enumerate(bot_settings.get("scar_keys", [])):
            safe_name = key[:10] + "..." if len(key) > 10 else key
            kb.append([{"text": f"Delete {safe_name}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_scar_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "scar_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 <b>Select ScarFace Key to Delete:</b>"), reply_markup={"inline_keyboard": kb})
        return True

    if data.startswith("del_scar_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("scar_keys", [])):
            del bot_settings["scar_keys"][idx]
            save_db()
            answer_callback(call["id"], "✅ ScarFace Key Deleted!", show_alert=True)
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_scar_keys", "id": call["id"]}, chat_id, msg_id, "view_scar_keys")
        return True

    if data == "scar_search_country":
        kb = []
        for idx, c in enumerate(bot_settings.get("scar_search_countries", [])):
            kb.append([{"text": f"Delete {c}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_scarsc_{idx}", "style": "danger"}])
        kb.append([{"text": "Add Country Code", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_scar_search_country", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "scar_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🌍 <b>ScarFace Allowed Ranges:</b>\nOnly these codes will be allowed in ScarFace Search Number."), reply_markup={"inline_keyboard": kb})
        return True

    if data == "add_scar_search_country":
        user_states[chat_id] = "wait_for_add_scarsc"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the ScarFace Range Code (e.g. 2246):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "scar_search_country", "style": "danger"}]]})
        return True

    if data.startswith("del_scarsc_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("scar_search_countries", [])):
            del bot_settings["scar_search_countries"][idx]
            save_db()
            answer_callback(call["id"], "✅ ScarFace Range Deleted!", show_alert=True)
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "scar_search_country", "id": call["id"]}, chat_id, msg_id, "scar_search_country")
        return True

    if data == "manage_scar_srv":
        kb = []
        for srv in bot_settings.get("scar_services", {}):
            kb.append([{"text": f"{srv}", "icon_custom_emoji_id": "5257969839313526622", "callback_data": f"scar_srv_{srv}", "style": "primary"}])
        kb.append([{"text": "Add New Service", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "scar_add_srv", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "scar_control", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text("🔪 <b>ScarFace Services Manager</b>\nManage your API-based manual services below:"), reply_markup={"inline_keyboard": kb})
        return True

    if data == "scar_add_srv":
        user_states[chat_id] = "wait_scar_srv_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Enter Service Name (e.g. GOOGLE):"), reply_markup=get_cancel_kb())
        return True

    if data.startswith("scar_srv_"):
        srv = data.replace("scar_srv_", "")
        kb = []
        for c in bot_settings.get("scar_services", {}).get(srv, {}):
            kb.append([{"text": f"{c} ({len(bot_settings['scar_services'][srv][c])} Ranges)", "icon_custom_emoji_id": "5780471598922337683", "callback_data": f"scar_cnt_{srv}_{c}", "style": "primary"}])
        kb.append([{"text": "Add Country", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"scar_add_cnt_{srv}", "style": "success"}])
        kb.append([{"text": "Delete Service", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"scar_del_srv_{srv}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_scar_srv", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📂 <b>Service: {srv}</b>\nManage countries for this service:"), reply_markup={"inline_keyboard": kb})
        return True

    if data.startswith("scar_add_cnt_"):
        srv = data.replace("scar_add_cnt_", "")
        user_states[chat_id] = "wait_scar_cnt_name"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv}
        edit_message(chat_id, msg_id, render_body_text(f"🌍 Enter Country Name for <b>{srv}</b>:"), reply_markup=get_cancel_kb())
        return True

    if data.startswith("scar_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        ranges = bot_settings["scar_services"][srv].get(cnt, [])
        kb, row = [], []
        for r in ranges:
            row.append({"text": f"Delete {r}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"scar_dr_{srv}_{cnt}_{r}", "style": "danger"})
            if len(row) == 2: kb.append(row); row = []
        if row: kb.append(row)
        kb.append([{"text": "Add Range", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"scar_addr_{srv}_{cnt}", "style": "success"}])
        kb.append([{"text": "Delete Entire Country", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"scar_del_cnt_{srv}_{cnt}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"scar_srv_{srv}", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📍 <b>Service: {srv} | Country: {cnt}</b>\n\n<b>Total Ranges:</b> {len(ranges)}"), reply_markup={"inline_keyboard": kb})
        return True

    if data.startswith("scar_addr_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        user_states[chat_id] = "wait_scar_addr"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Send the new Range for <b>{cnt}</b> (e.g. 2246):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"scar_cnt_{srv}_{cnt}", "style": "danger"}]]})
        return True

    if data.startswith("scar_dr_"):
        parts = data.split("_")
        srv, cnt, rng = parts[2], parts[3], parts[4]
        if rng in bot_settings["scar_services"].get(srv, {}).get(cnt, []):
            bot_settings["scar_services"][srv][cnt].remove(rng)
            save_db()
            answer_callback(call["id"], f"✅ Range {rng} deleted!", show_alert=True)
        handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"scar_cnt_{srv}_{cnt}", "id": call["id"]}, chat_id, msg_id, f"scar_cnt_{srv}_{cnt}")
        return True

    if data.startswith("scar_del_srv_"):
        srv = data.replace("scar_del_srv_", "")
        if srv in bot_settings["scar_services"]: del bot_settings["scar_services"][srv]
        save_db()
        handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_scar_srv", "id": call["id"]}, chat_id, msg_id, "manage_scar_srv")
        return True

    if data.startswith("scar_del_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[3], parts[4]
        if cnt in bot_settings["scar_services"].get(srv, {}): del bot_settings["scar_services"][srv][cnt]
        save_db()
        handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"scar_srv_{srv}", "id": call["id"]}, chat_id, msg_id, f"scar_srv_{srv}")
        return True
        
    # ---------------- FORCE JOIN ----------------
    if data == "manage_fj":
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['link']} <b>FORCE JOIN SYSTEM</b>\nManage channels below:"), reply_markup=fj_settings_keyboard())
        return True

    if data == "toggle_fj":
        bot_settings["fj_on"] = not bot_settings["fj_on"]
        save_db()
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['link']} <b>FORCE JOIN SYSTEM</b>\nManage channels below:"), reply_markup=fj_settings_keyboard())
        return True

    if data == "add_fj":
        user_states[chat_id] = "wait_for_add_fj"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send Channel Username or Invite Link:\n<i>(Note: For private channels, use the numeric ID like -100...)</i>"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_fj", "style": "danger"}]]})
        return True

    if data.startswith("del_fj_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["fj_channels"]):
            del bot_settings["fj_channels"][idx]
            save_db()
            answer_callback(call["id"], "✅ Channel deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text(f"{PEM['link']} <b>FORCE JOIN SYSTEM</b>\nManage channels below:"), reply_markup=fj_settings_keyboard())
        return True

    # ---------------- ADMIN MANAGEMENT ----------------
    if data == "manage_admins":
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['user']} <b>ADMIN MANAGEMENT</b>\nManage your bot admins below:"), reply_markup=admin_settings_keyboard())
        return True

    if data == "add_adm":
        user_states[chat_id] = "wait_for_add_adm"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the User ID of the new Admin:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_admins", "style": "danger"}]]})
        return True

    if data.startswith("del_adm_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["admins"]):
            del bot_settings["admins"][idx]
            save_db()
            answer_callback(call["id"], "✅ Admin deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text(f"{PEM['user']} <b>ADMIN MANAGEMENT</b>\nManage your bot admins below:"), reply_markup=admin_settings_keyboard())
        return True

    # ---------------- OTP GROUPS ----------------
    if data == "manage_otp_groups":
        edit_message(chat_id, msg_id, render_body_text("🛡 <b>OTP GROUP MANAGEMENT</b>\nManage settings below:"), reply_markup=otp_groups_list_keyboard())
        return True

    if data == "add_fw":
        user_states[chat_id] = "wait_for_add_fw_id"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Group ID/Username to forward messages to:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_otp_groups", "style": "danger"}]]})
        return True

    if data.startswith("manage_fw_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["fw_groups"]):
            grp_id = bot_settings["fw_groups"][idx]["chat_id"]
            edit_message(chat_id, msg_id, render_body_text(f"🛡 <b>Manage Group:</b> {grp_id}"), reply_markup=specific_fw_group_keyboard(idx))
        return True

    if data.startswith("add_fwbtn_"):
        idx = int(data.split("_")[2])
        user_states[chat_id] = "wait_for_add_fw_btn"
        temp_data[chat_id] = {"msg_id": msg_id, "fw_idx": idx}
        edit_message(chat_id, msg_id, render_body_text("📝 Send Custom Inline Button format:\n<code>Button Text - https://link.com</code>"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"manage_fw_{idx}", "style": "danger"}]]})
        return True

    if data.startswith("del_fwbtn_"):
        parts = data.split("_")
        idx, b_idx = int(parts[2]), int(parts[3])
        if 0 <= idx < len(bot_settings["fw_groups"]):
            if 0 <= b_idx < len(bot_settings["fw_groups"][idx]["buttons"]):
                del bot_settings["fw_groups"][idx]["buttons"][b_idx]
                save_db()
                answer_callback(call["id"], "✅ Button deleted!", show_alert=True)
                edit_message(chat_id, msg_id, render_body_text(f"🛡 <b>Manage Group:</b> {bot_settings['fw_groups'][idx]['chat_id']}"), reply_markup=specific_fw_group_keyboard(idx))
        return True

    if data.startswith("del_fw_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["fw_groups"]):
            del bot_settings["fw_groups"][idx]
            save_db()
            answer_callback(call["id"], "✅ Group deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text("🛡 <b>OTP GROUP MANAGEMENT</b>\nManage settings below:"), reply_markup=otp_groups_list_keyboard())
        return True

    if data == "edit_otp_link":
        user_states[chat_id] = "wait_for_otp_link"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new OTP Group Link:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_otp_groups", "style": "danger"}]]})
        return True

    # ---------------- PANEL MANAGEMENT ----------------
    if data == "manage_panels":
        api_count = len([p for p in bot_settings["panels"] if p.get("type", "API Panel") == "API Panel"])
        cpt_count = len([p for p in bot_settings["panels"] if p.get("type", "API Panel") == "Auto Captcha Panel"])
        text = f"{PEM['gear']} <b>Panel Management</b>\n\nSelect which type of panel system you want to manage:"
        kb = {"inline_keyboard": [
            [{"text": f"Manage API Panels ({api_count})", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "manage_api_panels", "style": "primary"}],
            [{"text": f"Manage JSON Panels ({len([p for p in bot_settings['panels'] if p.get('type') == 'JSON Panel'])})", "icon_custom_emoji_id": "5420517437885943844", "callback_data": "manage_json_panels", "style": "primary"}],
            [{"text": f"Manage Auto Captcha Panels ({cpt_count})", "icon_custom_emoji_id": "5353022963132174959", "callback_data": "manage_cpt_panels", "style": "success"}],
            [{"text": "Back to System", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]
        ]}
        edit_message(chat_id, msg_id, render_body_text(text), reply_markup=kb)
        return True

    if data in ["manage_api_panels", "manage_cpt_panels", "manage_json_panels"]:
        p_type = {"manage_api_panels": "API Panel", "manage_json_panels": "JSON Panel"}.get(data, "Auto Captcha Panel")
        p_list = [p for p in bot_settings["panels"] if p.get("type", "API Panel") == p_type]
        icon = f"{PEM['world']} API" if p_type == 'API Panel' else f"{PEM['lock']} Auto Captcha"

        text = f"{icon} <b>{p_type}s Management</b>\n\n👀 <b>Active Monitors:</b> {len(p_list)}\n\n🟢 <b>Available Providers:</b>\n"
        for p in p_list:
            status = "Monitoring" if p['status'] == 'ON' else "Stopped"
            login_state = p.get('login_status', '')
            if p['type'] == 'Auto Captcha Panel':
                conf = f" {login_state}" if login_state else f"{PEM['ok']} Configured"
            else:
                conf = f"{PEM['ok']} Configured" if (p.get('api_url') or p.get('full_api_url')) else f"{PEM['no']} Not Configured"
            text += f"• {p['name']}: {PEM['ok'] if p['status']=='ON' else PEM['no']} {status} | {conf}\n"
        edit_message(chat_id, msg_id, render_body_text(text), reply_markup=typed_panels_list_keyboard(p_type))
        return True

    if data in ["add_api_panel", "add_cpt_panel", "add_json_panel"]:
        user_states[chat_id] = "wait_for_panel_name"
        p_type = {"add_api_panel": "api", "add_json_panel": "json"}.get(data, "logc")
        temp_data[chat_id] = {"msg_id": msg_id, "add_type": p_type}
        edit_message(chat_id, msg_id, render_body_text("📝 Please send the name of the New Provider:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"manage_{p_type if p_type in ('api', 'json') else 'cpt'}_panels", "style": "danger"}]]})
        return True

    if data in ["list_del_api", "list_del_cpt", "list_del_json"]:
        p_type = {"list_del_api": "API Panel", "list_del_json": "JSON Panel"}.get(data, "Auto Captcha Panel")
        _bk = {"API Panel": "api", "JSON Panel": "json"}.get(p_type, "cpt")
        kb = []
        for idx, p in enumerate(bot_settings["panels"]):
            if p.get("type", "API Panel") == p_type:
                kb.append([{"text": f"Delete {p['name']}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"do_del_pnl_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"manage_{_bk}_panels", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['trash']} <b>Select a Provider to Delete:</b>"), reply_markup={"inline_keyboard": kb})
        return True

    if data.startswith("do_del_pnl_"):
        idx = int(data.split("_")[3])
        if 0 <= idx < len(bot_settings["panels"]):
            p_type = bot_settings["panels"][idx].get("type", "API Panel")
            del bot_settings["panels"][idx]
            save_db()
            answer_callback(call["id"], "✅ Provider Deleted!", show_alert=True)
            _bk = {"API Panel": "api", "JSON Panel": "json"}.get(p_type, "cpt")
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"manage_{_bk}_panels", "id": "internal"}, chat_id, msg_id, f"manage_{_bk}_panels")
        return True

    if data.startswith("tog_pnl_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["panels"]):
            p = bot_settings["panels"][idx]
            p["status"] = "ON" if p["status"] == "OFF" else "OFF"
            save_db()

            if p["type"] == "Auto Captcha Panel":
                text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>Login Status:</b> {p.get('login_status', 'Unknown')}\n<b>Login URL:</b> <code>{p.get('login_url', 'None')}</code>\n<b>User:</b> <code>{p.get('username', 'None')}</code>"
            else:
                text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>API URL:</b> <code>{p.get('api_url', 'None')}</code>\n<b>Token:</b> <code>{p.get('token', 'None')}</code>"
            edit_message(chat_id, msg_id, render_body_text(text), reply_markup=panel_config_keyboard(idx))
        return True

    if data.startswith("conf_pnl_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["panels"]):
            p = bot_settings["panels"][idx]
            if p["type"] == "Auto Captcha Panel":
                text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>Login Status:</b> {p.get('login_status', 'Unknown')}\n<b>Login URL:</b> <code>{p.get('login_url', 'None')}</code>\n<b>User:</b> <code>{p.get('username', 'None')}</code>\n<b>Num Col:</b> {p.get('num_col_name')} (Idx: {p.get('num_col_idx')})\n<b>Msg Col:</b> {p.get('msg_col_name')} (Idx: {p.get('msg_col_idx')})"
            else:
                text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>API URL:</b> <code>{p.get('api_url', 'None')}</code>\n<b>Token:</b> <code>{p.get('token', 'None')}</code>\n<b>Full API URL:</b> <code>{p.get('full_api_url', 'None')}</code>"
            edit_message(chat_id, msg_id, render_body_text(text), reply_markup=panel_config_keyboard(idx))
        return True

    if data.startswith("set_p_api_"):
        idx = int(data.split("_")[3])
        user_states[chat_id] = "wait_for_p_api"
        temp_data[chat_id] = {"msg_id": msg_id, "p_idx": idx}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the API URL for this provider:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"conf_pnl_{idx}", "style": "danger"}]]})
        return True

    if data.startswith("set_p_tok_"):
        idx = int(data.split("_")[3])
        user_states[chat_id] = "wait_for_p_tok"
        temp_data[chat_id] = {"msg_id": msg_id, "p_idx": idx}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Token for this provider:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"conf_pnl_{idx}", "style": "danger"}]]})
        return True

    if data.startswith("set_p_fapi_"):
        idx = int(data.split("_")[3])
        user_states[chat_id] = "wait_for_p_fapi"
        temp_data[chat_id] = {"msg_id": msg_id, "p_idx": idx}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the FULL API URL (Example: http://api.com/get?key=YOUR_TOKEN&start=0):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"conf_pnl_{idx}", "style": "danger"}]]})
        return True

    if data.startswith("set_p_rec_"):
        idx = int(data.split("_")[3])
        user_states[chat_id] = "wait_for_p_rec"
        temp_data[chat_id] = {"msg_id": msg_id, "p_idx": idx}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the number of records to fetch (e.g. 10).\nType <code>0</code> for Unlimited:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"conf_pnl_{idx}", "style": "danger"}]]})
        return True

    if data.startswith("test_p_conn_"):
        idx = int(data.split("_")[3])
        _handle_test_panel_connection(call, chat_id, msg_id, idx)
        return True

    # ---------------- RDX CONTROL ----------------
    if data == "rdx_control":
        if chat_id in user_states: del user_states[chat_id]
        edit_message(chat_id, msg_id, render_body_text("🕹 <b>RDX CONTROL PANEL</b>"), reply_markup=rdx_control_keyboard())
        return True

    if data == "rdx_toggle_w":
        bot_settings["withdraw_on"] = not bot_settings["withdraw_on"]
        save_db()
        edit_message(chat_id, msg_id, render_body_text("🕹 <b>RDX CONTROL PANEL</b>"), reply_markup=rdx_control_keyboard())
        return True

    if data == "manage_w_methods":
        edit_message(chat_id, msg_id, render_body_text("💳 <b>WITHDRAWAL METHODS</b>\n\nManage your withdrawal methods below:"), reply_markup=w_methods_keyboard())
        return True

    if data == "add_wm":
        user_states[chat_id] = "wait_for_add_wm"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the name of the new Withdrawal Method:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_w_methods", "style": "danger"}]]})
        return True

    if data.startswith("del_wm_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["w_methods"]):
            del bot_settings["w_methods"][idx]
            save_db()
            answer_callback(call["id"], "✅ Method deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text("💳 <b>WITHDRAWAL METHODS</b>\n\nManage your withdrawal methods below:"), reply_markup=w_methods_keyboard())
        return True

    if data.startswith("rdx_"):
        key = data.replace("rdx_", "")
        key_map = {"min_w": "min_withdraw", "otp_r": "otp_reward", "ref_r": "refer_reward", "cool": "cooldown", "num_req": "num_req", "num_share": "num_share", "sup_link": "support_link", "w_group": "w_group"}
        if key in key_map:
            temp_data[chat_id] = {"msg_id": msg_id, "key": key_map[key]}
            user_states[chat_id] = "set_rdx"
            cancel_kb = {"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_rdx_edit", "style": "danger"}]]}
            edit_message(chat_id, msg_id, render_body_text(f"📝 Please send the new value for <code>{key_map[key]}</code>:"), reply_markup=cancel_kb)
            answer_callback(call["id"])
        return True

    if data == "cancel_rdx_edit":
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        edit_message(chat_id, msg_id, render_body_text("🕹 <b>RDX CONTROL PANEL</b>"), reply_markup=rdx_control_keyboard())
        return True

    return False


# ==========================================
# EMOJI TXT GENERATOR
# ==========================================
def generate_emoji_txt(mode):
    lines = []
    if mode == "flags":
        for code, data in bot_settings.get("premium_flags", {}).items():
            char = data.get("char", "")
            eid = data.get("id", "")
            iso = data.get("iso", "")
            name = data.get("name", "")
            line = f"{char} ({code}) ({iso}) {name} {{\"emoji\":\"{char}\",\"id\":\"{eid}\"}}"
            lines.append(line)
    else:
        for name, data in bot_settings.get("premium_apps", {}).items():
            char = data.get("char", "")
            eid = data.get("id", "")
            disp_name = data.get("name", name)
            line = f"{char} {disp_name} {{\"emoji\":\"{char}\",\"id\":\"{eid}\"}}"
            lines.append(line)
    if not lines: return None
    return "\n".join(lines).encode('utf-8')


# ==========================================
# PANEL TEST CONNECTION (Separate Helper)
# ==========================================
def _handle_test_panel_connection(call, chat_id, msg_id, idx):
    p = bot_settings["panels"][idx]
    wait_msg = send_message(chat_id, render_body_text("⏳ Testing connection. Please wait..."))
    wait_msg_id = wait_msg.get("result", {}).get("message_id") if wait_msg else None
    answer_callback(call["id"])

    try:
        parsed = []
        raw_text = ""

        if p["type"] == "Auto Captcha Panel":
            sess = panel_sessions.get(idx)
            if not sess:
                success = attempt_auto_login(p, idx)
                if not success:
                    if wait_msg_id: delete_message(chat_id, wait_msg_id)
                    send_message(chat_id, render_body_text(f"❌ <b>Auto Login Failed!</b>\nReason: {html.escape(str(p.get('login_status', 'Unknown')))}"))
                    return
                sess = panel_sessions.get(idx)

            login_url = p.get("login_url", "").strip()
            if not login_url.startswith("http"): login_url = "http://" + login_url
            msg_link = p.get("msg_link", "").strip()
            if not msg_link.startswith("http") and msg_link != "": msg_link = "http://" + msg_link
            check_url = msg_link if msg_link else f"{login_url.split('/login')[0]}/client/SMSCDRStats"

            parsed, raw_text = fetch_cpt_panel_cdrs(p, sess, check_url)

        else:
            full_url = p.get("full_api_url", "").strip()
            url = p.get("api_url", "").strip()
            token = p.get("token", "").strip()
            if not full_url and not url:
                if wait_msg_id: delete_message(chat_id, wait_msg_id)
                send_message(chat_id, render_body_text("❌ Please Set API URL or Full API URL first!"))
                return

            urls_to_try = []
            if full_url:
                urls_to_try.append(full_url)
            else:
                if "{token}" in url or "{key}" in url:
                    urls_to_try.append(url.replace("{token}", token).replace("{key}", token))
                elif "token=" in url or "key=" in url:
                    urls_to_try.append(url)
                else:
                    sep = '&' if '?' in url else '?'
                    urls_to_try.append(f"{url}{sep}token={token}")
                    urls_to_try.append(f"{url}{sep}key={token}&start=0")
                    urls_to_try.append(f"{url}{sep}key={token}")

            parsed = []
            raw_text = ""
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
            
            if token:
                headers['Authorization'] = f"Bearer {token}"
                
            for try_url in urls_to_try:
                try:
                    res = requests.get(try_url, headers=headers, timeout=10)
                    raw_text = res.text
                    parsed = parse_panel_response(raw_text, p)
                    if parsed:
                        if not full_url and try_url != url and token:
                            p["api_url"] = try_url.replace(token, "{token}")
                            save_db()
                        break
                except:
                    pass

        if wait_msg_id: delete_message(chat_id, wait_msg_id)

        if parsed:
            send_message(chat_id, render_body_text(f"{PEM['ok']} <b>Connected!</b>  Panel: {html.escape(str(p.get('name', '')))}  |  Messages found: {len(parsed)}\nSamples below look exactly like the real OTP group post:"))
            _fw0 = (bot_settings.get("fw_groups") or [None])[0]
            for sample in parsed[:3]:
                num, msg, otp = sample['number'], sample['message'], sample['otp']
                char_f, iso_f = get_flag_and_code(num)
                try: lang_f = LANG_MAP.get(detect_language(msg), "English")
                except Exception: lang_f = "English"
                send_message(chat_id, build_group_text(f"+{str(num).replace('+', '')}", iso_f, None, lang_f, msg),
                             reply_markup={"inline_keyboard": group_keyboard(msg, _fw0)})
        elif parsed:
            txt = f"✅ <b>Connection Successful!</b>\n\n🎯 <b>Parsed Data Sample (Max 3):</b>\n\n"

            for i, sample in enumerate(parsed[:3]):
                num = sample['number']
                msg = sample['message']
                otp = sample['otp']

                detected_app = detect_service(msg)
                app_name = detected_app if detected_app else p.get("name", "Unknown")
                app_full_name, prem_app_html = get_service_info_html(app_name, msg)

                txt += f"<b>{i+1}.</b> {prem_app_html} <b>{app_full_name}</b>\n"
                txt += f"📱 Number: <code>{num}</code>\n"
                txt += f"📝 Full Msg: <code>{html.escape(msg)}</code>\n"
                txt += f"🔐 OTP: <code>{otp}</code>\n"
                txt += "➖" * 12 + "\n"

            send_message(chat_id, render_body_text(txt))
        else:
            if p["type"] == "Auto Captcha Panel":
                try:
                    soup = BeautifulSoup(raw_text, 'html.parser')
                    tables = soup.find_all('table')
                    if tables:
                        full_table_data = "🔍 FULL TABLE DATA (A-Z)\n" + "=" * 50 + "\n\n"
                        for t_idx, table in enumerate(tables):
                            full_table_data += f"--- Table {t_idx+1} ---\n"
                            rows = table.find_all('tr')
                            for r_idx, row in enumerate(rows):
                                cols = row.find_all(['th', 'td'])
                                col_texts = [f"[{c_idx+1}] {c.get_text(separator=' ', strip=True)}" for c_idx, c in enumerate(cols)]
                                full_table_data += f"Row {r_idx+1}: {' | '.join(col_texts)}\n"
                            full_table_data += "\n" + "=" * 50 + "\n"

                        send_document(chat_id, f"Full_Panel_Data_{idx}.txt", full_table_data.encode('utf-8'))
                        fail_txt = f"⚠️ <b>Connected, but couldn't parse OTP data!</b>\n\n<i>আমি ওই লিংকের সম্পূর্ণ (A-Z) ডাটা একটি Text File এ পাঠিয়েছি। ফাইলটি ওপেন করে সঠিক Column Number (যেমন: [1], [3]) চেক করে প্যানেলে আপডেট করে নাও।</i>"
                        send_message(chat_id, render_body_text(fail_txt))
                    else:
                        send_message(chat_id, render_body_text(f"⚠️ <b>Connected, but no HTML Table found!</b>\nMake sure the message link is correct."))
                except Exception as e:
                    send_message(chat_id, render_body_text(f"❌ <b>Error parsing HTML:</b> {html.escape(str(e))}"))
            else:
                safe_html = html.escape(str(raw_text)[:300])
                send_message(chat_id, render_body_text(f"⚠️ <b>Connected, but couldn't find/parse OTP data.</b>\n\n<i>Make sure your API config is correct.</i>\n\nRaw HTML/Data (excerpt):\n<code>{safe_html}...</code>"))
    except Exception as e:
        if wait_msg_id: delete_message(chat_id, wait_msg_id)
        send_message(chat_id, render_body_text(f"❌ <b>Connection Failed!</b>\nError: {html.escape(str(e))}"))


# ======================================================================
#  USER HANDLERS
# ======================================================================
def handle_user_message(msg):
    global total_assigned_stats, total_uploaded_stats
    chat_id = msg["chat"]["id"]
    chat_type = msg["chat"].get("type", "private")

    if chat_type != "private":
        return

    text = normalize_menu_text(msg.get("text", ""))
    register_user_local(chat_id)

    if text and is_menu_disabled(text):
        send_message(chat_id, render_body_text("🚫 <b>" + tt("disabled", chat_id) + "</b>"), reply_markup=main_menu(chat_id))
        return

    if text and is_admin(chat_id) and admin_allowed(chat_id, "bct_menu") and text.split(None, 1)[0].lower() in ("/bc", "/bchelp", "/schedule"):
        handle_admin_broadcast_cmd(chat_id, text)
        return

    if is_user_banned(chat_id):
        send_message(chat_id, render_body_text("🚫 <b>You are banned from using this bot!</b>\nIf you think this is a mistake, please contact support."))
        return

    # --- REFERRAL FIX: Save inviter BEFORE Force Join ---
    if text.startswith("/start"):
        parts = text.split()
        if len(parts) > 1 and parts[1].isdigit():
            inviter = int(parts[1])
            if inviter != chat_id:
                if db:
                    doc = db.collection('users').document(str(chat_id)).get()
                    if not doc.exists:
                        get_user(chat_id)
                        db.collection('users').document(str(chat_id)).update({"referred_by": inviter, "ref_paid": False})

    if not check_force_join(chat_id):
        send_force_join_msg(chat_id)
        return

    MAIN_MENU_CMDS = ["𝗚𝗘𝗧 𝗡𝗨𝗠𝗕𝗘𝗥", "Search Number", "𝗧𝗥𝗔𝗙𝗙𝗜𝗖", "𝗥𝗘𝗙𝗘𝗥", "𝗪𝗜𝗧𝗛𝗗𝗥𝗔𝗪𝗔𝗟", "𝗦𝗨𝗣𝗣𝗢𝗥𝗧", "𝗔𝗱𝗺𝗶𝗻 𝗣𝗮𝗻𝗲𝗹", "𝟮𝗙𝗔 𝗢𝗡𝗟𝗜𝗡𝗘"]

    is_main_cmd = False
    if text in MAIN_MENU_CMDS or text.startswith("/start"):
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        is_main_cmd = True

    if chat_id in user_states and not is_main_cmd:
        state = user_states[chat_id]

        # =========================================================
        # AUTO CAPTCHA PANEL SETUP FLOW
        # =========================================================
        if state == "wait_for_cpanel_url" and text:
            temp_data[chat_id]["p_data"]["login_url"] = text.strip()
            user_states[chat_id] = "wait_for_cpanel_user"
            send_message(chat_id, render_body_text("2️⃣ <b>Username</b>\n➡️ Panel এর Username দিন:"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_cpanel_user" and text:
            temp_data[chat_id]["p_data"]["username"] = text.strip()
            user_states[chat_id] = "wait_for_cpanel_pass"
            send_message(chat_id, render_body_text("3️⃣ <b>Password</b>\n➡️ Panel এর Password দিন:"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_cpanel_pass" and text:
            temp_data[chat_id]["p_data"]["password"] = text.strip()
            user_states[chat_id] = "wait_for_cpanel_msg_link"
            send_message(chat_id, render_body_text("4️⃣ <b>Message Link</b>\n➡️ যেখান থেকে SMS/OTP ডাটা (JSON) আসবে সেই Link দিন:"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_cpanel_msg_link" and text:
            temp_data[chat_id]["p_data"]["msg_link"] = text.strip()
            user_states[chat_id] = "wait_for_cpanel_num_col_name"
            send_message(chat_id, render_body_text("5️⃣ <b>Number Column Name</b>\n➡️ Data তে Number column এর নাম কী? (যেমন: number, phone):"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_cpanel_num_col_name" and text:
            temp_data[chat_id]["p_data"]["num_col_name"] = text.strip()
            user_states[chat_id] = "wait_for_cpanel_num_col_idx"
            send_message(chat_id, render_body_text("6️⃣ <b>Number Column Serial</b>\n➡️ Number Column এর Serial Number কত? (যেমন: 3, 5):"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_cpanel_num_col_idx" and text:
            if text.isdigit():
                temp_data[chat_id]["p_data"]["num_col_idx"] = int(text)
                user_states[chat_id] = "wait_for_cpanel_msg_col_name"
                send_message(chat_id, render_body_text("7️⃣ <b>Message Column Name</b>\n➡️ Message/OTP column এর নাম কী? (যেমন: message, sms):"), reply_markup=get_cancel_kb())
            else:
                send_message(chat_id, render_body_text("❌ Please enter a valid number serial!"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_cpanel_msg_col_name" and text:
            temp_data[chat_id]["p_data"]["msg_col_name"] = text.strip()
            user_states[chat_id] = "wait_for_cpanel_msg_col_idx"
            send_message(chat_id, render_body_text("8️⃣ <b>Message Column Serial</b>\n➡️ Message Column এর Serial Number কত? (যেমন: 5, 7):"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_cpanel_msg_col_idx" and text:
            if text.isdigit():
                temp_data[chat_id]["p_data"]["msg_col_idx"] = int(text)
                temp_data[chat_id]["p_data"]["login_status"] = "⏳ Pending Auto-Login"

                bot_settings["panels"].append(temp_data[chat_id]["p_data"])
                save_db()

                send_message(chat_id, render_body_text(f"{PEM['ok']} <b>Auto Captcha Panel Added Successfully!</b>\nবট এখন থেকে নিজেই ব্যাকগ্রাউন্ডে ক্যাপচা সলভ করে লগিন করে নিবে।"), reply_markup=main_menu(chat_id))

                msg_id = temp_data[chat_id]["msg_id"]
                handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_cpt_panels", "id": "internal"}, chat_id, msg_id, "manage_cpt_panels")

                del user_states[chat_id]
                del temp_data[chat_id]
            else:
                send_message(chat_id, render_body_text("❌ Please enter a valid number serial!"), reply_markup=get_cancel_kb())
            return

        # =========================================================
        # USER MANAGEMENT FLOWS
        # =========================================================
        elif state == "wait_for_um_bal_uid" and text:
            target_uid_str = text.strip()
            if not target_uid_str.isdigit():
                send_message(chat_id, render_body_text("❌ Invalid ID! Please send a numeric User ID."), reply_markup=get_cancel_kb())
                return
            target_uid = int(target_uid_str)
            if db:
                doc = db.collection('users').document(str(target_uid)).get()
                if not doc.exists:
                    send_message(chat_id, render_body_text("❌ User not found in database!"), reply_markup=get_cancel_kb())
                    return
                current_bal = doc.to_dict().get('balance', 0.0)
                temp_data[chat_id]["target_uid"] = target_uid
                user_states[chat_id] = "wait_for_um_bal_amt"
                send_message(chat_id, render_body_text(f"✅ User found!\n💰 Current Balance: {current_bal} ৳\n\n📝 Send the amount to ADD (e.g. 50) or REMOVE (e.g. -50):"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_um_bal_amt" and text:
            try:
                amt = float(text.strip())
                target_uid = temp_data[chat_id]["target_uid"]
                update_balance(target_uid, amt)
                send_message(chat_id, render_body_text(f"{PEM['ok']} Balance updated successfully for {target_uid}!"), reply_markup=main_menu(chat_id))
                send_message(target_uid, render_body_text(f"🔔 Your balance has been adjusted by <b>{amt} ৳</b> by an Admin."))
                del user_states[chat_id]
                del temp_data[chat_id]
            except ValueError:
                send_message(chat_id, render_body_text("❌ Invalid amount! Please send a number."), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_um_ban_uid" and text:
            target_uid_str = text.strip()
            if not target_uid_str.isdigit():
                send_message(chat_id, render_body_text("❌ Invalid ID!"), reply_markup=get_cancel_kb())
                return
            target_uid = int(target_uid_str)
            if db:
                doc_ref = db.collection('users').document(str(target_uid))
                doc = doc_ref.get()
                if not doc.exists:
                    send_message(chat_id, render_body_text("❌ User not found in database!"), reply_markup=get_cancel_kb())
                    return
                current_status = doc.to_dict().get("banned", False)
                new_status = not current_status
                doc_ref.update({"banned": new_status})

                user_banned_cache[target_uid] = {'banned': new_status, 'time': time.time()}

                status_text = "BANNED 🚫" if new_status else "UNBANNED ✅"
                send_message(chat_id, render_body_text(f"✅ User {target_uid} has been {status_text}!"), reply_markup=main_menu(chat_id))
                del user_states[chat_id]
                del temp_data[chat_id]
            return

        elif state == "wait_for_um_prof_uid" and text:
            target_uid_str = text.strip()
            if not target_uid_str.isdigit():
                send_message(chat_id, render_body_text("❌ Invalid ID!"), reply_markup=get_cancel_kb())
                return
            target_uid = int(target_uid_str)
            if db:
                doc = db.collection('users').document(str(target_uid)).get()
                if not doc.exists:
                    send_message(chat_id, render_body_text("❌ User not found in database!"), reply_markup=get_cancel_kb())
                    return
                data = doc.to_dict()
                is_verified = True if data.get('total_otps', 0) > 0 else data.get('verified', False)
                prof_text = f"""➖➖➖➖➖➖➖➖
👤 <b>USER PROFILE</b>
➖➖➖➖➖➖➖➖
🆔 ID: <code>{target_uid}</code>
💰 Balance: {data.get('balance', 0.0)} ৳
🤝 Total Refers: {data.get('total_refers', 0)}
🔐 Total OTPs: {data.get('total_otps', 0)}
✅ Verified: {is_verified}
🚫 Banned: {data.get('banned', False)}
➖➖➖➖➖➖➖➖"""
                kb = {"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "user_management", "style": "primary"}]]}
                send_message(chat_id, render_body_text(prof_text), reply_markup=kb)
                del user_states[chat_id]
                del temp_data[chat_id]
            return

        # =========================================================
        # MENU DESIGN FLOWS
        # =========================================================
        elif state == "wait_for_menu_text" and text:
            try:
                menu_key = temp_data[chat_id]["menu_key"]
                formatted_html_text = extract_premium_html(msg)

                bot_settings["custom_messages"][menu_key]["text"] = formatted_html_text
                save_db()

                delete_message(chat_id, msg["message_id"])

                preview_text = render_body_text(formatted_html_text)
                success_text = f"{PEM['ok']} <b>Message Body Updated successfully!</b>\n\n🎨 <b>Editing: {menu_key.upper()}</b>\n\nPreview of current Text:\n{preview_text}"
                edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(success_text), reply_markup=menu_edit_options_keyboard(menu_key))
            except Exception as e:
                send_message(chat_id, f"❌ Error saving text: {e}")
            finally:
                if chat_id in user_states: del user_states[chat_id]
                if chat_id in temp_data: del temp_data[chat_id]
            return

        elif state == "wait_for_menu_btn" and text:
            try:
                menu_key = temp_data[chat_id]["menu_key"]
                if "-" in text:
                    parts = text.split("-", 1)
                    btn_text = parts[0].strip()
                    btn_url = parts[1].strip()

                    emoji_id = None
                    emoji_char = ""
                    for ent in msg.get("entities", []):
                        if ent.get("type") == "custom_emoji":
                            emoji_id = ent.get("custom_emoji_id")
                            offset = ent.get("offset", 0)
                            length = ent.get("length", 0)
                            b_text = text.encode('utf-16-le')
                            emoji_char = b_text[offset*2:(offset+length)*2].decode('utf-16-le')
                            break

                    if emoji_char:
                        btn_text = btn_text.replace(emoji_char, "").strip()

                    btn_data = {"text": btn_text, "url": btn_url, "style": "primary"}
                    if emoji_id:
                        btn_data["icon_custom_emoji_id"] = emoji_id

                    bot_settings["custom_messages"][menu_key]["buttons"].append(btn_data)
                    save_db()
                    delete_message(chat_id, msg["message_id"])
                    edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"{PEM['gear']} <b>Edit Inline Buttons: {menu_key.upper()}</b>"), reply_markup=menu_buttons_list_keyboard(menu_key))
                else:
                    send_message(chat_id, render_body_text(f"{PEM['no']} Invalid format. Use <code>Button Text - https://link.com</code>"))
            except Exception:
                pass
            finally:
                if chat_id in user_states: del user_states[chat_id]
                if chat_id in temp_data: del temp_data[chat_id]
            return

        # =========================================================
        # TEST MESSAGE FLOW
        # =========================================================
        elif state == "wait_for_test_service" and text:
            temp_data[chat_id]["service"] = text.strip()
            user_states[chat_id] = "wait_for_test_number"
            send_message(chat_id, render_body_text("📝 Send the Number (e.g. +8801712345678):"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_test_number" and text:
            temp_data[chat_id]["number"] = text.strip()
            user_states[chat_id] = "wait_for_test_otp"
            send_message(chat_id, render_body_text("📝 Send the OTP (e.g. 556677):"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_test_otp" and text:
            temp_data[chat_id]["otp"] = text.strip()
            user_states[chat_id] = "wait_for_test_lang"
            send_message(chat_id, render_body_text("📝 Send the Language (e.g. EN, AR):"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_test_lang" and text:
            lang = text.strip().upper()
            if not lang.startswith("#"):
                lang = "#" + lang

            srv = temp_data[chat_id]["service"]
            num = temp_data[chat_id]["number"]
            otp = temp_data[chat_id]["otp"]

            char, iso = get_flag_and_code(num)
            lang_name = LANG_MAP.get(lang, "English") if 'LANG_MAP' in globals() else lang.replace("#", "")
            full_sms = f"{srv} code: {otp}"
            disp = "+" + re.sub(r"\D", "", str(num))
            post = build_group_text(disp, iso, None, lang_name, full_sms, service=srv, otp=otp)
            for fw in bot_settings.get("fw_groups", []):
                enqueue_group_send(fw["chat_id"], post, {"inline_keyboard": group_keyboard(full_sms, fw)})

            send_message(chat_id, render_body_text(f"{PEM['ok']} Test message formatted and sent to all Forward Groups!"), reply_markup=main_menu(chat_id))
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        # =========================================================
        # EMOJI EXTRACT (Single Emoji Add)
        # =========================================================
        elif state == "wait_for_emoji_extract":
            entities = msg.get("entities", [])
            custom_emoji_id = None
            emoji_text = ""
            for ent in entities:
                if ent.get("type") == "custom_emoji":
                    custom_emoji_id = ent.get("custom_emoji_id")
                    offset = ent.get("offset", 0)
                    length = ent.get("length", 0)
                    b_text = msg.get("text", "").encode('utf-16-le')
                    emoji_text = b_text[offset*2:(offset+length)*2].decode('utf-16-le')
                    break

            if custom_emoji_id:
                temp_data[chat_id] = {"id": custom_emoji_id, "char": emoji_text}
                user_states[chat_id] = "wait_for_emoji_details"
                send_message(chat_id, render_body_text(f"{PEM['ok']} Emoji ID পাওয়া গেছে: <code>{custom_emoji_id}</code>\n\n📌 এখন এটি সেভ করার জন্য টাইপ এবং নাম লিখুন।\n\n<b>ফরমেট:</b>\n`FLAG | 880 | BD | Bangladesh`\nঅথবা\n`APP | WhatsApp`"), reply_markup=get_cancel_kb())
            else:
                send_message(chat_id, render_body_text(f"{PEM['no']} কোনো Premium Emoji পাওয়া যায়নি! দয়া করে Custom Emoji সেন্ড করুন।"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_emoji_details" and text:
            parts = [p.strip() for p in text.split("|")]
            mode = parts[0].upper()
            eid = temp_data[chat_id]["id"]
            char = temp_data[chat_id]["char"]

            if mode == "FLAG" and len(parts) == 4:
                code, iso, name = parts[1], parts[2], parts[3]
                bot_settings["premium_flags"][code] = {"char": char, "iso": iso.upper(), "name": name, "id": eid}
                save_db()
                send_message(chat_id, render_body_text(f"{PEM['ok']} Flag Emoji সেভ হয়েছে!\nCode: {code} | Name: {name}"), reply_markup=emoji_settings_keyboard())
            elif mode == "APP" and len(parts) == 2:
                name = parts[1]
                bot_settings["premium_apps"][name.upper()] = {"char": char, "id": eid, "name": name.title()}
                save_db()
                send_message(chat_id, render_body_text(f"{PEM['ok']} App Emoji সেভ হয়েছে!\nName: {name}"), reply_markup=emoji_settings_keyboard())
            else:
                send_message(chat_id, render_body_text(f"{PEM['no']} ফরম্যাট ভুল!\n\nসঠিক ফরম্যাট:\n`FLAG | 880 | BD | Bangladesh`\n`APP | WhatsApp`"))
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        # =========================================================
        # EMOJI TXT UPLOAD
        # =========================================================
        elif state in ["wait_for_flag_txt", "wait_for_app_txt"] and "document" in msg:
            doc = msg["document"]
            if not doc["file_name"].endswith(".txt"):
                send_message(chat_id, render_body_text(f"{PEM['no']} Please upload a .txt file only."))
                return
            file_id = doc["file_id"]
            file_info = requests.get(f"{BASE_URL}/getFile?file_id={file_id}").json()
            file_path = file_info["result"]["file_path"]
            content = requests.get(f"{FILE_URL}{file_path}").text

            mode = "flags" if state == "wait_for_flag_txt" else "apps"
            count = 0

            if mode == "flags":
                for line in content.splitlines():
                    json_match = re.search(r'(\{.*\})', line)
                    if json_match:
                        try:
                            data = json.loads(json_match.group(1))
                            char = data.get("emoji")
                            eid = data.get("id")

                            prefix_str = line[:json_match.start()].strip()
                            code_match = re.search(r'\((\d+)\)', prefix_str)
                            iso_match = re.search(r'\(([A-Za-z]+)\)', prefix_str)

                            if code_match and iso_match and char and eid:
                                code = code_match.group(1)
                                iso = iso_match.group(1).upper()
                                name = prefix_str.replace(f"({code})", "").replace(f"({iso_match.group(1)})", "").replace(char, "").strip()
                                bot_settings["premium_flags"][code] = {"char": char, "iso": iso, "name": name, "id": eid}
                                count += 1
                        except:
                            pass
            else:
                for line in content.splitlines():
                    json_match = re.search(r'(\{.*\})', line)
                    if json_match:
                        try:
                            data = json.loads(json_match.group(1))
                            char = data.get("emoji")
                            eid = data.get("id")

                            name_part = line[:json_match.start()].strip()
                            name = name_part.replace(char, '').strip() if char else name_part

                            if char and eid and name:
                                bot_settings["premium_apps"][name.upper()] = {"char": char, "id": eid, "name": name}
                                count += 1
                        except:
                            pass

            save_db()
            send_message(chat_id, render_body_text(f"{PEM['ok']} Successfully loaded {count} Emojis!"), reply_markup=emoji_settings_keyboard())
            del user_states[chat_id]
            return

        # =========================================================
        # BROADCAST
        # =========================================================
        elif state == "wait_for_broadcast":
            msg_id = msg["message_id"]
            send_message(chat_id, render_body_text(f"{PEM['ok']} Broadcast started..."))
            import threading
            threading.Thread(target=broadcast_copymessage, args=(chat_id, msg_id)).start()
            del user_states[chat_id]
            return

        # =========================================================
        # NUMBER UPLOAD FLOW
        # =========================================================
        elif state == "wait_for_txt" and "document" in msg:
            doc = msg["document"]
            if not doc["file_name"].endswith(".txt"):
                send_message(chat_id, render_body_text(f"{PEM['no']} Please upload a .txt file only."))
                return
            file_id = doc["file_id"]
            file_info = requests.get(f"{BASE_URL}/getFile?file_id={file_id}").json()
            file_path = file_info["result"]["file_path"]
            file_content = requests.get(f"{FILE_URL}{file_path}").text

            temp_data[chat_id] = {"numbers": file_content.splitlines(), "filename": doc["file_name"]}
            user_states[chat_id] = "wait_for_service"
            send_message(chat_id, render_body_text(f"{PEM['ok']} File received.\n\n📌 Enter the service name (e.g., WHATSAPP):"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_service" and text:
            temp_data[chat_id]["service"] = text.upper()
            user_states[chat_id] = "wait_for_country"
            send_message(chat_id, render_body_text(f"{PEM['ok']} Service set.\n\n🌍 Enter the country name (e.g., YEMEN):"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_country" and text:
            country = text.upper()
            temp_data[chat_id]["country"] = country
            user_states[chat_id] = "wait_for_file_rate"
            send_message(chat_id, render_body_text(f"{PEM['ok']} Country set.\n\n💰 Enter the OTP reward rate for this file (e.g. 5.0):"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_file_rate" and text:
            try:
                rate = float(text.strip())
            except ValueError:
                send_message(chat_id, render_body_text("❌ Invalid rate! Please enter a number (e.g. 5.0):"), reply_markup=get_cancel_kb())
                return

            temp_data[chat_id]["rate"] = rate
            user_states[chat_id] = "wait_for_no_reward"
            send_message(chat_id, render_body_text(f"{PEM['ok']} Rate set.\n\n🚫 <b>No-reward apps</b> (optional)\nSend app names separated by comma. OTP from these apps will still reach the user's inbox and the group, but <b>no reward</b> will be given.\n\nExample: <code>TIKTOK, FACEBOOK</code>\nSend <code>-</code> to skip."), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_no_reward" and text:
            rate = temp_data[chat_id]["rate"]
            no_apps = parse_app_list(text)
            country = temp_data[chat_id]["country"]
            service = temp_data[chat_id]["service"]
            raw_numbers = temp_data[chat_id]["numbers"]

            clean_nums = []
            for num in raw_numbers:
                num = num.strip()
                if num:
                    if not num.startswith('+'): num = '+' + num
                    clean_nums.append(num)

            batch_id = str(uuid.uuid4())[:8]
            number_batches[batch_id] = {
                "filename": temp_data[chat_id]["filename"],
                "service": service,
                "country": country,
                "rate": rate,
                "no_reward_apps": no_apps,
                "numbers": [{"num": n, "shares": 0, "used_by": []} for n in clean_nums]
            }
            total_uploaded_stats += len(clean_nums)
            save_db()

            app_full_name, prem_app_html = get_service_info_html(service)
            prem_flag_html = get_flag_info_html(clean_nums[0]) if clean_nums else f"{PEM['world']} "

            plain_txt = render_body_text(f"➖➖➖➖➖➖➖➖\n《 NEW NUMBERS 》\n➖➖➖➖➖➖➖➖\n{prem_flag_html} {country} {prem_app_html} {service}\n➖➖➖➖➖➖➖➖\n📤 Total Added: <b>{len(clean_nums)}</b>\n💰 Reward: <b>{rate} TK</b>\n➖➖➖➖➖➖➖➖\nPress Get Number below!")
            rows = [
                (PEM['gear'], "SERVICE", f"{prem_app_html} <b>{html.escape(str(app_full_name))}</b>"),
                (PEM['world'], "COUNTRY", f"{prem_flag_html} <b>{html.escape(str(country))}</b>"),
                (PEM['num'], "CAPACITY", f"<b>{len(clean_nums)}</b>"),
            ]
            rate_rows = [(PEM['money'], "PER OTP", f"<b>{rate} Tk</b>")]
            rich_html = (f"<h2>{PEM['warn']} New Number Added!</h2>" + "<table bordered>" + "".join(f"<tr><td>{e} <b>{l}</b></td><td>{v}</td></tr>" for e, l, v in rows) + "</table>"
                         f"<h2>{PEM['money']} OTP RATE</h2>" + "<table bordered>" + "".join(f"<tr><td>{e} <b>{l}</b></td><td>{v}</td></tr>" for e, l, v in rate_rows) + "</table>")
            broadcast_txt = rich_pack(rich_html, plain_txt)
            bc_markup = {"inline_keyboard": [[{"text": "Get Number", "icon_custom_emoji_id": "5337132498965010628", "url": f"https://t.me/{BOT_USERNAME}?start=getnumber", "style": "primary"}]]}

            send_message(chat_id, render_body_text(f"{PEM['ok']} Numbers added to local stock with {rate} TK rate!"))

            def simple_broadcast(txt):
                for u_id in list(all_known_users):
                    try:
                        send_message(u_id, txt, reply_markup=copy.deepcopy(bc_markup))
                    except Exception:
                        pass
                    time.sleep(0.04)
            pending_broadcasts[chat_id] = {"txt": broadcast_txt, "fn": simple_broadcast}
            send_message(chat_id, render_body_text("📢 <b>Send this notice to all users?</b>"))
            _prev_kb = copy.deepcopy(bc_markup)["inline_keyboard"] + [[
                {"text": "Allow", "callback_data": "bc_allow", "style": "success"},
                {"text": "Deny", "callback_data": "bc_deny", "style": "danger"}]]
            send_message(chat_id, broadcast_txt, reply_markup={"inline_keyboard": _prev_kb})

            del user_states[chat_id]
            del temp_data[chat_id]
            return
            
        # =========================================================
        # STEX KEY INPUT
        # =========================================================
        elif state == "wait_for_add_stex_key" and text:
            bot_settings["stex_keys"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ StexSMS API Key Added! Total Keys: {len(bot_settings.get('stex_keys', []))}"), reply_markup=stex_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        # =========================================================
        # VOLTX KEY INPUT
        # =========================================================
        elif state == "wait_for_add_voltx_key" and text:
            bot_settings["voltx_keys"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ Voltx API Key Added! Total Keys: {len(bot_settings.get('voltx_keys', []))}"), reply_markup=voltx_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        # =========================================================
        # STEX SEARCH COUNTRY ADD
        # =========================================================
        elif state == "wait_for_add_sc" and text:
            code = text.strip().replace("+", "")
            if "search_countries" not in bot_settings: bot_settings["search_countries"] = []
            bot_settings["search_countries"].append(code)
            save_db()
            delete_message(chat_id, msg["message_id"])
            kb = []
            for idx, c in enumerate(bot_settings.get("search_countries", [])):
                kb.append([{"text": f"❌ Delete {c}", "callback_data": f"del_sc_{idx}", "style": "danger"}])
            kb.append([{"text": "➕ Add Country Code", "callback_data": "add_search_country", "style": "success"}])
            kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "stex_control", "style": "primary"}])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("🌍 <b>Allowed Search Countries:</b>\nOnly these country codes will be allowed in Search Number."), reply_markup={"inline_keyboard": kb})
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        # =========================================================
        # VOLTX SEARCH COUNTRY ADD
        # =========================================================
        elif state == "wait_for_add_vsc" and text:
            code = text.strip().replace("+", "")
            if "voltx_search_countries" not in bot_settings: bot_settings["voltx_search_countries"] = []
            bot_settings["voltx_search_countries"].append(code)
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "voltx_search_country", "id": "internal"}, chat_id, temp_data[chat_id]["msg_id"], "voltx_search_country")
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        # =========================================================
        # STEX SERVICE NAME
        # =========================================================
        elif state == "wait_nx_srv_name" and text:
            srv = text.strip().upper()
            if "stex_services" not in bot_settings: bot_settings["stex_services"] = {}
            if srv not in bot_settings["stex_services"]: bot_settings["stex_services"][srv] = {}
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "manage_stex_srv", "id": "internal"}, chat_id, temp_data[chat_id]["msg_id"], "manage_stex_srv")
            del user_states[chat_id]
            return

        # =========================================================
        # STEX COUNTRY NAME
        # =========================================================
        elif state == "wait_nx_cnt_name" and text:
            cnt = text.strip()
            srv = temp_data[chat_id]["srv"]
            if cnt not in bot_settings["stex_services"][srv]: bot_settings["stex_services"][srv][cnt] = []
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"nx_srv_{srv}", "id": "internal"}, chat_id, temp_data[chat_id]["msg_id"], f"nx_srv_{srv}")
            del user_states[chat_id]
            return

        # =========================================================
        # STEX RANGE ADD
        # =========================================================
        elif state == "wait_nx_addr" and text:
            srv, cnt = temp_data[chat_id]["srv"], temp_data[chat_id]["cnt"]
            new_range = text.strip().replace("+", "")

            if new_range not in bot_settings["stex_services"][srv][cnt]:
                bot_settings["stex_services"][srv][cnt].append(new_range)

                if "search_countries" not in bot_settings:
                    bot_settings["search_countries"] = []
                if new_range not in bot_settings["search_countries"]:
                    bot_settings["search_countries"].append(new_range)

                save_db()

            delete_message(chat_id, msg["message_id"])
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"nx_cnt_{srv}_{cnt}", "id": "internal"}, chat_id, temp_data[chat_id]["msg_id"], f"nx_cnt_{srv}_{cnt}")
            del user_states[chat_id]
            return

        # =========================================================
        # VOLTX SERVICE NAME
        # =========================================================
        elif state == "wait_vx_srv_name" and text:
            srv = text.strip().upper()
            if "voltx_services" not in bot_settings: bot_settings["voltx_services"] = {}
            if srv not in bot_settings["voltx_services"]: bot_settings["voltx_services"][srv] = {}
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "manage_voltx_srv", "id": "internal"}, chat_id, temp_data[chat_id]["msg_id"], "manage_voltx_srv")
            del user_states[chat_id]
            return

        # =========================================================
        # VOLTX COUNTRY NAME
        # =========================================================
        elif state == "wait_vx_cnt_name" and text:
            cnt = text.strip()
            srv = temp_data[chat_id]["srv"]
            if cnt not in bot_settings["voltx_services"][srv]: bot_settings["voltx_services"][srv][cnt] = []
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"vx_srv_{srv}", "id": "internal"}, chat_id, temp_data[chat_id]["msg_id"], f"vx_srv_{srv}")
            del user_states[chat_id]
            return

        # =========================================================
        # VOLTX RANGE ADD
        # =========================================================
        elif state == "wait_vx_addr" and text:
            srv, cnt = temp_data[chat_id]["srv"], temp_data[chat_id]["cnt"]
            new_range = text.strip().replace("+", "")

            if new_range not in bot_settings["voltx_services"][srv][cnt]:
                bot_settings["voltx_services"][srv][cnt].append(new_range)

                if "voltx_search_countries" not in bot_settings:
                    bot_settings["voltx_search_countries"] = []
                if new_range not in bot_settings["voltx_search_countries"]:
                    bot_settings["voltx_search_countries"].append(new_range)

                save_db()

            delete_message(chat_id, msg["message_id"])
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"vx_cnt_{srv}_{cnt}", "id": "internal"}, chat_id, temp_data[chat_id]["msg_id"], f"vx_cnt_{srv}_{cnt}")
            del user_states[chat_id]
            return

        # =========================================================
        # ZENEX KEY INPUT
        # =========================================================
        elif state == "wait_for_add_zenex_key" and text:
            bot_settings["zenex_keys"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ Zenex API Key Added! Total Keys: {len(bot_settings.get('zenex_keys', []))}"), reply_markup=zenex_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        # =========================================================
        # ZENEX SEARCH COUNTRY
        # =========================================================
        elif state == "wait_for_add_zsc" and text:
            code = text.strip().replace("+", "")
            if "zenex_search_countries" not in bot_settings: bot_settings["zenex_search_countries"] = []
            bot_settings["zenex_search_countries"].append(code)
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "zenex_search_country", "id": "internal"}, chat_id, temp_data[chat_id]["msg_id"], "zenex_search_country")
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        # =========================================================
        # ZENEX SERVICE / COUNTRY / RANGE
        # =========================================================
        elif state == "wait_zx_srv_name" and text:
            srv = text.strip().upper()
            if "zenex_services" not in bot_settings: bot_settings["zenex_services"] = {}
            if srv not in bot_settings["zenex_services"]: bot_settings["zenex_services"][srv] = {}
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "manage_zenex_srv", "id": "internal"}, chat_id, temp_data[chat_id]["msg_id"], "manage_zenex_srv")
            del user_states[chat_id]
            return

        elif state == "wait_zx_cnt_name" and text:
            cnt = text.strip()
            srv = temp_data[chat_id]["srv"]
            if cnt not in bot_settings["zenex_services"][srv]: bot_settings["zenex_services"][srv][cnt] = []
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"zx_srv_{srv}", "id": "internal"}, chat_id, temp_data[chat_id]["msg_id"], f"zx_srv_{srv}")
            del user_states[chat_id]
            return

        elif state == "wait_zx_addr" and text:
            srv, cnt = temp_data[chat_id]["srv"], temp_data[chat_id]["cnt"]
            new_range = text.strip().replace("+", "")
            if new_range not in bot_settings["zenex_services"][srv][cnt]:
                bot_settings["zenex_services"][srv][cnt].append(new_range)
                if "zenex_search_countries" not in bot_settings: bot_settings["zenex_search_countries"] = []
                if new_range not in bot_settings["zenex_search_countries"]: bot_settings["zenex_search_countries"].append(new_range)
                save_db()
            delete_message(chat_id, msg["message_id"])
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"zx_cnt_{srv}_{cnt}", "id": "internal"}, chat_id, temp_data[chat_id]["msg_id"], f"zx_cnt_{srv}_{cnt}")
            del user_states[chat_id]
            return

        # =========================================================
        # ZEBRA KEY INPUT
        # =========================================================
        elif state == "wait_for_add_zebra_key" and text:
            bot_settings["zebra_keys"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ Zebra API Key Added! Total Keys: {len(bot_settings.get('zebra_keys', []))}"), reply_markup=zebra_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        # =========================================================
        # ZEBRA SEARCH COUNTRY
        # =========================================================
        elif state == "wait_for_add_msc" and text:
            code = text.strip().replace("+", "")
            if "zebra_search_countries" not in bot_settings: bot_settings["zebra_search_countries"] = []
            bot_settings["zebra_search_countries"].append(code)
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "zebra_search_country", "id": "internal"}, chat_id, temp_data[chat_id]["msg_id"], "zebra_search_country")
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        # =========================================================
        # ZEBRA SERVICE / COUNTRY / RANGE
        # =========================================================
        elif state == "wait_zbr_srv_name" and text:
            srv = text.strip().upper()
            if "zebra_services" not in bot_settings: bot_settings["zebra_services"] = {}
            if srv not in bot_settings["zebra_services"]: bot_settings["zebra_services"][srv] = {}
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "manage_zebra_srv", "id": "internal"}, chat_id, temp_data[chat_id]["msg_id"], "manage_zebra_srv")
            del user_states[chat_id]
            return

        elif state == "wait_zbr_cnt_name" and text:
            cnt = text.strip()
            srv = temp_data[chat_id]["srv"]
            if cnt not in bot_settings["zebra_services"][srv]: bot_settings["zebra_services"][srv][cnt] = []
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"zbr_srv_{srv}", "id": "internal"}, chat_id, temp_data[chat_id]["msg_id"], f"zbr_srv_{srv}")
            del user_states[chat_id]
            return

        elif state == "wait_zbr_addr" and text:
            srv, cnt = temp_data[chat_id]["srv"], temp_data[chat_id]["cnt"]
            new_range = text.strip().replace("+", "")
            if new_range not in bot_settings["zebra_services"][srv][cnt]:
                bot_settings["zebra_services"][srv][cnt].append(new_range)
                if "zebra_search_countries" not in bot_settings: bot_settings["zebra_search_countries"] = []
                if new_range not in bot_settings["zebra_search_countries"]: bot_settings["zebra_search_countries"].append(new_range)
                save_db()
            delete_message(chat_id, msg["message_id"])
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"zbr_cnt_{srv}_{cnt}", "id": "internal"}, chat_id, temp_data[chat_id]["msg_id"], f"zbr_cnt_{srv}_{cnt}")
            del user_states[chat_id]
            return

        # =========================================================
        # MK NETWORK INPUTS
        # =========================================================
        elif state == "wait_for_add_mk_key" and text:
            if "mk_keys" not in bot_settings: bot_settings["mk_keys"] = []
            bot_settings["mk_keys"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ MK Network Key Added! Total Keys: {len(bot_settings.get('mk_keys', []))}"), reply_markup=mk_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_mksc" and text:
            code = text.strip().replace("+", "")
            if "mk_search_countries" not in bot_settings: bot_settings["mk_search_countries"] = []
            bot_settings["mk_search_countries"].append(code)
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "mk_search_country", "id": "internal"}, chat_id, temp_data[chat_id]["msg_id"], "mk_search_country")
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_mk_srv_name" and text:
            srv = text.strip().upper()
            if "mk_services" not in bot_settings: bot_settings["mk_services"] = {}
            if srv not in bot_settings["mk_services"]: bot_settings["mk_services"][srv] = {}
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "manage_mk_srv", "id": "internal"}, chat_id, temp_data[chat_id]["msg_id"], "manage_mk_srv")
            del user_states[chat_id]
            return

        elif state == "wait_mk_cnt_name" and text:
            cnt = text.strip()
            srv = temp_data[chat_id]["srv"]
            if cnt not in bot_settings["mk_services"][srv]: bot_settings["mk_services"][srv][cnt] = []
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"mk_srv_{srv}", "id": "internal"}, chat_id, temp_data[chat_id]["msg_id"], f"mk_srv_{srv}")
            del user_states[chat_id]
            return

        elif state == "wait_mk_addr" and text:
            srv, cnt = temp_data[chat_id]["srv"], temp_data[chat_id]["cnt"]
            new_range = text.strip().replace("+", "")
            if new_range not in bot_settings["mk_services"][srv][cnt]:
                bot_settings["mk_services"][srv][cnt].append(new_range)
                if "mk_search_countries" not in bot_settings: bot_settings["mk_search_countries"] = []
                if new_range not in bot_settings["mk_search_countries"]: bot_settings["mk_search_countries"].append(new_range)
                save_db()
            delete_message(chat_id, msg["message_id"])
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"mk_cnt_{srv}_{cnt}", "id": "internal"}, chat_id, temp_data[chat_id]["msg_id"], f"mk_cnt_{srv}_{cnt}")
            del user_states[chat_id]
            return

        # =========================================================
        # SCARFACE INPUTS
        # =========================================================
        elif state == "wait_for_add_scar_key" and text:
            if "scar_keys" not in bot_settings: bot_settings["scar_keys"] = []
            bot_settings["scar_keys"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ ScarFace Key Added! Total Keys: {len(bot_settings.get('scar_keys', []))}"), reply_markup=scar_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_scarsc" and text:
            code = text.strip().replace("+", "")
            if "scar_search_countries" not in bot_settings: bot_settings["scar_search_countries"] = []
            bot_settings["scar_search_countries"].append(code)
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "scar_search_country", "id": "internal"}, chat_id, temp_data[chat_id]["msg_id"], "scar_search_country")
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_scar_srv_name" and text:
            srv = text.strip().upper()
            if "scar_services" not in bot_settings: bot_settings["scar_services"] = {}
            if srv not in bot_settings["scar_services"]: bot_settings["scar_services"][srv] = {}
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "manage_scar_srv", "id": "internal"}, chat_id, temp_data[chat_id]["msg_id"], "manage_scar_srv")
            del user_states[chat_id]
            return

        elif state == "wait_scar_cnt_name" and text:
            cnt = text.strip()
            srv = temp_data[chat_id]["srv"]
            if cnt not in bot_settings["scar_services"][srv]: bot_settings["scar_services"][srv][cnt] = []
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"scar_srv_{srv}", "id": "internal"}, chat_id, temp_data[chat_id]["msg_id"], f"scar_srv_{srv}")
            del user_states[chat_id]
            return

        elif state == "wait_scar_addr" and text:
            srv, cnt = temp_data[chat_id]["srv"], temp_data[chat_id]["cnt"]
            new_range = text.strip().replace("+", "")
            if new_range not in bot_settings["scar_services"][srv][cnt]:
                bot_settings["scar_services"][srv][cnt].append(new_range)
                if "scar_search_countries" not in bot_settings: bot_settings["scar_search_countries"] = []
                if new_range not in bot_settings["scar_search_countries"]: bot_settings["scar_search_countries"].append(new_range)
                save_db()
            delete_message(chat_id, msg["message_id"])
            handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"scar_cnt_{srv}_{cnt}", "id": "internal"}, chat_id, temp_data[chat_id]["msg_id"], f"scar_cnt_{srv}_{cnt}")
            del user_states[chat_id]
            return

        # =========================================================
        # WITHDRAWAL METHOD ADD
        # =========================================================
        elif state == "wait_for_add_wm" and text:
            bot_settings["w_methods"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("💳 <b>WITHDRAWAL METHODS</b>\n\nManage your withdrawal methods below:"), reply_markup=w_methods_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        # =========================================================
        # FORCE JOIN CHANNEL ADD
        # =========================================================
        elif state == "wait_for_add_fj" and text:
            bot_settings["fj_channels"].append(parse_chat_id(text))
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("🔗 <b>FORCE JOIN SYSTEM</b>\nManage channels below:\n<i>(Note: For private links, use numeric IDs like -100...)</i>"), reply_markup=fj_settings_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        # =========================================================
        # ADMIN ADD
        # =========================================================
        elif state == "wait_for_add_adm" and text:
            if text.isdigit():
                bot_settings["admins"].append(int(text))
                save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("👥 <b>ADMIN MANAGEMENT</b>\nManage your bot admins below:"), reply_markup=admin_settings_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        # =========================================================
        # OTP FORWARD GROUP ADD
        # =========================================================
        elif state == "wait_for_add_fw_id" and text:
            bot_settings["fw_groups"].append({"chat_id": text.strip(), "buttons": []})
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("🛡 <b>OTP GROUP MANAGEMENT</b>\nManage settings below:"), reply_markup=otp_groups_list_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        # =========================================================
        # OTP FORWARD GROUP BUTTON ADD
        # =========================================================
        elif state == "wait_for_add_fw_btn" and text:
            fw_idx = temp_data[chat_id]["fw_idx"]
            if "-" in text:
                parts = text.split("-", 1)
                btn_text = parts[0].strip()
                btn_url = parts[1].strip()

                emoji_id = None
                emoji_char = ""
                for ent in msg.get("entities", []):
                    if ent.get("type") == "custom_emoji":
                        emoji_id = ent.get("custom_emoji_id")
                        offset = ent.get("offset", 0)
                        length = ent.get("length", 0)
                        b_text = text.encode('utf-16-le')
                        emoji_char = b_text[offset*2:(offset+length)*2].decode('utf-16-le')
                        break

                if emoji_char:
                    btn_text = btn_text.replace(emoji_char, "").strip()

                btn_data = {"text": btn_text, "url": btn_url}
                if emoji_id:
                    btn_data["icon_custom_emoji_id"] = emoji_id

                bot_settings["fw_groups"][fw_idx]["buttons"].append(btn_data)
                save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"🛡 <b>Manage Group:</b> {bot_settings['fw_groups'][fw_idx]['chat_id']}"), reply_markup=specific_fw_group_keyboard(fw_idx))
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        # =========================================================
        # OTP GROUP LINK EDIT
        # =========================================================
        elif state == "wait_for_otp_link" and text:
            bot_settings["otp_link"] = text.strip()
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("🛡 <b>OTP GROUP MANAGEMENT</b>\nManage settings below:"), reply_markup=otp_groups_list_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        # =========================================================
        # PANEL NAME INPUT
        # =========================================================
        elif state == "wait_bct_text" and text:
            d = temp_data.get(chat_id, {})
            delete_message(chat_id, msg["message_id"])
            pending_bct[chat_id] = {"group": d.get("group", "all"), "text": text}
            user_states.pop(chat_id, None)
            kb = [
                [{"text": "Send Now", "callback_data": "bct_send_0", "style": "success"}],
                [{"text": "In 5 min", "callback_data": "bct_send_5", "style": "primary"},
                 {"text": "In 15 min", "callback_data": "bct_send_15", "style": "primary"}],
                [{"text": "In 30 min", "callback_data": "bct_send_30", "style": "primary"},
                 {"text": "In 60 min", "callback_data": "bct_send_60", "style": "primary"}],
                [{"text": "Cancel", "callback_data": "bct_menu", "style": "danger"}],
            ]
            edit_message(chat_id, d.get("msg_id"), render_body_text(f"👀 <b>PREVIEW</b> ({pending_bct[chat_id]['group']})\n━━━━━━━━━━━━━━━\n{text}\n━━━━━━━━━━━━━━━"), reply_markup={"inline_keyboard": kb})
            temp_data.pop(chat_id, None)
            return

        elif state == "wait_ta_step" and text:
            d = temp_data.get(chat_id, {})
            i = d.get("ta_i", 0)
            val = text.strip()
            delete_message(chat_id, msg["message_id"])
            key, label, hint, check = TA_STEPS[i]
            if not check(val):
                edit_message(chat_id, d["msg_id"], _ta_prompt(i, err=True), reply_markup=_ta_cancel_kb())
                return
            d["ta"][key] = val
            if i + 1 < len(TA_STEPS):
                d["ta_i"] = i + 1
                edit_message(chat_id, d["msg_id"], _ta_prompt(i + 1), reply_markup=_ta_cancel_kb())
            else:
                user_states.pop(chat_id, None)
                temp_data.pop(chat_id, None)
                edit_message(chat_id, d["msg_id"], render_body_text("⏳ Sending your application..."))
                _ta_finish(chat_id, msg.get("from", {}).get("first_name", "User"), msg.get("from", {}).get("username", ""), d["ta"])
            return

        elif state in ("wait_ta_tg", "wait_ta_wa") and text:
            d = temp_data.get(chat_id, {})
            delete_message(chat_id, msg["message_id"])
            bot_settings["ta_tg" if state == "wait_ta_tg" else "ta_wa"] = text.strip()
            save_db()
            user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
            edit_message(chat_id, d.get("msg_id"), render_body_text("✅ Saved."), reply_markup={"inline_keyboard": [[{"text": "Back", "callback_data": "ta_menu", "style": "primary"}]]})
            return

        elif state == "wait_fl_edit" and text:
            d = temp_data.get(chat_id, {})
            b = number_batches.get(d.get("b_id"))
            delete_message(chat_id, msg["message_id"])
            if b:
                val = text.strip()
                try:
                    if d["field"] == "noreward":
                        b["no_reward_apps"] = parse_app_list(val)
                    else:
                        b[d["field"]] = float(val) if d["field"] == "rate" else val
                    save_db()
                except ValueError:
                    send_message(chat_id, render_body_text("❌ Rate must be a number. Try again:"))
                    return
                edit_message(chat_id, d["msg_id"], render_body_text(file_detail_text(d["b_id"])), reply_markup=file_detail_kb(d["b_id"]))
            user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
            return

        elif state == "wait_for_panel_name" and text:
            p_name = text.strip()
            t_key = temp_data[chat_id].get("add_type", "api")
            msg_id = temp_data[chat_id]["msg_id"]
            delete_message(chat_id, msg["message_id"])

            if t_key == "logc":
                user_states[chat_id] = "wait_for_cpanel_url"
                temp_data[chat_id] = {"msg_id": msg_id, "p_data": {
                    "name": p_name, "type": "Auto Captcha Panel", "status": "ON", "records": 0, "login_status": "⏳ Pending First Login"
                }}
                edit_message(chat_id, msg_id, render_body_text("1️⃣ <b>Login URL</b>\n➡️ Panel এর Login Link দিন:"), reply_markup=get_cancel_kb())
                return
            else:
                _is_json = (t_key == "json")
                bot_settings["panels"].append({
                    "name": p_name, "type": "JSON Panel" if _is_json else "API Panel", "status": "OFF", "api_url": "", "token": "", "records": 0
                })
                save_db()
                _bk = "manage_json_panels" if _is_json else "manage_api_panels"
                handle_admin_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": _bk, "id": "internal"}, chat_id, msg_id, _bk)
                if chat_id in user_states: del user_states[chat_id]
                if chat_id in temp_data: del temp_data[chat_id]
                return

        # =========================================================
        # PANEL API URL
        # =========================================================
        elif state == "wait_for_p_api" and text:
            idx = temp_data[chat_id]["p_idx"]
            bot_settings["panels"][idx]["api_url"] = text.strip()
            save_db()
            delete_message(chat_id, msg["message_id"])
            p = bot_settings["panels"][idx]
            ui_text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>API URL:</b> <code>{p.get('api_url', 'None')}</code>\n<b>Token:</b> <code>{p.get('token', 'None')}</code>"
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(ui_text), reply_markup=panel_config_keyboard(idx))
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        # =========================================================
        # PANEL TOKEN
        # =========================================================
        elif state == "wait_for_p_tok" and text:
            idx = temp_data[chat_id]["p_idx"]
            bot_settings["panels"][idx]["token"] = text.strip()
            save_db()
            delete_message(chat_id, msg["message_id"])
            p = bot_settings["panels"][idx]
            ui_text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>API URL:</b> <code>{p.get('api_url', 'None')}</code>\n<b>Token:</b> <code>{p.get('token', 'None')}</code>"
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(ui_text), reply_markup=panel_config_keyboard(idx))
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        # =========================================================
        # PANEL FULL API URL
        # =========================================================
        elif state == "wait_for_p_fapi" and text:
            idx = temp_data[chat_id]["p_idx"]
            bot_settings["panels"][idx]["full_api_url"] = text.strip()
            save_db()
            delete_message(chat_id, msg["message_id"])
            p = bot_settings["panels"][idx]
            ui_text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>API URL:</b> <code>{p.get('api_url', 'None')}</code>\n<b>Full API URL:</b> <code>{p.get('full_api_url', 'None')}</code>"
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(ui_text), reply_markup=panel_config_keyboard(idx))
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        # =========================================================
        # PANEL RECORDS
        # =========================================================
        elif state == "wait_for_p_rec" and text:
            if text.isdigit():
                idx = temp_data[chat_id]["p_idx"]
                bot_settings["panels"][idx]["records"] = int(text)
                save_db()
                delete_message(chat_id, msg["message_id"])
                p = bot_settings["panels"][idx]
                ui_text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>API URL:</b> <code>{p.get('api_url', 'None')}</code>\n<b>Token:</b> <code>{p.get('token', 'None')}</code>"
                edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(ui_text), reply_markup=panel_config_keyboard(idx))
            else:
                send_message(chat_id, render_body_text("❌ Please enter a valid number! Try again."), reply_markup=get_cancel_kb())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        # =========================================================
        # RDX SETTINGS INPUT
        # =========================================================
        elif state == "set_rdx":
            msg_id = temp_data[chat_id]["msg_id"]
            key = temp_data[chat_id]["key"]
            try:
                if key in ["min_withdraw", "otp_reward", "refer_reward"]: bot_settings[key] = float(text)
                elif key in ["cooldown", "num_req", "num_share"]: bot_settings[key] = int(text)
                else: bot_settings[key] = text
                save_db()
                delete_message(chat_id, msg["message_id"])
                edit_message(chat_id, msg_id, render_body_text("🕹 <b>RDX CONTROL PANEL</b>"), reply_markup=rdx_control_keyboard())
            except:
                delete_message(chat_id, msg["message_id"])
                edit_message(chat_id, msg_id, render_body_text("🕹 <b>RDX CONTROL PANEL</b>\n\n❌ Invalid value!"), reply_markup=rdx_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        # =========================================================
        # SEARCH NUMBER
        # =========================================================
        elif state == "wait_for_search" and text:
            query = text.strip().replace("+", "")
            if not query.isdigit() or len(query) < 3 or len(query) > 9:
                send_message(chat_id, render_body_text("❌ Please enter a valid 3 to 9 digit number!"))
                return

            wait_msg = send_message(chat_id, render_body_text("⌛ <i>Processing... Finding Number...</i>"))
            wait_msg_id = wait_msg.get("result", {}).get("message_id")

            found_indices = []
            for b_id, b_data in number_batches.items():
                if b_data.get("stopped"): continue
                for idx, n_obj in enumerate(b_data["numbers"]):
                    if n_obj["num"].replace("+", "").startswith(query) and chat_id not in n_obj.get("used_by", []):
                        found_indices.append((b_id, idx))

            fetched_nums = []
            is_voltx_used = False
            is_zebra_used = False
            if not found_indices:
                stex_allowed = bot_settings.get("search_countries", [])
                voltx_allowed = bot_settings.get("voltx_search_countries", [])
                zebra_allowed = bot_settings.get("zebra_search_countries", [])

                is_stex_allowed = any(query.startswith(c) for c in stex_allowed) if stex_allowed else False
                is_voltx_allowed = any(query.startswith(c) for c in voltx_allowed) if voltx_allowed else False
                is_zebra_allowed = any(query.startswith(c) for c in zebra_allowed) if zebra_allowed else False

                if not is_stex_allowed and not is_voltx_allowed and not is_zebra_allowed:
                    if wait_msg_id: delete_message(chat_id, wait_msg_id)
                    send_message(chat_id, render_body_text("❌ This country code is not allowed!"), reply_markup=main_menu(chat_id))
                    del user_states[chat_id]
                    return

                if wait_msg_id: edit_message(chat_id, wait_msg_id, render_body_text("⌛ <i>Processing... Finding Number via API...</i>"))

                req_count = bot_settings.get("num_req", 1)

                if is_zebra_allowed:
                    zebra_keys = bot_settings.get("zebra_keys", [])
                    def _one_zebra():
                        for api_key in zebra_keys:
                            try:
                                headers = {"MAuth": api_key}
                                res = _http.post(f"{ZEBRA_BASE_URL}/getnum", json={"range": query}, headers=headers, timeout=10)
                                resp_data = res.json()
                                zebra_rows = (resp_data.get("data") or {}).get("rows") or []
                                if resp_data.get("meta", {}).get("code") == 0 and zebra_rows:
                                    num_str = str(zebra_rows[0].get("number", "")).replace("+", "").strip()
                                    if num_str: return num_str
                            except:
                                continue
                        return None
                    for num_str in fetch_numbers_parallel(req_count - len(fetched_nums), _one_zebra):
                        if num_str in fetched_nums: continue
                        fetched_nums.append(num_str)
                        zebra_assigned_numbers[num_str] = chat_id
                        total_assigned_stats += 1
                        is_zebra_used = True

                if len(fetched_nums) < req_count and is_voltx_allowed and not is_zebra_used:
                    voltx_keys = bot_settings.get("voltx_keys", [])
                    def _one_voltx():
                        for api_key in voltx_keys:
                            try:
                                headers = {"mauthapi": api_key}
                                res = _http.post(f"{VOLTX_BASE_URL}/getnum", json={"rid": query}, headers=headers, timeout=10)
                                resp_data = res.json()
                                if resp_data.get("meta", {}).get("code") == 200 and resp_data.get("data"):
                                    num_str = str(resp_data["data"].get("no_plus_number", "")).replace("+", "")
                                    if not num_str: num_str = str(resp_data["data"].get("national_number", ""))
                                    if num_str: return num_str
                            except:
                                continue
                        return None
                    for num_str in fetch_numbers_parallel(req_count - len(fetched_nums), _one_voltx):
                        if num_str in fetched_nums: continue
                        fetched_nums.append(num_str)
                        voltx_assigned_numbers[num_str] = chat_id
                        total_assigned_stats += 1
                        is_voltx_used = True

                if len(fetched_nums) < req_count and is_stex_allowed and not is_voltx_used and not is_zebra_used:
                    stex_keys = bot_settings.get("stex_keys", [])
                    def _one_stex():
                        for api_key in stex_keys:
                            try:
                                headers = {"mauthapi": api_key}
                                res = _http.post(f"{STEX_BASE_URL}/getnum", json={"rid": query}, headers=headers, timeout=10)
                                resp_data = res.json()
                                if resp_data.get("meta", {}).get("code") == 200 and resp_data.get("data"):
                                    num_str = str(resp_data["data"].get("no_plus_number", "")).replace("+", "")
                                    if not num_str: num_str = str(resp_data["data"].get("national_number", ""))
                                    if num_str: return num_str
                            except:
                                continue
                        return None
                    for num_str in fetch_numbers_parallel(req_count - len(fetched_nums), _one_stex):
                        if num_str in fetched_nums: continue
                        fetched_nums.append(num_str)
                        stex_assigned_numbers[num_str] = chat_id
                        total_assigned_stats += 1

                if not fetched_nums:
                    if wait_msg_id: delete_message(chat_id, wait_msg_id)
                    send_message(chat_id, render_body_text("❌ Number out of stock!"), reply_markup=main_menu(chat_id))
                    del user_states[chat_id]
                    return
                save_db()
            else:
                random.shuffle(found_indices)
                for b_id, idx in found_indices:
                    if len(fetched_nums) >= bot_settings.get("num_req", 1): break
                    n_obj = number_batches[b_id]["numbers"][idx]
                    num_str = n_obj["num"]

                    fetched_nums.append(num_str)
                    _set_no_reward(num_str, number_batches[b_id])

                    n_obj["shares"] += 1
                    n_obj["used_by"].append(chat_id)
                    total_assigned_stats += 1

                    if n_obj["shares"] >= bot_settings.get("num_share", 1):
                        n_obj["to_remove"] = True
                        used_numbers_list.append(num_str)

                for b_id in number_batches:
                    number_batches[b_id]["numbers"] = [n for n in number_batches[b_id]["numbers"] if not n.get("to_remove")]
                save_db()

            kb = []
            flags_db = bot_settings.get("premium_flags", {})
            country_emoji_html = ""
            for num in fetched_nums:
                clean_num = str(num).replace("+", "")
                calling_code = get_calling_code(clean_num)
                national_num = clean_num[len(calling_code):] if clean_num.startswith(calling_code) else clean_num
                char_flag, iso = get_flag_and_code(num)
                flag_emoji_id = "5780471598922337683"
                for flag_code, flag_data in flags_db.items():
                    if iso == flag_data.get("iso"):
                        if "id" in flag_data:
                            flag_emoji_id = flag_data["id"]
                            country_emoji_html = f'<tg-emoji emoji-id="{flag_emoji_id}">{flag_data["char"]}</tg-emoji>'
                        break
                if not country_emoji_html: country_emoji_html = char_flag
                num_cc_map[clean_num] = clean_num; num_cc_map[national_num] = clean_num
                kb.append([{"text": f"+{clean_num}", "icon_custom_emoji_id": flag_emoji_id, "copy_text": {"text": f"+{clean_num}"}, "style": "success"}])

            if fetched_nums:
                kb.append([{"text": "Remove CC", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "del_cc_all", "style": "danger"}])

            vtx_ext = "_vtx" if is_voltx_used else "_zbr" if is_zebra_used else ""
            kb.append([{"text": "Change Number", "icon_custom_emoji_id": "5465368548702446780", "callback_data": f"c_n_s_{query}{vtx_ext}", "style": "danger"}])

            c_btns = bot_settings["custom_messages"].get("search_number", {}).get("buttons", [])
            for c_b in c_btns:
                b_copy = c_b.copy()
                if "style" not in b_copy: b_copy["style"] = "primary"
                kb.append([b_copy])

            kb.append([{"text": "OTP Group", "icon_custom_emoji_id": "5190447043545438788", "url": bot_settings["otp_link"], "style": "primary"}])

            custom_star_html = f'<tg-emoji emoji-id="5305517382138112561">⭐️</tg-emoji>'
            text_numbers = render_body_text(f"{country_emoji_html} {custom_star_html} NEW NUMBER\n")

            if wait_msg_id:
                edit_message(chat_id, wait_msg_id, text_numbers, reply_markup={"inline_keyboard": kb})
                user_active_sessions[chat_id] = {"msg_id": wait_msg_id, "nums": fetched_nums}
                record_history(chat_id, fetched_nums, locals().get("service", ""), locals().get("country", ""))
            else:
                msg_res = send_message(chat_id, text_numbers, reply_markup={"inline_keyboard": kb})
                if msg_res and "result" in msg_res:
                    user_active_sessions[chat_id] = {"msg_id": msg_res["result"]["message_id"], "nums": fetched_nums}
                    record_history(chat_id, fetched_nums, locals().get("service", ""), locals().get("country", ""))
            return

        # =========================================================
        # WITHDRAWAL AMOUNT
        # =========================================================
        elif state == "wait_for_withdraw_amount" and text:
            msg_id_to_edit = temp_data[chat_id].get("msg_id")
            try:
                amount = float(text.strip())
                bal = temp_data[chat_id]["balance"]
                min_w = bot_settings['min_withdraw']

                if amount < min_w:
                    if msg_id_to_edit: edit_message(chat_id, msg_id_to_edit, render_body_text(f"❌ Minimum withdrawal is {min_w} ৳!\n💰 Balance: {bal} ৳\n\n📝 Enter again:"), reply_markup=get_cancel_kb())
                    return
                if amount > bal:
                    if msg_id_to_edit: edit_message(chat_id, msg_id_to_edit, render_body_text(f"❌ You don't have enough balance!\n💰 Balance: {bal} ৳\n\n📝 Enter again:"), reply_markup=get_cancel_kb())
                    return

                temp_data[chat_id]["amount"] = amount
                user_states[chat_id] = "wait_for_withdraw_number"
                if msg_id_to_edit:
                    edit_message(chat_id, msg_id_to_edit, render_body_text(f"✅ Amount: {amount} ৳\n\n📱 Now send your <b>{temp_data[chat_id]['method']}</b> account number:"), reply_markup=get_cancel_kb())
            except ValueError:
                if msg_id_to_edit: edit_message(chat_id, msg_id_to_edit, render_body_text("❌ Invalid amount!\n\n📝 Please send a valid number:"), reply_markup=get_cancel_kb())
            return

        # =========================================================
        # 2FA KEY
        # =========================================================
        elif state == "wait_for_2fa_key" and text:
            msg_id_to_edit = temp_data.get(chat_id, {}).get("msg_id")
            delete_message(chat_id, msg.get("message_id"))

            if not msg_id_to_edit:
                send_message(chat_id, render_body_text("❌ Error: Message not found. Try again."))
                del user_states[chat_id]
                return

            try:
                secret = text.strip().replace(" ", "")
                totp = pyotp.TOTP(secret)
                code = totp.now()
                remaining_time = 30 - (int(time.time()) % 30)

                success_txt = (
                    f"━━━━━━━━━━━━━━━\n"
                    f"《 🔐 <b>2FA CODE</b> 》\n"
                    f"━━━━━━━━━━━━━━━\n"
                    f"🔐 <b>CODE:</b> <code>{code}</code>\n"
                    f"━━━━━━━━━━━━━━━\n"
                    f"🕓 <b>EXPIRES IN:</b> {remaining_time}s\n"
                    f"━━━━━━━━━━━━━━━"
                )
                kb = [[{"text": f"Click to copy {code}", "icon_custom_emoji_id": "5353022963132174959", "copy_text": {"text": code}, "style": "success"}],
                      [{"text": "Refresh", "icon_custom_emoji_id": "5420155432272438703", "callback_data": f"ref_2fa_{secret}", "style": "primary"},
                       {"text": "New Code", "icon_custom_emoji_id": "5352552689983067014", "callback_data": "gen_2fa", "style": "danger"}],
                      [{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]

                edit_message(chat_id, msg_id_to_edit, render_body_text(success_txt), reply_markup={"inline_keyboard": kb})
                del user_states[chat_id]
                if chat_id in temp_data: del temp_data[chat_id]
            except Exception:
                error_txt = "━━━━━━━━━━━━━━━\n《 🔑 <b>ENTER 2FA KEY</b> 》\n━━━━━━━━━━━━━━━\n📝 <b>SEND YOUR 2FA SECRET KEY</b>\n━━━━━━━━━━━━━━━\n❌ <b>Invalid Secret Key! Try again.</b>\n━━━━━━━━━━━━━━━"
                cancel_kb = {"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_2fa", "style": "danger"}]]}
                edit_message(chat_id, msg_id_to_edit, render_body_text(error_txt), reply_markup=cancel_kb)
            return

        # =========================================================
        # WITHDRAWAL ACCOUNT NUMBER
        # =========================================================
        elif state == "wait_for_withdraw_number":
            msg_id_to_edit = temp_data[chat_id].get("msg_id")

            method = temp_data[chat_id]["method"]
            amount = temp_data[chat_id]["amount"]
            number = text
            req_id = f"W_{str(uuid.uuid4())[:6].upper()}"

            first_name = msg.get("from", {}).get("first_name", "User")
            last_name = msg.get("from", {}).get("last_name", "")
            full_name = f"{first_name} {last_name}".strip()

            update_balance(chat_id, -amount)
            pending_withdrawals[req_id] = {"user_id": chat_id, "amount": amount, "method": method, "number": number, "full_name": full_name}

            if db:
                try:
                    db.collection('withdrawals').document(req_id).set({
                        "user_id": str(chat_id),
                        "amount": amount,
                        "method": method,
                        "status": "pending",
                        "timestamp": firestore.SERVER_TIMESTAMP
                    })
                except:
                    pass

            if bot_settings["w_group"]:
                admin_msg = f"🎙 <b>NEW WITHDRAWAL REQUEST</b>\n\n👤 <b>USER:</b> <a href='tg://user?id={chat_id}'>{full_name}</a>\n💳 <b>WITHDRAWAL:</b> {amount} TK\n🍏 <b>NUMBER:</b> <code>{number}</code>\n🏦 <b>METHOD:</b> {method}\n\n🧾 <b>REQ ID:</b> {req_id}\n👨‍⚖️ <b>PROCESSED BY ADMIN</b>"
                kb = {"inline_keyboard": [[{"text": "APPROVE", "icon_custom_emoji_id": "5352694861990501856", "callback_data": f"wapp_{req_id}", "style": "success"}, {"text": "REJECT", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"wrej_{req_id}", "style": "danger"}]]}
                send_message(bot_settings["w_group"], render_body_text(admin_msg), reply_markup=kb)

            kb = {"inline_keyboard": [[{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]}
            success_text = f"{PEM['ok']} Your withdrawal request has been submitted!\n\n🧾 <b>Req ID:</b> {req_id}\n💰 <b>Amount:</b> {amount} ৳\n🏦 <b>Method:</b> {method}\n📱 <b>Number:</b> <code>{number}</code>"

            if msg_id_to_edit:
                edit_message(chat_id, msg_id_to_edit, render_body_text(success_text), reply_markup=kb)
            else:
                send_message(chat_id, render_body_text(success_text), reply_markup=kb)

            del user_states[chat_id]
            del temp_data[chat_id]
            return

    # =========================================================
    # REGULAR COMMANDS
    # =========================================================
    if text.startswith("/start") and len(text.split()) > 1 and text.split()[1].lower() == "getnumber":
        get_user(chat_id)
        send_message(chat_id, render_body_text(f"{PEM['gear']} Navigation Menu:"), reply_markup=main_menu(chat_id))
        text = "𝗚𝗘𝗧 𝗡𝗨𝗠𝗕𝗘𝗥"

    if text.startswith("/start"):
        get_user(chat_id)

        # --- PROCESS PENDING REFERRAL ---
        if db:
            doc = db.collection('users').document(str(chat_id)).get()
            if doc.exists:
                u_data = doc.to_dict()
                if u_data.get("referred_by") and not u_data.get("ref_paid"):
                    inviter = u_data["referred_by"]
                    db.collection('users').document(str(chat_id)).update({"ref_paid": True})
                    reward = ref_reward_for(inviter)
                    update_balance(inviter, reward)
                    db.collection('users').document(str(inviter)).update({"total_refers": firestore.Increment(1)})
                    if inviter in user_cache:
                        user_cache[inviter]["total_refers"] = user_cache[inviter].get("total_refers", 0) + 1
                    ref_msg = (
                        f"{PEM['gift']} <b>New Referral !</b>\n"
                        f"------------------\n"
                        f"🔥 <b>You Received {reward} TK</b>\n"
                        f"------------------\n"
                        f"{PEM['user']} <b>From User ID:</b> <code>{chat_id}</code>"
                    )
                    send_message(inviter, render_body_text(ref_msg))

        c_msg = bot_settings["custom_messages"].get("start", {})
        txt = render_body_text(c_msg.get("text", f"{PEM['hi']} Welcome!"))
        kb = []
        for b in c_msg.get("buttons", []):
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])

        if kb:
            send_message(chat_id, txt, reply_markup={"inline_keyboard": kb})
            send_message(chat_id, render_body_text(f"{PEM['gear']} Navigation Menu:"), reply_markup=main_menu(chat_id))
        else:
            send_message(chat_id, txt, reply_markup=main_menu(chat_id))

    elif text == "𝗧𝗥𝗔𝗙𝗙𝗜𝗖":
        txt, markup = build_traffic_ui()
        send_message(chat_id, txt, reply_markup=markup)

    elif text == "𝗥𝗘𝗙𝗘𝗥":
        u_data = get_user(chat_id)
        ref_link = f"https://t.me/{BOT_USERNAME}?start={chat_id}"
        c_msg = bot_settings["custom_messages"].get("refer", {})

        raw_txt = c_msg.get("text", f"{PEM['gift']} Refer").replace("{ref_link}", ref_link).replace("{total_ref}", str(u_data.get('total_refers', 0))).replace("{ref_reward}", str(bot_settings['refer_reward']))
        _lvl, _mult = ref_level_info(int(u_data.get("total_refers", 0)))
        _rows = [
            (_emo("link"), "YOUR LINK", f"<code>{html.escape(ref_link)}</code>"),
            (_emo("gift"), "TOTAL REFER", str(u_data.get("total_refers", 0))),
            (_emo("money"), "REWARD / REFER", f"{ref_reward_for(chat_id)} Tk"),
            (_emo("star"), "REFER LEVEL", f"{_lvl} (x{_mult})"),
        ]
        txt = rich_pack(rich_table(f"{_emo('gift')} REFER &amp; EARN", _rows), render_body_text(raw_txt))

        kb = [[{"text": "COPY LINK", "icon_custom_emoji_id": "6169933851729600414", "copy_text": {"text": ref_link}, "style": "success"}]]
        for b in c_msg.get("buttons", []):
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
        kb.append([{"text": "CLOSE", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])

        send_message(chat_id, txt, reply_markup={"inline_keyboard": kb})

    elif text == "/language":
        kb = [[{"text": nm, "callback_data": f"lang_set_{code}", "style": "primary"}] for code, nm in LANG_NAMES.items()]
        send_message(chat_id, render_body_text("🌐 Choose your language"), reply_markup={"inline_keyboard": kb})

    elif text == "𝗣𝗥𝗢𝗙𝗜𝗟𝗘" or text == "/profile":
        u = get_user(chat_id)
        first = msg.get("from", {}).get("first_name", "User")
        lvl, mult = ref_level_info(int(u.get("total_refers", 0)))
        rows = [
            (_emo("user"), "NAME", html.escape(first)),
            (_emo("num"), "USER ID", f"<code>{chat_id}</code>"),
            (_emo("money"), "BALANCE", f"{u.get('balance', 0.0)} ৳"),
            (_emo("lock"), "TOTAL OTP", str(u.get("total_otps", 0))),
            (_emo("gift"), "TOTAL REFER", str(u.get("total_refers", 0))),
            (_emo("star"), "REFER LEVEL", f"{lvl} (x{mult})"),
            (_emo("money"), "MIN WITHDRAW", f"{bot_settings.get('min_withdraw', 0)} ৳"),
        ]
        fb_txt = (f"👤 <b>PROFILE</b>\nID: <code>{chat_id}</code>\nBalance: {u.get('balance', 0.0)} ৳\nTotal OTP: {u.get('total_otps', 0)}\nTotal Refer: {u.get('total_refers', 0)}")
        send_message(chat_id, rich_pack(rich_table(f"{_emo('user')} PROFILE", rows), fb_txt), reply_markup={"inline_keyboard": [
            [{"text": tt("language_btn", chat_id), "callback_data": "lang_menu", "style": "primary"}],
            [{"text": "Team Owner Apply", "callback_data": "ta_start", "style": "success"}],
            [{"text": tt("close", chat_id), "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]})

    elif text == "𝗪𝗜𝗧𝗛𝗗𝗥𝗔𝗪𝗔𝗟":
        if not bot_settings["withdraw_on"]:
            send_message(chat_id, render_body_text(f"{PEM['no']} Withdrawals are currently disabled."))
            return

        u_data = get_user(chat_id)
        bal = u_data.get('balance', 0.0)

        c_msg = bot_settings["custom_messages"].get("withdrawal", {})
        raw_txt = c_msg.get("text", "Withdrawal").replace("{bal}", str(bal)).replace("{total_otp}", str(u_data.get('total_otps', 0))).replace("{total_ref}", str(u_data.get('total_refers', 0))).replace("{min_w}", str(bot_settings['min_withdraw']))
        _rows = [
            (_emo("money"), "BALANCE", f"{bal} ৳"),
            (_emo("lock"), "TOTAL OTP", str(u_data.get("total_otps", 0))),
            (_emo("gift"), "TOTAL REFER", str(u_data.get("total_refers", 0))),
            (_emo("money"), "MIN WITHDRAW", f"{bot_settings['min_withdraw']} ৳"),
        ]
        txt = rich_pack(rich_table(f"{_emo('money')} WITHDRAWAL", _rows), render_body_text(raw_txt))

        kb = []
        for m in bot_settings["w_methods"]:
            kb.append([{"text": m.strip(), "icon_custom_emoji_id": "5190899075968441286", "callback_data": f"sel_wm_{m.strip()}", "style": "primary"}])

        for b in c_msg.get("buttons", []):
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
        kb.append([{"text": "Cancel", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
        send_message(chat_id, txt, reply_markup={"inline_keyboard": kb})

    elif text == "𝗔𝗱𝗺𝗶𝗻 𝗣𝗮𝗻𝗲𝗹" and is_admin(chat_id):
        send_message(chat_id, get_admin_text(), reply_markup=admin_panel_keyboard())

    elif text == "𝗚𝗘𝗧 𝗡𝗨𝗠𝗕𝗘𝗥":
        local_srvs = set([b["service"] for b in number_batches.values() if b["numbers"] and not b.get("stopped")])
        stex_srvs = set(bot_settings.get("stex_services", {}).keys())
        voltx_srvs = set(bot_settings.get("voltx_services", {}).keys())
        zenex_srvs = set(bot_settings.get("zenex_services", {}).keys())
        zebra_srvs = set(bot_settings.get("zebra_services", {}).keys())
        mk_srvs = set(bot_settings.get("mk_services", {}).keys())
        scar_srvs = set(bot_settings.get("scar_services", {}).keys())
        all_services = local_srvs.union(stex_srvs).union(voltx_srvs).union(zenex_srvs).union(zebra_srvs).union(mk_srvs).union(scar_srvs)

        if not all_services:
            send_message(chat_id, render_body_text(f"{PEM['no']} No numbers or services available!"))
        else:
            c_msg = bot_settings["custom_messages"].get("get_number", {})
            txt = render_body_text(c_msg.get("text", f"{PEM['pin']} Select Service"))

            apps_db = bot_settings.get("premium_apps", {})
            kb = []
            if bot_settings.get("direct_country"):
                flags_db = bot_settings.get("premium_flags", {})
                country_service = {}
                for srv in sorted(all_services):
                    cs = set(b["country"] for b in number_batches.values() if b["service"] == srv and b["numbers"] and not b.get("stopped"))
                    for key in ("stex_services", "voltx_services", "zenex_services", "zebra_services", "mk_services", "scar_services"):
                        cs |= set(bot_settings.get(key, {}).get(srv, {}).keys())
                    for c in cs:
                        country_service.setdefault(c, srv)
                for c, srv in sorted(country_service.items()):
                    emoji_id = "5780471598922337683"
                    for flag_code, flag_data in flags_db.items():
                        iso = flag_data.get("iso", "").upper(); name = flag_data.get("name", "").upper()
                        if c.upper() == iso or c.upper() == name or c.upper() in name or name in c.upper():
                            if "id" in flag_data: emoji_id = flag_data["id"]; break
                    otp_price = bot_settings.get("otp_reward", 0.0)
                    for b in number_batches.values():
                        if b.get("service") == srv and b.get("country") == c and "rate" in b and b.get("numbers"):
                            otp_price = b.get("rate"); break
                    label = f"{c}" if bot_settings.get("hide_rate") else f"{c} - {otp_price} TK/OTP"
                    kb.append([{"text": label, "icon_custom_emoji_id": emoji_id, "callback_data": f"g_c_{srv}_{c}", "style": "success"}])
                txt = render_body_text(bot_settings["custom_messages"].get("select_country", {}).get("text", "📌 Select a country:").replace("{service}", "").replace("for :", ":"))
                all_services = []
            for s in all_services:
                emoji_id = "5352694861990501856"
                for app_key, app_data in apps_db.items():
                    if s.upper() == app_key or s.upper() in app_key or app_key in s.upper():
                        if "id" in app_data:
                            emoji_id = app_data["id"]
                            break
                kb.append([{"text": f"{s}", "icon_custom_emoji_id": emoji_id, "callback_data": f"g_s_{s}", "style": "primary"}])

            for b in c_msg.get("buttons", []):
                b_copy = b.copy()
                if "style" not in b_copy: b_copy["style"] = "primary"
                kb.append([b_copy])
            kb.append([{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])

            send_message(chat_id, txt, reply_markup={"inline_keyboard": kb})

    elif text == "Search Number":
        user_states[chat_id] = "wait_for_search"
        c_msg = bot_settings["custom_messages"].get("search_number", {})
        txt = render_body_text(c_msg.get("text", f"{PEM['num']} Search Number"))
        kb = [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_state", "style": "danger"}]]
        for b in c_msg.get("buttons", []):
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
        send_message(chat_id, txt, reply_markup={"inline_keyboard": kb})

    elif text == "𝟮𝗙𝗔 𝗢𝗡𝗟𝗜𝗡𝗘" or text == "🔐 2FA ONLINE":
        txt = "━━━━━━━━━━━━━━━\n《 🔐 <b>2FA ONLINE</b> 》\n━━━━━━━━━━━━━━━\n<i>Generate your 2FA security code instantly using your secret key.</i>\n━━━━━━━━━━━━━━━"
        kb = [[{"text": "Generate 2fa code", "icon_custom_emoji_id": "5353022963132174959", "callback_data": "gen_2fa", "style": "success"}],
              [{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]
        send_message(chat_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif text == "𝗦𝗨𝗣𝗣𝗢𝗥𝗧":
        c_msg = bot_settings["custom_messages"].get("support", {})
        txt = render_body_text(c_msg.get("text", f"{PEM['msg']} Support"))
        if not txt.strip(): txt = render_body_text(f"{PEM['msg']} Support")
        kb = []
        for b in c_msg.get("buttons", []):
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])

        sup_link = bot_settings.get("support_link", "")
        if sup_link:
            kb.insert(0, [{"text": "Contact Support", "icon_custom_emoji_id": "5337302974806922068", "url": sup_link, "style": "success"}])

        kb.append([{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
        send_message(chat_id, txt, reply_markup={"inline_keyboard": kb} if kb else None)


# =========================================================
# FAST NUMBER FETCH: all getnum requests run in parallel over keep-alive connections
# (previously they ran one after another, each with a fresh HTTPS connection)
# =========================================================
_http = requests.Session()
_http.mount("https://", _HTTPAdapter(pool_connections=16, pool_maxsize=64))
_http.mount("http://", _HTTPAdapter(pool_connections=16, pool_maxsize=64))
_getnum_pool = _TPE(max_workers=64)


def fetch_numbers_parallel(count, fetch_one):
    """Call fetch_one() `count` times at the same time. fetch_one returns a number string or None."""
    if count <= 0:
        return []
    futures = [_getnum_pool.submit(fetch_one) for _ in range(count)]
    found = []
    for f in futures:
        try:
            n = f.result()
        except Exception:
            n = None
        if n and n not in found:
            found.append(n)
    return found


# ==========================================
# EXPIRE PREVIOUS NUMBER SESSION
# ==========================================
def expire_previous_number(chat_id):
    if chat_id in user_active_sessions:
        prev_data = user_active_sessions[chat_id]
        prev_msg_id = prev_data["msg_id"]
        nums = prev_data["nums"]

        for num in nums:
            if num in stex_assigned_numbers: del stex_assigned_numbers[num]
            if num in voltx_assigned_numbers: del voltx_assigned_numbers[num]
            if num in zenex_assigned_numbers: del zenex_assigned_numbers[num]
            if num in zebra_assigned_numbers: del zebra_assigned_numbers[num]
        save_db()

        kb = [[{"text": "Number Expired", "icon_custom_emoji_id": "5336997731481193790", "callback_data": "ignore", "style": "danger"}]]
        try:
            edit_message(chat_id, prev_msg_id, "NEW NUMBER\n", reply_markup={"inline_keyboard": kb})
        except:
            pass
        del user_active_sessions[chat_id]
        
# ==========================================
# USER CALLBACK HANDLER
# ==========================================
def handle_user_callback(call):
    global total_assigned_stats
    chat_id = call["message"]["chat"]["id"]
    chat_type = call["message"]["chat"].get("type", "private")
    data = call.get("data", "")

    if not data.startswith("test_p_conn_") and not data.startswith("c_n_") and not data.startswith("g_c_") and data not in ("ta_start", "ta_apply"):
        try:
            import threading
            threading.Thread(target=answer_callback, args=(call["id"],)).start()
        except:
            pass

    if chat_type != "private" and not (data.startswith("wapp_") or data.startswith("wrej_")):
        return

    msg_id = call["message"]["message_id"]

    if chat_type == "private":
        if is_user_banned(chat_id):
            answer_callback(call["id"], "🚫 You are banned from using this bot!", show_alert=True)
            return

        if not check_force_join(chat_id) and data != "check_fj":
            send_force_join_msg(chat_id)
            return

    # =========================================================
    # ADD / REMOVE CC (toggle country-code prefix on ALL numbers in this message)
    # =========================================================
    if data == "add_cc_all" or data == "del_cc_all":
        # Button label = the ACTION:
        #   numbers WITH country code  -> button says "Remove CC"
        #   numbers WITHOUT country code -> button says "Add CC"
        show_cc = (data == "add_cc_all")   # "Add CC" pressed -> full number now; button becomes "Remove CC"
        new_cc_text = "Remove CC" if show_cc else "Add CC"
        new_cc_icon = "5422557736330106570" if show_cc else "5420323438508155202"
        new_cc_style = "danger" if show_cc else "success"
        new_cc_cb = "del_cc_all" if show_cc else "add_cc_all"
        sess_nums = [str(x).replace("+", "") for x in user_active_sessions.get(chat_id, {}).get("nums", [])]
        for n in sess_nums:
            cc = get_calling_code(n)
            num_cc_map[n] = n
            num_cc_map[n[len(cc):] if n.startswith(cc) else n] = n
        try:
            old_kb = call["message"].get("reply_markup", {}).get("inline_keyboard", [])
            new_kb = []
            for row in old_kb:
                if any(btn.get("callback_data", "") in ("add_cc_all", "del_cc_all") for btn in row):
                    new_kb.append([{"text": new_cc_text, "icon_custom_emoji_id": new_cc_icon, "callback_data": new_cc_cb, "style": new_cc_style}])
                    continue
                new_row = []
                for btn in row:
                    cur = btn.get("copy_text", {}).get("text", "").replace("+", "")
                    if "copy_text" in btn and cur.isdigit():
                        full_n = num_cc_map.get(cur) or next((x for x in sess_nums if x.endswith(cur)), cur)
                        cc = get_calling_code(full_n)
                        national_n = full_n[len(cc):] if full_n.startswith(cc) else full_n
                        shown = f"+{full_n}" if show_cc else national_n
                        b = dict(btn)
                        b["text"] = shown
                        b["copy_text"] = {"text": shown}
                        new_row.append(b)
                    else:
                        new_row.append(btn)
                new_kb.append(new_row)
            r = edit_reply_markup(chat_id, msg_id, {"inline_keyboard": new_kb})
            answer_callback(call["id"], "✅ Done", show_alert=False)
        except Exception as e:
            print(f"CC toggle error: {e}")
        return

    # =========================================================
    # FORCE JOIN CHECK
    # =========================================================
    if data == "check_fj":
        if check_force_join(chat_id):
            delete_message(chat_id, msg_id)
            send_message(chat_id, render_body_text(f"{PEM['ok']} Thanks for joining! You can now use the bot."), reply_markup=main_menu(chat_id))

            if db:
                doc = db.collection('users').document(str(chat_id)).get()
                if doc.exists:
                    u_data = doc.to_dict()
                    if u_data.get("referred_by") and not u_data.get("ref_paid"):
                        inviter = u_data["referred_by"]
                        db.collection('users').document(str(chat_id)).update({"ref_paid": True})
                        reward = ref_reward_for(inviter)
                        update_balance(inviter, reward)
                        db.collection('users').document(str(inviter)).update({"total_refers": firestore.Increment(1)})
                        if inviter in user_cache:
                            user_cache[inviter]["total_refers"] = user_cache[inviter].get("total_refers", 0) + 1
                        ref_msg = (
                            f"{PEM['gift']} <b>New Referral !</b>\n"
                            f"------------------\n"
                            f"🔥 <b>You Received {reward} TK</b>\n"
                            f"------------------\n"
                            f"{PEM['user']} <b>From User ID:</b> <code>{chat_id}</code>"
                        )
                        send_message(inviter, render_body_text(ref_msg))
        else:
            answer_callback(call["id"], "❌ You haven't joined all channels yet!", show_alert=True)
        return

    # =========================================================
    # CLOSE / CANCEL
    # =========================================================
    if data == "close_msg":
        delete_message(chat_id, msg_id)
        return

    if data == "cancel_state":
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        delete_message(chat_id, msg_id)
        return

    if data == "cancel_2fa":
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        txt = "━━━━━━━━━━━━━━━\n《 🔐 <b>2FA ONLINE</b> 》\n━━━━━━━━━━━━━━━\n<i>Generate your 2FA security code instantly using your secret key.</i>\n━━━━━━━━━━━━━━━"
        kb = [[{"text": "Generate 2fa code", "icon_custom_emoji_id": "5353022963132174959", "callback_data": "gen_2fa", "style": "success"}],
              [{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})
        answer_callback(call["id"])
        return

    # =========================================================
    # 2FA GENERATE / REFRESH
    # =========================================================
    if data == "gen_2fa":
        user_states[chat_id] = "wait_for_2fa_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        txt = "━━━━━━━━━━━━━━━\n《 🔑 <b>ENTER 2FA KEY</b> 》\n━━━━━━━━━━━━━━━\n📝 <b>SEND YOUR 2FA SECRET KEY</b>\n━━━━━━━━━━━━━━━"
        kb = {"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_2fa", "style": "danger"}]]}
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup=kb)
        answer_callback(call["id"])
        return

    if data.startswith("ref_2fa_"):
        secret = data.replace("ref_2fa_", "")
        try:
            totp = pyotp.TOTP(secret)
            code = totp.now()
            remaining_time = 30 - (int(time.time()) % 30)

            success_txt = (
                f"━━━━━━━━━━━━━━━\n"
                f"《 🔐 <b>2FA CODE</b> 》\n"
                f"━━━━━━━━━━━━━━━\n"
                f"🔐 <b>CODE:</b> <code>{code}</code>\n"
                f"━━━━━━━━━━━━━━━\n"
                f"🕓 <b>EXPIRES IN:</b> {remaining_time}s\n"
                f"━━━━━━━━━━━━━━━"
            )
            kb = [[{"text": f"Click to copy {code}", "icon_custom_emoji_id": "5353022963132174959", "copy_text": {"text": code}, "style": "success"}],
                  [{"text": "Refresh", "icon_custom_emoji_id": "5420155432272438703", "callback_data": f"ref_2fa_{secret}", "style": "primary"},
                   {"text": "New Code", "icon_custom_emoji_id": "5352552689983067014", "callback_data": "gen_2fa", "style": "danger"}],
                  [{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]

            edit_message(chat_id, msg_id, render_body_text(success_txt), reply_markup={"inline_keyboard": kb})
        except:
            answer_callback(call["id"], "❌ Error refreshing code!", show_alert=True)
        return

    # =========================================================
    # TRAFFIC REFRESH + EXPLORE
    # =========================================================
    if data == "refresh_traffic":
        txt, markup = build_traffic_ui()
        edit_message(chat_id, msg_id, txt, reply_markup=markup)
        answer_callback(call["id"], "✅ Traffic Refreshed!", show_alert=False)
        return

    if data.startswith("exp_rng_"):
        srv_query = data.replace("exp_rng_", "")

        country_stats = {}
        current_time = time.time()
        for t in recent_traffic:
            if current_time - t.get("time", 0) <= 3600:
                if t.get("service", "").startswith(srv_query):
                    iso = t.get("iso", "XX")
                    flag = t.get("flag", "🌍")
                    if iso not in country_stats:
                        country_stats[iso] = {"count": 0, "flag": flag}
                    country_stats[iso]["count"] += 1

        if not country_stats:
            answer_callback(call["id"], "❌ No recent traffic found for this service!", show_alert=True)
            return

        kb = []
        for iso, c_data in sorted(country_stats.items(), key=lambda x: x[1]["count"], reverse=True):
            count = c_data["count"]
            c_name = iso
            emoji_id = "5780471598922337683"
            for code, fdata in bot_settings.get("premium_flags", {}).items():
                if fdata.get("iso") == iso:
                    c_name = fdata.get("name", iso)
                    if "id" in fdata: emoji_id = fdata["id"]
                    break

            btn_text = f"{c_name} ({iso}) - {count} OTP"
            kb.append([{"text": btn_text, "icon_custom_emoji_id": emoji_id, "callback_data": f"exp_c_{srv_query}_{iso}", "style": "primary"}])

        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "refresh_traffic", "style": "danger"}])

        app_full_name, prem_app_html = get_service_info_html(srv_query)
        edit_message(chat_id, msg_id, render_body_text(f"📊 <b>Explore Service: {prem_app_html} {app_full_name}</b>\n\nSelect a country to view available ranges:"), reply_markup={"inline_keyboard": kb})
        answer_callback(call["id"])
        return

    if data.startswith("exp_c_"):
        parts = data.split("_")
        srv_query = parts[2]
        iso_query = parts[3]

        nums = []
        current_time = time.time()
        for t in recent_traffic:
            if current_time - t.get("time", 0) <= 3600:
                if t.get("service", "").startswith(srv_query) and t.get("iso") == iso_query:
                    num = t.get("real_range", t.get("number", "").replace("X", "").replace("x", "")).replace("+", "").strip()
                    if num: nums.append(num)

        if not nums:
            answer_callback(call["id"], "❌ No recent numbers found for this country!", show_alert=True)
            return

        known_ranges = set()
        for s_name, c_dict in bot_settings.get("stex_services", {}).items():
            for c_name, r_list in c_dict.items():
                for r in r_list:
                    known_ranges.add(r.replace("X", "").replace("x", ""))

        sorted_known = sorted(list(known_ranges), key=len, reverse=True)

        from collections import Counter
        r_counts = Counter()
        for num in nums:
            matched = False
            for r in sorted_known:
                if num.startswith(r):
                    r_counts[r] += 1
                    matched = True
                    break
            if not matched:
                if len(num) >= 7:
                    r_counts[num[:7]] += 1
                else:
                    r_counts[num] += 1

        r_list = r_counts.most_common(12)

        kb = []
        temp_row = []
        for r, count in r_list:
            clean_r = str(r).replace("X", "").replace("x", "")
            temp_row.append({"text": f"{clean_r} ({count})", "icon_custom_emoji_id": "5352862640592949843", "callback_data": f"c_n_s_{clean_r}_{srv_query}", "style": "primary"})
            if len(temp_row) == 2:
                kb.append(temp_row)
                temp_row = []
        if temp_row:
            kb.append(temp_row)

        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"exp_rng_{srv_query}", "style": "danger"}])

        app_full_name, prem_app_html = get_service_info_html(srv_query)
        prem_flag_html = get_flag_info_html(iso_query)

        edit_message(chat_id, msg_id, render_body_text(f"📊 <b>Ranges for {prem_app_html} {app_full_name} - {prem_flag_html} {iso_query}</b>\n\nClick on any range to copy it."), reply_markup={"inline_keyboard": kb})
        answer_callback(call["id"])
        return

    # =========================================================
    # WITHDRAWAL METHOD SELECT
    # =========================================================
    if data.startswith("sel_wm_"):
        method = data.replace("sel_wm_", "")
        bal = get_user(chat_id).get('balance', 0.0)
        min_w = bot_settings['min_withdraw']

        if bal < min_w:
            answer_callback(call["id"], f"❌ আপনার ব্যালেন্স অপর্যাপ্ত! মিনিমাম {min_w} ৳ প্রয়োজন।", show_alert=True)
            return

        temp_data[chat_id] = {"method": method, "balance": bal, "msg_id": msg_id}
        user_states[chat_id] = "wait_for_withdraw_amount"
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['ok']} Method: {method}\n💰 Available Balance: {bal} ৳\n\n📝 Enter the amount you want to withdraw (Min: {min_w} ৳):"), reply_markup=get_cancel_kb())
        answer_callback(call["id"])
        return

    # =========================================================
    # GET SERVICES / COUNTRIES
    # =========================================================
    if data == "back_to_services":
        local_srvs = set([b["service"] for b in number_batches.values() if b["numbers"] and not b.get("stopped")])
        stex_srvs = set(bot_settings.get("stex_services", {}).keys())
        voltx_srvs = set(bot_settings.get("voltx_services", {}).keys())
        zenex_srvs = set(bot_settings.get("zenex_services", {}).keys())
        zebra_srvs = set(bot_settings.get("zebra_services", {}).keys())
        mk_srvs = set(bot_settings.get("mk_services", {}).keys())
        scar_srvs = set(bot_settings.get("scar_services", {}).keys())
        all_services = local_srvs.union(stex_srvs).union(voltx_srvs).union(zenex_srvs).union(zebra_srvs).union(mk_srvs).union(scar_srvs)

        if not all_services:
            answer_callback(call["id"], "❌ No numbers or services available!", show_alert=True)
            return

        c_msg = bot_settings["custom_messages"].get("get_number", {})
        txt = render_body_text(c_msg.get("text", f"{PEM['pin']} Select Service"))

        apps_db = bot_settings.get("premium_apps", {})
        kb = []
        for s in all_services:
            emoji_id = "5352694861990501856"
            for app_key, app_data in apps_db.items():
                if s.upper() == app_key or s.upper() in app_key or app_key in s.upper():
                    if "id" in app_data:
                        emoji_id = app_data["id"]
                        break
            kb.append([{"text": f"{s}", "icon_custom_emoji_id": emoji_id, "callback_data": f"g_s_{s}", "style": "primary"}])

        for b in c_msg.get("buttons", []):
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
        kb.append([{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])

        edit_message(chat_id, msg_id, txt, reply_markup={"inline_keyboard": kb})
        return

    if data.startswith("g_s_"):
        service = data.split("g_s_")[1]
        local_cnts = set([b["country"] for b in number_batches.values() if b["service"] == service and b["numbers"] and not b.get("stopped")])
        stex_cnts = set(bot_settings.get("stex_services", {}).get(service, {}).keys())
        voltx_cnts = set(bot_settings.get("voltx_services", {}).get(service, {}).keys())
        zenex_cnts = set(bot_settings.get("zenex_services", {}).get(service, {}).keys())
        zebra_cnts = set(bot_settings.get("zebra_services", {}).get(service, {}).keys())
        mk_cnts = set(bot_settings.get("mk_services", {}).get(service, {}).keys())
        scar_cnts = set(bot_settings.get("scar_services", {}).get(service, {}).keys())
        all_countries = local_cnts.union(stex_cnts).union(voltx_cnts).union(zenex_cnts).union(zebra_cnts).union(mk_cnts).union(scar_cnts)

        c_msg = bot_settings["custom_messages"].get("select_country", {})
        raw_txt = c_msg.get("text", "📌 Select a country for {service}:").replace("{service}", service)
        txt = render_body_text(raw_txt)

        flags_db = bot_settings.get("premium_flags", {})
        kb = []
        for c in all_countries:
            emoji_id = "5780471598922337683"
            for flag_code, flag_data in flags_db.items():
                iso = flag_data.get("iso", "").upper()
                name = flag_data.get("name", "").upper()
                if c.upper() == iso or c.upper() == name or c.upper() in name or name in c.upper():
                    if "id" in flag_data:
                        emoji_id = flag_data["id"]
                        break

            otp_price = bot_settings.get("otp_reward", 0.0)
            for b in number_batches.values():
                if b.get("service") == service and b.get("country") == c and "rate" in b and b.get("numbers"):
                    otp_price = b.get("rate")
                    break

            kb.append([{"text": (f"{c}" if bot_settings.get("hide_rate") else f"{c} - {otp_price} TK/OTP"), "icon_custom_emoji_id": emoji_id, "callback_data": f"g_c_{service}_{c}", "style": "success"}])

        for b in c_msg.get("buttons", []):
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])

        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_services", "style": "danger"}])
        edit_message(chat_id, msg_id, txt, reply_markup={"inline_keyboard": kb})
        return

    # =========================================================
    # GET NUMBER (g_c_) / CHANGE NUMBER (c_n_) — CORE LOGIC
    # =========================================================
    if data.startswith("g_c_") or data.startswith("c_n_"):
        now = time.time()
        if now - user_cooldowns.get(chat_id, 0) < bot_settings["cooldown"]:
            answer_callback(call["id"], f"⌛ Please wait {int(bot_settings['cooldown'] - (now - user_cooldowns.get(chat_id, 0)))}s.", show_alert=True)
            return

        user_cooldowns[chat_id] = now
        expire_previous_number(chat_id)

        # ---------- CHANGE NUMBER VIA SEARCH ----------
        if data.startswith("c_n_s_"):
            is_voltx_req = data.endswith("_vtx")
            is_zenex_req = data.endswith("_znx")
            is_zebra_req = data.endswith("_zbr")
            is_mk_req = data.endswith("_mk")
            is_scar_req = data.endswith("_scar")

            if is_voltx_req or is_zenex_req or is_zebra_req: clean_data = data[:-4]
            elif is_mk_req: clean_data = data[:-3]
            elif is_scar_req: clean_data = data[:-5]
            else: clean_data = data
            parts_s = clean_data.split("_", 4)

            query = parts_s[3] if len(parts_s) > 3 else ""
            service_from_cb = parts_s[4] if len(parts_s) > 4 else None

            allowed_countries = bot_settings.get("search_countries", [])
            voltx_allowed = bot_settings.get("voltx_search_countries", [])
            zenex_allowed = bot_settings.get("zenex_search_countries", [])
            zebra_allowed = bot_settings.get("zebra_search_countries", [])
            mk_allowed = bot_settings.get("mk_search_countries", [])
            scar_allowed = bot_settings.get("scar_search_countries", [])

            is_stex_allowed = any(query.startswith(c) for c in allowed_countries) if allowed_countries else False
            is_voltx_allowed = any(query.startswith(c) for c in voltx_allowed) if voltx_allowed else False
            is_zenex_allowed = any(query.startswith(c) for c in zenex_allowed) if zenex_allowed else False
            is_zebra_allowed = any(query.startswith(c) for c in zebra_allowed) if zebra_allowed else False
            is_mk_allowed = any(query.startswith(c) for c in mk_allowed) if mk_allowed else False
            is_scar_allowed = any(query.startswith(c) for c in scar_allowed) if scar_allowed else False

            if not is_voltx_req and not is_zenex_req and not is_zebra_req and not is_mk_req and not is_scar_req and not is_stex_allowed and not is_voltx_allowed and not is_zenex_allowed and not is_zebra_allowed and not is_mk_allowed and not is_scar_allowed:
                answer_callback(call["id"], "❌ This country code is not allowed for search!", show_alert=True)
                return

            edit_message(chat_id, msg_id, render_body_text("⌛ <i>Processing... Finding Number...</i>"))
            wait_msg_id = msg_id

            found_indices = []
            for b_id, b_data in number_batches.items():
                if b_data.get("stopped"): continue
                for idx, n_obj in enumerate(b_data["numbers"]):
                    if n_obj["num"].replace("+", "").startswith(query) and chat_id not in n_obj.get("used_by", []):
                        found_indices.append((b_id, idx))

            fetched_nums = []
            if not found_indices:
                api_found = False
                req_count = bot_settings.get("num_req", 1)


                # Zebra First
                if is_zebra_allowed or is_zebra_req:
                    zebra_keys = bot_settings.get("zebra_keys", [])
                    def _one_zebra():
                        for api_key in zebra_keys:
                            try:
                                headers = {"MAuth": api_key}
                                res = _http.post(f"{ZEBRA_BASE_URL}/getnum", json={"range": query}, headers=headers, timeout=10)
                                resp_data = res.json()
                                zebra_rows = (resp_data.get("data") or {}).get("rows") or []
                                if resp_data.get("meta", {}).get("code") == 0 and zebra_rows:
                                    num_str = str(zebra_rows[0].get("number", "")).replace("+", "").strip()
                                    if num_str: return num_str
                            except:
                                continue
                        return None
                    for num_str in fetch_numbers_parallel(req_count - len(fetched_nums), _one_zebra):
                        if num_str in fetched_nums: continue
                        fetched_nums.append(num_str)
                        zebra_assigned_numbers[num_str] = chat_id
                        total_assigned_stats += 1
                        is_zebra_req = True
                        api_found = True

                # MK Network API
                if len(fetched_nums) < req_count and (is_mk_allowed or is_mk_req) and not api_found:
                    mk_keys = bot_settings.get("mk_keys", [])
                    def _one_mk():
                        for api_key in mk_keys:
                            try:
                                headers = {"mknetwork-key": api_key, "Content-Type": "application/json"}
                                res = _http.post("https://mknetworkbd.com/api/v3/public/getnum/number", json={"range": query}, headers=headers, timeout=10)
                                resp_data = res.json()
                                if resp_data.get("meta", {}).get("code") == 200 and resp_data.get("data"):
                                    num_str = str(resp_data["data"].get("full_number", "")).replace("+", "")
                                    if not num_str: num_str = str(resp_data["data"].get("number", "")).replace("+", "")
                                    if num_str: return num_str
                            except:
                                continue
                        return None
                    for num_str in fetch_numbers_parallel(req_count - len(fetched_nums), _one_mk):
                        if num_str in fetched_nums: continue
                        fetched_nums.append(num_str)
                        total_assigned_stats += 1
                        is_mk_req = True
                        api_found = True

                # ScarFace API
                if len(fetched_nums) < req_count and (is_scar_allowed or is_scar_req) and not api_found:
                    scar_keys = bot_settings.get("scar_keys", [])
                    def _one_scar():
                        for api_key in scar_keys:
                            try:
                                headers = {"X-API-Key": api_key, "Content-Type": "application/json"}
                                res = _http.post("https://nexaotpservice.com/api/v1/numbers/allocate", json={"prefix": query}, headers=headers, timeout=10)
                                resp_data = res.json()
                                if resp_data.get("msisdn"):
                                    num_str = str(resp_data.get("msisdn", "")).replace("+", "")
                                    if num_str: return num_str
                            except:
                                continue
                        return None
                    for num_str in fetch_numbers_parallel(req_count - len(fetched_nums), _one_scar):
                        if num_str in fetched_nums: continue
                        fetched_nums.append(num_str)
                        total_assigned_stats += 1
                        is_scar_req = True
                        api_found = True

                # Zenex Second
                if len(fetched_nums) < req_count and (is_zenex_allowed or is_zenex_req) and not is_zebra_req:
                    zenex_keys = bot_settings.get("zenex_keys", [])
                    def _one_zenex():
                        for api_key in zenex_keys:
                            try:
                                headers = {"mapikey": api_key}
                                payload = {"range": query, "is_national": False, "remove_plus": False}
                                res = _http.post(f"{ZENEX_BASE_URL}/v1/getnum", json=payload, headers=headers, timeout=10)
                                resp_data = res.json()
                                if resp_data.get("meta", {}).get("code") == 200 and resp_data.get("data"):
                                    num_str = str(resp_data["data"].get("full_number", "")).replace("+", "")
                                    if not num_str: num_str = str(resp_data["data"].get("number", "")).replace("+", "")
                                    if num_str: return num_str
                            except:
                                continue
                        return None
                    for num_str in fetch_numbers_parallel(req_count - len(fetched_nums), _one_zenex):
                        if num_str in fetched_nums: continue
                        fetched_nums.append(num_str)
                        zenex_assigned_numbers[num_str] = chat_id
                        total_assigned_stats += 1
                        is_zenex_req = True
                        api_found = True

                # Voltx Third
                if len(fetched_nums) < req_count and (is_voltx_allowed or is_voltx_req) and not is_zenex_req and not is_zebra_req:
                    voltx_keys = bot_settings.get("voltx_keys", [])
                    def _one_voltx():
                        for api_key in voltx_keys:
                            try:
                                headers = {"mauthapi": api_key}
                                res = _http.post(f"{VOLTX_BASE_URL}/getnum", json={"rid": query}, headers=headers, timeout=10)
                                resp_data = res.json()
                                if resp_data.get("meta", {}).get("code") == 200 and resp_data.get("data"):
                                    num_str = str(resp_data["data"].get("no_plus_number", "")).replace("+", "")
                                    if not num_str: num_str = str(resp_data["data"].get("national_number", ""))
                                    if num_str: return num_str
                            except:
                                continue
                        return None
                    for num_str in fetch_numbers_parallel(req_count - len(fetched_nums), _one_voltx):
                        if num_str in fetched_nums: continue
                        fetched_nums.append(num_str)
                        voltx_assigned_numbers[num_str] = chat_id
                        total_assigned_stats += 1
                        is_voltx_req = True
                        api_found = True

                # Stex Fourth
                if len(fetched_nums) < req_count and (is_stex_allowed and not is_voltx_req and not is_zenex_req and not is_zebra_req):
                    stex_keys = bot_settings.get("stex_keys", [])
                    def _one_stex():
                        for api_key in stex_keys:
                            try:
                                headers = {"mauthapi": api_key}
                                res = _http.post(f"{STEX_BASE_URL}/getnum", json={"rid": query}, headers=headers, timeout=10)
                                resp_data = res.json()
                                if resp_data.get("meta", {}).get("code") == 200 and resp_data.get("data"):
                                    num_str = str(resp_data["data"].get("no_plus_number", "")).replace("+", "")
                                    if not num_str: num_str = str(resp_data["data"].get("national_number", ""))
                                    if num_str: return num_str
                            except:
                                continue
                        return None
                    for num_str in fetch_numbers_parallel(req_count - len(fetched_nums), _one_stex):
                        if num_str in fetched_nums: continue
                        fetched_nums.append(num_str)
                        stex_assigned_numbers[num_str] = chat_id
                        total_assigned_stats += 1
                        api_found = True

                if not api_found:
                    answer_callback(call["id"], "❌ Number out of stock!", show_alert=True)
                    delete_message(chat_id, wait_msg_id)
                    return
                save_db()
            else:
                random.shuffle(found_indices)
                for b_id, idx in found_indices:
                    if len(fetched_nums) >= bot_settings.get("num_req", 1): break
                    n_obj = number_batches[b_id]["numbers"][idx]
                    num_str = n_obj["num"]
                    fetched_nums.append(num_str)

                    assigned_number_rates[num_str] = float(number_batches[b_id].get("rate", bot_settings.get("otp_reward", 0.0)))
                    _set_no_reward(num_str, number_batches[b_id])

                    n_obj["shares"] += 1
                    n_obj["used_by"].append(chat_id)
                    total_assigned_stats += 1
                    if n_obj["shares"] >= bot_settings.get("num_share", 1):
                        n_obj["to_remove"] = True
                        used_numbers_list.append(num_str)
                for b_id in number_batches:
                    number_batches[b_id]["numbers"] = [n for n in number_batches[b_id]["numbers"] if not n.get("to_remove")]
                save_db()

            kb = []
            
            display_service_name = service_from_cb if service_from_cb else "SERVICE"
            app_full_name, char_app = get_service_info_html(display_service_name)
            app_emoji_id = "5337302974806922068"
            for app_key, app_data in bot_settings.get("premium_apps", {}).items():
                if display_service_name.upper() == app_key or display_service_name.upper() in app_key or app_key in display_service_name.upper():
                    if "id" in app_data: app_emoji_id = app_data["id"]; break

            rate_val = bot_settings.get("otp_reward", 0.0)
            if fetched_nums:
                rate_val = assigned_number_rates.get(fetched_nums[0], rate_val)

            app_emoji_html = f'<tg-emoji emoji-id="{app_emoji_id}">{char_app}</tg-emoji>' if app_emoji_id else char_app

            for num in fetched_nums:
                clean_num = str(num).replace("+", "")
                calling_code = get_calling_code(clean_num)
                national_num = clean_num[len(calling_code):] if clean_num.startswith(calling_code) else clean_num
                
                # Number Button with No Color Style & ONLY App Emoji
                num_cc_map[clean_num] = clean_num; num_cc_map[national_num] = clean_num
                btn = {"text": f"+{clean_num}", "copy_text": {"text": f"+{clean_num}"}}
                if app_emoji_id: btn["icon_custom_emoji_id"] = app_emoji_id
                kb.append([btn])

            if fetched_nums:
                kb.append([{"text": "Remove CC", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "del_cc_all", "style": "danger"}])

            vtx_ext = "_vtx" if is_voltx_req else "_znx" if is_zenex_req else "_zbr" if is_zebra_req else "_mk" if is_mk_req else "_scar" if is_scar_req else ""
            srv_ext = f"_{service_from_cb}" if service_from_cb else ""
            change_cb = f"c_n_s_{query}{srv_ext}{vtx_ext}"
            
            kb.append([
                {"text": "Change Number", "icon_custom_emoji_id": "5465368548702446780", "callback_data": change_cb, "style": "success"},
                {"text": "OTP Group", "icon_custom_emoji_id": "5190447043545438788", "url": bot_settings["otp_link"], "style": "success"}
            ])

            c_btns = bot_settings["custom_messages"].get("search_number", {}).get("buttons", [])
            for c_b in c_btns:
                b_copy = c_b.copy()
                if "style" not in b_copy: b_copy["style"] = "primary"
                kb.append([b_copy])

            if service_from_cb:
                kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"g_s_{service_from_cb}", "style": "danger"}])
            else:
                kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_state", "style": "danger"}])

            text_numbers = build_number_wait_text(app_emoji_html, app_full_name, rate_val, 120, bot_settings.get("hide_rate", False))
            edit_message(chat_id, wait_msg_id, text_numbers, reply_markup={"inline_keyboard": kb})
            user_active_sessions[chat_id] = {"msg_id": wait_msg_id, "nums": fetched_nums}
            record_history(chat_id, fetched_nums, locals().get("service", ""), locals().get("country", ""))
            return

        # ---------- GET NUMBER VIA SERVICE + COUNTRY ----------
        parts = data.split("_")
        service = parts[2]
        country = parts[3]

        available_indices = []
        for b_id, b_data in number_batches.items():
            if b_data["service"] == service and b_data["country"] == country and not b_data.get("stopped"):
                for idx, n_obj in enumerate(b_data["numbers"]):
                    if chat_id not in n_obj.get("used_by", []):
                        available_indices.append((b_id, idx))

        if not available_indices:
            stex_srv_data = bot_settings.get("stex_services", {}).get(service, {}).get(country)
            voltx_srv_data = bot_settings.get("voltx_services", {}).get(service, {}).get(country)
            zenex_srv_data = bot_settings.get("zenex_services", {}).get(service, {}).get(country)
            zebra_srv_data = bot_settings.get("zebra_services", {}).get(service, {}).get(country)
            mk_srv_data = bot_settings.get("mk_services", {}).get(service, {}).get(country)
            scar_srv_data = bot_settings.get("scar_services", {}).get(service, {}).get(country)

            target_range = None
            is_voltx = is_zenex = is_zebra = is_mk = is_scar = False

            if stex_srv_data and len(stex_srv_data) > 0: target_range = random.choice(stex_srv_data)
            elif voltx_srv_data and len(voltx_srv_data) > 0: target_range, is_voltx = random.choice(voltx_srv_data), True
            elif zenex_srv_data and len(zenex_srv_data) > 0: target_range, is_zenex = random.choice(zenex_srv_data), True
            elif zebra_srv_data and len(zebra_srv_data) > 0: target_range, is_zebra = random.choice(zebra_srv_data), True
            elif mk_srv_data and len(mk_srv_data) > 0: target_range, is_mk = random.choice(mk_srv_data), True
            elif scar_srv_data and len(scar_srv_data) > 0: target_range, is_scar = random.choice(scar_srv_data), True

            if target_range:
                user_cooldowns[chat_id] = 0
                vtx_flag = "_vtx" if is_voltx else "_znx" if is_zenex else "_zbr" if is_zebra else "_mk" if is_mk else "_scar" if is_scar else ""
                handle_user_callback({"message": call["message"], "data": f"c_n_s_{target_range}_{service}{vtx_flag}", "id": call["id"]})
                return
            else:
                answer_callback(call["id"], "❌ Number out of stock or range missing!", show_alert=True)
                if data.startswith("c_n_"): delete_message(chat_id, msg_id)
                return

        random.shuffle(available_indices)

        fetched_nums = []
        for b_id, idx in available_indices:
            if len(fetched_nums) >= bot_settings["num_req"]: break
            n_obj = number_batches[b_id]["numbers"][idx]

            fetched_nums.append(n_obj["num"])

            assigned_number_rates[n_obj["num"]] = float(number_batches[b_id].get("rate", bot_settings.get("otp_reward", 0.0)))
            _set_no_reward(n_obj["num"], number_batches[b_id])

            n_obj["shares"] += 1
            n_obj["used_by"].append(chat_id)
            total_assigned_stats += 1

            if n_obj["shares"] >= bot_settings.get("num_share", 1):
                n_obj["to_remove"] = True
                used_numbers_list.append(n_obj["num"])

        for b_id in number_batches:
            number_batches[b_id]["numbers"] = [n for n in number_batches[b_id]["numbers"] if not n.get("to_remove")]
        save_db()

        if not fetched_nums:
            answer_callback(call["id"], "❌ You have already taken all numbers or stock is empty!", show_alert=True)
            if data.startswith("c_n_"): delete_message(chat_id, msg_id)
            return

        kb = []
        
        app_full_name, char_app = get_service_info_html(service)
        app_emoji_id = "5337302974806922068"
        apps_db = bot_settings.get("premium_apps", {})
        for app_key, app_data in apps_db.items():
            if service.upper() == app_key or service.upper() in app_key or app_key in service.upper():
                if "id" in app_data: app_emoji_id = app_data["id"]; break

        rate_val = bot_settings.get("otp_reward", 0.0)
        if fetched_nums:
            rate_val = assigned_number_rates.get(fetched_nums[0], rate_val)

        app_emoji_html = f'<tg-emoji emoji-id="{app_emoji_id}">{char_app}</tg-emoji>' if app_emoji_id else char_app

        for num in fetched_nums:
            clean_num = str(num).replace("+", "")
            calling_code = get_calling_code(clean_num)
            national_num = clean_num[len(calling_code):] if clean_num.startswith(calling_code) else clean_num
            
            # Number Button with No Color Style & ONLY App Emoji
            num_cc_map[clean_num] = clean_num; num_cc_map[national_num] = clean_num
            btn = {"text": f"+{clean_num}", "copy_text": {"text": f"+{clean_num}"}}
            if app_emoji_id: btn["icon_custom_emoji_id"] = app_emoji_id
            kb.append([btn])

        if fetched_nums:
            kb.append([{"text": "Remove CC", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "del_cc_all", "style": "danger"}])

        change_cb = f"c_n_{service}_{country}"
        kb.append([
            {"text": "Change Number", "icon_custom_emoji_id": "5465368548702446780", "callback_data": change_cb, "style": "success"},
            {"text": "OTP Group", "icon_custom_emoji_id": "5190447043545438788", "url": bot_settings["otp_link"], "style": "success"}
        ])

        c_btns = bot_settings["custom_messages"].get("get_number", {}).get("buttons", [])
        for c_b in c_btns:
            b_copy = c_b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])

        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"g_s_{service}", "style": "danger"}])

        text_numbers = build_number_wait_text(app_emoji_html, app_full_name, rate_val, 120, bot_settings.get("hide_rate", False))
        try:
            edit_message(chat_id, msg_id, text_numbers, reply_markup={"inline_keyboard": kb})
            user_active_sessions[chat_id] = {"msg_id": msg_id, "nums": fetched_nums}
            record_history(chat_id, fetched_nums, locals().get("service", ""), locals().get("country", ""))
        except:
            msg_res = send_message(chat_id, text_numbers, reply_markup={"inline_keyboard": kb})
            if msg_res and "result" in msg_res:
                user_active_sessions[chat_id] = {"msg_id": msg_res["result"]["message_id"], "nums": fetched_nums}
                record_history(chat_id, fetched_nums, locals().get("service", ""), locals().get("country", ""))
        return

    # =========================================================
    # WITHDRAWAL APPROVE / REJECT (from OTP group admin)
    # =========================================================
    if data.startswith("wapp_") or data.startswith("wrej_"):
        user_id_clicked = call["from"]["id"]
        if not is_admin(user_id_clicked):
            answer_callback(call["id"], "🚫 Only Bot Admins can process withdrawals!", show_alert=True)
            return

        action = "APPROVE" if data.startswith("wapp_") else "REJECT"
        req_id = data.replace("wapp_", "").replace("wrej_", "")

        if req_id in pending_withdrawals:
            req_data = pending_withdrawals[req_id]
            u_id, amt = req_data["user_id"], req_data["amount"]
            num = req_data["number"]
            full_name = req_data.get("full_name", u_id)

            if action == "APPROVE" and len(num) >= 7:
                masked_num = f"{num[:4]}❖𝗥+𝗦❖{num[-3:]}"
            else:
                masked_num = num

            status_text = "APPROVED" if action == "APPROVE" else "REJECTED"
            emoji_icon_id = "5352694861990501856" if action == "APPROVE" else "5420130255174145507"
            new_text = f"🎙 <b>WITHDRAWAL {status_text}</b>\n\n👤 <b>USER:</b> <a href='tg://user?id={u_id}'>{full_name}</a>\n💳 <b>WITHDRAWAL:</b> {amt} TK\n🍏 <b>NUMBER:</b> <code>{masked_num}</code>\n🏦 <b>METHOD:</b> {req_data['method']}\n\n🧾 <b>REQ ID:</b> {req_id}\n👨‍⚖️ <b>PROCESSED BY ADMIN</b>"

            kb = {"inline_keyboard": [[{"text": status_text, "icon_custom_emoji_id": emoji_icon_id, "callback_data": "ignore", "style": "success" if action == "APPROVE" else "danger"}]]}
            edit_message(chat_id, msg_id, render_body_text(new_text), reply_markup=kb)

            if action == "REJECT":
                update_balance(u_id, amt)
                send_message(u_id, render_body_text(f"❌ Your {amt} TK withdrawal request was rejected. Balance refunded."))
            else:
                send_message(u_id, render_body_text(f"{PEM['ok']} Your {amt} TK withdrawal request has been paid successfully!"))

            if db:
                try:
                    db.collection('withdrawals').document(req_id).update({"status": "approved" if action == "APPROVE" else "rejected"})
                except:
                    pass

            del pending_withdrawals[req_id]
        else:
            answer_callback(call["id"], "❌ Request already processed!", show_alert=True)
        return

    # =========================================================
    # IGNORE / UNKNOWN
    # =========================================================
    if data == "ta_start":
        if not bot_settings.get("ta_on", True):
            answer_callback(call["id"], "Applications are closed right now.", show_alert=True); return
        info = ("📝 <b>TEAM OWNER APPLY</b>\n\nYou will be asked, one by one:\n"
                "1. Bot Username\n2. Bot Token\n3. Admin Chat ID\n4. OTP Group Link\n5. OTP Group Chat ID\n6. Channel / Group Link (proof that you are a team owner)\n7. WhatsApp Number\n\n"
                "Please also add our Telegram and WhatsApp to your contacts so the admin can message you at any time (buttons below).\n\n"
                "To apply, press the button below.")
        kb = _ta_contact_kb() + [[{"text": "Apply Now", "callback_data": "ta_apply", "style": "success"}],
                                 [{"text": "Close", "callback_data": "close_msg", "style": "danger"}]]
        edit_message(chat_id, msg_id, render_body_text(info), reply_markup={"inline_keyboard": kb})
        return

    if data == "ta_apply":
        if not bot_settings.get("ta_on", True):
            answer_callback(call["id"], "Applications are closed right now.", show_alert=True); return
        if any(a.get("uid") == chat_id and a.get("status") == "pending" for a in bot_settings.get("team_apps", {}).values()):
            answer_callback(call["id"], "You already have a pending application.", show_alert=True); return
        user_states[chat_id] = "wait_ta_step"
        temp_data[chat_id] = {"ta_i": 0, "ta": {}, "msg_id": msg_id}
        edit_message(chat_id, msg_id, _ta_prompt(0), reply_markup=_ta_cancel_kb())
        return

    if data == "ta_cancel":
        user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
        edit_message(chat_id, msg_id, render_body_text("❌ Application cancelled."), reply_markup={"inline_keyboard": [[{"text": "Close", "callback_data": "close_msg", "style": "danger"}]]})
        return

    if data == "lang_menu":
        kb = [[{"text": nm, "callback_data": f"lang_set_{code}", "style": "primary"}] for code, nm in LANG_NAMES.items()]
        edit_message(chat_id, msg_id, render_body_text(tt("choose_lang", chat_id)), reply_markup={"inline_keyboard": kb})
        return

    if data.startswith("lang_set_"):
        code = data[len("lang_set_"):]
        if code in LANG_NAMES:
            user_lang[str(chat_id)] = code
            _save_json_file(_LANG_FILE, user_lang)
            answer_callback(call["id"], tt("lang_set", chat_id), show_alert=False)
            edit_message(chat_id, msg_id, render_body_text(tt("lang_set", chat_id)), reply_markup={"inline_keyboard": [[{"text": tt("close", chat_id), "callback_data": "close_msg", "style": "danger"}]]})
            send_message(chat_id, render_body_text("🌐 " + LANG_NAMES[code]), reply_markup=main_menu(chat_id))
        return

    if data == "my_history":
        L = list(reversed(num_history.get(str(chat_id), [])))[:10]
        if not L:
            body = tt("empty", chat_id)
        else:
            rows = []
            for e in L:
                when = time.strftime("%d %b %H:%M", time.localtime(e.get("t", 0)))
                rows.append(f"📱 <code>+{e['n']}</code> — {html.escape(e.get('s', ''))} {html.escape(e.get('c', ''))} <i>({when})</i>")
            body = "\n".join(rows)
        edit_message(chat_id, msg_id, render_body_text(f"📜 <b>{tt('history', chat_id)}</b>\n━━━━━━━━━━━━━━━\n{body}"),
                     reply_markup={"inline_keyboard": [[{"text": tt("close", chat_id), "callback_data": "close_msg", "style": "danger"}]]})
        return

    if data == "ignore":
        return


# ======================================================================
#  APP
# ======================================================================
_BU = BOT_USERNAME


# =========================================================
# SAFE WRAPPER (thread exception gulo log e dekhabe)
# =========================================================
def safe(fn):
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except Exception:
            print(f"🔥 Exception in {getattr(fn, '__name__', 'handler')}:")
            traceback.print_exc()
    return wrapper


# =========================================================
# UNIFIED CALLBACK ROUTER
# =========================================================
def route_callback(call):
    """Routes callback to admin or user handler."""
    data = call.get("data", "")
    chat_id = call["message"]["chat"]["id"]


    # permission check for limited admins
    if is_admin(chat_id) and chat_id != OWNER_ID:
        _owner_only = (data in ADMIN_OWNER_ONLY or data in ("add_adm",) or data.startswith(("perm_", "del_adm_", "ta_ok_", "ta_no_")))
        _parent = _perm_parent_of(data)
        if _owner_only or (_parent and not admin_allowed(chat_id, _parent)):
            answer_callback(call["id"], "⛔ You do not have permission for this.", show_alert=True)
            return

    # Try admin first (only for private admin users)
    if is_admin(chat_id):
        try:
            handled = handle_admin_callback(call, chat_id, call["message"]["message_id"], data)
            if handled:
                return
        except Exception as e:
            print(f"⚠️ Admin handler error: {e}")

    # Fall through to user handler
    try:
        handle_user_callback(call)
    except Exception as e:
        print(f"⚠️ User handler error: {e}")


# =========================================================
# MAIN
# =========================================================
def main():
    # Get bot username
    global BOT_USERNAME
    res = api_call("getMe")
    if res.get("ok"):
        BOT_USERNAME = res["result"]["username"]
        # also patch module-level BOT_USERNAME in user_handlers
        BOT_USERNAME = BOT_USERNAME
    else:
        print(f"🚨 getMe FAILED -> TOKEN vul/revoked hote pare! Response: {res}")

    # Webhook thakle getUpdates kaj kore na, tai remove kore dilam
    wh = api_call("deleteWebhook", {"drop_pending_updates": False})
    print(f"🔧 deleteWebhook: {wh}")
    print(f"🤖 Bot is starting... @{BOT_USERNAME}")

    # Load DB
    print("📂 Loading DB...")
    load_db()
    print("📂 DB load finished")

    # Start background threads
    threading.Thread(target=sync_users_list, daemon=True).start()
    threading.Thread(target=panel_monitor_thread, daemon=True).start()
    threading.Thread(target=global_sms_listener, daemon=True).start()
    threading.Thread(target=stex_console_listener, daemon=True).start()
    threading.Thread(target=voltx_sms_listener, daemon=True).start()
    threading.Thread(target=voltx_console_listener, daemon=True).start()
    threading.Thread(target=zenex_sms_listener, daemon=True).start()
    threading.Thread(target=zenex_console_listener, daemon=True).start()
    threading.Thread(target=zebra_sms_listener, daemon=True).start()
    threading.Thread(target=zebra_console_listener, daemon=True).start()
    threading.Thread(target=scar_sms_listener, daemon=True).start()
    threading.Thread(target=scar_console_listener, daemon=True).start()
    threading.Thread(target=mk_console_listener, daemon=True).start()
    threading.Thread(target=mk_radar_listener, daemon=True).start()
    threading.Thread(target=panel_health_loop, daemon=True).start()
    threading.Thread(target=daily_backup_loop, daemon=True).start()
    print("📡 Background APIs & Global SMS Listener Started!")

    executor = ThreadPoolExecutor(max_workers=500)

    offset = None
    print("✅ Polling started, waiting for messages...")
    while True:
        try:
            # read timeout must be longer than Telegram's 50s long-poll, otherwise overlapping
            # getUpdates requests are created -> "Conflict" errors and delayed updates
            _q = f"getUpdates?timeout=50&offset={offset}" if offset else "getUpdates?timeout=50"
            updates = api_call(_q, timeout=65)

            if not updates or "result" not in updates:
                # error hole (409 Conflict / 401 etc.) tight loop na kore opekkha kori
                time.sleep(3)
                continue

            for update in updates["result"]:
                offset = update["update_id"] + 1
                if "message" in update:
                    m = update["message"]
                    print(f"📩 Message from {m.get('chat', {}).get('id')}: {str(m.get('text', ''))[:40]}")
                    executor.submit(safe(handle_user_message), m)
                elif "callback_query" in update:
                    c = update["callback_query"]
                    print(f"🔘 Callback: {c.get('data')}")
                    executor.submit(safe(route_callback), c)
        except Exception as e:
            print(f"⚠️ Polling error: {e}")
            traceback.print_exc()
            time.sleep(2)


if __name__ == "__main__":
    main()
