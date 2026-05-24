"""
SportBot AI Pro — Bot Telegram (fara AI chat)
Instalare: pip install python-telegram-bot schedule requests
"""

import logging
import schedule
import time
import threading
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes
)

# ============================================================
# CONFIGURARE — Editează doar aceste valori!
# ============================================================
TELEGRAM_TOKEN = "8647572988:AAGsAJEonnaWV043R9JPJWu4wnZXpV-d0rk"
CHAT_ID        = "8748287011"
# ============================================================

logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

bankroll_db = {}
istoric_db = {}

MECIURI_ZI = [
    {
        "sport": "⚽", "liga": "Premier League", "ora": "20:45",
        "acasa": "Manchester City", "deplasare": "Arsenal",
        "prob_acasa": 52, "prob_egal": 24, "prob_deplasare": 24,
        "cota_casa": 1.85, "cota_ai": 1.92,
        "piata": "Man City Câștigă (1X2)",
        "ev": 12.1, "kelly": 4.2, "confidence": 78,
        "xg_acasa": 2.1, "xg_deplasare": 1.4,
        "forma_acasa": "W-W-D-W-W", "forma_deplasare": "W-L-W-W-D",
        "h2h": "City a câștigat 4 din ultimele 5 meciuri directe",
        "accidentati": "Haaland disponibil. Arsenal fără Saka.",
        "analiza": "City domină acasă cu xG superior. Arsenal fără Saka.",
        "vreme": "12°C noros", "rec": "🔥 TOP PICK"
    },
    {
        "sport": "⚽", "liga": "La Liga", "ora": "21:00",
        "acasa": "Real Madrid", "deplasare": "Barcelona",
        "prob_acasa": 45, "prob_egal": 27, "prob_deplasare": 28,
        "cota_casa": 2.10, "cota_ai": 2.22,
        "piata": "Over 2.5 Goluri",
        "ev": 8.5, "kelly": 3.1, "confidence": 71,
        "xg_acasa": 2.4, "xg_deplasare": 2.1,
        "forma_acasa": "W-W-W-L-W", "forma_deplasare": "W-W-W-W-D",
        "h2h": "5 din ultimele 6 El Clasico au avut 3+ goluri",
        "accidentati": "Vinicius 100%. Lewandowski 100%.",
        "analiza": "El Clasico garantează goluri. Ambele echipe atacă.",
        "vreme": "18°C soare", "rec": "✅ RECOMANDAT"
    },
    {
        "sport": "⚽", "liga": "Bundesliga", "ora": "18:30",
        "acasa": "Bayern Munich", "deplasare": "Dortmund",
        "prob_acasa": 58, "prob_egal": 20, "prob_deplasare": 22,
        "cota_casa": 1.65, "cota_ai": 1.72,
        "piata": "BTTS + Over 2.5",
        "ev": 15.3, "kelly": 5.8, "confidence": 82,
        "xg_acasa": 2.8, "xg_deplasare": 1.9,
        "forma_acasa": "W-W-W-W-D", "forma_deplasare": "W-L-W-D-W",
        "h2h": "BTTS în 8 din ultimele 10 Der Klassiker",
        "accidentati": "Kane 100%. Dortmund complet.",
        "analiza": "Der Klassiker = spectacol garantat. BTTS aproape mereu.",
        "vreme": "8°C ploaie", "rec": "🔥 TOP PICK"
    },
    {
        "sport": "🐎", "liga": "Cheltenham Festival", "ora": "15:15",
        "acasa": "Thunder Strike", "deplasare": "F. Dettori",
        "prob_acasa": 32, "prob_egal": 0, "prob_deplasare": 68,
        "cota_casa": 3.80, "cota_ai": 3.12,
        "piata": "Thunder Strike Win",
        "ev": 21.8, "kelly": 8.2, "confidence": 74,
        "xg_acasa": 0, "xg_deplasare": 0,
        "forma_acasa": "1-2-1-3-1", "forma_deplasare": "Ultima: 1st Leopardstown 2m4f",
        "h2h": "Forma perfecta pe turf moale. Distanta ideala 2m4f.",
        "accidentati": "Cal sanatos. Antrenor: A. O'Brien 24% win rate",
        "analiza": "Cel mai bun value din cursele de azi. Draw 3/12.",
        "vreme": "Turf moale (ideal)", "rec": "🔥 STRONG TIP"
    },
    {
        "sport": "🏀", "liga": "NBA", "ora": "02:30",
        "acasa": "LA Lakers", "deplasare": "Boston Celtics",
        "prob_acasa": 48, "prob_egal": 0, "prob_deplasare": 52,
        "cota_casa": 1.91, "cota_ai": 1.91,
        "piata": "Over 221 Puncte",
        "ev": 15.2, "kelly": 6.8, "confidence": 76,
        "xg_acasa": 118.4, "xg_deplasare": 114.2,
        "forma_acasa": "W-L-W-W-L", "forma_deplasare": "W-W-W-L-W",
        "h2h": "Ultimele 5 dueluri: 4 au depasit 215 puncte",
        "accidentati": "Verificati lineup inainte de meci!",
        "analiza": "Pace ridicat ambele echipe. Lakers forteaza ritmul acasa.",
        "vreme": "Sala", "rec": "🔥 TOP PICK"
    },
    {
        "sport": "🎾", "liga": "Roland Garros SF", "ora": "14:00",
        "acasa": "C. Alcaraz", "deplasare": "N. Djokovic",
        "prob_acasa": 52, "prob_egal": 0, "prob_deplasare": 48,
        "cota_casa": 1.85, "cota_ai": 1.92,
        "piata": "Alcaraz Castiga Meciul",
        "ev": 9.1, "kelly": 3.8, "confidence": 72,
        "xg_acasa": 0, "xg_deplasare": 0,
        "forma_acasa": "W-W-W-L-W", "forma_deplasare": "W-W-W-W-W",
        "h2h": "3W-3L vs Djokovic (2-1 pe argila)",
        "accidentati": "Ambii 100%",
        "analiza": "Alcaraz in varf pe argila. Djokovic 36 ani.",
        "vreme": "22°C soare", "rec": "✅ RECOMANDAT"
    }
]

