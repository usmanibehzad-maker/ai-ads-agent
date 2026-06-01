# ============================================================
#   HORMOZI-STYLE ADS AUTOMATION AGENT
#   Powered by Claude AI
#
#   WHAT IT DOES:
#   1. Generates ad ideas using Hormozi's frameworks
#   2. Writes ad copy for LinkedIn + Facebook + Instagram
#   3. Creates multiple ad variations (A/B testing)
#   4. Auto-publishes via LinkedIn API + Meta API
#   5. Tracks performance (CTR, impressions, spend, leads)
#   6. Optimises — pauses bad ads, scales good ones
#   7. Weekly performance report via email
#
#   HORMOZI FRAMEWORKS USED:
#   - Problem → Agitate → Solution (PAS)
#   - Dream outcome → Perceived likelihood
#   - Offer stack (make it obvious to say yes)
#   - $100M Offers pricing psychology
#   - Before/After/Bridge
#
#   INSTALL:
#   pip install flask anthropic apscheduler requests flask-cors
#
#   RUN:
#   python app.py
#   Open: http://localhost:5000
# ============================================================

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import anthropic, json, os, re, smtplib, requests, uuid
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

app = Flask(__name__, static_folder=".")
CORS(app)

# ============================================================
# YOUR SETTINGS
# ============================================================

ANTHROPIC_API_KEY = "your-claude-api-key-here"

# Gmail
GMAIL_ADDRESS  = "your-email@gmail.com"
GMAIL_PASSWORD = "your-gmail-app-password"
REPORT_EMAIL   = "your-email@gmail.com"

# LinkedIn Ads API
LINKEDIN_TOKEN      = "your-linkedin-access-token"
LINKEDIN_AD_ACCOUNT = "urn:li:sponsoredAccount:YOUR_ACCOUNT_ID"

# Meta (Facebook + Instagram) Ads API
META_ACCESS_TOKEN  = "your-meta-access-token"
META_AD_ACCOUNT_ID = "act_YOUR_ACCOUNT_ID"
META_PAGE_ID       = "YOUR_FACEBOOK_PAGE_ID"

# Your business
YOUR_COMPANY   = "UMC-Tech.AI"
YOUR_WEBSITE   = "https://umc-tech.ai"
CALENDLY_LINK  = "https://calendly.com/YOUR_LINK"
YOUR_NICHE     = "AI automation agents for Polish businesses"

# Daily ad budget per platform (in your currency)
LINKEDIN_DAILY_BUDGET = 15   # USD
META_DAILY_BUDGET     = 10   # USD

# Performance thresholds for auto-optimisation
MIN_CTR_THRESHOLD    = 0.5   # Pause ad if CTR below 0.5%
GOOD_CTR_THRESHOLD   = 2.0   # Scale ad if CTR above 2%
MAX_COST_PER_LEAD    = 30    # USD — pause if cost per lead exceeds this

# Data files
ADS_FILE        = "ads_library.json"
CAMPAIGNS_FILE  = "campaigns.json"
PERFORMANCE_FILE = "performance.json"
IDEAS_FILE      = "ad_ideas.json"

# ============================================================
# HELPERS
# ============================================================

def safe_print(msg):
    try: print(msg)
    except OSError: pass

def load_json(path, default):
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except: pass
    return default

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

claude = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

# ============================================================
# CLAUDE AI — HORMOZI AD GENERATION ENGINE
# ============================================================

HORMOZI_CONTEXT = f"""
BUSINESS: {YOUR_COMPANY}
WEBSITE: {YOUR_WEBSITE}
NICHE: {YOUR_NICHE}
OFFER: Custom AI agents starting from €150

SERVICES:
1. Email Responder Agent — auto-replies to all emails (€150)
2. Appointment Reminder Agent — WhatsApp + email reminders (€150)
3. LinkedIn Marketing Agent — daily content on autopilot (€250)
4. Lead Generation Agent — finds and emails B2B leads (€250)
5. AI Data Analyst — analyses your business data weekly (€200)
6. Custom AI agents — any workflow automated (custom price)

UNIQUE ANGLES:
- Deployed in 72 hours
- Zero technical knowledge needed
- 14-day money back guarantee
- Works for Polish AND English speaking businesses
- Bilingual (Polish + English) by default
- Free 30-min demo before you commit
"""

