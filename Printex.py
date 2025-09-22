from flask import Flask, request, Response
from twilio.twiml.messaging_response import MessagingResponse
import spacy
import os

# ⚡ Chaje modèl spaCy (français)
nlp = spacy.load("fr_core_news_sm")

app = Flask(__name__)

# ✅ Lis entansyon ak mo kle
intentions = {
    "kisa_printex_ye": ["kisa printex", "ki sa printex", "printex ye", "kisa nou ye"],
    "kote_printex": ["kote printex", "adrès", "ki kote", "chatelain", "taba", "stephia"],
    "kalite_enpresyon": ["enpresyon", "kalite enpresyon", "ki sèvis", "flyers", "affiches", "liv", "carnet"],
    "roll_up": ["roll-up", "banners", "baniè", "baniè roll-up"],
    "marketing": ["marketing", "maketing", "seo", "branding", "solisyon dijital", "sit entènèt", "kanpay"],
    "fotografi": ["foto", "fotografi", "evenman", "pwofesyonèl"],
    "informatique": ["informatique", "sipò teknik", "rezo", "sekirite", "done", "it"],
    "logo": ["logo", "branding", "imaj de mak", "charte graphique"],
    "badges": ["badj", "badge", "atik", "anplwaye", "ruban", "port de protection"],
    "deviz": ["deviz", "boostez", "slogan"],
    "kontakte": ["kontakte", "nimewo", "whatsapp", "ki jan", "kominike"],
    "menm_jou": ["menm jou", "livrezon menm jou", "jodi a", "kounye a"],
    "vann_aparèy": ["vann aparèy", "vann machin", "eske nou vann"],
    "prix": ["pri", "konbyen", "taux", "dollar", "usd", "kòmanse"],
    "peman": ["peman", "mwayen", "moncash", "unibank", "ki jan pou peye"],
    "livrezon": ["livrezon", "sèvis livrezon", "eske nou delivre", "resevwa"],
    "depo": ["peye anvan", "depo", "70%", "avans", "règleman peman"]
}

