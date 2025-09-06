#!/usr/bin/env python3
"""
Discord bot integration for MoGre Financial Planning Assistant.
"""

import os
import logging
import asyncio
import sys
from typing import Optional

import discord
from discord.ext import commands
from dotenv import load_dotenv

# Add src directory to path
sys.path.insert(0, os.path.dirname(__file__))

from financial_bot import FinancialBot


# Load environment variables
load_dotenv()

# Bot configuration
TOKEN = os.getenv('DISCORD_TOKEN')
PREFIX = os.getenv('BOT_PREFIX', '!')
BOT_NAME = os.getenv('BOT_NAME', 'MoGre Financial Assistant')

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/discord_bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Create bot instances
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix=PREFIX, intents=intents, help_command=None)
financial_bot = FinancialBot(BOT_NAME)


@bot.event
async def on_ready():
    """Called when the bot is ready."""
    logger.info(f'{bot.user} has connected to Discord!')
    print(f'🤖 {bot.user} is now online and ready to help with financial planning!')
    
    # Set bot status
    activity = discord.Activity(
        type=discord.ActivityType.watching, 
        name="your financial goals 💰"
    )
    await bot.change_presence(activity=activity)


@bot.event
async def on_message(message):
    """Handle incoming messages."""
    
    # Ignore messages from the bot itself
    if message.author == bot.user:
        return
    
    # Process commands first
    await bot.process_commands(message)
    
    # If message is a DM or mentions the bot, process it
    if isinstance(message.channel, discord.DMChannel) or bot.user in message.mentions:
        # Remove bot mention from message
        content = message.content
        if bot.user in message.mentions:
            content = content.replace(f'<@{bot.user.id}>', '').strip()
            content = content.replace(f'<@!{bot.user.id}>', '').strip()
        
        if content:  # Only process non-empty messages
            # Show typing indicator
            async with message.channel.typing():
                # Process the message
                user_id = str(message.author.id)
                response = financial_bot.process_message(content, user_id)
                
                # Split long responses
                await send_long_message(message.channel, response)


@bot.command(name='help')
async def help_command(ctx):
    """Show help information."""
    
    embed = discord.Embed(
        title="🏦 MoGre Financial Planning Assistant",
        description="I'm here to help you with personal finance and goal planning!",
        color=0x00ff00
    )
    
    embed.add_field(
        name="💬 How to Chat",
        value=(
            "• Send me a DM for private financial advice\n"
            "• Mention me in any channel: @MoGre Financial Assistant\n"
            "• Use natural language - just tell me about your finances!"
        ),
        inline=False
    )
    
    embed.add_field(
        name="💰 What I Can Help With",
        value=(
            "• Budgeting and saving strategies\n"
            "• Debt management and payoff plans\n"
            "• Investment advice and projections\n"
            "• Retirement planning\n"
            "• Goal setting and financial planning"
        ),
        inline=False
    )
    
    embed.add_field(
        name="📝 Example Messages",
        value=(
            "• 'I make $5000 per month'\n"
            "• 'I have debt of $25000'\n"
            "• 'How much should I save for retirement?'\n"
            "• 'I want to buy a house'\n"
            "• 'Help me create a budget'"
        ),
        inline=False
    )
    
    embed.add_field(
        name="🔧 Commands",
        value=(
            f"`{PREFIX}help` - Show this help message\n"
            f"`{PREFIX}demo` - See a demo conversation\n"
            f"`{PREFIX}profile` - View your financial profile\n"
            f"`{PREFIX}reset` - Reset your saved data\n"
            f"`{PREFIX}track <amount> <category>` - Track an expense\n"
            f"`{PREFIX}save <amount> <category>` - Track savings\n"
            f"`{PREFIX}earn <amount> <category>` - Track income\n"
            f"`{PREFIX}summary` - View transaction summary"
        ),
        inline=False
    )
    
    embed.add_field(
        name="💳 Transaction Examples",
        value=(
            f"`{PREFIX}track 50 groceries` - Track $50 spent on groceries\n"
            f"`{PREFIX}save 200 vacation` - Save $200 for vacation\n"
            f"`{PREFIX}earn 1000 freelancing` - Earned $1000 from freelancing\n"
            f"`{PREFIX}summary` - Show all tracked transactions"
        ),
        inline=False
    )
    
    embed.set_footer(text="Your privacy is important - financial data is only stored during your session")
    
    await ctx.send(embed=embed)


@bot.command(name='demo')
async def demo_command(ctx):
    """Show a demo conversation."""
    
    embed = discord.Embed(
        title="🎬 Demo Conversation",
        description="Here's an example of how to chat with me:",
        color=0x0099ff
    )
    
    demo_conversation = [
        ("User", "Hello! I need help with my finances."),
        ("Bot", "Hello! I'm MoGre Financial Assistant. I'm here to help you with budgeting, saving, investing, and financial planning. What's on your mind?"),
        ("User", "I make $6000 per month but I'm not saving much."),
        ("Bot", "Got it! You earn $6,000 per month. To give you specific savings advice, what are your typical monthly expenses?"),
        ("User", "I spend about $4500 per month on everything."),
        ("Bot", "Based on your monthly income of $6,000 and expenses of $4,500, you have $1,500 available for savings (25% savings rate - excellent!). Here's my recommendation:\n\n🚨 Emergency Fund: Save $600/month (Target: $27,000)\n🏖️ Retirement: Save $900/month (15% of income)")
    ]
    
    conversation_text = ""
    for speaker, message in demo_conversation:
        conversation_text += f"**{speaker}:** {message}\n\n"
    
    embed.description = conversation_text
    embed.set_footer(text="Try starting your own conversation by messaging me!")
    
    await ctx.send(embed=embed)


