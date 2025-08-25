"""
Enhanced Communication and Bot Creation Tools
Provides comprehensive bot creation for Discord, Telegram, email automation, and more.
"""

import os
import time
import json
import logging
import asyncio
import smtplib
import imaplib
import email
import tempfile
from pathlib import Path
from typing import Dict, List, Any, Optional, Union, Tuple
from email.mime.text import MimeText
from email.mime.multipart import MimeMultipart
from email.mime.base import MimeBase
from email import encoders
import threading
import subprocess

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False
    logging.warning("Requests not available. HTTP functionality will be limited.")

try:
    import discord
    from discord.ext import commands
    DISCORD_AVAILABLE = True
except ImportError:
    DISCORD_AVAILABLE = False
    logging.warning("Discord.py not available. Discord bot functionality will be limited.")

try:
    from telegram import Update, Bot
    from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
    TELEGRAM_AVAILABLE = True
except ImportError:
    TELEGRAM_AVAILABLE = False
    logging.warning("python-telegram-bot not available. Telegram bot functionality will be limited.")

from enhanced_agent_core import ToolMetadata, ToolResult, ToolCategory

logger = logging.getLogger(__name__)

class EnhancedCommunicationManager:
    """Enhanced communication manager for bots and automation."""
    
    def __init__(self):
        self.bots_directory = Path("bots")
        self.bots_directory.mkdir(exist_ok=True)
        self.active_bots = {}
        self.email_configs = {}
        
        # Bot templates
        self.bot_templates = {
            "discord": {
                "name": "Discord Bot",
                "description": "Feature-rich Discord bot with commands and events",
                "files": ["discord_bot.py", "config.json", "requirements.txt"],
                "dependencies": ["discord.py", "python-dotenv"]
            },
            "telegram": {
                "name": "Telegram Bot",
                "description": "Comprehensive Telegram bot with inline keyboards",
                "files": ["telegram_bot.py", "config.json", "requirements.txt"],
                "dependencies": ["python-telegram-bot", "python-dotenv"]
            },
            "email_automation": {
                "name": "Email Automation Bot",
                "description": "Email sending and monitoring automation",
                "files": ["email_bot.py", "config.json", "templates/"],
                "dependencies": ["smtplib", "imaplib", "email"]
            },
            "webhook_server": {
                "name": "Webhook Server Bot",
                "description": "HTTP webhook server for integrations",
                "files": ["webhook_bot.py", "config.json"],
                "dependencies": ["flask", "requests"]
            },
            "social_media": {
                "name": "Social Media Bot",
                "description": "Multi-platform social media automation",
                "files": ["social_bot.py", "config.json"],
                "dependencies": ["requests", "tweepy", "facebook-sdk"]
            }
        }
    
    def create_bot_project(self, bot_name: str, bot_type: str, output_directory: str, config: Dict[str, Any] = None) -> ToolResult:
        """Create a new bot project from template."""
        try:
            start_time = time.time()
            
            if bot_type not in self.bot_templates:
                return ToolResult(
                    success=False,
                    error=f"Unknown bot type: {bot_type}. Available: {list(self.bot_templates.keys())}",
                    metadata={"available_types": list(self.bot_templates.keys())}
                )
            
            output_path = Path(output_directory) / bot_name
            output_path.mkdir(parents=True, exist_ok=True)
            
            template_info = self.bot_templates[bot_type]
            created_files = []
            
            # Create bot files based on template
            if bot_type == "discord":
                created_files.extend(self._create_discord_bot(output_path, config or {}))
            elif bot_type == "telegram":
                created_files.extend(self._create_telegram_bot(output_path, config or {}))
            elif bot_type == "email_automation":
                created_files.extend(self._create_email_bot(output_path, config or {}))
            elif bot_type == "webhook_server":
                created_files.extend(self._create_webhook_bot(output_path, config or {}))
            elif bot_type == "social_media":
                created_files.extend(self._create_social_bot(output_path, config or {}))
            
            # Create README
            readme_content = f"""# {bot_name}

{template_info['description']}

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Configure your bot:
   - Edit `config.json` with your API keys and settings
   - For Discord: Get token from https://discord.com/developers/applications
   - For Telegram: Get token from @BotFather on Telegram
   - For Email: Configure SMTP/IMAP settings

3. Run the bot:
   ```bash
   python {bot_type}_bot.py
   ```

## Features

"""
            
            if bot_type == "discord":
                readme_content += """- Slash commands and prefix commands
- Event handling (messages, reactions, etc.)
- Role management
- Moderation tools
- Custom embeds
- Database integration ready
"""
            elif bot_type == "telegram":
                readme_content += """- Command handling
- Inline keyboards
- File handling
- Group chat support
- Callback query handling
- Admin commands
"""
            elif bot_type == "email_automation":
                readme_content += """- Automated email sending
- Email template system
- IMAP monitoring
- Attachment handling
- Bulk email support
- Email parsing
"""
            elif bot_type == "webhook_server":
                readme_content += """- HTTP webhook endpoints
- JSON payload handling
- Authentication support
- Rate limiting
- Logging and monitoring
- Integration ready
"""
            elif bot_type == "social_media":
                readme_content += """- Multi-platform posting
- Content scheduling
- Analytics tracking
- Hashtag management
- Media upload support
- API rate limiting
"""
            
            readme_content += f"""
## Configuration

Edit `config.json` to customize your bot settings.

## Bot Type: {template_info['name']}
Generated by Enhanced AI Agent Communication Manager
"""
            
            readme_path = output_path / "README.md"
            with open(readme_path, 'w') as f:
                f.write(readme_content)
            created_files.append(str(readme_path))
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "bot_name": bot_name,
                    "bot_type": bot_type,
                    "output_directory": str(output_path.absolute()),
                    "created_files": created_files,
                    "file_count": len(created_files),
                    "template_info": template_info
                },
                execution_time=execution_time,
                metadata={"operation": "create_bot_project", "bot_type": bot_type}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to create bot project: {str(e)}",
                metadata={"bot_name": bot_name, "bot_type": bot_type, "error_type": type(e).__name__}
            )
    
    def _create_discord_bot(self, output_path: Path, config: Dict[str, Any]) -> List[str]:
        """Create Discord bot files."""
        created_files = []
        
        # Discord bot code
        discord_code = '''import discord
from discord.ext import commands
import json
import logging
import asyncio
import os
from datetime import datetime

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load configuration
with open('config.json', 'r') as f:
    config = json.load(f)

# Bot setup
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True

bot = commands.Bot(
    command_prefix=config.get('prefix', '!'),
    intents=intents,
    description="Enhanced Discord Bot"
)

@bot.event
async def on_ready():
    """Called when the bot is ready."""
    logger.info(f'{bot.user} has connected to Discord!')
    logger.info(f'Bot is in {len(bot.guilds)} guilds')
    
    # Set bot status
    activity = discord.Game(name=config.get('status', 'Enhanced AI Bot'))
    await bot.change_presence(activity=activity)

@bot.event
async def on_message(message):
    """Handle incoming messages."""
    if message.author == bot.user:
        return
    
    # Log messages (optional)
    if config.get('log_messages', False):
        logger.info(f'{message.author}: {message.content}')
    
    # Auto-respond to mentions
    if bot.user.mentioned_in(message) and not message.mention_everyone:
        await message.reply("Hello! I'm an enhanced AI bot. Use `/help` to see available commands.")
    
    await bot.process_commands(message)

@bot.event
async def on_member_join(member):
    """Welcome new members."""
    if config.get('welcome_enabled', True):
        channel = discord.utils.get(member.guild.channels, name=config.get('welcome_channel', 'general'))
        if channel:
            embed = discord.Embed(
                title="Welcome!",
                description=f"Welcome to {member.guild.name}, {member.mention}!",
                color=discord.Color.green(),
                timestamp=datetime.utcnow()
            )
            embed.set_thumbnail(url=member.avatar.url if member.avatar else member.default_avatar.url)
            await channel.send(embed=embed)

@bot.event
async def on_command_error(ctx, error):
    """Handle command errors."""
    if isinstance(error, commands.CommandNotFound):
        await ctx.send("Command not found. Use `/help` to see available commands.")
    elif isinstance(error, commands.MissingPermissions):
        await ctx.send("You don't have permission to use this command.")
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(f"Missing required argument: {error.param}")
    else:
        logger.error(f"Command error: {error}")
        await ctx.send("An error occurred while processing the command.")

# Basic Commands
@bot.command(name='ping')
async def ping(ctx):
    """Check bot latency."""
    latency = round(bot.latency * 1000)
    embed = discord.Embed(
        title="🏓 Pong!",
        description=f"Latency: {latency}ms",
        color=discord.Color.blue()
    )
    await ctx.send(embed=embed)

@bot.command(name='info')
async def info(ctx):
    """Show bot information."""
    embed = discord.Embed(
        title="Bot Information",
        color=discord.Color.blue(),
        timestamp=datetime.utcnow()
    )
    embed.add_field(name="Servers", value=len(bot.guilds), inline=True)
    embed.add_field(name="Users", value=len(bot.users), inline=True)
    embed.add_field(name="Latency", value=f"{round(bot.latency * 1000)}ms", inline=True)
    embed.set_footer(text="Enhanced AI Bot")
    await ctx.send(embed=embed)

@bot.command(name='say')
@commands.has_permissions(manage_messages=True)
async def say(ctx, *, message):
    """Make the bot say something."""
    await ctx.message.delete()
    await ctx.send(message)

@bot.command(name='embed')
@commands.has_permissions(manage_messages=True)
async def create_embed(ctx, title, *, description):
    """Create a custom embed."""
    embed = discord.Embed(
        title=title,
        description=description,
        color=discord.Color.random(),
        timestamp=datetime.utcnow()
    )
    embed.set_author(name=ctx.author.display_name, icon_url=ctx.author.avatar.url if ctx.author.avatar else ctx.author.default_avatar.url)
    await ctx.send(embed=embed)

@bot.command(name='poll')
async def poll(ctx, question, *options):
    """Create a poll with reactions."""
    if len(options) > 10:
        await ctx.send("Too many options! Maximum 10 allowed.")
        return
    
    if len(options) < 2:
        await ctx.send("Need at least 2 options for a poll.")
        return
    
    embed = discord.Embed(
        title="📊 Poll",
        description=question,
        color=discord.Color.orange(),
        timestamp=datetime.utcnow()
    )
    
    reactions = ['1️⃣', '2️⃣', '3️⃣', '4️⃣', '5️⃣', '6️⃣', '7️⃣', '8️⃣', '9️⃣', '🔟']
    
    for i, option in enumerate(options):
        embed.add_field(name=f"{reactions[i]} {option}", value="\\u200b", inline=False)
    
    embed.set_footer(text=f"Poll by {ctx.author.display_name}")
    
    poll_message = await ctx.send(embed=embed)
    
    for i in range(len(options)):
        await poll_message.add_reaction(reactions[i])

@bot.command(name='clear')
@commands.has_permissions(manage_messages=True)
async def clear(ctx, amount: int = 10):
    """Clear messages from the channel."""
    if amount > 100:
        await ctx.send("Cannot delete more than 100 messages at once.")
        return
    
    deleted = await ctx.channel.purge(limit=amount + 1)
    
    embed = discord.Embed(
        title="Messages Cleared",
        description=f"Deleted {len(deleted) - 1} messages",
        color=discord.Color.green()
    )
    
    msg = await ctx.send(embed=embed)
    await asyncio.sleep(3)
    await msg.delete()

@bot.command(name='userinfo')
async def userinfo(ctx, member: discord.Member = None):
    """Get information about a user."""
    if member is None:
        member = ctx.author
    
    embed = discord.Embed(
        title=f"User Info - {member.display_name}",
        color=member.color,
        timestamp=datetime.utcnow()
    )
    
    embed.set_thumbnail(url=member.avatar.url if member.avatar else member.default_avatar.url)
    embed.add_field(name="Username", value=str(member), inline=True)
    embed.add_field(name="ID", value=member.id, inline=True)
    embed.add_field(name="Status", value=str(member.status).title(), inline=True)
    embed.add_field(name="Joined Server", value=member.joined_at.strftime("%Y-%m-%d %H:%M:%S"), inline=True)
    embed.add_field(name="Account Created", value=member.created_at.strftime("%Y-%m-%d %H:%M:%S"), inline=True)
    embed.add_field(name="Roles", value=", ".join([role.name for role in member.roles[1:]]) or "None", inline=False)
    
    await ctx.send(embed=embed)

@bot.command(name='serverinfo')
async def serverinfo(ctx):
    """Get information about the server."""
    guild = ctx.guild
    
    embed = discord.Embed(
        title=f"Server Info - {guild.name}",
        color=discord.Color.blue(),
        timestamp=datetime.utcnow()
    )
    
    if guild.icon:
        embed.set_thumbnail(url=guild.icon.url)
    
    embed.add_field(name="Owner", value=guild.owner.mention, inline=True)
    embed.add_field(name="Members", value=guild.member_count, inline=True)
    embed.add_field(name="Channels", value=len(guild.channels), inline=True)
    embed.add_field(name="Roles", value=len(guild.roles), inline=True)
    embed.add_field(name="Created", value=guild.created_at.strftime("%Y-%m-%d %H:%M:%S"), inline=True)
    embed.add_field(name="Verification Level", value=str(guild.verification_level).title(), inline=True)
    
    await ctx.send(embed=embed)

# Slash Commands
@bot.tree.command(name="hello", description="Say hello to the bot")
async def hello_slash(interaction: discord.Interaction):
    """Slash command to say hello."""
    await interaction.response.send_message(f"Hello {interaction.user.mention}! 👋")

@bot.tree.command(name="roll", description="Roll a dice")
async def roll_slash(interaction: discord.Interaction, sides: int = 6):
    """Slash command to roll a dice."""
    import random
    result = random.randint(1, sides)
    await interaction.response.send_message(f"🎲 You rolled a {result} (1-{sides})")

# Run the bot
if __name__ == "__main__":
    try:
        bot.run(config['token'])
    except KeyError:
        logger.error("Bot token not found in config.json")
    except Exception as e:
        logger.error(f"Error running bot: {e}")
'''
        
        bot_file = output_path / "discord_bot.py"
        with open(bot_file, 'w') as f:
            f.write(discord_code)
        created_files.append(str(bot_file))
        
        # Config file
        config_data = {
            "token": "YOUR_BOT_TOKEN_HERE",
            "prefix": "!",
            "status": "Enhanced AI Bot",
            "welcome_enabled": True,
            "welcome_channel": "general",
            "log_messages": False
        }
        config_data.update(config)
        
        config_file = output_path / "config.json"
        with open(config_file, 'w') as f:
            json.dump(config_data, f, indent=2)
        created_files.append(str(config_file))
        
        # Requirements file
        requirements = """discord.py>=2.3.0
python-dotenv>=1.0.0
asyncio
logging
"""
        
        req_file = output_path / "requirements.txt"
        with open(req_file, 'w') as f:
            f.write(requirements)
        created_files.append(str(req_file))
        
        return created_files
    
    def _create_telegram_bot(self, output_path: Path, config: Dict[str, Any]) -> List[str]:
        """Create Telegram bot files."""
        created_files = []
        
        # Telegram bot code
        telegram_code = '''import json
import logging
import asyncio
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, BotCommand
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler

# Setup logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Load configuration
with open('config.json', 'r') as f:
    config = json.load(f)

class TelegramBot:
    def __init__(self):
        self.application = Application.builder().token(config['token']).build()
        self.setup_handlers()
    
    def setup_handlers(self):
        """Setup command and message handlers."""
        # Commands
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("info", self.info_command))
        self.application.add_handler(CommandHandler("ping", self.ping_command))
        self.application.add_handler(CommandHandler("echo", self.echo_command))
        self.application.add_handler(CommandHandler("keyboard", self.keyboard_command))
        self.application.add_handler(CommandHandler("poll", self.poll_command))
        self.application.add_handler(CommandHandler("weather", self.weather_command))
        
        # Callback query handler for inline keyboards
        self.application.add_handler(CallbackQueryHandler(self.button_callback))
        
        # Message handlers
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        self.application.add_handler(MessageHandler(filters.PHOTO, self.handle_photo))
        self.application.add_handler(MessageHandler(filters.Document.ALL, self.handle_document))
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command."""
        user = update.effective_user
        welcome_text = f"""
🤖 **Welcome to Enhanced Telegram Bot!**

Hello {user.first_name}! I'm an advanced Telegram bot with many features.

**Available Commands:**
• /help - Show all commands
• /info - Bot information
• /ping - Check bot response time
• /echo <message> - Echo your message
• /keyboard - Show inline keyboard
• /poll <question> - Create a poll
• /weather <city> - Get weather info

**Features:**
✅ Inline keyboards
✅ File handling
✅ Group chat support
✅ Admin commands
✅ Custom responses

Type /help for more details!
        """
        
        await update.message.reply_text(
            welcome_text,
            parse_mode='Markdown'
        )
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command."""
        help_text = """
🆘 **Bot Commands Help**

**Basic Commands:**
• `/start` - Start the bot and see welcome message
• `/help` - Show this help message
• `/info` - Display bot information
• `/ping` - Check bot response time

**Interactive Commands:**
• `/echo <message>` - Bot will repeat your message
• `/keyboard` - Show interactive inline keyboard
• `/poll <question>` - Create a poll with Yes/No options

**Utility Commands:**
• `/weather <city>` - Get weather information (demo)

**File Support:**
📷 Send photos - Bot will analyze them
📄 Send documents - Bot will process them
💬 Send messages - Bot will respond intelligently

**Group Features:**
👥 Works in group chats
🔧 Admin commands (for group admins)
📊 Message statistics

**Need more help?** Contact the bot administrator.
        """
        
        await update.message.reply_text(
            help_text,
            parse_mode='Markdown'
        )
    
    async def info_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /info command."""
        bot_info = await context.bot.get_me()
        
        info_text = f"""
ℹ️ **Bot Information**

**Bot Details:**
• Name: {bot_info.first_name}
• Username: @{bot_info.username}
• ID: `{bot_info.id}`

**Chat Information:**
• Chat ID: `{update.effective_chat.id}`
• Chat Type: {update.effective_chat.type}

**User Information:**
• Your ID: `{update.effective_user.id}`
• Your Name: {update.effective_user.first_name}

**Bot Status:**
✅ Online and operational
🔄 Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

**Version:** Enhanced Telegram Bot v1.0
**Powered by:** Enhanced AI Agent
        """
        
        await update.message.reply_text(
            info_text,
            parse_mode='Markdown'
        )
    
    async def ping_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /ping command."""
        start_time = datetime.now()
        message = await update.message.reply_text("🏓 Pinging...")
        end_time = datetime.now()
        
        latency = (end_time - start_time).total_seconds() * 1000
        
        await message.edit_text(f"🏓 **Pong!**\\n\\n⚡ Response time: {latency:.2f}ms")
    
    async def echo_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /echo command."""
        if not context.args:
            await update.message.reply_text("Please provide a message to echo.\\nUsage: `/echo your message here`", parse_mode='Markdown')
            return
        
        message = ' '.join(context.args)
        await update.message.reply_text(f"🔊 **Echo:**\\n{message}", parse_mode='Markdown')
    
    async def keyboard_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /keyboard command - show inline keyboard."""
        keyboard = [
            [
                InlineKeyboardButton("🔔 Notifications", callback_data='notifications'),
                InlineKeyboardButton("⚙️ Settings", callback_data='settings')
            ],
            [
                InlineKeyboardButton("📊 Statistics", callback_data='stats'),
                InlineKeyboardButton("❓ Help", callback_data='help')
            ],
            [
                InlineKeyboardButton("🎮 Games", callback_data='games'),
                InlineKeyboardButton("🌟 Features", callback_data='features')
            ]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "🎛️ **Interactive Menu**\\n\\nChoose an option below:",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    
    async def poll_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /poll command."""
        if not context.args:
            await update.message.reply_text("Please provide a question for the poll.\\nUsage: `/poll Your question here?`", parse_mode='Markdown')
            return
        
        question = ' '.join(context.args)
        
        await context.bot.send_poll(
            chat_id=update.effective_chat.id,
            question=question,
            options=["👍 Yes", "👎 No", "🤷 Maybe"],
            is_anonymous=False,
            allows_multiple_answers=False
        )
    
    async def weather_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /weather command (demo)."""
        if not context.args:
            await update.message.reply_text("Please provide a city name.\\nUsage: `/weather London`", parse_mode='Markdown')
            return
        
        city = ' '.join(context.args)
        
        # Demo weather response (in real implementation, use weather API)
        weather_text = f"""
🌤️ **Weather for {city}**

**Current Conditions:**
🌡️ Temperature: 22°C (72°F)
💧 Humidity: 65%
💨 Wind: 15 km/h NW
☁️ Conditions: Partly Cloudy

**Forecast:**
📅 Today: Partly cloudy, high 25°C
📅 Tomorrow: Sunny, high 28°C

*Note: This is a demo response. Connect a real weather API for live data.*
        """
        
        await update.message.reply_text(weather_text, parse_mode='Markdown')
    
    async def button_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle inline keyboard button presses."""
        query = update.callback_query
        await query.answer()
        
        data = query.data
        
        responses = {
            'notifications': "🔔 **Notifications**\\n\\nYour notifications are currently enabled.\\nYou'll receive updates about important events.",
            'settings': "⚙️ **Settings**\\n\\nBot settings:\\n• Language: English\\n• Timezone: UTC\\n• Notifications: Enabled",
            'stats': "📊 **Statistics**\\n\\nBot usage stats:\\n• Commands used today: 42\\n• Active users: 15\\n• Uptime: 99.9%",
            'help': "❓ **Quick Help**\\n\\nUse /help for detailed command list.\\nFor support, contact the administrator.",
            'games': "🎮 **Games**\\n\\nAvailable games:\\n• Trivia Quiz\\n• Number Guessing\\n• Word Games\\n\\nComing soon!",
            'features': "🌟 **Features**\\n\\n✅ Inline keyboards\\n✅ File handling\\n✅ Group support\\n✅ Admin tools\\n✅ Custom commands"
        }
        
        response = responses.get(data, "Unknown option selected.")
        
        await query.edit_message_text(
            text=response,
            parse_mode='Markdown'
        )
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle regular text messages."""
        message_text = update.message.text.lower()
        user = update.effective_user
        
        # Simple AI-like responses
        if any(greeting in message_text for greeting in ['hello', 'hi', 'hey']):
            await update.message.reply_text(f"Hello {user.first_name}! 👋 How can I help you today?")
        elif any(word in message_text for word in ['thanks', 'thank you']):
            await update.message.reply_text("You're welcome! 😊 Happy to help!")
        elif 'how are you' in message_text:
            await update.message.reply_text("I'm doing great! Thanks for asking. How are you?")
        elif any(word in message_text for word in ['bye', 'goodbye']):
            await update.message.reply_text("Goodbye! 👋 Have a great day!")
        elif '?' in message_text:
            await update.message.reply_text("That's an interesting question! 🤔 I'm still learning, but I'll do my best to help.")
        else:
            # Echo with some intelligence
            await update.message.reply_text(f"I received your message: \"{update.message.text}\"\\n\\nType /help to see what I can do!")
    
    async def handle_photo(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle photo messages."""
        await update.message.reply_text(
            "📷 **Photo received!**\\n\\nI can see you sent a photo. In a full implementation, I could:\\n• Analyze the image\\n• Extract text (OCR)\\n• Identify objects\\n• Generate descriptions",
            parse_mode='Markdown'
        )
    
    async def handle_document(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle document messages."""
        document = update.message.document
        file_name = document.file_name
        file_size = document.file_size
        
        await update.message.reply_text(
            f"📄 **Document received!**\\n\\n**File:** {file_name}\\n**Size:** {file_size} bytes\\n\\nI can process various file types in a full implementation.",
            parse_mode='Markdown'
        )
    
    async def setup_commands(self):
        """Setup bot commands menu."""
        commands = [
            BotCommand("start", "Start the bot"),
            BotCommand("help", "Show help message"),
            BotCommand("info", "Bot information"),
            BotCommand("ping", "Check bot response"),
            BotCommand("echo", "Echo a message"),
            BotCommand("keyboard", "Show inline keyboard"),
            BotCommand("poll", "Create a poll"),
            BotCommand("weather", "Get weather info")
        ]
        
        await self.application.bot.set_my_commands(commands)
    
    async def run(self):
        """Run the bot."""
        await self.setup_commands()
        await self.application.run_polling()

# Main execution
if __name__ == "__main__":
    try:
        bot = TelegramBot()
        asyncio.run(bot.run())
    except KeyError:
        logger.error("Bot token not found in config.json")
    except Exception as e:
        logger.error(f"Error running bot: {e}")
'''
        
        bot_file = output_path / "telegram_bot.py"
        with open(bot_file, 'w') as f:
            f.write(telegram_code)
        created_files.append(str(bot_file))
        
        # Config file
        config_data = {
            "token": "YOUR_BOT_TOKEN_HERE",
            "admin_users": [],
            "welcome_message": "Welcome to our bot!",
            "log_messages": False
        }
        config_data.update(config)
        
        config_file = output_path / "config.json"
        with open(config_file, 'w') as f:
            json.dump(config_data, f, indent=2)
        created_files.append(str(config_file))
        
        # Requirements file
        requirements = """python-telegram-bot>=20.0
python-dotenv>=1.0.0
asyncio
logging
"""
        
        req_file = output_path / "requirements.txt"
        with open(req_file, 'w') as f:
            f.write(requirements)
        created_files.append(str(req_file))
        
        return created_files
    
    def _create_email_bot(self, output_path: Path, config: Dict[str, Any]) -> List[str]:
        """Create Email automation bot files."""
        created_files = []
        
        # Email bot code
        email_code = '''import smtplib
import imaplib
import email
import json
import logging
import time
import schedule
from datetime import datetime
from email.mime.text import MimeText
from email.mime.multipart import MimeMultipart
from email.mime.base import MimeBase
from email import encoders
from pathlib import Path
import threading

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load configuration
with open('config.json', 'r') as f:
    config = json.load(f)

class EmailBot:
    def __init__(self):
        self.smtp_server = config['smtp']['server']
        self.smtp_port = config['smtp']['port']
        self.imap_server = config['imap']['server']
        self.imap_port = config['imap']['port']
        self.email_address = config['email']
        self.password = config['password']
        self.templates_dir = Path('templates')
        self.templates_dir.mkdir(exist_ok=True)
        
        self.create_default_templates()
    
    def create_default_templates(self):
        """Create default email templates."""
        templates = {
            'welcome': {
                'subject': 'Welcome to our service!',
                'body': '''