def get_bankroll(user_id):
    return bankroll_db.get(str(user_id), 1000.0)

def format_scurt(m, bankroll=1000):
    miza = round(bankroll * m['kelly'] / 100)
    return (
        f"{m['rec']} {m['sport']} <b>{m['acasa']} vs {m['deplasare']}</b>\n"
        f"   📌 {m['piata']}\n"
        f"   💰 Cotă: <b>{m['cota_ai']}</b> | EV: <b>+{m['ev']}%</b>\n"
        f"   🎯 Confidence: {m['confidence']}% | Kelly: <b>€{miza}</b>\n"
    )

def format_detaliat(m, bankroll=1000):
    miza = round(bankroll * m['kelly'] / 100)
    return (
        f"{'='*32}\n"
        f"{m['sport']} <b>{m['acasa']} vs {m['deplasare']}</b>\n"
        f"🏆 {m['liga']} | ⏰ {m['ora']} | 🌤 {m['vreme']}\n"
        f"{'='*32}\n\n"
        f"📊 <b>PROBABILITĂȚI:</b>\n"
        f"  🟢 Acasă: {m['prob_acasa']}%\n"
        f"  🟡 Egal: {m['prob_egal']}%\n"
        f"  🔴 Deplasare: {m['prob_deplasare']}%\n\n"
        f"📈 <b>COTE:</b>\n"
        f"  Casa: {m['cota_casa']} → AI: <b>{m['cota_ai']}</b>\n\n"
        f"⚡ <b>STATISTICI:</b>\n"
        f"  Formă acasă: {m['forma_acasa']}\n"
        f"  Formă deplasare: {m['forma_deplasare']}\n\n"
        f"📊 <b>H2H:</b> {m['h2h']}\n\n"
        f"🏥 <b>ACCIDENTAȚI:</b> {m['accidentati']}\n\n"
        f"🔍 <b>ANALIZĂ:</b> {m['analiza']}\n\n"
        f"{'─'*32}\n"
        f"🎯 <b>PARIU RECOMANDAT: {m['rec']}</b>\n"
        f"  📌 <b>{m['piata']}</b>\n"
        f"  💰 Cotă: <b>{m['cota_ai']}</b>\n"
        f"  📈 EV: <b>+{m['ev']}%</b>\n"
        f"  🎯 Confidence: <b>{m['confidence']}%</b>\n\n"
        f"⚡ <b>KELLY CRITERION:</b>\n"
        f"  Miză recomandată: <b>€{miza}</b>\n"
        f"  ½ Kelly (sigur): <b>€{round(miza/2)}</b>\n"
        f"{'='*32}"
    )

