
import os, random, csv
from datetime import date, timedelta
from faker import Faker

fake = Faker()
random.seed(42)

os.makedirs("data/csv", exist_ok=True)
os.makedirs("data/pdfs", exist_ok=True)

MOVIES = [
    ("Stellar Run","Sci-Fi"),("Dark Orbit","Sci-Fi"),("Last Kingdom","Drama"),
    ("Echo Chamber","Thriller"),("Neon Nights","Action"),("The Lost Signal","Mystery"),
    ("Crimson Tide Rising","Drama"),("Wild Frontier","Western"),("Comedy Chaos","Comedy"),
    ("Laugh Track","Comedy"),("Beneath the Surface","Horror"),("Rising Storm","Action"),
    ("Silent Protocol","Thriller"),("Galaxy's End","Sci-Fi"),("The Long Road","Drama"),
    ("Street Level","Comedy"),("Phantom Circuit","Mystery"),("Iron Veil","Action"),
    ("Blue Horizon","Drama"),("Night Shift","Horror"),
]
CITIES = ["Mumbai","Delhi","Bangalore","Chennai","Hyderabad","Pune","Kolkata",
          "New York","London","Tokyo","Sydney","Toronto","Dubai","Singapore"]
REGIONS = {"Mumbai":"West","Delhi":"North","Bangalore":"South","Chennai":"South",
           "Hyderabad":"South","Pune":"West","Kolkata":"East","New York":"Americas",
           "London":"Europe","Tokyo":"APAC","Sydney":"APAC","Toronto":"Americas",
           "Dubai":"MEA","Singapore":"APAC"}
start = date(2024,1,1)

