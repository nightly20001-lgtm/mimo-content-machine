#!/usr/bin/env python3
"""
MiMo Content Machine — Web API Server
Serves the web UI and handles content generation via MiMo V2.5 Pro
"""

import os
import json
import asyncio
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

# ─── MiMo Client ───
mimo = OpenAI(
    api_key=os.getenv("MIMO_API_KEY"),
    base_url=os.getenv("MIMO_BASE_URL", "https://api.xiaomimimo.com/v1")
)
MODEL = os.getenv("MIMO_MODEL", "mimo-v2.5-pro")

# ─── Platform Prompts ───
PROMPTS = {
    "twitter": "Generate a Twitter/X thread (5-8 tweets). Tweet 1: HOOK (bold claim, max 200 chars). Tweets 2-6: One insight per tweet, short and punchy. Last tweet: CTA + summary. Tone: confident, direct. Match input language.",
    "instagram": "Generate an Instagram caption. First line: scroll-stopping hook. Body: 3-5 short paragraphs. End with question for comments. Add 20-30 hashtags. Tone: conversational, authentic. Match input language.",
    "tiktok": "Generate a TikTok/Reels script (60-90s). [0-3s] HOOK: pattern interrupt. [3-15s] CONTEXT. [15-50s] VALUE: main insight step by step. [50-60s] CTA. Include [PAUSE], [SHOW TEXT] cues. Casual, energetic tone. Match input language.",
    "linkedin": "Generate a LinkedIn post. Opening: hook for 'see more'. Short paragraphs. Personal anecdote. End with thought-provoking question. 3-5 hashtags. Professional but human tone. Match input language.",
    "newsletter": "Generate a newsletter section. Compelling intro. Key points with subheadings. One actionable takeaway. Teaser for next edition. Informative, slightly casual tone. Match input language.",
    "telegram": "Generate a Telegram channel post. Bold headline with emoji. Concise (200-400 words). Bullet points for takeaways. End with CTA. Use Telegram markdown. Match input language.",
}

# ─── Stats ───
stats = {"generated": 0, "tokens": 0}


def generate_content(text: str, platform: str) -> dict:
    """Generate content for a single platform using MiMo."""
    prompt = PROMPTS.get(platform)
    if not prompt:
        return {"error": f"Unknown platform: {platform}"}

    response = mimo.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": f"You are a world-class content repurposing expert. {prompt}"},
            {"role": "user", "content": f"Repurpose this:\n\n{text}"}
        ],
        max_tokens=2000,
        temperature=0.7
    )

    content = response.choices[0].message.content
    tokens = response.usage.total_tokens if response.usage else 200000

    stats["generated"] += 1
    stats["tokens"] += tokens

    return {"content": content, "tokens": tokens}


class ContentHandler(SimpleHTTPRequestHandler):
    """HTTP handler for web UI and API."""

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self.path = "/web/index.html"
            return super().do_GET()
        elif self.path == "/api/stats":
            self.send_json(stats)
        elif self.path == "/api/health":
            self.send_json({"status": "ok", "model": MODEL})
        else:
            return super().do_GET()

    def do_POST(self):
        if self.path == "/api/generate":
            try:
                length = int(self.headers.get("Content-Length", 0))
                body = json.loads(self.rfile.read(length))

                text = body.get("text", "")
                platform = body.get("platform", "twitter")
                custom_prompt = body.get("prompt", "")

                if not text:
                    self.send_json({"error": "No text provided"}, 400)
                    return

                # Use custom prompt if provided, otherwise use default
                if custom_prompt:
                    prompt = custom_prompt
                else:
                    prompt = PROMPTS.get(platform, PROMPTS["twitter"])

                response = mimo.chat.completions.create(
                    model=MODEL,
                    messages=[
                        {"role": "system", "content": f"You are a world-class content repurposing expert. {prompt}"},
                        {"role": "user", "content": f"Repurpose this:\n\n{text}"}
                    ],
                    max_tokens=2000,
                    temperature=0.7
                )

                content = response.choices[0].message.content
                tokens = response.usage.total_tokens if response.usage else 200000

                stats["generated"] += 1
                stats["tokens"] += tokens

                self.send_json({"content": content, "tokens": tokens})

            except Exception as e:
                self.send_json({"error": str(e)}, 500)
        else:
            self.send_json({"error": "Not found"}, 404)

    def send_json(self, data, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def log_message(self, format, *args):
        print(f"[DevPulse] {args[0]}")


def main():
    port = int(os.getenv("PORT", "8080"))
    host = os.getenv("HOST", "0.0.0.0")

    # Change to project root so static files work
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    server = HTTPServer((host, port), ContentHandler)
    print(f"🤖 MiMo Content Machine Web running on http://{host}:{port}")
    print(f"📡 Model: {MODEL}")
    server.serve_forever()


if __name__ == "__main__":
    main()
