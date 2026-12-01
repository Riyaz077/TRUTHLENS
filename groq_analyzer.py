import json
import re
from groq import Groq

class GroqAnalyzer:
    """Structured news screening using the Groq chat-completions API."""
    def __init__(self, api_key: str, model: str = "llama-3.3-70b-versatile"):
        if not api_key:
            raise ValueError("A Groq API key is required.")
        self.client = Groq(api_key=api_key)
        self.model = model

    def analyze_article(self, title: str, text: str, metadata=None) -> dict:
        metadata = metadata or {}
        prompt = f"""You are a careful news-literacy assistant. Assess the article below for potential misinformation indicators.
Do not claim to have verified facts externally. Treat the output as a preliminary screening, not a definitive verdict.
Return ONLY valid JSON with exactly these keys:
classification: one of "Real", "Fake", "Needs Verification"
confidence: a percentage string such as "82%"
justification: concise explanation of signals, limitations and what should be checked
summary: neutral 2-3 sentence summary
Avoid declaring an article fake solely because it is controversial, emotional, political or unfamiliar. If evidence is insufficient, choose Needs Verification.

Headline: {title}
Metadata: {json.dumps(metadata, ensure_ascii=False)}
Article:
{text[:18000]}
"""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role":"system","content":"Return concise, valid JSON only. Never fabricate external verification."},
                {"role":"user","content":prompt},
            ],
            temperature=0.15,
            max_tokens=900,
            response_format={"type":"json_object"},
        )
        content = response.choices[0].message.content or "{}"
        try:
            data = json.loads(content)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", content, re.S)
            data = json.loads(match.group(0)) if match else {}
        classification = str(data.get("classification","Needs Verification"))
        if classification.lower() not in {"real","fake","needs verification"}:
            classification = "Needs Verification"
        return {
            "classification": classification,
            "confidence": str(data.get("confidence","N/A")),
            "justification": str(data.get("justification","No explanation returned.")),
            "summary": str(data.get("summary","No summary returned.")),
        }
