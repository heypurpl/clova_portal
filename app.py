import os
import time
import requests
from flask import Flask, render_template_string, request, redirect, url_for

app = Flask(__name__)

AIRTABLE_API_KEY = os.environ.get("AIRTABLE_API_KEY")
AIRTABLE_BASE_ID = os.environ.get("AIRTABLE_BASE_ID")
AIRTABLE_TABLE_NAME = os.environ.get("AIRTABLE_TABLE_NAME")

AIRTABLE_BASE_URL = f"https://api.airtable.com/v0/{AIRTABLE_BASE_ID}/{AIRTABLE_TABLE_NAME}"

HEADERS = {
    "Authorization": f"Bearer {AIRTABLE_API_KEY}",
    "Content-Type": "application/json"
}

# ─────────────────────────────────────────────
# HTML TEMPLATES
# ─────────────────────────────────────────────

BASE_STYLE = """
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<script src="https://cdn.tailwindcss.com"></script>
<link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Outfit:wght@300;400;500;600&display=swap" rel="stylesheet">
<style>
  :root {
    --gold: #C9A84C;
    --gold-light: #E8C96A;
    --silver: #A8B2C0;
    --night: #04070F;
    --deep: #080D1A;
    --panel: rgba(255,255,255,0.03);
    --border: rgba(201,168,76,0.18);
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: var(--night);
    background-image:
      radial-gradient(ellipse 80% 60% at 50% -10%, rgba(12,28,72,0.9) 0%, transparent 70%),
      radial-gradient(ellipse 40% 30% at 90% 80%, rgba(9,20,55,0.5) 0%, transparent 60%);
    font-family: 'Outfit', sans-serif;
    color: #E2E8F0;
    min-height: 100vh;
  }
  .brand {
    font-family: 'Bebas Neue', sans-serif;
    letter-spacing: 0.18em;
    background: linear-gradient(135deg, #E8C96A 0%, #C9A84C 40%, #A8B2C0 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
  }
  .tagline {
    letter-spacing: 0.35em;
    font-size: 0.65rem;
    color: var(--silver);
    text-transform: uppercase;
  }
  .card {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 2px;
    backdrop-filter: blur(12px);
  }
  .rule {
    height: 1px;
    background: linear-gradient(to right, transparent, var(--gold), transparent);
    opacity: 0.4;
  }
  .field-label {
    font-size: 0.65rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: var(--silver);
    margin-bottom: 6px;
    display: block;
  }
  input, select {
    width: 100%;
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(201,168,76,0.15);
    color: #E2E8F0;
    padding: 11px 14px;
    font-family: 'Outfit', sans-serif;
    font-size: 0.9rem;
    outline: none;
    transition: border-color 0.2s, background 0.2s;
    border-radius: 1px;
  }
  input:focus, select:focus {
    border-color: rgba(201,168,76,0.55);
    background: rgba(255,255,255,0.07);
  }
  select option { background: #0D1629; color: #E2E8F0; }
  .btn-primary {
    background: linear-gradient(135deg, #C9A84C, #9A7A2E);
    color: #04070F;
    font-family: 'Bebas Neue', sans-serif;
    letter-spacing: 0.2em;
    font-size: 1.05rem;
    padding: 14px 40px;
    border: none;
    cursor: pointer;
    width: 100%;
    transition: opacity 0.2s, transform 0.15s;
  }
  .btn-primary:hover { opacity: 0.88; transform: translateY(-1px); }
  .btn-primary:active { transform: translateY(0); }
  .corner-mark {
    position: absolute;
    width: 18px; height: 18px;
    border-color: var(--gold);
    border-style: solid;
    opacity: 0.5;
  }
  .corner-tl { top: -1px; left: -1px; border-width: 1px 0 0 1px; }
  .corner-tr { top: -1px; right: -1px; border-width: 1px 1px 0 0; }
  .corner-bl { bottom: -1px; left: -1px; border-width: 0 0 1px 1px; }
  .corner-br { bottom: -1px; right: -1px; border-width: 0 1px 1px 0; }
  .quote-value {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 3.5rem;
    letter-spacing: 0.05em;
    background: linear-gradient(135deg, #E8C96A, #C9A84C);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
  }
  .detail-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px 0;
    border-bottom: 1px solid rgba(201,168,76,0.08);
  }
  .detail-row:last-child { border-bottom: none; }
  .detail-key { font-size: 0.65rem; letter-spacing: 0.2em; text-transform: uppercase; color: var(--silver); }
  .detail-val { font-size: 0.9rem; color: #E2E8F0; font-weight: 500; }
  .badge-express {
    display: inline-block;
    padding: 2px 10px;
    font-size: 0.6rem;
    letter-spacing: 0.25em;
    text-transform: uppercase;
    background: rgba(201,168,76,0.12);
    border: 1px solid rgba(201,168,76,0.3);
    color: var(--gold-light);
  }
  .error-box {
    background: rgba(220,38,38,0.08);
    border: 1px solid rgba(220,38,38,0.25);
    color: #FCA5A5;
    padding: 12px 16px;
    font-size: 0.85rem;
    border-radius: 1px;
  }
  .checkbox-wrap { display: flex; align-items: center; gap: 10px; cursor: pointer; }
  .checkbox-wrap input[type=checkbox] {
    width: 18px; height: 18px; padding: 0;
    accent-color: var(--gold);
    cursor: pointer;
  }
  .checkbox-wrap span { font-size: 0.85rem; color: var(--silver); }
</style>
"""