Hello {name},

Welcome to our service! We're excited to have you on board.

Here's what you can expect:
- Regular updates and news
- Exclusive offers and promotions
- 24/7 customer support

If you have any questions, feel free to reply to this email.

Best regards,
The Team
'''
            },
            'notification': {
                'subject': 'Important Notification',
                'body': '''
Hello {name},

This is an important notification regarding your account.

Details: {details}

If you have any concerns, please contact us immediately.

Best regards,
Support Team
'''
            },
            'newsletter': {
                'subject': 'Monthly Newsletter - {month}',
                'body': '''
Hello {name},

Here's your monthly newsletter for {month}!

📰 Latest News:
{news}

🎯 Featured Content:
{featured}

📊 Statistics:
{stats}

Thank you for being a valued subscriber!

Best regards,
Newsletter Team
'''
            }
        }
        
        for template_name, template_data in templates.items():
            template_file = self.templates_dir / f'{template_name}.json'
            if not template_file.exists():
                with open(template_file, 'w') as f:
                    json.dump(template_data, f, indent=2)
    
    def load_template(self, template_name):
        """Load an email template."""
        template_file = self.templates_dir / f'{template_name}.json'
        if template_file.exists():
            with open(template_file, 'r') as f:
                return json.load(f)
        return None
    
    def send_email(self, to_email, subject, body, attachments=None, template=None, template_vars=None):
        """Send an email."""
        try:
            # Use template if provided
            if template:
                template_data = self.load_template(template)
                if template_data:
                    subject = template_data['subject']
                    body = template_data['body']
                    
                    # Replace variables
                    if template_vars:
                        subject = subject.format(**template_vars)
                        body = body.format(**template_vars)
            
            # Create message
            msg = MimeMultipart()
            msg['From'] = self.email_address
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # Add body
            msg.attach(MimeText(body, 'plain'))
            
            # Add attachments
            if attachments:
                for file_path in attachments:
                    if Path(file_path).exists():
                        with open(file_path, 'rb') as attachment:
                            part = MimeBase('application', 'octet-stream')
                            part.set_payload(attachment.read())
                        
                        encoders.encode_base64(part)
                        part.add_header(
                            'Content-Disposition',
                            f'attachment; filename= {Path(file_path).name}'
                        )
                        msg.attach(part)
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.email_address, self.password)
                server.send_message(msg)
            
            logger.info(f"Email sent successfully to {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {e}")
            return False
    
    def send_bulk_email(self, recipients, subject, body, template=None, template_vars=None):
        """Send bulk emails."""
        sent_count = 0
        failed_count = 0
        
        for recipient in recipients:
            # Personalize template variables if needed
            vars_for_recipient = template_vars.copy() if template_vars else {}
            if isinstance(recipient, dict):
                email_addr = recipient['email']
                vars_for_recipient.update(recipient)
            else:
                email_addr = recipient
                vars_for_recipient['name'] = email_addr.split('@')[0]
            
            if self.send_email(email_addr, subject, body, template=template, template_vars=vars_for_recipient):
                sent_count += 1
            else:
                failed_count += 1
            
            # Add delay to avoid rate limiting
            time.sleep(1)
        
        logger.info(f"Bulk email completed: {sent_count} sent, {failed_count} failed")
        return {'sent': sent_count, 'failed': failed_count}
    
    def check_emails(self):
        """Check for new emails."""
        try:
            with imaplib.IMAP4_SSL(self.imap_server, self.imap_port) as mail:
                mail.login(self.email_address, self.password)
                mail.select('inbox')
                
                # Search for unread emails
                status, messages = mail.search(None, 'UNSEEN')
                
                if status == 'OK':
                    email_ids = messages[0].split()
                    
                    for email_id in email_ids:
                        status, msg_data = mail.fetch(email_id, '(RFC822)')
                        
                        if status == 'OK':
                            email_body = msg_data[0][1]
                            email_message = email.message_from_bytes(email_body)
                            
                            subject = email_message['Subject']
                            sender = email_message['From']
                            date = email_message['Date']
                            
                            logger.info(f"New email from {sender}: {subject}")
                            
                            # Process email (customize as needed)
                            self.process_email(email_message)
                
                return len(email_ids) if email_ids else 0
                
        except Exception as e:
            logger.error(f"Failed to check emails: {e}")
            return 0
    
    def process_email(self, email_message):
        """Process incoming email (customize as needed)."""
        subject = email_message['Subject']
        sender = email_message['From']
        
        # Auto-reply logic
        if config.get('auto_reply', {}).get('enabled', False):
            auto_reply_subject = f"Re: {subject}"
            auto_reply_body = config['auto_reply']['message']
            
            # Extract sender email
            sender_email = sender.split('<')[-1].strip('>')
            
            self.send_email(sender_email, auto_reply_subject, auto_reply_body)
            logger.info(f"Auto-reply sent to {sender_email}")
    
    def schedule_email(self, to_email, subject, body, send_time, template=None, template_vars=None):
        """Schedule an email to be sent later."""
        def send_scheduled():
            self.send_email(to_email, subject, body, template=template, template_vars=template_vars)
        
        schedule.every().day.at(send_time).do(send_scheduled)
        logger.info(f"Email scheduled for {send_time}")
    
    def run_scheduler(self):
        """Run the email scheduler."""
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    
    def start_monitoring(self):
        """Start email monitoring."""
        def monitor():
            while True:
                try:
                    new_emails = self.check_emails()
                    if new_emails > 0:
                        logger.info(f"Processed {new_emails} new emails")
                    time.sleep(config.get('check_interval', 300))  # Check every 5 minutes
                except Exception as e:
                    logger.error(f"Monitoring error: {e}")
                    time.sleep(60)
        
        monitor_thread = threading.Thread(target=monitor, daemon=True)
        monitor_thread.start()
        logger.info("Email monitoring started")
    
    def run(self):
        """Run the email bot."""
        logger.info("Starting Email Bot...")
        
        # Start monitoring if enabled
        if config.get('monitoring', {}).get('enabled', False):
            self.start_monitoring()
        
        # Start scheduler if enabled
        if config.get('scheduler', {}).get('enabled', False):
            scheduler_thread = threading.Thread(target=self.run_scheduler, daemon=True)
            scheduler_thread.start()
            logger.info("Email scheduler started")
        
        # Example usage
        if config.get('demo_mode', True):
            logger.info("Running in demo mode...")
            
            # Send welcome email
            demo_recipients = config.get('demo_recipients', [])
            if demo_recipients:
                for recipient in demo_recipients:
                    self.send_email(
                        recipient,
                        "Email Bot Test",
                        "This is a test email from the Enhanced Email Bot!",
                        template='welcome',
                        template_vars={'name': recipient.split('@')[0]}
                    )
        
        # Keep running
        try:
            while True:
                time.sleep(60)
        except KeyboardInterrupt:
            logger.info("Email bot stopped")

# Main execution
if __name__ == "__main__":
    try:
        bot = EmailBot()
        bot.run()
    except KeyError as e:
        logger.error(f"Configuration error: {e}")
    except Exception as e:
        logger.error(f"Error running email bot: {e}")
'''
        
        bot_file = output_path / "email_bot.py"
        with open(bot_file, 'w') as f:
            f.write(email_code)
        created_files.append(str(bot_file))
        
        # Config file
        config_data = {
            "email": "your_email@gmail.com",
            "password": "your_app_password",
            "smtp": {
                "server": "smtp.gmail.com",
                "port": 587
            },
            "imap": {
                "server": "imap.gmail.com",
                "port": 993
            },
            "monitoring": {
                "enabled": True
            },
            "scheduler": {
                "enabled": True
            },
            "auto_reply": {
                "enabled": False,
                "message": "Thank you for your email. We'll get back to you soon!"
            },
            "check_interval": 300,
            "demo_mode": True,
            "demo_recipients": []
        }
        config_data.update(config)
        
        config_file = output_path / "config.json"
        with open(config_file, 'w') as f:
            json.dump(config_data, f, indent=2)
        created_files.append(str(config_file))
        
        # Create templates directory
        templates_dir = output_path / "templates"
        templates_dir.mkdir(exist_ok=True)
        
        return created_files
    
    def _create_webhook_bot(self, output_path: Path, config: Dict[str, Any]) -> List[str]:
        """Create Webhook server bot files."""
        created_files = []
        
        # Webhook bot code
        webhook_code = '''from flask import Flask, request, jsonify
import json
import logging
import hashlib
import hmac
from datetime import datetime
from functools import wraps

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load configuration
with open('config.json', 'r') as f:
    config = json.load(f)

app = Flask(__name__)

class WebhookBot:
    def __init__(self):
        self.webhooks = {}
        self.secret_key = config.get('secret_key', 'your-secret-key')
        self.setup_routes()
    
    def verify_signature(self, payload, signature, secret):
        """Verify webhook signature."""
        if not signature:
            return False
        
        expected_signature = hmac.new(
            secret.encode('utf-8'),
            payload,
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(f"sha256={expected_signature}", signature)
    
    def require_signature(self, f):
        """Decorator to require valid signature."""
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if config.get('require_signature', True):
                signature = request.headers.get('X-Hub-Signature-256')
                if not self.verify_signature(request.data, signature, self.secret_key):
                    logger.warning(f"Invalid signature from {request.remote_addr}")
                    return jsonify({'error': 'Invalid signature'}), 401
            return f(*args, **kwargs)
        return decorated_function
    
    def setup_routes(self):
        """Setup webhook routes."""
        
        @app.route('/')
        def index():
            return jsonify({
                'message': 'Enhanced Webhook Bot',
                'version': '1.0',
                'endpoints': [
                    '/webhook/github',
                    '/webhook/gitlab',
                    '/webhook/generic',
                    '/webhook/custom/<name>',
                    '/status',
                    '/health'
                ]
            })
        
        @app.route('/health')
        def health():
            return jsonify({
                'status': 'healthy',
                'timestamp': datetime.utcnow().isoformat(),
                'uptime': 'running'
            })
        
        @app.route('/status')
        def status():
            return jsonify({
                'webhooks_received': len(self.webhooks),
                'last_webhook': max(self.webhooks.keys()) if self.webhooks else None,
                'config': {
                    'require_signature': config.get('require_signature', True),
                    'log_payloads': config.get('log_payloads', False)
                }
            })
        
        @app.route('/webhook/github', methods=['POST'])
        @self.require_signature
        def github_webhook():
            """Handle GitHub webhooks."""
            payload = request.json
            event_type = request.headers.get('X-GitHub-Event')
            
            logger.info(f"GitHub webhook received: {event_type}")
            
            if config.get('log_payloads', False):
                logger.info(f"Payload: {json.dumps(payload, indent=2)}")
            
            # Process different GitHub events
            if event_type == 'push':
                return self.handle_github_push(payload)
            elif event_type == 'pull_request':
                return self.handle_github_pr(payload)
            elif event_type == 'issues':
                return self.handle_github_issue(payload)
            else:
                return self.handle_generic_webhook(payload, 'github', event_type)
        
        @app.route('/webhook/gitlab', methods=['POST'])
        @self.require_signature
        def gitlab_webhook():
            """Handle GitLab webhooks."""
            payload = request.json
            event_type = request.headers.get('X-Gitlab-Event')
            
            logger.info(f"GitLab webhook received: {event_type}")
            
            if config.get('log_payloads', False):
                logger.info(f"Payload: {json.dumps(payload, indent=2)}")
            
            return self.handle_generic_webhook(payload, 'gitlab', event_type)
        
        @app.route('/webhook/generic', methods=['POST'])
        @self.require_signature
        def generic_webhook():
            """Handle generic webhooks."""
            payload = request.json or request.form.to_dict()
            
            logger.info("Generic webhook received")
            
            if config.get('log_payloads', False):
                logger.info(f"Payload: {json.dumps(payload, indent=2)}")
            
            return self.handle_generic_webhook(payload, 'generic')
        
        @app.route('/webhook/custom/<name>', methods=['POST'])
        @self.require_signature
        def custom_webhook(name):
            """Handle custom named webhooks."""
            payload = request.json or request.form.to_dict()
            
            logger.info(f"Custom webhook '{name}' received")
            
            if config.get('log_payloads', False):
                logger.info(f"Payload: {json.dumps(payload, indent=2)}")
            
            return self.handle_custom_webhook(name, payload)
    
    def handle_github_push(self, payload):
        """Handle GitHub push events."""
        repository = payload.get('repository', {}).get('name', 'unknown')
        pusher = payload.get('pusher', {}).get('name', 'unknown')
        commits = payload.get('commits', [])
        
        logger.info(f"Push to {repository} by {pusher}: {len(commits)} commits")
        
        # Custom logic for push events
        response = {
            'status': 'processed',
            'event': 'github_push',
            'repository': repository,
            'pusher': pusher,
            'commits_count': len(commits),
            'message': f'Processed push to {repository}'
        }
        
        self.store_webhook('github_push', response)
        return jsonify(response)
    
    def handle_github_pr(self, payload):
        """Handle GitHub pull request events."""
        action = payload.get('action', 'unknown')
        pr_number = payload.get('number', 0)
        repository = payload.get('repository', {}).get('name', 'unknown')
        
        logger.info(f"PR #{pr_number} {action} in {repository}")
        
        response = {
            'status': 'processed',
            'event': 'github_pr',
            'action': action,
            'pr_number': pr_number,
            'repository': repository,
            'message': f'Processed PR #{pr_number} {action}'
        }
        
        self.store_webhook('github_pr', response)
        return jsonify(response)
    
    def handle_github_issue(self, payload):
        """Handle GitHub issue events."""
        action = payload.get('action', 'unknown')
        issue_number = payload.get('issue', {}).get('number', 0)
        repository = payload.get('repository', {}).get('name', 'unknown')
        
        logger.info(f"Issue #{issue_number} {action} in {repository}")
        
        response = {
            'status': 'processed',
            'event': 'github_issue',
            'action': action,
            'issue_number': issue_number,
            'repository': repository,
            'message': f'Processed issue #{issue_number} {action}'
        }
        
        self.store_webhook('github_issue', response)
        return jsonify(response)
    
    def handle_generic_webhook(self, payload, source='generic', event_type=None):
        """Handle generic webhooks."""
        response = {
            'status': 'processed',
            'event': 'generic_webhook',
            'source': source,
            'event_type': event_type,
            'timestamp': datetime.utcnow().isoformat(),
            'payload_keys': list(payload.keys()) if isinstance(payload, dict) else [],
            'message': f'Processed {source} webhook'
        }
        
        self.store_webhook(f'{source}_generic', response)
        return jsonify(response)
    
    def handle_custom_webhook(self, name, payload):
        """Handle custom named webhooks."""
        # Custom logic based on webhook name
        custom_handlers = config.get('custom_handlers', {})
        
        if name in custom_handlers:
            handler_config = custom_handlers[name]
            logger.info(f"Using custom handler for {name}: {handler_config}")
        
        response = {
            'status': 'processed',
            'event': 'custom_webhook',
            'name': name,
            'timestamp': datetime.utcnow().isoformat(),
            'payload_keys': list(payload.keys()) if isinstance(payload, dict) else [],
            'message': f'Processed custom webhook: {name}'
        }
        
        self.store_webhook(f'custom_{name}', response)
        return jsonify(response)
    
    def store_webhook(self, webhook_type, data):
        """Store webhook data for later processing."""
        timestamp = datetime.utcnow().isoformat()
        self.webhooks[timestamp] = {
            'type': webhook_type,
            'data': data,
            'processed_at': timestamp
        }
        
        # Keep only last 100 webhooks
        if len(self.webhooks) > 100:
            oldest_key = min(self.webhooks.keys())
            del self.webhooks[oldest_key]
    
    def run(self):
        """Run the webhook server."""
        host = config.get('host', '0.0.0.0')
        port = config.get('port', 5000)
        debug = config.get('debug', False)
        
        logger.info(f"Starting webhook server on {host}:{port}")
        app.run(host=host, port=port, debug=debug)

# Global webhook bot instance
webhook_bot = WebhookBot()

# Main execution
if __name__ == "__main__":
    try:
        webhook_bot.run()
    except Exception as e:
        logger.error(f"Error running webhook bot: {e}")
'''
        
        bot_file = output_path / "webhook_bot.py"
        with open(bot_file, 'w') as f:
            f.write(webhook_code)
        created_files.append(str(bot_file))
        
        # Config file
        config_data = {
            "host": "0.0.0.0",
            "port": 5000,
            "debug": False,
            "secret_key": "your-webhook-secret-key",
            "require_signature": True,
            "log_payloads": False,
            "custom_handlers": {
                "deployment": {
                    "action": "deploy",
                    "environment": "production"
                },
                "notification": {
                    "action": "notify",
                    "channels": ["email", "slack"]
                }
            }
        }
        config_data.update(config)
        
        config_file = output_path / "config.json"
        with open(config_file, 'w') as f:
            json.dump(config_data, f, indent=2)
        created_files.append(str(config_file))
        
        return created_files
    
    def _create_social_bot(self, output_path: Path, config: Dict[str, Any]) -> List[str]:
        """Create Social Media bot files."""
        created_files = []
        
        # Social media bot code
        social_code = '''import json
import logging
import time
import requests
from datetime import datetime, timedelta
import schedule
import threading

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load configuration
with open('config.json', 'r') as f:
    config = json.load(f)

class SocialMediaBot:
    def __init__(self):
        self.platforms = config.get('platforms', {})
        self.content_queue = []
        self.posted_content = []
        self.hashtags = config.get('hashtags', [])
        
    def post_to_twitter(self, content, media_path=None):
        """Post to Twitter (X) - Demo implementation."""
        try:
            # In real implementation, use tweepy or Twitter API v2
            logger.info(f"Posting to Twitter: {content[:50]}...")
            
            # Demo response
            response = {
                'platform': 'twitter',
                'content': content,
                'media': media_path,
                'timestamp': datetime.utcnow().isoformat(),
                'status': 'posted',
                'id': f'twitter_{int(time.time())}'
            }
            
            self.posted_content.append(response)
            logger.info("Successfully posted to Twitter")
            return response
            
        except Exception as e:
            logger.error(f"Failed to post to Twitter: {e}")
            return None
    
    def post_to_facebook(self, content, media_path=None):
        """Post to Facebook - Demo implementation."""
        try:
            # In real implementation, use Facebook Graph API
            logger.info(f"Posting to Facebook: {content[:50]}...")
            
            # Demo response
            response = {
                'platform': 'facebook',
                'content': content,
                'media': media_path,
                'timestamp': datetime.utcnow().isoformat(),
                'status': 'posted',
                'id': f'facebook_{int(time.time())}'
            }
            
            self.posted_content.append(response)
            logger.info("Successfully posted to Facebook")
            return response
            
        except Exception as e:
            logger.error(f"Failed to post to Facebook: {e}")
            return None
    
    def post_to_instagram(self, content, media_path=None):
        """Post to Instagram - Demo implementation."""
        try:
            # In real implementation, use Instagram Basic Display API
            logger.info(f"Posting to Instagram: {content[:50]}...")
            
            if not media_path:
                logger.warning("Instagram posts require media")
                return None
            
            # Demo response
            response = {
                'platform': 'instagram',
                'content': content,
                'media': media_path,
                'timestamp': datetime.utcnow().isoformat(),
                'status': 'posted',
                'id': f'instagram_{int(time.time())}'
            }
            
            self.posted_content.append(response)
            logger.info("Successfully posted to Instagram")
            return response
            
        except Exception as e:
            logger.error(f"Failed to post to Instagram: {e}")
            return None
    
    def post_to_linkedin(self, content, media_path=None):
        """Post to LinkedIn - Demo implementation."""
        try:
            # In real implementation, use LinkedIn API
            logger.info(f"Posting to LinkedIn: {content[:50]}...")
            
            # Demo response
            response = {
                'platform': 'linkedin',
                'content': content,
                'media': media_path,
                'timestamp': datetime.utcnow().isoformat(),
                'status': 'posted',
                'id': f'linkedin_{int(time.time())}'
            }
            
            self.posted_content.append(response)
            logger.info("Successfully posted to LinkedIn")
            return response
            
        except Exception as e:
            logger.error(f"Failed to post to LinkedIn: {e}")
            return None
    
    def add_hashtags(self, content):
        """Add hashtags to content."""
        if self.hashtags:
            hashtag_string = ' '.join([f'#{tag}' for tag in self.hashtags])
            return f"{content}\\n\\n{hashtag_string}"
        return content
    
    def schedule_post(self, content, platforms, post_time, media_path=None):
        """Schedule a post for later."""
        post_data = {
            'content': content,
            'platforms': platforms,
            'media_path': media_path,
            'scheduled_time': post_time,
            'status': 'scheduled'
        }
        
        self.content_queue.append(post_data)
        logger.info(f"Post scheduled for {post_time}")
        
        # Schedule with the schedule library
        schedule.every().day.at(post_time).do(self.execute_scheduled_post, post_data)
    
    def execute_scheduled_post(self, post_data):
        """Execute a scheduled post."""
        content = self.add_hashtags(post_data['content'])
        platforms = post_data['platforms']
        media_path = post_data.get('media_path')
        
        results = []
        
        for platform in platforms:
            if platform == 'twitter' and 'twitter' in self.platforms:
                result = self.post_to_twitter(content, media_path)
            elif platform == 'facebook' and 'facebook' in self.platforms:
                result = self.post_to_facebook(content, media_path)
            elif platform == 'instagram' and 'instagram' in self.platforms:
                result = self.post_to_instagram(content, media_path)
            elif platform == 'linkedin' and 'linkedin' in self.platforms:
                result = self.post_to_linkedin(content, media_path)
            else:
                logger.warning(f"Platform {platform} not configured or supported")
                continue
            
            if result:
                results.append(result)
        
        # Update post status
        post_data['status'] = 'posted'
        post_data['results'] = results
        
        logger.info(f"Scheduled post executed on {len(results)} platforms")
        return results
    
    def post_now(self, content, platforms, media_path=None):
        """Post content immediately to specified platforms."""
        content = self.add_hashtags(content)
        results = []
        
        for platform in platforms:
            if platform == 'twitter' and 'twitter' in self.platforms:
                result = self.post_to_twitter(content, media_path)
            elif platform == 'facebook' and 'facebook' in self.platforms:
                result = self.post_to_facebook(content, media_path)
            elif platform == 'instagram' and 'instagram' in self.platforms:
                result = self.post_to_instagram(content, media_path)
            elif platform == 'linkedin' and 'linkedin' in self.platforms:
                result = self.post_to_linkedin(content, media_path)
            else:
                logger.warning(f"Platform {platform} not configured or supported")
                continue
            
            if result:
                results.append(result)
            
            # Add delay between posts to avoid rate limiting
            time.sleep(2)
        
        logger.info(f"Posted to {len(results)} platforms")
        return results
    
    def get_analytics(self):
        """Get posting analytics."""
        total_posts = len(self.posted_content)
        platforms_used = {}
        
        for post in self.posted_content:
            platform = post['platform']
            platforms_used[platform] = platforms_used.get(platform, 0) + 1
        
        return {
            'total_posts': total_posts,
            'platforms_used': platforms_used,
            'scheduled_posts': len([p for p in self.content_queue if p['status'] == 'scheduled']),
            'last_post': self.posted_content[-1] if self.posted_content else None
        }
    
    def run_scheduler(self):
        """Run the post scheduler."""
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    
    def demo_posts(self):
        """Create demo posts for testing."""
        demo_content = [
            "🚀 Exciting news! Our Enhanced AI Agent is now live and ready to help automate your tasks!",
            "💡 Did you know? AI automation can save you hours of work every day. Let us show you how!",
            "🎯 Focus on what matters most while our AI handles the repetitive tasks. #Productivity #AI",
            "🌟 Transform your workflow with intelligent automation. The future is here! #Innovation",
            "📊 Analytics show that businesses using AI automation are 40% more efficient. Join them today!"
        ]
        
        for i, content in enumerate(demo_content):
            # Schedule posts at different times
            post_time = (datetime.now() + timedelta(minutes=i*5)).strftime("%H:%M")
            self.schedule_post(
                content,
                ['twitter', 'facebook', 'linkedin'],
                post_time
            )
    
    def run(self):
        """Run the social media bot."""
        logger.info("Starting Social Media Bot...")
        
        # Start scheduler in background
        scheduler_thread = threading.Thread(target=self.run_scheduler, daemon=True)
        scheduler_thread.start()
        logger.info("Post scheduler started")
        
        # Demo mode
        if config.get('demo_mode', True):
            logger.info("Running in demo mode...")
            self.demo_posts()
            
            # Post one immediately for testing
            self.post_now(
                "🤖 Hello from the Enhanced AI Social Media Bot! Ready to automate your social presence!",
                ['twitter', 'facebook']
            )
        
        # Keep running
        try:
            while True:
                time.sleep(60)
                
                # Show analytics every hour
                if datetime.now().minute == 0:
                    analytics = self.get_analytics()
                    logger.info(f"Analytics: {analytics}")
                    
        except KeyboardInterrupt:
            logger.info("Social media bot stopped")

# Main execution
if __name__ == "__main__":
    try:
        bot = SocialMediaBot()
        bot.run()
    except Exception as e:
        logger.error(f"Error running social media bot: {e}")
'''
        
        bot_file = output_path / "social_bot.py"
        with open(bot_file, 'w') as f:
            f.write(social_code)
        created_files.append(str(bot_file))
        
        # Config file
        config_data = {
            "platforms": {
                "twitter": {
                    "enabled": True,
                    "api_key": "your_twitter_api_key",
                    "api_secret": "your_twitter_api_secret",
                    "access_token": "your_twitter_access_token",
                    "access_token_secret": "your_twitter_access_token_secret"
                },
                "facebook": {
                    "enabled": True,
                    "page_access_token": "your_facebook_page_access_token",
                    "page_id": "your_facebook_page_id"
                },
                "instagram": {
                    "enabled": True,
                    "access_token": "your_instagram_access_token",
                    "user_id": "your_instagram_user_id"
                },
                "linkedin": {
                    "enabled": True,
                    "access_token": "your_linkedin_access_token",
                    "person_id": "your_linkedin_person_id"
                }
            },
            "hashtags": ["AI", "Automation", "Technology", "Innovation", "Productivity"],
            "demo_mode": True,
            "post_delay": 2,
            "max_posts_per_hour": 10
        }
        config_data.update(config)
        
        config_file = output_path / "config.json"
        with open(config_file, 'w') as f:
            json.dump(config_data, f, indent=2)
        created_files.append(str(config_file))
        
        # Requirements file
        requirements = """requests>=2.28.0
schedule>=1.2.0
tweepy>=4.14.0
facebook-sdk>=3.1.0
python-dotenv>=1.0.0
"""
        
        req_file = output_path / "requirements.txt"
        with open(req_file, 'w') as f:
            f.write(requirements)
        created_files.append(str(req_file))
        
        return created_files
    
    def run_bot(self, bot_directory: str) -> ToolResult:
        """Run a bot project."""
        try:
            start_time = time.time()
            bot_path = Path(bot_directory)
            
            if not bot_path.exists():
                return ToolResult(
                    success=False,
                    error=f"Bot directory does not exist: {bot_directory}",
                    metadata={"path": str(bot_path)}
                )
            
            # Detect bot type and run accordingly
            bot_files = list(bot_path.glob("*_bot.py"))
            
            if not bot_files:
                return ToolResult(
                    success=False,
                    error="No bot files found. Expected files ending with '_bot.py'",
                    metadata={"directory": str(bot_path)}
                )
            
            bot_file = bot_files[0]  # Use first bot file found
            
            # Install requirements if they exist
            requirements_file = bot_path / "requirements.txt"
            if requirements_file.exists():
                install_result = subprocess.run(
                    ["pip3", "install", "-r", "requirements.txt"],
                    cwd=bot_path,
                    capture_output=True,
                    text=True,
                    timeout=300
                )
                
                if install_result.returncode != 0:
                    logger.warning(f"Failed to install requirements: {install_result.stderr}")
            
            # Run the bot
            process = subprocess.Popen(
                ["python3", bot_file.name],
                cwd=bot_path,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "bot_directory": str(bot_path.absolute()),
                    "bot_file": bot_file.name,
                    "process_id": process.pid,
                    "status": "running"
                },
                execution_time=execution_time,
                metadata={"operation": "run_bot", "bot_type": bot_file.stem}
            )
            
        except subprocess.TimeoutExpired:
            return ToolResult(
                success=False,
                error="Bot installation timed out",
                metadata={"timeout": 300}
            )
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to run bot: {str(e)}",
                metadata={"bot_directory": bot_directory, "error_type": type(e).__name__}
            )
    
    def send_email(self, to_email: str, subject: str, body: str, from_email: str = None, smtp_config: Dict[str, Any] = None) -> ToolResult:
        """Send an email using SMTP."""
        try:
            start_time = time.time()
            
            # Use provided config or default
            if smtp_config:
                smtp_server = smtp_config.get('server', 'smtp.gmail.com')
                smtp_port = smtp_config.get('port', 587)
                email_address = smtp_config.get('email', from_email)
                password = smtp_config.get('password')
            else:
                # Use environment variables or defaults
                smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
                smtp_port = int(os.getenv('SMTP_PORT', 587))
                email_address = from_email or os.getenv('EMAIL_ADDRESS')
                password = os.getenv('EMAIL_PASSWORD')
            
            if not email_address or not password:
                return ToolResult(
                    success=False,
                    error="Email credentials not provided. Set EMAIL_ADDRESS and EMAIL_PASSWORD environment variables or provide smtp_config.",
                    metadata={"smtp_server": smtp_server, "smtp_port": smtp_port}
                )
            
            # Create message
            msg = MimeMultipart()
            msg['From'] = email_address
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # Add body
            msg.attach(MimeText(body, 'plain'))
            
            # Send email
            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.starttls()
                server.login(email_address, password)
                server.send_message(msg)
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "to_email": to_email,
                    "from_email": email_address,
                    "subject": subject,
                    "body_length": len(body),
                    "smtp_server": smtp_server
                },
                execution_time=execution_time,
                metadata={"operation": "send_email"}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to send email: {str(e)}",
                metadata={"to_email": to_email, "error_type": type(e).__name__}
            )
    
    def list_bot_templates(self) -> ToolResult:
        """List available bot templates."""
        try:
            return ToolResult(
                success=True,
                data={
                    "templates": self.bot_templates,
                    "template_count": len(self.bot_templates)
                },
                metadata={"operation": "list_bot_templates"}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to list bot templates: {str(e)}",
                metadata={"error_type": type(e).__name__}
            )

