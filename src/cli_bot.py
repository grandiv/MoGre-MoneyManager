#!/usr/bin/env python3
"""
CLI interface for the MoGre Financial Planning Assistant.
Run this for interactive command-line conversations with the bot.
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

from financial_bot import FinancialBot


def main():
    """Main CLI loop for the financial bot."""
    
    # Create bot instance
    bot = FinancialBot()
    
    print("=" * 60)
    print("🏦 Welcome to MoGre Financial Planning Assistant! 🏦")
    print("=" * 60)
    print("Type 'quit', 'exit', or 'bye' to end the conversation.")
    print("Type 'help' to see what I can do.")
    print("=" * 60)
    print()
    
    # Main conversation loop
    user_id = "cli_user"
    
    try:
        while True:
            # Get user input
            user_input = input("You: ").strip()
            
            # Check for exit commands
            if user_input.lower() in ['quit', 'exit', 'bye', 'goodbye']:
                response = bot.process_message(user_input, user_id)
                print(f"\n{bot.name}: {response}")
                break
            
            # Skip empty input
            if not user_input:
                continue
            
            # Process message and get response
            response = bot.process_message(user_input, user_id)
            
            # Display response
            print(f"\n{bot.name}: {response}")
            print()
            
    except KeyboardInterrupt:
        print(f"\n\n{bot.name}: Thanks for using MoGre Financial Assistant! Have a great day!")
    except Exception as e:
        print(f"\nAn error occurred: {e}")
        print("Please try again or contact support.")


def demo_conversation():
    """Run a demo conversation to showcase bot capabilities."""
    
    bot = FinancialBot()
    user_id = "demo_user"
    
    print("=" * 60)
    print("🎬 DEMO CONVERSATION")
    print("=" * 60)
    
    demo_inputs = [
        "Hello!",
        "I make $75000 per year",
        "I have debt of $25000",
        "I want to buy a house and save for retirement",
        "I'm 28 years old",
        "How much should I save each month?",
        "What about investing?",
        "Thank you for the help!"
    ]
    
    for user_input in demo_inputs:
        print(f"\nUser: {user_input}")
        response = bot.process_message(user_input, user_id)
        print(f"{bot.name}: {response}")
        print("-" * 40)
    
    print("\n🎬 Demo completed!")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="MoGre Financial Planning Assistant CLI")
    parser.add_argument("--demo", action="store_true", help="Run demo conversation")
    
    args = parser.parse_args()
    
    if args.demo:
        demo_conversation()
    else:
        main()
