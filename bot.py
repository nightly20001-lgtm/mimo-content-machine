#!/usr/bin/env python3
"""
MiMo Content Machine — Telegram bot for multi-platform content generation
Powered by Xiaomi MiMo V2.5 Pro
"""

import os
import json
import asyncio
from dotenv import load_dotenv
from openai import AsyncOpenAI
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, ContextTypes, filters
)

load_dotenv()

# ─── MiMo Client ───
mimo = AsyncOpenAI(
    api_key=os.getenv("MIMO_API_KEY"),
    base_url=os.getenv("MIMO_BASE_URL", "https://api.xiaomimimo.com/v1")
)
MODEL = os.getenv("MIMO_MODEL", "mimo-v2.5-pro")

# ─── Platform Templates ───
PLATFORMS = {
    "twitter": {
        "name": "Twitter/X Thread",
        "icon": "🐦",
        "prompt": """Generate a Twitter/X thread (5-8 tweets) from this content.
Rules:
- Tweet 1: HOOK — bold claim, question, or contrarian take. Max 200 chars.
- Tweets 2-6: One key insight per tweet. Short, punchy, no fluff.
- Last tweet: CTA + summary. Ask for follow/retweet.
- Use line breaks for readability. No hashtags in body (only last tweet).
- Tone: confident, direct, slightly provocative.
- Language: match the input language."""
    },
    "instagram": {
        "name": "Instagram Caption",
        "icon": "📸",
        "prompt": """Generate an Instagram caption from this content.
Rules:
- First line: HOOK that stops the scroll (question or bold statement)
- Body: 3-5 short paragraphs with line breaks
- End with a question to drive comments
- Add 20-30 relevant hashtags at the end (mix of popular + niche)
- Tone: conversational, relatable, authentic
- Language: match the input language."""
    },
    "tiktok": {
        "name": "TikTok/Reels Script",
        "icon": "🎬",
        "prompt": """Generate a TikTok/Reels video script (60-90 seconds) from this content.
Format:
[0-3s] HOOK: Pattern interrupt. Bold claim or question.
[3-15s] CONTEXT: Why should they care? Quick setup.
[15-50s] VALUE: The main insight, step by step. Be specific.
[50-60s] CTA: Follow for more, comment their take, or save this.

Rules:
- Write as spoken word, not written text
- Include [PAUSE], [SHOW TEXT], [ZOOM IN] cues
- Casual, energetic tone
- Language: match the input language."""
    },
    "linkedin": {
        "name": "LinkedIn Post",
        "icon": "💼",
        "prompt": """Generate a LinkedIn post from this content.
Rules:
- Opening line: hook that makes people click "see more"
- Use short paragraphs (1-2 sentences each)
- Include a personal anecdote or lesson learned
- End with a thought-provoking question
- Add 3-5 relevant hashtags at the end
- Tone: professional but human, not corporate-speak
- Language: match the input language."""
    },
    "newsletter": {
        "name": "Newsletter Paragraph",
        "icon": "📧",
        "prompt": """Generate a newsletter section from this content.
Rules:
- Start with a compelling intro paragraph (2-3 sentences)
- Break down the key points with subheadings
- Include one actionable takeaway
- End with a teaser for the next edition
- Tone: informative, slightly casual, like talking to a smart friend
- Language: match the input language."""
    },
    "telegram": {
        "name": "Telegram Channel Post",
        "icon": "✈️",
        "prompt": """Generate a Telegram channel post from this content.
Rules:
- Start with an emoji + bold headline
- Keep it concise (200-400 words max)
- Use bullet points for key takeaways
- End with a question or call to action
- Use Telegram markdown: *bold*, _italic_, `code`
- Language: match the input language."""
    }
}

# ─── Content Generation ───

async def generate_content(input_text: str, platforms: list[str] = None) -> dict:
    """Generate content for specified platforms using MiMo."""
    if platforms is None:
        platforms = list(PLATFORMS.keys())
    
    results = {}
    
    for platform in platforms:
        if platform not in PLATFORMS:
            continue
        
        template = PLATFORMS[platform]
        
        response = await mimo.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": f"You are a world-class content repurposing expert. {template['prompt']}"
                },
                {
                    "role": "user",
                    "content": f"Repurpose this into {template['name']}:\n\n{input_text}"
                }
            ],
            max_tokens=2000,
            temperature=0.7
        )
        
        results[platform] = {
            "name": template["name"],
            "icon": template["icon"],
            "content": response.choices[0].message.content
        }
    
    return results


