Build a working web application (any stack: Python + Flask/FastAPI, Node + Express, React,
Next.js, or similar). The frontend does not need to be elaborate, but it must be functional and
presentable.
• The tool must accept competitor names as input (pre-filled defaults are fine) and have a clear
“Generate Briefing” action.
• Integrate with at least two external data sources to fetch real or realistic competitor mention
data.
• Use an LLM API (OpenAI or Claude) to process the raw mentions and generate a briefing
that includes: a sentiment summary per competitor, top recurring themes or complaints,
notable quotes or discussion threads worth flagging, and a short “Positioning Opportunities”
section.

• The briefing output must be displayed in the UI and optionally downloadable as a Markdown
or PDF file.
• Include basic error handling: what happens if an API call fails, if no mentions are found, or if
the LLM returns an unexpected response.
