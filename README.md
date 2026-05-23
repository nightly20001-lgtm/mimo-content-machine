# MiMo Content Machine

Telegram bot yang mengubah apapun jadi konten multi-platform menggunakan Xiaomi MiMo V2.5 Pro.

## Apa yang Dilakukan

Kirim apapun ke bot — artikel, ide, video YouTube, dokumen — dan bot akan generate:
- Thread Twitter/X (dengan hook, body, CTA)
- Caption Instagram (dengan hashtag)
- Script TikTok/Reels (60-90 detik)
- LinkedIn post (professional tone)
- Newsletter paragraph
- Telegram channel post

Semua dari satu input. MiMo yang handle repurposing.

## Kenapa MiMo?

Konten repurposing butuh pemahaman konteks yang dalam:
- MiMo 128K context: bisa baca artikel panjang + instruksi platform sekaligus
- MiMo reasoning: tahu beda tone Twitter vs LinkedIn vs TikTok
- MiMo bahasa Indonesia: bisa handle input Indonesia, output English (atau sebaliknya)
- Cost efficiency: 1 input → 6 platform = ~200K-500K tokens, affordable untuk daily use

## Token Usage

| Input Type | Est. Tokens |
|-----------|-------------|
| Ide singkat (< 50 kata) | 50K-100K |
| Artikel medium (500-1000 kata) | 150K-300K |
| Artikel panjang (2000+ kata) | 300K-500K |
| YouTube transcript | 200K-400K |
| Dokumen/file | 200K-500K |

Harian: 5-10 input = ~500K-3M tokens/day

## Setup

```bash
pip install python-telegram-bot openai python-dotenv
cp .env.example .env
# Isi MIMO_API_KEY dan TELEGRAM_BOT_TOKEN
python bot.py
```

## Commands

/start — Mulai bot
/help — Bantuan
/content [input] — Generate konten multi-platform
/thread [input] — Generate Twitter thread saja
/caption [input] — Generate Instagram caption saja
/script [input] — Generate TikTok script saja
/translate [text] — Translate + adaptasi budaya
/custom [platform] [input] — Custom platform target

## Tech Stack

- Xiaomi MiMo V2.5 Pro (reasoning engine)
- python-telegram-bot (bot framework)
- OpenAI SDK (MiMo API client)

## Live

@MimoContentMachine (Telegram)