FORM_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <title>Clova Logistics — Shipping Quote</title>
  """ + BASE_STYLE + """
</head>
<body>
  <div style="max-width:480px; margin:0 auto; padding:40px 20px 60px;">

    <!-- Header -->
    <div style="text-align:center; margin-bottom:40px;">
      <div style="display:flex; align-items:center; justify-content:center; gap:14px; margin-bottom:12px;">
        <div class="rule" style="flex:1;"></div>
        <svg width="28" height="28" viewBox="0 0 28 28" fill="none">
          <polygon points="14,2 26,8 26,20 14,26 2,20 2,8" stroke="#C9A84C" stroke-width="1" fill="none" opacity="0.6"/>
          <polygon points="14,6 22,10 22,18 14,22 6,18 6,10" stroke="#C9A84C" stroke-width="0.5" fill="none" opacity="0.35"/>
          <circle cx="14" cy="14" r="3" fill="#C9A84C" opacity="0.7"/>
        </svg>
        <div class="rule" style="flex:1;"></div>
      </div>
      <h1 class="brand" style="font-size:2.4rem;">Clova Logistics</h1>
      <p class="tagline">Precision Shipping · UAE</p>
    </div>

    <!-- Form Card -->
    <div class="card" style="padding:32px; position:relative;">
      <span class="corner-mark corner-tl"></span>
      <span class="corner-mark corner-tr"></span>
      <span class="corner-mark corner-bl"></span>
      <span class="corner-mark corner-br"></span>

      <p style="font-size:0.7rem; letter-spacing:0.2em; text-transform:uppercase; color:var(--gold); margin-bottom:24px; opacity:0.8;">
        — Instant Rate Calculator
      </p>

      {% if error %}
      <div class="error-box" style="margin-bottom:20px;">{{ error }}</div>
      {% endif %}

      <form method="POST" action="/submit">
        <div style="display:flex; flex-direction:column; gap:20px;">

          <div>
            <label class="field-label" for="full_name">Full Name</label>
            <input type="text" id="full_name" name="full_name" placeholder="Enter your full name" required value="{{ form.full_name or '' }}">
          </div>

          <div>
            <label class="field-label" for="whatsapp">WhatsApp Number</label>
            <input type="tel" id="whatsapp" name="whatsapp" placeholder="+971 50 000 0000" required value="{{ form.whatsapp or '' }}">
          </div>

          <div>
            <label class="field-label" for="destination">Destination</label>
            <select id="destination" name="destination" required>
              <option value="" disabled {% if not form.destination %}selected{% endif %}>Select city</option>
              <option value="Dubai" {% if form.destination == 'Dubai' %}selected{% endif %}>Dubai</option>
              <option value="Abu Dhabi" {% if form.destination == 'Abu Dhabi' %}selected{% endif %}>Abu Dhabi</option>
              <option value="Sharjah" {% if form.destination == 'Sharjah' %}selected{% endif %}>Sharjah</option>
            </select>
          </div>

          <div>
            <label class="field-label" for="weight">Weight (kg)</label>
            <input type="number" id="weight" name="weight" placeholder="0.0" min="0.1" step="0.1" required value="{{ form.weight or '' }}">
          </div>

          <div>
            <label class="checkbox-wrap">
              <input type="checkbox" name="express" value="yes" {% if form.express %}checked{% endif %}>
              <span>Express Shipping &nbsp;<span style="color:var(--gold); font-size:0.75em;">+Priority Handling</span></span>
            </label>
          </div>

          <div class="rule" style="margin-top:4px;"></div>

          <button type="submit" class="btn-primary">Calculate My Quote</button>

        </div>
      </form>
    </div>

    <!-- Footer -->
    <p style="text-align:center; margin-top:28px; font-size:0.6rem; letter-spacing:0.2em; color:rgba(168,178,192,0.4); text-transform:uppercase;">
      Rates displayed in UAE Dirham · All rights reserved
    </p>

  </div>