async def generate_single(input_text: str, platform: str) -> str:
    """Generate content for a single platform."""
    if platform not in PLATFORMS:
        return f"Platform '{platform}' not found. Available: {', '.join(PLATFORMS.keys())}"
    
    template = PLATFORMS[platform]
    
    response = await mimo.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": f"You are a world-class content repurposing expert. {template['prompt']}"
            },
            {
                "role": "user",
                "content": f"Repurpose this into {template['name']}:\n\n{input_text}"
            }
        ],
        max_tokens=2000,
        temperature=0.7
    )
    
    return response.choices[0].message.content


# ─── Telegram Handlers ───

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 *MiMo Content Machine*\n\n"
        "Kirim apapun — ide, artikel, link — dan aku akan generate konten untuk:\n\n"
        "🐦 Twitter/X Thread\n"
        "📸 Instagram Caption\n"
        "🎬 TikTok/Reels Script\n"
        "💼 LinkedIn Post\n"
        "📧 Newsletter\n"
        "✈️ Telegram Post\n\n"
        "Atau pakai command:\n"
        "/content _input_ — Semua platform\n"
        "/thread _input_ — Twitter thread\n"
        "/caption _input_ — Instagram caption\n"
        "/script _input_ — TikTok script\n\n"
        "Powered by Xiaomi MiMo V2.5 Pro 🧠",
        parse_mode="Markdown"
    )


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    platforms_list = "\n".join(
        f"{v['icon']} /{k} — {v['name']}" for k, v in PLATFORMS.items()
    )
    await update.message.reply_text(
        f"📋 *Available Commands:*\n\n{platforms_list}\n\n"
        "💡 *Tips:*\n"
        "- Kirim artikel panjang, bot akan handle semuanya\n"
        "- Bisa kirim dalam Bahasa Indonesia, output bisa English\n"
        "- Gunakan /custom untuk target platform spesifik",
        parse_mode="Markdown"
    )


