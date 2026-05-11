import streamlit as st
import requests
from datetime import datetime
from openai import OpenAI
import os
from dotenv import load_dotenv
import time

load_dotenv()

# ====================== CONFIG ======================
st.set_page_config(page_title="Deskflow Competitor Intelligence", layout="wide")
st.title("🕵️ Competitor Mention Tracker & Briefing Generator")
st.markdown("**Internal Tool** — Powered by OpenRouter (Free)")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

# Sidebar
st.sidebar.header("Configuration")
competitors_input = st.sidebar.text_input(
    "Competitors (comma separated)", 
    "Freshservice, Jira Service Management, SysAid"
)
competitors = [c.strip() for c in competitors_input.split(",") if c.strip()]

if st.sidebar.button("🔄 Generate Briefing", type="primary"):
    if not os.getenv("OPENROUTER_API_KEY"):
        st.error("❌ Please add your OPENROUTER_API_KEY in the .env file")
        st.stop()

    with st.spinner("Fetching mentions from Hacker News & Reddit..."):
        mentions = []

        # ================== HACKER NEWS ==================
        for comp in competitors:
            try:
                url = f"https://hn.algolia.com/api/v1/search?query={comp}&tags=comment&hitsPerPage=20"
                resp = requests.get(url, timeout=10)
                if resp.status_code == 200:
                    for hit in resp.json().get("hits", []):
                        created_at = hit.get('created_at_i', 0)
                        # Filter for somewhat recent posts (last ~3 years)
                        if created_at > (time.time() - 94608000):
                            mentions.append({
                                "source": "Hacker News",
                                "title": hit.get("story_title", "Comment"),
                                "text": (hit.get("comment_text") or hit.get("story_text", ""))[:750],
                                "url": f"https://news.ycombinator.com/item?id={hit.get('story_id')}",
                                "date": datetime.fromtimestamp(created_at).strftime("%Y-%m-%d")
                            })
            except:
                continue

        # ================== REDDIT ==================
        for comp in competitors:
            try:
                url = f"https://www.reddit.com/search.json?q={comp}&sort=new&limit=15"
                headers = {'User-agent': 'Deskflow Intelligence Tool 1.0'}
                resp = requests.get(url, headers=headers, timeout=10)
                if resp.status_code == 200:
                    for post in resp.json().get('data', {}).get('children', []):
                        data = post['data']
                        mentions.append({
                            "source": "Reddit",
                            "title": data.get("title", ""),
                            "text": (data.get("selftext") or data.get("body", ""))[:750],
                            "url": f"https://reddit.com{data.get('permalink')}",
                            "date": datetime.fromtimestamp(data.get('created_utc', 0)).strftime("%Y-%m-%d")
                        })
            except:
                continue

        if not mentions:
            st.error("No mentions found. Please try again later.")
        else:
            mentions_text = "\n\n".join([
                f"Source: {m['source']} | Date: {m['date']}\nTitle: {m['title']}\nURL: {m['url']}\nText: {m['text']}"
                for m in mentions[:45]
            ])

            with st.spinner("🤖 Generating AI Competitive Briefing..."):
                prompt = f"""
You are a professional competitive intelligence analyst for Deskflow (B2B IT Service Management platform).

Competitors: {', '.join(competitors)}

Recent public mentions:
{mentions_text}

Generate a clean, professional briefing with this exact structure:

# Competitive Intelligence Briefing — {datetime.now().strftime('%B %d, %Y')}

## 1. Sentiment Summary
(One short line per competitor)

## 2. Top Recurring Themes & Complaints

## 3. Notable Quotes / Threads
(Include 3-5 important ones with source)

## 4. Positioning Opportunities & Threats for Deskflow

Keep it insightful and actionable.
"""

                try:
                    response = client.chat.completions.create(
                        model="openrouter/free",
                        messages=[{"role": "user", "content": prompt}],
                        temperature=0.7,
                        max_tokens=1600
                    )
                    briefing = response.choices[0].message.content
                    if not briefing:
                        st.error("❌ API returned empty response. Please try again.")
                        st.stop()
                    
                    briefing = briefing.strip()

                    st.success("✅ Briefing Generated Successfully!")
                    st.markdown(briefing)

                    # Fixed Download Button
                    st.download_button(
                        label="📥 Download as Markdown",
                        data=briefing,
                        file_name=f"competitor_briefing_{datetime.now().strftime('%Y%m%d_%H%M')}.md",
                        mime="text/markdown"
                    )

                except Exception as e:
                    st.error(f"LLM Error: {str(e)}")

            # Show raw data for transparency
            with st.expander("📋 View Raw Mentions Collected"):
                st.json(mentions[:10])

else:
    st.info("👈 Enter competitors in the sidebar and click **Generate Briefing**")

st.caption("Deskflow Competitor Intelligence Tool | OpenRouter Free Tier • Built for Assessment")