</body>
</html>
"""

QUOTE_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <title>Clova Logistics — Your Quote</title>
  """ + BASE_STYLE + """
  <style>
    @keyframes fadeUp {
      from { opacity:0; transform:translateY(20px); }
      to   { opacity:1; transform:translateY(0); }
    }
    .animate-in { animation: fadeUp 0.6s ease forwards; }
    .delay-1 { animation-delay: 0.1s; opacity:0; }
    .delay-2 { animation-delay: 0.25s; opacity:0; }
    .delay-3 { animation-delay: 0.4s; opacity:0; }
  </style>
</head>
<body>
  <div style="max-width:480px; margin:0 auto; padding:40px 20px 60px;">

    <!-- Header -->
    <div style="text-align:center; margin-bottom:40px;" class="animate-in">
      <div style="display:flex; align-items:center; justify-content:center; gap:14px; margin-bottom:12px;">
        <div class="rule" style="flex:1;"></div>
        <svg width="28" height="28" viewBox="0 0 28 28" fill="none">
          <polygon points="14,2 26,8 26,20 14,26 2,20 2,8" stroke="#C9A84C" stroke-width="1" fill="none" opacity="0.6"/>
          <polygon points="14,6 22,10 22,18 14,22 6,18 6,10" stroke="#C9A84C" stroke-width="0.5" fill="none" opacity="0.35"/>
          <circle cx="14" cy="14" r="3" fill="#C9A84C" opacity="0.7"/>
        </svg>
        <div class="rule" style="flex:1;"></div>
      </div>
      <h1 class="brand" style="font-size:2.4rem;">Clova Logistics</h1>
      <p class="tagline">Precision Shipping · UAE</p>
    </div>

    <!-- Quote Price Card -->
    <div class="card animate-in delay-1" style="padding:32px; text-align:center; position:relative; margin-bottom:16px;">
      <span class="corner-mark corner-tl"></span>
      <span class="corner-mark corner-tr"></span>
      <span class="corner-mark corner-bl"></span>
      <span class="corner-mark corner-br"></span>

      <p style="font-size:0.62rem; letter-spacing:0.25em; text-transform:uppercase; color:var(--silver); margin-bottom:6px;">
        Your Estimated Quote
      </p>
      <div class="quote-value">AED {{ total_quote }}</div>
      <p style="font-size:0.7rem; letter-spacing:0.15em; color:rgba(168,178,192,0.5); margin-top:4px;">
        UAE Dirham · Inc. all handling fees
      </p>

      {% if express %}
      <div style="margin-top:14px;">
        <span class="badge-express">⚡ Express Priority Active</span>
      </div>
      {% endif %}
    </div>

    <!-- Details Card -->
    <div class="card animate-in delay-2" style="padding:28px; position:relative; margin-bottom:16px;">
      <span class="corner-mark corner-tl"></span>
      <span class="corner-mark corner-tr"></span>
      <span class="corner-mark corner-bl"></span>
      <span class="corner-mark corner-br"></span>

      <p style="font-size:0.65rem; letter-spacing:0.2em; text-transform:uppercase; color:var(--gold); margin-bottom:18px; opacity:0.8;">
        — Shipment Summary
      </p>

      <div class="detail-row">
        <span class="detail-key">Customer</span>
        <span class="detail-val">{{ full_name }}</span>
      </div>
      <div class="detail-row">
        <span class="detail-key">WhatsApp</span>
        <span class="detail-val">{{ whatsapp }}</span>
      </div>
      <div class="detail-row">
        <span class="detail-key">Destination</span>
        <span class="detail-val">{{ destination }}</span>
      </div>
      <div class="detail-row">
        <span class="detail-key">Weight</span>
        <span class="detail-val">{{ weight }} kg</span>
      </div>
      <div class="detail-row">
        <span class="detail-key">Express</span>
        <span class="detail-val">{% if express %}Yes{% else %}No{% endif %}</span>
      </div>
      <div class="detail-row">
        <span class="detail-key">Reference ID</span>
        <span class="detail-val" style="font-size:0.75rem; color:var(--silver); letter-spacing:0.05em;">{{ record_id }}</span>
      </div>
    </div>

    <!-- CTA -->
    <div class="animate-in delay-3" style="text-align:center;">
      <a href="/" style="display:inline-block; margin-top:8px;">
        <button class="btn-primary" style="width:auto; padding:12px 36px; font-size:0.9rem;">
          New Quote
        </button>
      </a>
    </div>

    <p style="text-align:center; margin-top:28px; font-size:0.6rem; letter-spacing:0.2em; color:rgba(168,178,192,0.35); text-transform:uppercase;">
      Our team will contact you via WhatsApp to confirm
    </p>

  </div>
</body>
</html>
"""