# Global communication manager instance
communication_manager = EnhancedCommunicationManager()

# Tool function wrappers for the registry
def create_bot(bot_name: str, bot_type: str, output_directory: str = "bots", config: Dict[str, Any] = None, context: Dict[str, Any] = None) -> ToolResult:
    """Create a new bot project from template."""
    return communication_manager.create_bot_project(bot_name, bot_type, output_directory, config or {})

def run_bot(bot_directory: str, context: Dict[str, Any] = None) -> ToolResult:
    """Run a bot project."""
    return communication_manager.run_bot(bot_directory)

def send_email(to_email: str, subject: str, body: str, from_email: str = None, smtp_config: Dict[str, Any] = None, context: Dict[str, Any] = None) -> ToolResult:
    """Send an email using SMTP."""
    return communication_manager.send_email(to_email, subject, body, from_email, smtp_config)

def list_bot_templates(context: Dict[str, Any] = None) -> ToolResult:
    """List available bot templates."""
    return communication_manager.list_bot_templates()

# Enhanced tool definitions for registration
ENHANCED_TOOLS = [
    {
        "metadata": ToolMetadata(
            name="create_bot",
            description="Create a new bot project (Discord, Telegram, Email, Webhook, Social Media)",
            category=ToolCategory.COMMUNICATION,
            input_schema={
                "bot_name": "string",
                "bot_type": "string",
                "output_directory": "string",
                "config": "object"
            },
            output_schema={
                "bot_name": "string",
                "bot_type": "string",
                "output_directory": "string",
                "created_files": "array",
                "file_count": "integer"
            },
            required_params=["bot_name", "bot_type"],
            optional_params=["output_directory", "config", "context"],
            tags=["bot", "create", "discord", "telegram", "email"],
            examples=[
                {
                    "input": {"bot_name": "my_discord_bot", "bot_type": "discord"},
                    "output": {"bot_name": "my_discord_bot", "bot_type": "discord", "file_count": 3}
                }
            ],
            security_level="safe"
        ),
        "function": create_bot
    },
    {
        "metadata": ToolMetadata(
            name="run_bot",
            description="Run a bot project",
            category=ToolCategory.COMMUNICATION,
            input_schema={
                "bot_directory": "string"
            },
            output_schema={
                "bot_directory": "string",
                "bot_file": "string",
                "process_id": "integer",
                "status": "string"
            },
            required_params=["bot_directory"],
            optional_params=["context"],
            tags=["bot", "run", "execute"],
            examples=[
                {
                    "input": {"bot_directory": "bots/my_discord_bot"},
                    "output": {"bot_directory": "bots/my_discord_bot", "status": "running"}
                }
            ],
            security_level="moderate"
        ),
        "function": run_bot
    },
    {
        "metadata": ToolMetadata(
            name="send_email",
            description="Send an email using SMTP",
            category=ToolCategory.COMMUNICATION,
            input_schema={
                "to_email": "string",
                "subject": "string",
                "body": "string",
                "from_email": "string",
                "smtp_config": "object"
            },
            output_schema={
                "to_email": "string",
                "from_email": "string",
                "subject": "string",
                "body_length": "integer"
            },
            required_params=["to_email", "subject", "body"],
            optional_params=["from_email", "smtp_config", "context"],
            tags=["email", "send", "smtp", "communication"],
            examples=[
                {
                    "input": {"to_email": "user@example.com", "subject": "Test", "body": "Hello!"},
                    "output": {"to_email": "user@example.com", "subject": "Test", "body_length": 6}
                }
            ],
            security_level="moderate"
        ),
        "function": send_email
    },
    {
        "metadata": ToolMetadata(
            name="list_bot_templates",
            description="List all available bot templates",
            category=ToolCategory.COMMUNICATION,
            input_schema={},
            output_schema={
                "templates": "object",
                "template_count": "integer"
            },
            required_params=[],
            optional_params=["context"],
            tags=["bot", "template", "list"],
            examples=[
                {
                    "input": {},
                    "output": {"template_count": 5, "templates": {}}
                }
            ],
            security_level="safe"
        ),
        "function": list_bot_templates
    }
]