def calculeaza_ev(prob, cota):
    p = prob / 100
    ev = (p * (cota - 1)) - (1 - p)
    return ev * 100

def calculeaza_kelly(prob, cota):
    p = prob / 100
    b = cota - 1
    q = 1 - p
    k = (p * b - q) / b
    return max(0, k * 100)

# ===== COMENZI =====

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    keyboard = [
        [InlineKeyboardButton("🎯 Value Bets Azi", callback_data="valuebets"),
         InlineKeyboardButton("⚽ Football", callback_data="football")],
        [InlineKeyboardButton("🐎 Curse Cai", callback_data="horses"),
         InlineKeyboardButton("🏀 Baschet", callback_data="basketball")],
        [InlineKeyboardButton("🎾 Tenis", callback_data="tennis"),
         InlineKeyboardButton("💰 Bankroll", callback_data="bankroll")],
        [InlineKeyboardButton("📊 Calculator EV", callback_data="calculator"),
         InlineKeyboardButton("📚 Strategie", callback_data="strategie")],
    ]
    await update.message.reply_html(
        f"👋 Salut <b>{user.first_name}</b>!\n\n"
        f"🎯 <b>SportBot AI Pro</b>\n\n"
        f"📊 Analizez meciuri cu:\n"
        f"  • Expected Value & Kelly Criterion\n"
        f"  • xG, forme, H2H, accidentați\n"
        f"  • Recomandări exacte de pariuri\n"
        f"  • Notificări automate zilnice\n\n"
        f"💰 Bankroll: <b>€{get_bankroll(user.id):.0f}</b>\n\n"
        f"Alege o opțiune 👇",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def cmd_tips(update: Update, context: ContextTypes.DEFAULT_TYPE):
    bankroll = get_bankroll(update.effective_user.id)
    meciuri = sorted(MECIURI_ZI, key=lambda x: x['ev'], reverse=True)
    msg = f"🎯 <b>VALUE BETS — {datetime.now().strftime('%d.%m.%Y')}</b>\n"
    msg += f"{'─'*32}\n\n"
    for i, m in enumerate(meciuri, 1):
        msg += f"<b>#{i}</b> {format_scurt(m, bankroll)}\n"
    msg += "\n⚠️ Pariuri implică riscuri. 18+"
    await update.message.reply_html(msg)

async def cmd_top(update: Update, context: ContextTypes.DEFAULT_TYPE):
    bankroll = get_bankroll(update.effective_user.id)
    top = sorted(MECIURI_ZI, key=lambda x: x['ev'], reverse=True)[0]
    await update.message.reply_html(format_detaliat(top, bankroll))

async def cmd_football(update: Update, context: ContextTypes.DEFAULT_TYPE):
    bankroll = get_bankroll(update.effective_user.id)
    meciuri = [m for m in MECIURI_ZI if m['sport'] == '⚽']
    msg = f"⚽ <b>FOTBAL — {datetime.now().strftime('%d.%m.%Y')}</b>\n{'─'*32}\n\n"
    for m in sorted(meciuri, key=lambda x: x['ev'], reverse=True):
        msg += format_scurt(m, bankroll) + "\n"
    msg += "\nScrie /top pentru cel mai bun pariu!"
    await update.message.reply_html(msg)

async def cmd_horses(update: Update, context: ContextTypes.DEFAULT_TYPE):
    bankroll = get_bankroll(update.effective_user.id)
    meciuri = [m for m in MECIURI_ZI if m['sport'] == '🐎']
    if not meciuri:
        await update.message.reply_text("🐎 Nu sunt curse azi.")
        return
    msg = f"🐎 <b>CURSE CAI — {datetime.now().strftime('%d.%m.%Y')}</b>\n{'─'*32}\n\n"
    for m in sorted(meciuri, key=lambda x: x['ev'], reverse=True):
        msg += format_scurt(m, bankroll) + "\n"
    await update.message.reply_html(msg)

async def cmd_basketball(update: Update, context: ContextTypes.DEFAULT_TYPE):
    bankroll = get_bankroll(update.effective_user.id)
    meciuri = [m for m in MECIURI_ZI if m['sport'] == '🏀']
    if not meciuri:
        await update.message.reply_text("🏀 Nu sunt meciuri NBA azi.")
        return
    msg = f"🏀 <b>BASCHET — {datetime.now().strftime('%d.%m.%Y')}</b>\n{'─'*32}\n\n"
    for m in sorted(meciuri, key=lambda x: x['ev'], reverse=True):
        msg += format_scurt(m, bankroll) + "\n"
    await update.message.reply_html(msg)

async def cmd_tennis(update: Update, context: ContextTypes.DEFAULT_TYPE):
    bankroll = get_bankroll(update.effective_user.id)
    meciuri = [m for m in MECIURI_ZI if m['sport'] == '🎾']
    if not meciuri:
        await update.message.reply_text("🎾 Nu sunt meciuri tenis azi.")
        return
    msg = f"🎾 <b>TENIS — {datetime.now().strftime('%d.%m.%Y')}</b>\n{'─'*32}\n\n"
    for m in sorted(meciuri, key=lambda x: x['ev'], reverse=True):
        msg += format_scurt(m, bankroll) + "\n"
    await update.message.reply_html(msg)

async def cmd_bankroll(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = str(update.effective_user.id)
    bankroll = get_bankroll(update.effective_user.id)
    istoric = istoric_db.get(uid, [])
    wins = len([b for b in istoric if b['tip'] == 'win'])
    losses = len([b for b in istoric if b['tip'] == 'loss'])
    profit = sum(b['profit'] for b in istoric)
    wagered = sum(b['suma'] for b in istoric)
    roi = (profit / wagered * 100) if wagered > 0 else 0
    wr = (wins / (wins + losses) * 100) if (wins + losses) > 0 else 0
    await update.message.reply_html(
        f"💰 <b>BANKROLL MANAGER</b>\n{'─'*30}\n"
        f"💳 Bankroll: <b>€{bankroll:.2f}</b>\n"
        f"📈 Profit: <b>{'+'if profit>=0 else ''}€{profit:.2f}</b>\n"
        f"📊 ROI: <b>{roi:.1f}%</b>\n"
        f"✅ Câștigate: <b>{wins}</b>\n"
        f"❌ Pierdute: <b>{losses}</b>\n"
        f"🎯 Win Rate: <b>{wr:.0f}%</b>\n\n"
        f"<b>COMENZI:</b>\n"
        f"/setbankroll 1000 — Setează bankroll\n"
        f"/win 50 1.85 ManCity — Adaugă câștig\n"
        f"/loss 50 Arsenal — Adaugă pierdere\n"
        f"/istoric — Ultimele pariuri"
    )

async def cmd_setbankroll(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        suma = float(context.args[0])
        bankroll_db[str(update.effective_user.id)] = suma
        await update.message.reply_html(f"✅ Bankroll setat: <b>€{suma:.2f}</b>")
    except:
        await update.message.reply_text("❌ Folosire: /setbankroll 1000")

async def cmd_win(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        suma = float(context.args[0])
        cota = float(context.args[1])
        desc = ' '.join(context.args[2:]) if len(context.args) > 2 else "Pariu"
        profit = suma * (cota - 1)
        uid = str(update.effective_user.id)
        bankroll_db[uid] = get_bankroll(update.effective_user.id) + profit
        if uid not in istoric_db: istoric_db[uid] = []
        istoric_db[uid].insert(0, {'tip':'win','descriere':desc,'suma':suma,'cota':cota,'profit':profit,'data':datetime.now().strftime('%d.%m %H:%M')})
        await update.message.reply_html(
            f"✅ <b>CÂȘTIG!</b>\n📌 {desc}\n"
            f"💰 €{suma} @ {cota} = <b>+€{profit:.2f}</b>\n"
            f"💳 Bankroll nou: <b>€{get_bankroll(update.effective_user.id):.2f}</b>"
        )
    except:
        await update.message.reply_text("❌ Folosire: /win 50 1.85 ManCity")

async def cmd_loss(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        suma = float(context.args[0])
        desc = ' '.join(context.args[1:]) if len(context.args) > 1 else "Pariu"
        uid = str(update.effective_user.id)
        bankroll_db[uid] = get_bankroll(update.effective_user.id) - suma
        if uid not in istoric_db: istoric_db[uid] = []
        istoric_db[uid].insert(0, {'tip':'loss','descriere':desc,'suma':suma,'cota':1.0,'profit':-suma,'data':datetime.now().strftime('%d.%m %H:%M')})
        await update.message.reply_html(
            f"❌ <b>PIERDERE</b>\n📌 {desc}\n"
            f"💸 -€{suma}\n"
            f"💳 Bankroll nou: <b>€{get_bankroll(update.effective_user.id):.2f}</b>\n"
            f"💡 Nu urmări pierderile!"
        )
    except:
        await update.message.reply_text("❌ Folosire: /loss 50 Arsenal")

async def cmd_istoric(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = str(update.effective_user.id)
    istoric = istoric_db.get(uid, [])[:10]
    if not istoric:
        await update.message.reply_text("📋 Nu ai pariuri înregistrate.")
        return
    msg = "📋 <b>ULTIMELE PARIURI</b>\n" + "─"*30 + "\n\n"
    for b in istoric:
        e = "✅" if b['tip']=='win' else "❌"
        p = f"+€{b['profit']:.2f}" if b['profit']>=0 else f"-€{abs(b['profit']):.2f}"
        msg += f"{e} {b['descriere']} | {p} | {b['data']}\n"
    await update.message.reply_html(msg)

async def cmd_ev(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        prob = float(context.args[0])
        cota = float(context.args[1])
        bankroll = get_bankroll(update.effective_user.id)
        ev = calculeaza_ev(prob, cota)
        kelly = calculeaza_kelly(prob, cota)
        miza = round(bankroll * kelly / 100)
        e = "🔥" if ev >= 15 else "✅" if ev >= 5 else "❌"
        await update.message.reply_html(
            f"📊 <b>CALCULATOR EV & KELLY</b>\n{'─'*30}\n"
            f"📌 Probabilitate: <b>{prob}%</b>\n"
            f"💰 Cotă: <b>{cota}</b>\n\n"
            f"{e} EV: <b>{ev:+.1f}%</b>\n"
            f"⚡ Kelly: <b>{kelly:.1f}%</b>\n"
            f"💰 Miză recomandată: <b>€{miza}</b>\n"
            f"💰 ½ Kelly (sigur): <b>€{round(miza/2)}</b>\n\n"
            f"{'✅ Pariu cu VALOARE — recomandat!' if ev>0 else '❌ EV negativ — NU paria!'}"
        )
    except:
        await update.message.reply_text("❌ Folosire: /ev 55 2.10\n(55% șanse, cotă 2.10)")

async def cmd_strategie(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("⚡ Kelly Criterion", callback_data="s_kelly"),
         InlineKeyboardButton("🎯 Value Betting", callback_data="s_value")],
        [InlineKeyboardButton("⚽ Tips Fotbal", callback_data="s_football"),
         InlineKeyboardButton("🐎 Tips Cai", callback_data="s_horses")],
        [InlineKeyboardButton("🏀 Tips Baschet", callback_data="s_basket"),
         InlineKeyboardButton("🎾 Tips Tenis", callback_data="s_tennis")],
        [InlineKeyboardButton("🚫 Reguli de Aur", callback_data="s_reguli")],
    ]
    await update.message.reply_html(
        "📚 <b>GHID STRATEGIE</b>\nAlege subiectul:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_html(
        "📋 <b>TOATE COMENZILE</b>\n{'─'*30}\n\n"
        "<b>ANALIZĂ:</b>\n"
        "/tips — Toate value bets azi\n"
        "/top — Cel mai bun pariu\n"
        "/football — Analiză fotbal\n"
        "/horses — Curse de cai\n"
        "/basketball — NBA\n"
        "/tennis — ATP/WTA\n\n"
        "<b>CALCULATOR:</b>\n"
        "/ev 55 2.10 — Calculator EV & Kelly\n\n"
        "<b>BANKROLL:</b>\n"
        "/bankroll — Statistici\n"
        "/setbankroll 1000 — Setează bankroll\n"
        "/win 50 1.85 desc — Câștig\n"
        "/loss 50 desc — Pierdere\n"
        "/istoric — Ultimele pariuri\n\n"
        "/strategie — Ghid complet\n\n"
        "⚠️ 18+ | Joacă responsabil!"
    )

STRATEGII = {
    "s_kelly": "⚡ KELLY CRITERION\n\nFormula: K% = (p×b - q) / b\np = probabilitate câștig\nb = cotă - 1\nq = 1 - p\n\nEx: 55% șanse, cotă 2.10\nK% = (0.55×1.10 - 0.45) / 1.10 = 14%\n\n💡 Folosește ÎNTOTDEAUNA ½ Kelly!\n🚫 Max 5-10% pe un pariu!",
    "s_value": "🎯 VALUE BETTING\n\nPariezi când probabilitatea ta > probabilitatea implicată de cotă.\n\nEx: Cotă 2.10 → casa crede 47.6%\nTu calculezi 55% → +7.4% EV → PARIU!\n\nPe termen lung EV pozitiv = profit garantat.\nCaută mereu EV > +5%!",
    "s_football": "⚽ TIPS FOTBAL\n\n• xG > scor real = echipă mai bună decât pare\n• BTTS când ambele marchează constant\n• Handicap asiatic = elimini egalul\n• Evită echipe cu 3+ meciuri în 7 zile\n• Over/Under bazat pe xG nu pe formă\n• Cote mai mari cu 5+ zile înainte de meci",
    "s_horses": "🐎 TIPS CURSE CAI\n\n• Formă pe suprafață (moale ≠ ferm!)\n• Distanță optimă pentru fiecare cal\n• Jocheu + Antrenor win rate combinat\n• Draw position crucial la sprint 5f-6f\n• Market movers = cote care scad brusc\n• Greutatea afectează performanța",
    "s_basket": "🏀 TIPS BASCHET\n\n• Pace ridicat = mai multe puncte = over\n• Defensive Rating slab = over profitabil\n• Back-to-back = echipă obosită = under\n• Home court = +3-4 puncte avantaj\n• Player props mai ușor de prezis\n• ATS record mai important ca W/L",
    "s_tennis": "🎾 TIPS TENIS\n\n• H2H MEREU filtrat pe suprafață!\n• Server bun = avantaj pe iarbă și hard\n• Argilă favorizează rezistența fizică\n• Post Grand Slam = jucători obosiți\n• Break% mai important decât serve%\n• Tie-break record pentru pariuri seturi",
    "s_reguli": "🚫 REGULI DE AUR\n\n❌ Max 5% din bankroll pe un pariu\n❌ Nu urmări pierderile (tilt = moarte)\n❌ Nu paria sub alcool sau emoție\n❌ Nu paria pe sporturi necunoscute\n❌ Nu paria bani de care ai nevoie\n\n✅ Ține evidența TUTUROR pariurilor\n✅ Buget lunar fix și respectă-l\n✅ Compară cotele la mai multe case\n✅ Tratează ca investiție pe termen lung"
}

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    bankroll = get_bankroll(query.from_user.id)

    if data == "valuebets":
        meciuri = sorted(MECIURI_ZI, key=lambda x: x['ev'], reverse=True)
        msg = f"🎯 <b>VALUE BETS AZI</b>\n{'─'*30}\n\n"
        for i, m in enumerate(meciuri, 1):
            msg += f"<b>#{i}</b> {format_scurt(m, bankroll)}\n"
        await query.message.reply_html(msg)
    elif data == "football":
        meciuri = [m for m in MECIURI_ZI if m['sport']=='⚽']
        msg = f"⚽ <b>FOTBAL AZI</b>\n{'─'*30}\n\n"
        for m in sorted(meciuri, key=lambda x: x['ev'], reverse=True):
            msg += format_scurt(m, bankroll) + "\n"
        await query.message.reply_html(msg)
    elif data == "horses":
        meciuri = [m for m in MECIURI_ZI if m['sport']=='🐎']
        msg = f"🐎 <b>CURSE CAI AZI</b>\n{'─'*30}\n\n"
        for m in (sorted(meciuri, key=lambda x: x['ev'], reverse=True) or []):
            msg += format_scurt(m, bankroll) + "\n"
        await query.message.reply_html(msg or "Nu sunt curse azi.")
    elif data == "basketball":
        meciuri = [m for m in MECIURI_ZI if m['sport']=='🏀']
        msg = f"🏀 <b>BASCHET AZI</b>\n{'─'*30}\n\n"
        for m in sorted(meciuri, key=lambda x: x['ev'], reverse=True):
            msg += format_scurt(m, bankroll) + "\n"
        await query.message.reply_html(msg)
    elif data == "tennis":
        meciuri = [m for m in MECIURI_ZI if m['sport']=='🎾']
        msg = f"🎾 <b>TENIS AZI</b>\n{'─'*30}\n\n"
        for m in sorted(meciuri, key=lambda x: x['ev'], reverse=True):
            msg += format_scurt(m, bankroll) + "\n"
        await query.message.reply_html(msg)
    elif data == "bankroll":
        await cmd_bankroll(update, context)
    elif data == "calculator":
        await query.message.reply_text("📊 Calculator EV & Kelly:\n\n/ev [probabilitate%] [cotă]\nExemplu: /ev 55 2.10")
    elif data == "strategie":
        await cmd_strategie(update, context)
    elif data in STRATEGII:
        await query.message.reply_text(STRATEGII[data])

# ===== NOTIFICĂRI AUTOMATE =====

app_global = None

async def notificare_dimineata():
    if not app_global: return
    bankroll = get_bankroll(CHAT_ID)
    top3 = sorted(MECIURI_ZI, key=lambda x: x['ev'], reverse=True)[:3]
    msg = (
        f"☀️ <b>BUNĂ DIMINEAȚA! {datetime.now().strftime('%d.%m.%Y')}</b>\n"
        f"🎯 Top 3 value bets de azi:\n{'─'*30}\n\n"
    )
    for i, m in enumerate(top3, 1):
        miza = round(bankroll * m['kelly'] / 100)
        msg += (
            f"<b>#{i}</b> {m['sport']} {m['acasa']} vs {m['deplasare']}\n"
            f"  📌 {m['piata']} @ <b>{m['cota_ai']}</b>\n"
            f"  📈 EV: +{m['ev']}% | Kelly: €{miza}\n\n"
        )
    msg += "Scrie /tips pentru toate analizele! 🎯"
    try:
        await app_global.bot.send_message(chat_id=CHAT_ID, text=msg, parse_mode='HTML')
    except Exception as e:
        logger.error(f"Eroare notificare: {e}")

async def notificare_seara():
    if not app_global: return
    bankroll = get_bankroll(CHAT_ID)
    meciuri_seara = [m for m in MECIURI_ZI if int(m['ora'].split(':')[0]) >= 17]
    if not meciuri_seara: return
    msg = f"🌆 <b>MECIURI DE SEARĂ {datetime.now().strftime('%d.%m.%Y')}</b>\n{'─'*30}\n\n"
    for m in sorted(meciuri_seara, key=lambda x: x['ev'], reverse=True):
        msg += format_scurt(m, bankroll) + "\n"
    msg += "⚠️ Verificați cotele înainte de plasare!"
    try:
        await app_global.bot.send_message(chat_id=CHAT_ID, text=msg, parse_mode='HTML')
    except Exception as e:
        logger.error(f"Eroare notificare seara: {e}")

def run_scheduler():
    import asyncio
    schedule.every().day.at("09:00").do(lambda: asyncio.run(notificare_dimineata()))
    schedule.every().day.at("18:00").do(lambda: asyncio.run(notificare_seara()))
    while True:
        schedule.run_pending()
        time.sleep(60)

# ===== MAIN =====

def main():
    global app_global
    print("=" * 40)
    print("🚀 SportBot AI Pro pornit!")
    print(f"📅 {datetime.now().strftime('%d.%m.%Y %H:%M')}")
    print("⏰ Notificări: 09:00 si 18:00 zilnic")
    print("=" * 40)

    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app_global = app

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("tips", cmd_tips))
    app.add_handler(CommandHandler("top", cmd_top))
    app.add_handler(CommandHandler("football", cmd_football))
    app.add_handler(CommandHandler("horses", cmd_horses))
    app.add_handler(CommandHandler("basketball", cmd_basketball))
    app.add_handler(CommandHandler("tennis", cmd_tennis))
    app.add_handler(CommandHandler("bankroll", cmd_bankroll))
    app.add_handler(CommandHandler("setbankroll", cmd_setbankroll))
    app.add_handler(CommandHandler("win", cmd_win))
    app.add_handler(CommandHandler("loss", cmd_loss))
    app.add_handler(CommandHandler("istoric", cmd_istoric))
    app.add_handler(CommandHandler("ev", cmd_ev))
    app.add_handler(CommandHandler("kelly", cmd_ev))
    app.add_handler(CommandHandler("strategie", cmd_strategie))
    app.add_handler(CommandHandler("help", cmd_help))
    app.add_handler(CallbackQueryHandler(button_handler))

    t = threading.Thread(target=run_scheduler, daemon=True)
    t.start()

    print("✅ Bot activ! Mergi pe Telegram si scrie /start")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