# ✅ Baz konesans: entansyon + kesyon + repons
base_connaissance = [
    {"intent": "kisa_printex_ye", "question": "Kisa Printex ye?", "answer": "Printex se yon antrepriz ayisyèn ki espesyalize nan enpresyon dijital ak offset, ansanm ak sèvis solisyon dijital pou biznis ak pwofesyonèl. Nou ofri tou sèvis infografi, maketing dijital, ak sipò teknik enfòmatik."},
    {"intent": "kote_printex", "question": "Ki kote Printex ye?", "answer": "Nou lokalize nan Taba 44 #4, a kote Stephioa Hotel, nan zòn Chatelain Tours."},
    {"intent": "kalite_enpresyon", "question": "Ki kalite enpresyon Printex ofri?", "answer": "Nou fè enpresyon dijital ak offset sou anpil kalite materyèl tankou:\n\n- Brouchures\n- Flyers\n- Posters / Affiches\n- Cartes (kat biznis, envitasyon)\n- Enveloppes\n- Étiquettes\n- Bannières / Roll-up Banners\n- Livres / Magasines\n- Blocs reçus, carnets\n- Rapports ak plis ankò."},
    {"intent": "roll_up", "question": "Èske Printex fè roll-up banners?", "answer": "Wi, nou fè Roll-Up Banners ak tout sèvis ki ladan: konsepsyon grafik, enpresyon, baz metalik, ak valiz pou transpò."},
    {"intent": "marketing", "question": "Eske nou ka jwenn sèvis maketing oswa solisyon dijital?", "answer": "Wi. Nou ofri yon pakèt sèvis dijital tankou:\n\n- Kreasyon sit entènèt (vitrin, e-commerce, enstitisyonèl)\n- Devlopman sou mezi\n- Optimisation SEO\n- Branding ak konsepsyon logo\n- Kampay piblisite sou entènèt\n- Afichaj tradisyonèl ak dijital"},
    {"intent": "fotografi", "question": "Èske Printex ofri sèvis fotografi?", "answer": "Wi. Nou ofri sèvis fotografi pou tout kalite evènman: sosyal, kiltirèl, pwofesyonèl ak plis ankò."},
    {"intent": "informatique", "question": "Ki sèvis informatique ou genyen?", "answer": "Nou bay sipò teknik enfòmatik, ki gen ladan:\n\n- Enstalasyon rezo\n- Sekirite enfòmatik\n- Depannage ak asistans\n- Jesyon done"},
    {"intent": "logo", "question": "Èske nou ka jwenn konsepsyon logo ak imaj de mak?", "answer": "Absoliman! Nou ofri sèvis branding konplè, tankou:\n\n- Konsepsyon logo\n- Devlopman charte graphique\n- Konsèy sou imaj de mak"},
    {"intent": "badges", "question": "Ki sèvis ou genyen pou badges ak atik pou anplwaye?", "answer": "Nou fè:\n\n- Badges pou anplwaye\n- Atik piblisite\n- Sèvis konplè pou badges: konsepsyon, enpresyon, ruban oswa kòd, port de protection"},
    {"intent": "deviz", "question": "Ki sa “Boostez votre entreprise avec nos solutions digitales” vle di?", "answer": "Sa se deviz nou pou ankouraje biznis yo itilize solisyon dijital pou yo devlope, amelyore operasyon yo, ogmante vizibilite yo epi rete konpetitif sou mache a."},
    {"intent": "kontakte", "question": "Kijan pou m kontakte Printex?", "answer": "Ou ka ekri nou sou WhatsApp 3142-3507 oswa vizite sit entènèt nou:\n🌐 www.printexhaiti.com"},
    {"intent": "menm_jou", "question": "Eske map jwenn travay kla menm jou mwen fel la?", "answer": "Non, se sou kòmand nou travay. Delè livrezon se 7 à 10 jou."},
    {"intent": "vann_aparèy", "question": "Eske nou vann aparèy (machin)?", "answer": "Non, nou pa vann aparèy."},
    {"intent": "prix", "question": "Ki pri sèvis ou yo?", "answer": "Pri sèvis yo kòmanse nan 135 goud, men yo varye selon kalite travay, gwosè, ak kantite."},
    {"intent": "peman", "question": "Kijan mwen kapab peye?", "answer": "Ou ka peye pa MonCash, Unibank, oubyen an lajan kach lè ou pase nan lokal nou an."},
    {"intent": "livrezon", "question": "Eske nou gen sèvis livrezon?", "answer": "Wi, nou ofri sèvis livrezon."},
    {"intent": "depo", "question": "Eske mwen dwe peye tout sèvis la anvan yo kòmanse travay la?", "answer": "Non, ou dwe bay 70% nan kantite lajan an lè ou mete kòmand lan, epi lè ou vini pran pwodwi a ou peye rès 30% la."}
]

# 🔍 Fonksyon pou detekte entansyon
def detect_intent(message):
    message = message.lower()
    for intent, keywords in intentions.items():
        for kw in keywords:
            if kw in message:
                return intent
    return None

# 🔍 Jwenn repons pou entansyon
def find_response(intent):
    for item in base_connaissance:
        if item["intent"] == intent:
            return item["answer"]
    return None

# 🤖 Fonksyon prensipal pou reponn
def get_bot_response(user_message):
    intent = detect_intent(user_message)
    if intent:
        response = find_response(intent)
        if response:
            return response
        else:
            return f"Mwen rekonèt entansyon '{intent}', men mwen pa jwenn repons ki koresponn."
    else:
        return "Mwen pa fin sèten mwen konprann ou. Tanpri re-fòme kesyon an oswa kontakte nou sou WhatsApp: 3142-3507."

# 📩 Webhook Twilio
@app.route("/bot", methods=["POST"])
def bot_webhook():
    user_message = request.form.get("Body", "")
    sender = request.form.get("From", "")
    print(f"📨 {sender} di: {user_message}")

    bot_reply = get_bot_response(user_message)

    resp = MessagingResponse()
    resp.message(bot_reply)
    return Response(str(resp), mimetype="application/xml")

# 🌐 Route pou health check (Render ap teste sa)
@app.route("/", methods=["GET"])
def home():
    return "Bot is running ✅", 200

# 🚀 Kouri app la lokalman
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 4000))
    app.run(host="0.0.0.0", port=port)
