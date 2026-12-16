# BCCI Cricket Updates Tracker

Har 30 minute mein bcci.tv check karta hai, naye Match Highlights, baaki videos aur News articles
`public/highlights.json` mein save karta hai, Telegram par bhejta hai, aur
Cloudflare Pages site par dikhata hai. Sab free, apne aap.

## Setup (ek baar, ~10 minute)

### 1. Telegram bot
1. Telegram mein @BotFather kholo -> `/newbot` -> naam do -> **bot token** copy karo.
2. Ek channel/group banao, bot ko usme **admin** banao.
3. Chat ID: group/channel mein koi message bhejo, phir browser mein kholo
   `https://api.telegram.org/bot<TOKEN>/getUpdates` -> `"chat":{"id": ...}` copy karo
   (channel ka ID `-100...` se shuru hota hai).

### 2. GitHub
1. Naya repo banao (private bhi chalega), ye saari files upload karo.
2. Repo -> Settings -> Secrets and variables -> Actions -> New repository secret:
   - `TELEGRAM_BOT_TOKEN` = bot token
   - `TELEGRAM_CHAT_ID` = chat ID
3. Settings -> Actions -> General -> Workflow permissions -> **Read and write** -> Save.
4. Actions tab -> "Check BCCI highlights" -> **Run workflow** (pehla test).

### 3. Cloudflare Pages
1. Cloudflare dashboard -> Workers & Pages -> Create -> Pages -> Connect to Git -> repo chuno.
2. Framework preset: None, Build command: (khali), Build output directory: `public`.
3. Deploy. Har naye highlight par GitHub commit hoga aur site apne aap update hogi.

## Kaise kaam karta hai
- Pages scan: homepage, Latest Videos, Domestic aur International video lists.
- Sirf wo videos jinke link mein `highlights` ho.
- Category: Women (IND-W / women), International (IND ...), baaki Domestic.
- Pehle run mein purane videos Telegram par nahi jaate (spam se bachne ke liye).
- Local test: `python scraper.py` (koi extra library nahi chahiye).