# movies.csv
with open("data/csv/movies.csv","w",newline="",encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id","title","genre","release_year","director","budget_usd","language","rating"])
    for i,(title,genre) in enumerate(MOVIES,1):
        w.writerow([i,title,genre,random.randint(2022,2025),fake.name(),
                    random.randint(500000,50000000),
                    random.choice(["English","Hindi","Japanese","Spanish"]),
                    round(random.uniform(5.5,9.5),1)])

# viewers.csv
with open("data/csv/viewers.csv","w",newline="",encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id","age_group","region","city","subscription_type","device"])
    for i in range(1,1001):
        city = random.choice(CITIES)
        w.writerow([i,random.choice(["18-24","25-34","35-44","45-54","55+"]),
                    REGIONS[city],city,random.choice(["Free","Basic","Premium"]),
                    random.choice(["Mobile","TV","Desktop","Tablet"])])

# watch_activity.csv
with open("data/csv/watch_activity.csv","w",newline="",encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id","movie_id","viewer_id","watch_date","watch_duration_mins","completion_rate","platform"])
    for i in range(1,8001):
        w.writerow([i,random.randint(1,20),random.randint(1,1000),
                    start+timedelta(days=random.randint(0,545)),
                    round(random.uniform(10,130),1),round(random.uniform(0.1,1.0),2),
                    random.choice(["Web","iOS","Android","SmartTV"])])

# reviews.csv
with open("data/csv/reviews.csv","w",newline="",encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id","movie_id","viewer_id","rating","sentiment","review_date","review_text"])
    for i in range(1,3001):
        sentiment = random.choices(["positive","neutral","negative"],weights=[60,25,15])[0]
        w.writerow([i,random.randint(1,20),random.randint(1,1000),
                    round(random.uniform(1,10),1),sentiment,
                    start+timedelta(days=random.randint(0,545)),fake.sentence(nb_words=12)])

# marketing_spend.csv
with open("data/csv/marketing_spend.csv","w",newline="",encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id","movie_id","channel","spend_usd","campaign_date","impressions","clicks"])
    CHANNELS=["Social Media","Email","TV","OOH","Search","Influencer","Podcast"]
    for i in range(1,501):
        w.writerow([i,random.randint(1,20),random.choice(CHANNELS),
                    round(random.uniform(1000,200000),2),
                    start+timedelta(days=random.randint(0,545)),
                    random.randint(5000,2000000),random.randint(100,50000)])

# regional_performance.csv
MONTHS=[f"2025-{str(m).zfill(2)}" for m in range(1,13)]+[f"2024-{str(m).zfill(2)}" for m in range(1,13)]
with open("data/csv/regional_performance.csv","w",newline="",encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id","movie_id","city","region","month","views","engagement_score","revenue_usd"])
    idx=1
    for movie_id in range(1,21):
        for city in CITIES:
            for month in random.sample(MONTHS,6):
                w.writerow([idx,movie_id,city,REGIONS[city],month,
                            random.randint(100,50000),round(random.uniform(1.0,10.0),2),
                            round(random.uniform(500,100000),2)])
                idx+=1

print("✅ CSV files generated in data/csv/")

# Generate PDFs
PDF_CONTENTS = {
    "quarterly_executive_report.pdf": """Q1 2025 Executive Report

EXECUTIVE SUMMARY
Q1 2025 showed strong growth in Sci-Fi and Drama genres.
Stellar Run exceeded all projections with 2.4M views in its first month.
Comedy segment underperformed expectations by 18% due to market saturation.

KEY HIGHLIGHTS
Total platform views: 42.3M (+12% YoY)
Premium subscriptions grew 23% QoQ
Mobile viewing accounts for 54% of all engagement
Top market: Mumbai with highest engagement score 8.7/10

GENRE PERFORMANCE
Sci-Fi: +34% growth driven by Stellar Run and Galaxy End
Drama: +21% growth, Last Kingdom and Blue Horizon performing well
Comedy: -18% vs target, needs content refresh and new talent
Action: Stable at +5%

RECOMMENDATIONS FOR Q2 2025
1. Invest in Sci-Fi original content as highest ROI genre
2. Commission audience research for Comedy segment
3. Expand regional marketing in South Indian cities
4. Increase social media spend by 30% for new releases""",

    "campaign_performance_summary.pdf": """Campaign Performance Summary FY 2025

OVERVIEW
Total marketing spend across all channels: $12.4M
Best performing channel: Social Media with 3.2x ROAS
Influencer campaigns drove highest completion rates at 78% average

TOP CAMPAIGNS
1. Stellar Run Launch Social plus Influencer: $2.1M spend, 48M impressions
2. Dark Orbit Awareness TV plus OOH: $1.8M spend, 32M impressions
3. Last Kingdom Finale Email plus Search: $0.9M spend, high intent conversion

STELLAR RUN TRENDING ANALYSIS
Stellar Run is trending because of strong social media word of mouth with viral moments in episodes 3 and 7.
Influencer reviews aligned perfectly with release window.
Search volume spiked 340% in week 2.
Premium subscribers binge-watched faster than any other title in platform history.

CHANNEL EFFECTIVENESS
Social Media: Highest reach, strong for 18 to 34 demographic
Influencer: Best for premium segment acquisition
TV: Broad awareness, effective in Tier 1 cities
Email: Best retention and re-engagement tool""",

    "audience_behavior_report.pdf": """Audience Behavior Report Q1 2025

VIEWING PATTERNS
Peak viewing hours: 8PM to 11PM local time accounting for 65% of all views
Weekend vs Weekday split: 60% to 40%
Average session length: 82 minutes
Binge rate of 3 or more episodes in one day: 34% of premium subscribers

DEMOGRAPHIC INSIGHTS
Age 18 to 24: Prefer Sci-Fi and Action with highest mobile usage at 78%
Age 25 to 34: Most diverse genre preference with highest binge rate
Age 35 to 44: Drama and Thriller preference with SmartTV dominant
Age 45 plus: Linear style viewing, Drama and classic content preferred

ENGAGEMENT BY CITY
Mumbai: 8.7 out of 10 average engagement, top city overall
Bangalore: 8.4 out of 10, fastest growing market
Delhi: 7.9 out of 10, large volume with moderate engagement
Chennai: 8.1 out of 10, strong Drama engagement
Hyderabad: 8.2 out of 10, growing Sci-Fi audience

COMEDY WEAKNESS FACTORS
Audience surveys show comedy writing rated 5.2 out of 10 versus 7.8 industry average.
Completion rates for comedy titles: 51% versus platform average of 71%.
Social sharing rate for comedy: 2.1% versus 8.4% for Sci-Fi.
Comedy skews older at 45 plus while platform growth is in 18 to 34 segment.""",

    "content_roadmap.pdf": """Content Roadmap 2025 to 2026

UPCOMING RELEASES
Q2 2025:
Crimson Dawn Drama: High budget Oscar contender positioning
Robot City Sci-Fi: YA audience target with social first campaign

Q3 2025:
Summer Laughs Comedy: Attempting comedy turnaround strategy
Shadow Protocol Thriller: International co-production

Q4 2025:
Galaxy Return Sci-Fi sequel: Leveraging Stellar Run audience base
Winter Solstice Drama: Awards season push

STRATEGIC PRIORITIES
1. Sci-Fi franchise building with sequels and spin-offs
2. Regional language content expansion in Hindi Tamil Telugu
3. Short form content for mobile first audiences
4. Interactive content experiments with viewer choice narratives

COMEDY TURNAROUND PLAN
Root cause identified as writing quality below audience expectations.
Actions include new writing room, audience testing before production lock,
and partnership with established comedy talent.""",

    "policy_guidelines.pdf": """Data Governance and Content Policy Guidelines

DATA PRIVACY
All viewer data is anonymized before analysis.
PII must never appear in analytical reports or AI responses.
Regional data is aggregated at city level minimum.

ACCESS CONTROLS
Tier 1 Public: Genre trends and aggregate views
Tier 2 Internal: Title level performance and regional breakdown
Tier 3 Leadership: Financial data, marketing ROI, and forecasts

AI ASSISTANT GUIDELINES
The AI assistant may only access pre-approved data queries.
Raw database access is prohibited.
All AI responses must cite data sources.
Sensitive financial projections require human review before external sharing.

CONTENT STANDARDS
All content must comply with regional broadcasting guidelines.
Comedy content must undergo sensitivity review before release."""
}

try:
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import A4
    width, height = A4
    for fname, content in PDF_CONTENTS.items():
        c = canvas.Canvas(f"data/pdfs/{fname}", pagesize=A4)
        c.setFont("Helvetica", 10)
        y = height - 50
        for line in content.split("\n"):
            if y < 60:
                c.showPage()
                c.setFont("Helvetica", 10)
                y = height - 50
            c.drawString(50, y, line[:105])
            y -= 16
        c.save()
    print("✅ PDF files generated in data/pdfs/")
except ImportError:
    print("⚠️  reportlab not found — run: pip install reportlab")
    print("Then re-run this script.")