async def handle_content(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /content command — generate for all platforms."""
    input_text = " ".join(context.args) if context.args else None
    
    if not input_text:
        await update.message.reply_text(
            "Kirim konten yang mau di-repurpose.\n"
            "Contoh: `/content AI agent bisa ganti 10 orang tim marketing`",
            parse_mode="Markdown"
        )
        return
    
    msg = await update.message.reply_text("⏳ Generating content untuk semua platform...")
    
    try:
        results = await generate_content(input_text)
        
        response = "✅ *Content Generated:*\n\n"
        for platform, data in results.items():
            response += f"{'━' * 20}\n"
            response += f"{data['icon']} *{data['name']}*\n\n"
            response += f"{data['content']}\n\n"
        
        # Split if too long
        if len(response) > 4000:
            for platform, data in results.items():
                part = f"{data['icon']} *{data['name']}*\n\n{data['content']}"
                await update.message.reply_text(part, parse_mode="Markdown")
            await msg.delete()
        else:
            await msg.edit_text(response, parse_mode="Markdown")
    
    except Exception as e:
        await msg.edit_text(f"❌ Error: {str(e)}")


async def handle_single_platform(update: Update, context: ContextTypes.DEFAULT_TYPE, platform: str):
    """Handle single platform commands."""
    input_text = " ".join(context.args) if context.args else None
    
    if not input_text:
        template = PLATFORMS.get(platform, {})
        await update.message.reply_text(
            f"Kirim konten untuk {template.get('icon', '')} {template.get('name', platform)}.\n"
            f"Contoh: `/{platform} AI agent bisa ganti 10 orang tim marketing`",
            parse_mode="Markdown"
        )
        return
    
    template = PLATFORMS.get(platform, {})
    msg = await update.message.reply_text(
        f"⏳ Generating {template.get('icon', '')} {template.get('name', platform)}..."
    )
    
    try:
        result = await generate_single(input_text, platform)
        await msg.edit_text(
            f"{template.get('icon', '')} *{template.get('name', platform)}*\n\n{result}",
            parse_mode="Markdown"
        )
    except Exception as e:
        await msg.edit_text(f"❌ Error: {str(e)}")


# Command wrappers for each platform
async def thread_cmd(update, context):
    await handle_single_platform(update, context, "twitter")

async def caption_cmd(update, context):
    await handle_single_platform(update, context, "instagram")

async def script_cmd(update, context):
    await handle_single_platform(update, context, "tiktok")

async def linkedin_cmd(update, context):
    await handle_single_platform(update, context, "linkedin")

async def newsletter_cmd(update, context):
    await handle_single_platform(update, context, "newsletter")

async def telegram_cmd(update, context):
    await handle_single_platform(update, context, "telegram")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle plain text messages — show platform selection."""
    text = update.message.text
    if not text or len(text) < 10:
        await update.message.reply_text(
            "Kirim konten yang lebih panjang (minimal 10 karakter).\n"
            "Atau pakai /help untuk lihat command yang tersedia."
        )
        return
    
    # Store the text for later use
    context.user_data["pending_input"] = text
    
    keyboard = [
        [
            InlineKeyboardButton("🐦 Thread", callback_data="gen_twitter"),
            InlineKeyboardButton("📸 Caption", callback_data="gen_instagram"),
            InlineKeyboardButton("🎬 Script", callback_data="gen_tiktok"),
        ],
        [
            InlineKeyboardButton("💼 LinkedIn", callback_data="gen_linkedin"),
            InlineKeyboardButton("📧 Newsletter", callback_data="gen_newsletter"),
            InlineKeyboardButton("✈️ Telegram", callback_data="gen_telegram"),
        ],
        [
            InlineKeyboardButton("⚡ Semua Platform", callback_data="gen_all"),
        ]
    ]
    
    await update.message.reply_text(
        f"📝 Input diterima ({len(text)} karakter)\n\n"
        "Pilih platform target:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle inline keyboard callbacks."""
    query = update.callback_query
    await query.answer()
    
    input_text = context.user_data.get("pending_input", "")
    if not input_text:
        await query.edit_message_text("❌ Input tidak ditemukan. Kirim ulang.")
        return
    
    action = query.data
    
    if action == "gen_all":
        await query.edit_message_text("⏳ Generating untuk semua platform...")
        results = await generate_content(input_text)
        
        for platform, data in results.items():
            part = f"{data['icon']} *{data['name']}*\n\n{data['content']}"
            await query.message.reply_text(part, parse_mode="Markdown")
        
        await query.edit_message_text("✅ Selesai!")
    
    elif action.startswith("gen_"):
        platform = action[4:]
        template = PLATFORMS.get(platform, {})
        await query.edit_message_text(
            f"⏳ Generating {template.get('icon', '')} {template.get('name', platform)}..."
        )
        
        result = await generate_single(input_text, platform)
        await query.message.reply_text(
            f"{template.get('icon', '')} *{template.get('name', platform)}*\n\n{result}",
            parse_mode="Markdown"
        )
        await query.edit_message_text("✅ Selesai!")


# ─── Main ───

def main():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        print("Error: TELEGRAM_BOT_TOKEN not set")
        return
    
    app = Application.builder().token(token).build()
    
    # Command handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("content", handle_content))
    app.add_handler(CommandHandler("thread", thread_cmd))
    app.add_handler(CommandHandler("caption", caption_cmd))
    app.add_handler(CommandHandler("script", script_cmd))
    app.add_handler(CommandHandler("linkedin", linkedin_cmd))
    app.add_handler(CommandHandler("newsletter", newsletter_cmd))
    app.add_handler(CommandHandler("telegram", telegram_cmd))
    
    # Callback handler for inline buttons
    app.add_handler(CallbackQueryHandler(callback_handler))
    
    # Plain text handler (must be last)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("🤖 MiMo Content Machine started!")
    print(f"📡 Model: {MODEL}")
    app.run_polling()


if __name__ == "__main__":
    main()
