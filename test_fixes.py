#!/usr/bin/env python3
"""
Test script to verify the fixes for repetitive questions and transaction tracking.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from financial_bot import FinancialBot

def test_repetitive_questions():
    """Test that the bot doesn't ask the same question repeatedly."""
    print("=== Testing Repetitive Questions Fix ===")
    
    bot = FinancialBot()
    user_id = "test_user_123"
    
    # Simulate multiple interactions
    responses = []
    
    # First interaction
    response1 = bot.process_message("I want to save money", user_id)
    responses.append(response1)
    print(f"Response 1: {response1[:100]}...")
    
    # Second interaction 
    response2 = bot.process_message("I make $5000 per month", user_id)
    responses.append(response2)
    print(f"Response 2: {response2[:100]}...")
    
    # Third interaction
    response3 = bot.process_message("I have $2000 in debt", user_id)
    responses.append(response3)
    print(f"Response 3: {response3[:100]}...")
    
    # Check that responses don't contain identical questions
    questions = []
    for response in responses:
        lines = response.split('\n')
        for line in lines:
            if '?' in line:
                questions.append(line.strip())
    
    unique_questions = set(questions)
    print(f"Total questions asked: {len(questions)}")
    print(f"Unique questions: {len(unique_questions)}")
    
    if len(unique_questions) < len(questions):
        print("❌ ISSUE: Some questions were repeated")
        for q in questions:
            print(f"  - {q}")
    else:
        print("✅ SUCCESS: No repeated questions detected")
    
    return len(unique_questions) == len(questions)

def test_transaction_tracking():
    """Test the new transaction tracking functionality."""
    print("\n=== Testing Transaction Tracking ===")
    
    bot = FinancialBot()
    user_id = "test_user_456"
    
    # Test expense tracking
    response1 = bot.process_message("I spent $50 on groceries", user_id)
    print(f"Expense tracking: {response1[:100]}...")
    
    # Test savings tracking
    response2 = bot.process_message("I saved $200 for vacation", user_id)
    print(f"Savings tracking: {response2[:100]}...")
    
    # Test income tracking
    response3 = bot.process_message("I earned $1000 from freelancing", user_id)
    print(f"Income tracking: {response3[:100]}...")
    
    # Test summary
    response4 = bot.process_message("show my financial summary", user_id)
    print(f"Summary: {response4[:200]}...")
    
    # Check that transactions are being tracked
    user_profile = bot.user_data.get(user_id, {})
    transactions = user_profile.get('transactions', [])
    total_saved = user_profile.get('total_saved', 0)
    total_spent = user_profile.get('total_spent', 0)
    
    print(f"Transactions recorded: {len(transactions)}")
    print(f"Total saved: ${total_saved}")
    print(f"Total spent: ${total_spent}")
    
    success = (
        len(transactions) >= 3 and  # At least 3 transactions
        total_saved > 0 and         # Some savings tracked
        total_spent > 0 and         # Some expenses tracked
        "💰" in response4 or "💳" in response4  # Summary contains emojis
    )
    
    if success:
        print("✅ SUCCESS: Transaction tracking working correctly")
    else:
        print("❌ ISSUE: Transaction tracking not working properly")
    
    return success

def main():
    """Run all tests."""
    print("Testing Financial Bot Fixes\n")
    
    test1_passed = test_repetitive_questions()
    test2_passed = test_transaction_tracking()
    
    print(f"\n=== Test Results ===")
    print(f"Repetitive Questions Fix: {'✅ PASSED' if test1_passed else '❌ FAILED'}")
    print(f"Transaction Tracking: {'✅ PASSED' if test2_passed else '❌ FAILED'}")
    
    if test1_passed and test2_passed:
        print("\n🎉 All tests passed! The fixes are working correctly.")
        return 0
    else:
        print("\n⚠️ Some tests failed. Please check the implementation.")
        return 1

if __name__ == "__main__":
    exit(main())
