# HORMOZI-STYLE ADS AUTOMATION AGENT
### Claude AI · LinkedIn + Facebook + Instagram · Auto-optimise · Weekly reports

---

## WHAT IT DOES (exactly like the Hormozi system)

1. IDEAS — Claude generates ad ideas using Hormozi's frameworks:
   - Problem → Agitate → Solution (PAS)
   - Dream Outcome (remove all risk)
   - Before / After / Bridge
   - Offer Stack (make it obvious to say yes)
   - Scroll-stopping hooks

2. COPY — Full ad copy generated for all 3 platforms:
   - LinkedIn (professional, B2B focused)
   - Facebook (conversational, benefit-led)
   - Instagram (ultra-short, visual-first)
   - A/B variations for every ad

3. PUBLISH — Auto-publishes via API:
   - LinkedIn Ads API
   - Meta Ads API (Facebook + Instagram)

4. TRACK — Pulls real performance data:
   - Impressions, clicks, CTR
   - Leads generated
   - Spend and cost per lead

5. OPTIMISE — Every 6 hours automatically:
   - Pauses ads with CTR below 0.5%
   - Pauses ads with cost per lead above $30
   - Flags high performers (CTR 2%+) for scaling

6. REPORT — Every Monday 08:00:
   - Full HTML performance report via email
   - Top ads, concerns, what to scale

---

## INSTALL

    pip install flask anthropic apscheduler requests flask-cors

---

## SETUP

### Step 1 — Claude API key
    ANTHROPIC_API_KEY = "sk-ant-..."

### Step 2 — Gmail (for reports)
    GMAIL_ADDRESS  = "you@gmail.com"
    GMAIL_PASSWORD = "your-app-password"
    REPORT_EMAIL   = "you@gmail.com"

### Step 3 — LinkedIn Ads API
1. Go to linkedin.com/campaignmanager
2. Get your Campaign Manager account ID
3. Get access token (same way as LinkedIn posting token)
4. Fill in:
   LINKEDIN_TOKEN      = "AQV..."
   LINKEDIN_AD_ACCOUNT = "urn:li:sponsoredAccount:12345678"

### Step 4 — Meta (Facebook + Instagram) Ads API
1. Go to developers.facebook.com
2. Create app → Business type
3. Add Marketing API product
4. Get access token with ads_management permission
5. Get your Ad Account ID from business.facebook.com
6. Get your Facebook Page ID
7. Fill in:
   META_ACCESS_TOKEN  = "EAA..."
   META_AD_ACCOUNT_ID = "act_123456789"
   META_PAGE_ID       = "123456789"

### Step 5 — Run it
    python app.py
    Open: http://localhost:5000

---

## TESTING WITHOUT API KEYS

The agent works WITHOUT LinkedIn/Meta API keys — it simulates publishing
and generates realistic fake performance data so you can test everything.
When you're ready to go live, add the real API keys.

---

## HOW TO USE

1. Create tab → Fill in campaign details → Click "Generate full campaign"
   Claude generates 9 ads (3 ideas × 3 platforms) with A/B variations

2. All Ads tab → Review generated copy → Click "Publish" per ad
   Or click "Publish all ads" to launch everything at once

3. Every 6 hours → Agent checks performance and auto-optimises

4. Every Monday 08:00 → Performance report in your email

5. Scale ready ads show an orange banner — increase their budget manually
   in LinkedIn Campaign Manager or Meta Ads Manager

---

## HORMOZI PRINCIPLES BAKED IN

Every ad Claude writes follows these rules:
- Never start with your company name
- Specific numbers beat vague claims ("10 hours" not "saves time")
- Remove all risk (guarantee, free demo, no commitment)
- One clear CTA per ad
- The hook is everything — first line must stop the scroll