HORMOZI_FRAMEWORKS = """
HORMOZI'S $100M LEADS AD FRAMEWORKS:

1. PROBLEM-AGITATE-SOLUTION (PAS):
   - Open with the exact painful problem
   - Agitate it (make them feel the cost of inaction)
   - Present your solution as the obvious answer

2. DREAM OUTCOME:
   - Paint the vivid picture of life AFTER using the product
   - Make the dream outcome specific and believable
   - Remove every perceived risk

3. BEFORE/AFTER/BRIDGE:
   - Before: their current painful reality
   - After: the transformation they want
   - Bridge: your product is the path

4. OFFER STACK (make it obvious to say yes):
   - List everything they get
   - Show the real value of each piece
   - Price it and then undercut dramatically

5. SOCIAL PROOF + SPECIFICITY:
   - Specific numbers beat vague claims
   - "Saves 10 hours/week" beats "saves time"
   - "€150 one-time" beats "affordable pricing"

6. HORMOZI'S HOOKS (first 3 seconds matter most):
   - Start with a bold claim
   - Or start with a problem they recognise instantly
   - Or start with a surprising number/stat
   - Never start with your company name
"""


def generate_ad_ideas(campaign_goal: str, target_audience: str, num_ideas: int = 5) -> list:
    """Generates Hormozi-style ad ideas using Claude."""

    prompt = f"""You are an expert performance marketer trained on Alex Hormozi's $100M Leads and $100M Offers frameworks.

BUSINESS CONTEXT:
{HORMOZI_CONTEXT}

HORMOZI FRAMEWORKS:
{HORMOZI_FRAMEWORKS}

CAMPAIGN GOAL: {campaign_goal}
TARGET AUDIENCE: {target_audience}

Generate {num_ideas} high-converting ad ideas using Hormozi's frameworks.
Each idea should be different (use different frameworks, angles, hooks).

For each idea include:
- Framework used (PAS, Dream Outcome, Before/After/Bridge, Offer Stack, Hook)
- Hook (first line — must stop the scroll)
- Core angle (what emotional/logical trigger it targets)
- Why it will convert (psychology behind it)

Respond ONLY with valid JSON array:
[
  {{
    "id": "idea_1",
    "framework": "PAS",
    "hook": "the opening line that stops the scroll",
    "angle": "what emotional trigger this targets",
    "core_message": "the main message in one sentence",
    "why_it_works": "the psychology behind why this converts",
    "best_platform": "LinkedIn|Facebook|Instagram|All"
  }}
]"""

    message = claude.messages.create(
        model="claude-opus-4-5",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}]
    )
    raw = message.content[0].text.strip()
    raw = re.sub(r"^```json\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)
    return json.loads(raw)


def generate_ad_copy(idea: dict, platform: str, audience: str) -> dict:
    """Generates full ad copy for a specific platform using a given idea."""

    platform_specs = {
        "LinkedIn": {
            "headline_chars": 70,
            "body_chars": 600,
            "cta_options": ["Learn More", "Sign Up", "Get Quote", "Download"],
            "tone": "professional but direct, B2B focused",
            "format": "text-based post with line breaks for readability"
        },
        "Facebook": {
            "headline_chars": 40,
            "body_chars": 125,
            "cta_options": ["Learn More", "Sign Up", "Get Quote", "Book Now"],
            "tone": "conversational, benefit-focused, casual",
            "format": "short punchy text with strong visual hook"
        },
        "Instagram": {
            "headline_chars": 40,
            "body_chars": 125,
            "cta_options": ["Learn More", "Shop Now", "Book Now", "Sign Up"],
            "tone": "visual-first, aspirational, quick scan friendly",
            "format": "ultra short text, relies heavily on visual, hashtags"
        }
    }

    spec = platform_specs.get(platform, platform_specs["Facebook"])

    prompt = f"""You are Alex Hormozi's head copywriter. Write a high-converting {platform} ad.

BUSINESS:
{HORMOZI_CONTEXT}

AD IDEA TO EXECUTE:
Framework: {idea['framework']}
Hook: {idea['hook']}
Angle: {idea['angle']}
Core message: {idea['core_message']}
Why it works: {idea['why_it_works']}

TARGET AUDIENCE: {audience}

PLATFORM: {platform}
Tone: {spec['tone']}
Format: {spec['format']}
Max headline: {spec['headline_chars']} chars
Max body: {spec['body_chars']} chars

HORMOZI RULES:
- Start with the hook (never the company name)
- Be specific with numbers (10 hours, €150, 72 hours, not "fast" or "affordable")
- Remove all risk (mention guarantee, free demo)
- Clear single CTA
- Polish OR English (write in English, note if a Polish version is needed)

Write 2 VARIATIONS of this ad (A and B test versions — different hooks, same core message).

Respond ONLY with valid JSON:
{{
  "platform": "{platform}",
  "framework": "{idea['framework']}",
  "variation_a": {{
    "headline": "main headline",
    "primary_text": "full ad body text",
    "cta": "one of the CTA options",
    "image_concept": "describe what the ad image/visual should show",
    "hook_rating": 8
  }},
  "variation_b": {{
    "headline": "alternative headline",
    "primary_text": "alternative ad body text",
    "cta": "one of the CTA options",
    "image_concept": "alternative image concept",
    "hook_rating": 7
  }},
  "target_audience_notes": "specific targeting recommendations for this ad",
  "predicted_ctr": "0.8-1.5%",
  "best_for": "what type of buyer this ad will attract"
}}"""

    message = claude.messages.create(
        model="claude-opus-4-5",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}]
    )
    raw = message.content[0].text.strip()
    raw = re.sub(r"^```json\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)
    return json.loads(raw)


def generate_full_campaign(campaign_name: str, goal: str, audience: str, budget: float, platforms: list) -> dict:
    """Generates a complete ad campaign with ideas + copy for all platforms."""

    # Step 1: Generate ideas
    ideas = generate_ad_ideas(goal, audience, num_ideas=3)

    # Step 2: Generate copy for each platform
    all_ads = []
    for idea in ideas:
        for platform in platforms:
            try:
                copy = generate_ad_copy(idea, platform, audience)
                ad = {
                    "id":          str(uuid.uuid4())[:8],
                    "campaign":    campaign_name,
                    "platform":    platform,
                    "idea_id":     idea["id"],
                    "framework":   idea["framework"],
                    "angle":       idea["angle"],
                    "copy":        copy,
                    "status":      "draft",
                    "created_at":  datetime.now().isoformat(),
                    "performance": {
                        "impressions": 0, "clicks": 0, "ctr": 0,
                        "spend": 0, "leads": 0, "cost_per_lead": 0
                    }
                }
                all_ads.append(ad)
            except Exception as e:
                safe_print(f"[Campaign] Error generating {platform} ad: {e}")

    campaign = {
        "id":           str(uuid.uuid4())[:8],
        "name":         campaign_name,
        "goal":         goal,
        "audience":     audience,
        "budget":       budget,
        "platforms":    platforms,
        "ideas":        ideas,
        "ads":          all_ads,
        "status":       "draft",
        "created_at":   datetime.now().isoformat(),
        "total_spend":  0,
        "total_leads":  0
    }

    # Save
    campaigns = load_json(CAMPAIGNS_FILE, [])
    campaigns.append(campaign)
    save_json(CAMPAIGNS_FILE, campaigns)

    ads = load_json(ADS_FILE, [])
    ads.extend(all_ads)
    save_json(ADS_FILE, ads)

    return campaign


# ============================================================
# LINKEDIN ADS API
# ============================================================

def publish_linkedin_ad(ad: dict) -> dict:
    """Publishes an ad to LinkedIn Campaign Manager."""
    if not LINKEDIN_TOKEN or LINKEDIN_TOKEN == "your-linkedin-access-token":
        return {"success": False, "error": "LinkedIn token not configured", "simulated": True}

    try:
        copy = ad["copy"]
        variation = copy.get("variation_a", {})
        headers = {
            "Authorization": f"Bearer {LINKEDIN_TOKEN}",
            "Content-Type": "application/json",
            "X-Restli-Protocol-Version": "2.0.0"
        }

        # Create sponsored content
        payload = {
            "author": LINKEDIN_AD_ACCOUNT,
            "lifecycleState": "ACTIVE",
            "specificContent": {
                "com.linkedin.ugc.ShareContent": {
                    "shareCommentary": {"text": variation.get("primary_text", "")},
                    "shareMediaCategory": "NONE"
                }
            },
            "visibility": {"com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"}
        }

        res = requests.post(
            "https://api.linkedin.com/v2/ugcPosts",
            headers=headers, json=payload, timeout=15
        )

        if res.status_code in [200, 201]:
            return {"success": True, "post_id": res.headers.get("x-restli-id", ""), "platform": "LinkedIn"}
        return {"success": False, "error": f"LinkedIn API {res.status_code}: {res.text}"}

    except Exception as e:
        return {"success": False, "error": str(e)}


def get_linkedin_ad_performance(ad_id: str) -> dict:
    """Fetches performance metrics from LinkedIn."""
    if not LINKEDIN_TOKEN or LINKEDIN_TOKEN == "your-linkedin-access-token":
        # Return simulated data for testing
        import random
        return {
            "impressions": random.randint(500, 5000),
            "clicks":      random.randint(5, 150),
            "spend":       round(random.uniform(5, 50), 2),
            "simulated":   True
        }
    try:
        headers = {"Authorization": f"Bearer {LINKEDIN_TOKEN}"}
        res = requests.get(
            f"https://api.linkedin.com/v2/adAnalytics?q=analytics&pivot=CAMPAIGN&dateRange.start.day=1&dateRange.start.month=1&dateRange.start.year=2026",
            headers=headers, timeout=10
        )
        if res.status_code == 200:
            data = res.json()
            elements = data.get("elements", [{}])
            if elements:
                el = elements[0]
                return {
                    "impressions": el.get("impressions", 0),
                    "clicks":      el.get("clicks", 0),
                    "spend":       el.get("costInLocalCurrency", 0)
                }
    except: pass
    return {"impressions": 0, "clicks": 0, "spend": 0}


# ============================================================
# META (FACEBOOK + INSTAGRAM) ADS API
# ============================================================

def publish_meta_ad(ad: dict, placement: str = "facebook") -> dict:
    """Publishes an ad to Facebook or Instagram via Meta Ads API."""
    if not META_ACCESS_TOKEN or META_ACCESS_TOKEN == "your-meta-access-token":
        return {"success": False, "error": "Meta token not configured", "simulated": True}

    try:
        copy = ad["copy"]
        variation = copy.get("variation_a", {})
        base_url = f"https://graph.facebook.com/v18.0"

        # Step 1: Create campaign
        campaign_res = requests.post(
            f"{base_url}/{META_AD_ACCOUNT_ID}/campaigns",
            params={"access_token": META_ACCESS_TOKEN},
            json={
                "name":      f"UMC-Tech — {ad.get('framework','')} — {datetime.now().strftime('%Y%m%d')}",
                "objective": "LEAD_GENERATION",
                "status":    "ACTIVE",
                "special_ad_categories": []
            }, timeout=15
        )

        if campaign_res.status_code not in [200, 201]:
            return {"success": False, "error": f"Campaign create failed: {campaign_res.text}"}

        campaign_id = campaign_res.json().get("id")

        # Step 2: Create ad set
        adset_res = requests.post(
            f"{base_url}/{META_AD_ACCOUNT_ID}/adsets",
            params={"access_token": META_ACCESS_TOKEN},
            json={
                "name":          f"AdSet — {ad.get('angle','')}",
                "campaign_id":   campaign_id,
                "daily_budget":  int(META_DAILY_BUDGET * 100),  # in cents
                "billing_event": "IMPRESSIONS",
                "optimization_goal": "LEAD_GENERATION",
                "targeting": {
                    "geo_locations": {"countries": ["PL"]},
                    "age_min": 25, "age_max": 55,
                    "publisher_platforms": ["facebook", "instagram"] if placement == "both" else [placement]
                },
                "status": "ACTIVE"
            }, timeout=15
        )

        if adset_res.status_code not in [200, 201]:
            return {"success": False, "error": f"Ad set create failed: {adset_res.text}"}

        adset_id = adset_res.json().get("id")

        # Step 3: Create ad creative
        creative_res = requests.post(
            f"{base_url}/{META_AD_ACCOUNT_ID}/adcreatives",
            params={"access_token": META_ACCESS_TOKEN},
            json={
                "name": f"Creative — {variation.get('headline','')}",
                "object_story_spec": {
                    "page_id": META_PAGE_ID,
                    "link_data": {
                        "message": variation.get("primary_text", ""),
                        "link":    YOUR_WEBSITE,
                        "name":    variation.get("headline", ""),
                        "call_to_action": {
                            "type":  variation.get("cta", "LEARN_MORE").upper().replace(" ","_"),
                            "value": {"link": CALENDLY_LINK}
                        }
                    }
                }
            }, timeout=15
        )

        if creative_res.status_code not in [200, 201]:
            return {"success": False, "error": f"Creative create failed: {creative_res.text}"}

        creative_id = creative_res.json().get("id")

        # Step 4: Create the ad
        ad_res = requests.post(
            f"{base_url}/{META_AD_ACCOUNT_ID}/ads",
            params={"access_token": META_ACCESS_TOKEN},
            json={
                "name":       f"Ad — {variation.get('headline','')}",
                "adset_id":   adset_id,
                "creative":   {"creative_id": creative_id},
                "status":     "ACTIVE"
            }, timeout=15
        )

        if ad_res.status_code in [200, 201]:
            return {
                "success":     True,
                "ad_id":       ad_res.json().get("id"),
                "campaign_id": campaign_id,
                "platform":    placement
            }

        return {"success": False, "error": f"Ad create failed: {ad_res.text}"}

    except Exception as e:
        return {"success": False, "error": str(e)}


def get_meta_ad_performance(ad_id: str) -> dict:
    """Fetches performance from Meta Ads API."""
    if not META_ACCESS_TOKEN or META_ACCESS_TOKEN == "your-meta-access-token":
        import random
        return {
            "impressions": random.randint(1000, 10000),
            "clicks":      random.randint(20, 300),
            "spend":       round(random.uniform(5, 80), 2),
            "leads":       random.randint(0, 10),
            "simulated":   True
        }
    try:
        res = requests.get(
            f"https://graph.facebook.com/v18.0/{ad_id}/insights",
            params={
                "access_token": META_ACCESS_TOKEN,
                "fields": "impressions,clicks,spend,actions",
                "date_preset": "last_7d"
            }, timeout=10
        )
        if res.status_code == 200:
            data = res.json().get("data", [{}])
            if data:
                d = data[0]
                leads = next((a["value"] for a in d.get("actions",[]) if a["action_type"]=="lead"), 0)
                return {
                    "impressions": int(d.get("impressions", 0)),
                    "clicks":      int(d.get("clicks", 0)),
                    "spend":       float(d.get("spend", 0)),
                    "leads":       int(leads)
                }
    except: pass
    return {"impressions": 0, "clicks": 0, "spend": 0, "leads": 0}


# ============================================================
# AUTO-OPTIMISATION ENGINE
# ============================================================

def optimise_ads():
    """
    Runs every 6 hours:
    - Fetches real performance data for all active ads
    - Pauses ads with low CTR or high cost per lead
    - Flags high-performing ads for scaling
    - Logs all decisions
    """
    safe_print(f"[Optimiser] Running at {datetime.now()}")
    ads = load_json(ADS_FILE, [])
    updated = False

    for ad in ads:
        if ad.get("status") not in ["active", "published"]:
            continue

        platform = ad.get("platform", "")
        ad_id    = ad.get("platform_ad_id", "")

        # Fetch latest performance
        if platform == "LinkedIn" and ad_id:
            perf = get_linkedin_ad_performance(ad_id)
        elif platform in ["Facebook", "Instagram"] and ad_id:
            perf = get_meta_ad_performance(ad_id)
        else:
            continue

        # Calculate metrics
        impressions = perf.get("impressions", 0)
        clicks      = perf.get("clicks", 0)
        spend       = perf.get("spend", 0)
        leads       = perf.get("leads", 0)

        ctr           = (clicks / impressions * 100) if impressions > 0 else 0
        cost_per_lead = (spend / leads) if leads > 0 else 999

        # Update performance record
        ad["performance"] = {
            "impressions":   impressions,
            "clicks":        clicks,
            "ctr":           round(ctr, 2),
            "spend":         spend,
            "leads":         leads,
            "cost_per_lead": round(cost_per_lead, 2),
            "last_updated":  datetime.now().isoformat()
        }

        # Auto-optimise decisions
        if impressions > 500:
            if ctr < MIN_CTR_THRESHOLD:
                ad["status"]           = "paused_low_ctr"
                ad["optimisation_note"] = f"Paused: CTR {ctr:.2f}% below minimum {MIN_CTR_THRESHOLD}%"
                safe_print(f"[Optimiser] Paused low CTR ad: {ad['id']}")
            elif cost_per_lead > MAX_COST_PER_LEAD and leads > 0:
                ad["status"]           = "paused_high_cpl"
                ad["optimisation_note"] = f"Paused: Cost per lead €{cost_per_lead:.2f} exceeds max €{MAX_COST_PER_LEAD}"
            elif ctr >= GOOD_CTR_THRESHOLD:
                ad["status"]           = "scale"
                ad["optimisation_note"] = f"SCALE THIS: CTR {ctr:.2f}% — high performer!"
                safe_print(f"[Optimiser] Scale flag: {ad['id']}")

        updated = True

    if updated:
        save_json(ADS_FILE, ads)

    safe_print("[Optimiser] Done")


# ============================================================
# WEEKLY PERFORMANCE REPORT
# ============================================================

def send_performance_report():
    """Sends weekly performance report via email."""
    safe_print("[Report] Generating weekly report")
    ads       = load_json(ADS_FILE, [])
    campaigns = load_json(CAMPAIGNS_FILE, [])

    active_ads = [a for a in ads if a.get("status") in ["active","published","scale"]]
    total_spend    = sum(a.get("performance",{}).get("spend",0) for a in active_ads)
    total_leads    = sum(a.get("performance",{}).get("leads",0) for a in active_ads)
    total_clicks   = sum(a.get("performance",{}).get("clicks",0) for a in active_ads)
    total_impressions = sum(a.get("performance",{}).get("impressions",0) for a in active_ads)
    avg_ctr        = (total_clicks/total_impressions*100) if total_impressions>0 else 0
    avg_cpl        = (total_spend/total_leads) if total_leads>0 else 0

    top_ads    = sorted(active_ads, key=lambda x: x.get("performance",{}).get("ctr",0), reverse=True)[:3]
    scale_ads  = [a for a in ads if a.get("status")=="scale"]
    paused_ads = [a for a in ads if "paused" in a.get("status","")]

    top_html = "".join([f"""
        <tr>
          <td style="padding:8px;border-bottom:1px solid #f3f4f6;">{a.get('platform','')}</td>
          <td style="padding:8px;border-bottom:1px solid #f3f4f6;">{a.get('framework','')}</td>
          <td style="padding:8px;border-bottom:1px solid #f3f4f6;font-weight:600;color:#16a34a;">{a.get('performance',{}).get('ctr',0):.2f}%</td>
          <td style="padding:8px;border-bottom:1px solid #f3f4f6;">{a.get('performance',{}).get('leads',0)}</td>
          <td style="padding:8px;border-bottom:1px solid #f3f4f6;">€{a.get('performance',{}).get('spend',0):.2f}</td>
        </tr>""" for a in top_ads])

    html = f"""
<!DOCTYPE html><html><body style="margin:0;background:#f3f4f6;font-family:'Segoe UI',sans-serif;">
<div style="max-width:620px;margin:0 auto;padding:24px 16px;">
  <div style="background:linear-gradient(135deg,#0f172a,#1e3a5f);border-radius:12px;padding:28px;text-align:center;margin-bottom:20px;">
    <div style="font-size:28px;margin-bottom:8px;">📊</div>
    <div style="color:#fff;font-size:20px;font-weight:700;">Weekly Ads Performance Report</div>
    <div style="color:#7091b8;font-size:13px;margin-top:4px;">{YOUR_COMPANY} · {datetime.now().strftime('%d %B %Y')}</div>
  </div>

  <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:16px;">
    {"".join([f'<div style="background:#fff;border-radius:10px;padding:14px;text-align:center;border:1px solid #e5e7eb;"><div style="font-size:22px;font-weight:800;color:#0f172a;">{v}</div><div style="font-size:10px;color:#9ca3af;text-transform:uppercase;letter-spacing:1px;margin-top:3px;">{l}</div></div>' for v,l in [(f'{total_impressions:,}','Impressions'),(f'{total_clicks:,}','Clicks'),(f'{total_leads}','Leads'),(f'€{total_spend:.0f}','Spend')]])}
  </div>

  <div style="background:#fff;border-radius:10px;padding:18px;margin-bottom:16px;border:1px solid #e5e7eb;">
    <div style="font-weight:700;margin-bottom:4px;">Avg CTR: {avg_ctr:.2f}% | Avg Cost/Lead: €{avg_cpl:.2f}</div>
    <div style="font-size:13px;color:#6b7280;">Campaigns running: {len(campaigns)} | Active ads: {len(active_ads)}</div>
  </div>

  {f'<div style="background:#fef2f2;border:1px solid #fecaca;border-radius:10px;padding:16px;margin-bottom:16px;"><div style="font-weight:700;color:#991b1b;margin-bottom:8px;">⚡ {len(scale_ads)} ads ready to SCALE</div>{"".join([f"<div style=font-size:13px;color:#7f1d1d;padding:4px 0;>{a.get(platform,)} · {a.get(framework,)} · CTR {a.get(performance,{}).get(ctr,0):.2f}%</div>" for a in scale_ads])}</div>' if scale_ads else ''}

  <div style="background:#fff;border-radius:10px;padding:18px;margin-bottom:16px;border:1px solid #e5e7eb;">
    <div style="font-weight:700;margin-bottom:12px;">Top performing ads</div>
    <table style="width:100%;border-collapse:collapse;">
      <thead><tr style="background:#f9fafb;">
        <th style="padding:8px;text-align:left;font-size:11px;color:#6b7280;">Platform</th>
        <th style="padding:8px;text-align:left;font-size:11px;color:#6b7280;">Framework</th>
        <th style="padding:8px;text-align:left;font-size:11px;color:#6b7280;">CTR</th>
        <th style="padding:8px;text-align:left;font-size:11px;color:#6b7280;">Leads</th>
        <th style="padding:8px;text-align:left;font-size:11px;color:#6b7280;">Spend</th>
      </tr></thead>
      <tbody>{top_html}</tbody>
    </table>
  </div>

  <div style="text-align:center;color:#9ca3af;font-size:11px;">
    AI Ads Agent · {YOUR_COMPANY} · Powered by Claude
  </div>
</div></body></html>"""

    try:
        msg = MIMEMultipart("alternative")
        msg["From"]    = f"Ads Agent <{GMAIL_ADDRESS}>"
        msg["To"]      = REPORT_EMAIL
        msg["Subject"] = f"Weekly Ads Report — {total_leads} leads, €{total_spend:.0f} spent — {datetime.now().strftime('%d %b')}"
        msg.attach(MIMEText(html, "html", "utf-8"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(GMAIL_ADDRESS, GMAIL_PASSWORD)
            server.send_message(msg)

        safe_print("[Report] Sent successfully")
    except Exception as e:
        safe_print(f"[Report] Error: {e}")


# ============================================================
# SCHEDULER
# ============================================================

scheduler = BackgroundScheduler()
scheduler.add_job(optimise_ads,            "interval", hours=6)
scheduler.add_job(send_performance_report, "cron", day_of_week="monday", hour=8)
scheduler.start()


# ============================================================
# API ROUTES
# ============================================================

@app.route("/")
def index():
    return send_from_directory(".", "index.html")


@app.route("/api/generate-ideas", methods=["POST"])
def api_generate_ideas():
    data     = request.get_json()
    goal     = data.get("goal", "Get leads for AI automation services")
    audience = data.get("audience", "Small business owners in Poland")
    num      = data.get("num", 5)

    try:
        ideas = generate_ad_ideas(goal, audience, num)
        existing = load_json(IDEAS_FILE, [])
        for idea in ideas:
            idea["created_at"] = datetime.now().isoformat()
            existing.append(idea)
        save_json(IDEAS_FILE, existing)
        return jsonify({"success": True, "ideas": ideas})
    except anthropic.AuthenticationError:
        return jsonify({"error": "Invalid Claude API key"}), 401
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/generate-campaign", methods=["POST"])
def api_generate_campaign():
    data = request.get_json()
    try:
        campaign = generate_full_campaign(
            campaign_name = data.get("name", f"Campaign {datetime.now().strftime('%d %b')}"),
            goal          = data.get("goal", "Get leads for AI automation services"),
            audience      = data.get("audience", "Small business owners in Poland"),
            budget        = data.get("budget", 30),
            platforms     = data.get("platforms", ["LinkedIn", "Facebook", "Instagram"])
        )
        return jsonify({"success": True, "campaign": campaign})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/generate-copy", methods=["POST"])
def api_generate_copy():
    data = request.get_json()
    idea = data.get("idea", {})
    platform = data.get("platform", "LinkedIn")
    audience = data.get("audience", "Small business owners in Poland")

    try:
        copy = generate_ad_copy(idea, platform, audience)
        return jsonify({"success": True, "copy": copy})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/publish/<ad_id>", methods=["POST"])
def api_publish_ad(ad_id):
    ads = load_json(ADS_FILE, [])
    ad  = next((a for a in ads if a["id"] == ad_id), None)
    if not ad:
        return jsonify({"error": "Ad not found"}), 404

    platform = ad["platform"]
    if platform == "LinkedIn":
        result = publish_linkedin_ad(ad)
    elif platform in ["Facebook", "Instagram"]:
        result = publish_meta_ad(ad, platform.lower())
    else:
        return jsonify({"error": "Unknown platform"}), 400

    if result.get("success") or result.get("simulated"):
        for a in ads:
            if a["id"] == ad_id:
                a["status"]          = "active" if result.get("success") else "simulated"
                a["platform_ad_id"]  = result.get("ad_id", result.get("post_id", ""))
                a["published_at"]    = datetime.now().isoformat()
                break
        save_json(ADS_FILE, ads)
        return jsonify({"success": True, "result": result})

    return jsonify({"error": result.get("error","Failed")}), 500


@app.route("/api/campaigns", methods=["GET"])
def api_campaigns():
    return jsonify({"campaigns": list(reversed(load_json(CAMPAIGNS_FILE, [])))})


@app.route("/api/ads", methods=["GET"])
def api_ads():
    ads    = load_json(ADS_FILE, [])
    status = request.args.get("status","")
    if status:
        ads = [a for a in ads if a.get("status")==status]
    return jsonify({"ads": list(reversed(ads))})


@app.route("/api/ideas", methods=["GET"])
def api_ideas():
    return jsonify({"ideas": list(reversed(load_json(IDEAS_FILE, [])))})


@app.route("/api/optimise", methods=["POST"])
def api_trigger_optimise():
    import threading
    threading.Thread(target=optimise_ads).start()
    return jsonify({"success": True, "message": "Optimisation running..."})


@app.route("/api/report/send", methods=["POST"])
def api_send_report():
    import threading
    threading.Thread(target=send_performance_report).start()
    return jsonify({"success": True, "message": "Report sending..."})


@app.route("/api/stats", methods=["GET"])
def api_stats():
    ads       = load_json(ADS_FILE, [])
    campaigns = load_json(CAMPAIGNS_FILE, [])
    active    = [a for a in ads if a.get("status") in ["active","published","simulated","scale"]]
    return jsonify({
        "total_campaigns": len(campaigns),
        "total_ads":       len(ads),
        "active_ads":      len(active),
        "scale_ads":       len([a for a in ads if a.get("status")=="scale"]),
        "paused_ads":      len([a for a in ads if "paused" in a.get("status","")]),
        "total_spend":     round(sum(a.get("performance",{}).get("spend",0) for a in active),2),
        "total_leads":     sum(a.get("performance",{}).get("leads",0) for a in active),
        "total_impressions": sum(a.get("performance",{}).get("impressions",0) for a in active)
    })


# ============================================================
# START
# ============================================================

if __name__ == "__main__":
    print("\n" + "="*55)
    print("  HORMOZI-STYLE ADS AUTOMATION AGENT")
    print("  Powered by Claude AI · UMC-Tech.AI")
    print("="*55)
    print(f"\n  Dashboard:   http://localhost:5000")
    print(f"  Platforms:   LinkedIn + Facebook + Instagram")
    print(f"  Optimiser:   Runs every 6 hours")
    print(f"  Report:      Every Monday 08:00")
    print("\n  Press CTRL+C to stop\n")
    app.run(debug=True, port=5000, use_reloader=False)
