#!/usr/bin/env python3
"""
Demo of the new transaction tracking functionality.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from financial_bot import FinancialBot

def demo_transaction_tracking():
    """Demonstrate the new transaction tracking features."""
    print("🏦 MoGre Financial Bot - Transaction Tracking Demo")
    print("="*50)
    
    bot = FinancialBot()
    user_id = "demo_user"
    
    # Demo conversation showing transaction tracking
    interactions = [
        ("I spent $75 on groceries", "Track an expense"),
        ("I saved $300 for vacation", "Track savings"),
        ("I earned $500 from freelancing", "Track income"),
        ("I spent $40 on gas", "Track another expense"),
        ("I saved $150 for emergency fund", "Track more savings"),
        ("show my financial summary", "View summary"),
    ]
    
    for user_input, description in interactions:
        print(f"\n📝 {description}:")
        print(f"You: {user_input}")
        
        response = bot.process_message(user_input, user_id)
        print(f"Bot: {response}")
        print("-" * 50)
    
    print("\n✅ Demo completed! The bot can now:")
    print("• Track expenses with categories")
    print("• Track savings with goals")
    print("• Track income sources")
    print("• Provide comprehensive financial summaries")
    print("• Avoid asking repetitive questions")

if __name__ == "__main__":
    demo_transaction_tracking()