@bot.command(name='profile')
async def profile_command(ctx):
    """Show user's financial profile."""
    
    user_id = str(ctx.author.id)
    profile_data = financial_bot.get_user_summary(user_id)
    
    if not profile_data or not profile_data.get('profile'):
        embed = discord.Embed(
            title="📊 Your Financial Profile",
            description="You haven't shared any financial information with me yet. Start a conversation to build your profile!",
            color=0xffaa00
        )
    else:
        embed = discord.Embed(
            title="📊 Your Financial Profile",
            color=0x00ff00
        )
        
        profile = profile_data['profile']
        
        # Income information
        if 'monthly_income' in profile:
            embed.add_field(
                name="💵 Income",
                value=f"${profile['monthly_income']:,.0f}/month",
                inline=True
            )
        
        # Savings information
        if 'current_savings' in profile:
            embed.add_field(
                name="💰 Savings",
                value=f"${profile['current_savings']:,.0f}",
                inline=True
            )
        
        # Age
        if 'age' in profile:
            embed.add_field(
                name="🎂 Age",
                value=f"{profile['age']} years old",
                inline=True
            )
        
        # Goals
        if profile_data.get('goals'):
            goals_text = '\n'.join(f"• {goal.title()}" for goal in profile_data['goals'])
            embed.add_field(
                name="🎯 Goals",
                value=goals_text,
                inline=False
            )
        
        # Risk tolerance
        if 'risk_tolerance' in profile:
            embed.add_field(
                name="📈 Risk Tolerance",
                value=profile['risk_tolerance'].title(),
                inline=True
            )
        
        embed.set_footer(text=f"Conversations: {profile_data.get('conversation_count', 0)}")
    
    await ctx.send(embed=embed)


@bot.command(name='reset')
async def reset_command(ctx):
    """Reset user's saved financial data."""
    
    user_id = str(ctx.author.id)
    financial_bot.reset_user_data(user_id)
    
    embed = discord.Embed(
        title="🔄 Data Reset",
        description="Your financial profile has been reset. You can start fresh with a new conversation!",
        color=0xff6600
    )
    
    await ctx.send(embed=embed)


@bot.command(name='track', aliases=['t'])
async def track_expense(ctx, amount: float, *, category: str = "general"):
    """Track an expense: !track 50 groceries"""
    user_input = f"I spent ${amount} on {category}"
    response = financial_bot.process_message(user_input, str(ctx.author.id))
    await send_long_message(ctx.channel, response)


@bot.command(name='save', aliases=['s'])
async def track_savings(ctx, amount: float, *, category: str = "general"):
    """Track savings: !save 200 vacation"""
    user_input = f"I saved ${amount} for {category}"
    response = financial_bot.process_message(user_input, str(ctx.author.id))
    await send_long_message(ctx.channel, response)


@bot.command(name='earn', aliases=['e'])
async def track_income(ctx, amount: float, *, category: str = "work"):
    """Track income: !earn 1000 freelancing"""
    user_input = f"I earned ${amount} from {category}"
    response = financial_bot.process_message(user_input, str(ctx.author.id))
    await send_long_message(ctx.channel, response)


@bot.command(name='summary', aliases=['sum'])
async def financial_summary(ctx):
    """Show financial tracking summary"""
    user_input = "show my financial summary"
    response = financial_bot.process_message(user_input, str(ctx.author.id))
    await send_long_message(ctx.channel, response)


async def send_long_message(channel, message: str, max_length: int = 2000):
    """Send a long message by splitting it into multiple parts."""
    
    if len(message) <= max_length:
        await channel.send(message)
        return
    
    # Split by paragraphs first
    paragraphs = message.split('\n\n')
    current_message = ""
    
    for paragraph in paragraphs:
        # If adding this paragraph would exceed limit, send current message
        if len(current_message) + len(paragraph) + 2 > max_length:
            if current_message:
                await channel.send(current_message.strip())
                current_message = ""
        
        # If single paragraph is too long, split by lines
        if len(paragraph) > max_length:
            lines = paragraph.split('\n')
            for line in lines:
                if len(current_message) + len(line) + 1 > max_length:
                    if current_message:
                        await channel.send(current_message.strip())
                        current_message = ""
                current_message += line + '\n'
        else:
            current_message += paragraph + '\n\n'
    
    # Send remaining message
    if current_message.strip():
        await channel.send(current_message.strip())


@bot.event
async def on_command_error(ctx, error):
    """Handle command errors."""
    
    if isinstance(error, commands.CommandNotFound):
        # Ignore unknown commands
        return
    
    logger.error(f"Command error: {error}")
    
    embed = discord.Embed(
        title="❌ Error",
        description="Sorry, something went wrong. Please try again or use `!help` for assistance.",
        color=0xff0000
    )
    
    await ctx.send(embed=embed)


def main():
    """Main function to run the Discord bot."""
    
    if not TOKEN:
        print("❌ Error: DISCORD_TOKEN not found in environment variables.")
        print("Please create a .env file with your Discord bot token.")
        print("See .env.example for the required format.")
        return
    
    try:
        # Create logs directory if it doesn't exist
        os.makedirs('logs', exist_ok=True)
        
        print("🚀 Starting MoGre Financial Assistant Discord Bot...")
        bot.run(TOKEN)
        
    except discord.LoginFailure:
        print("❌ Error: Invalid Discord token. Please check your .env file.")
    except Exception as e:
        logger.error(f"Failed to start bot: {e}")
        print(f"❌ Error starting bot: {e}")


if __name__ == "__main__":
    main()