ERROR_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <title>Clova Logistics — Error</title>
  """ + BASE_STYLE + """
</head>
<body>
  <div style="max-width:480px; margin:0 auto; padding:80px 20px; text-align:center;">
    <h1 class="brand" style="font-size:2.4rem; margin-bottom:8px;">Clova Logistics</h1>
    <p class="tagline" style="margin-bottom:40px;">Precision Shipping · UAE</p>
    <div class="card" style="padding:32px;">
      <p style="color:#FCA5A5; font-size:0.8rem; letter-spacing:0.1em; margin-bottom:12px;">SUBMISSION ERROR</p>
      <p style="color:var(--silver); font-size:0.9rem; margin-bottom:24px;">{{ message }}</p>
      <a href="/"><button class="btn-primary">Try Again</button></a>
    </div>
  </div>
</body>
</html>
"""

# ─────────────────────────────────────────────
# ROUTES
# ─────────────────────────────────────────────

@app.route("/", methods=["GET"])
def index():
    return render_template_string(FORM_TEMPLATE, error=None, form={})


@app.route("/submit", methods=["POST"])
def submit():
    full_name   = request.form.get("full_name", "").strip()
    whatsapp    = request.form.get("whatsapp", "").strip()
    destination = request.form.get("destination", "").strip()
    weight      = request.form.get("weight", "").strip()
    express_raw = request.form.get("express", "")
    express     = express_raw == "yes"

    # Basic validation
    if not all([full_name, whatsapp, destination, weight]):
        return render_template_string(FORM_TEMPLATE, error="All fields are required.", form=request.form)

    try:
        weight_float = float(weight)
    except ValueError:
        return render_template_string(FORM_TEMPLATE, error="Please enter a valid weight.", form=request.form)

    # Build Airtable payload
    # Adjust field names here to match your Airtable column names exactly
    record_data = {
        "fields": {
            "Full Name": full_name,
            "WhatsApp Number": whatsapp,
            "Destination": destination,
            "Weight (kg)": weight_float,
            "Express Shipping": express,
        }
    }

    # Step 1: Create record
    try:
        create_resp = requests.post(AIRTABLE_BASE_URL, json=record_data, headers=HEADERS, timeout=10)
        create_resp.raise_for_status()
    except requests.exceptions.RequestException as e:
        return render_template_string(ERROR_TEMPLATE, message=f"Could not reach Airtable: {str(e)}")

    created = create_resp.json()
    record_id = created.get("id")

    if not record_id:
        return render_template_string(ERROR_TEMPLATE, message="Airtable did not return a record ID.")

    # Step 2: Wait for formula to calculate
    time.sleep(2)

    # Step 3: Re-fetch the record to get the computed Total Quote
    try:
        fetch_resp = requests.get(f"{AIRTABLE_BASE_URL}/{record_id}", headers=HEADERS, timeout=10)
        fetch_resp.raise_for_status()
    except requests.exceptions.RequestException as e:
        return render_template_string(ERROR_TEMPLATE, message=f"Could not retrieve quote: {str(e)}")

    fetched = fetch_resp.json()
    fields  = fetched.get("fields", {})

    # The formula field in Airtable should be named exactly "Total Quote"
    total_quote = fields.get("Total Quote", "—")

    # Format nicely if it's a number
    try:
        total_quote = f"{float(total_quote):,.2f}"
    except (ValueError, TypeError):
        pass

    return render_template_string(
        QUOTE_TEMPLATE,
        full_name   = full_name,
        whatsapp    = whatsapp,
        destination = destination,
        weight      = weight_float,
        express     = express,
        total_quote = total_quote,
        record_id   = record_id,
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
