import unittest
import sys
import os

# Add src directory to path for testing
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from cli_bot import main, demo_conversation
from financial_bot import FinancialBot


class TestCLIBot(unittest.TestCase):
    """Test cases for CLI bot functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.bot = FinancialBot()
    
    def test_demo_conversation_execution(self):
        """Test that demo conversation runs without errors."""
        try:
            # Capture stdout to avoid cluttering test output
            import io
            import contextlib
            
            f = io.StringIO()
            with contextlib.redirect_stdout(f):
                demo_conversation()
            
            output = f.getvalue()
            # Demo should produce output
            self.assertTrue(len(output) > 0)
            self.assertIn("Demo", output)
            
        except Exception as e:
            self.fail(f"Demo conversation failed with exception: {e}")
    
    def test_bot_responses_in_demo(self):
        """Test that bot provides meaningful responses in demo scenarios."""
        bot = FinancialBot()
        user_id = "demo_test"
        
        # Simulate demo conversation steps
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
        
        responses = []
        for user_input in demo_inputs:
            response = bot.process_message(user_input, user_id)
            responses.append(response)
        
        # Verify we got responses for all inputs
        self.assertEqual(len(responses), len(demo_inputs))
        
        # Verify responses are substantial (not just acknowledgments)
        substantial_responses = [r for r in responses if len(r) > 50]
        self.assertGreater(len(substantial_responses), 5)
        
        # Verify financial advice is included
        all_responses = ' '.join(responses).lower()
        financial_keywords = ['save', 'invest', 'debt', 'budget', 'retirement', 'emergency']
        found_keywords = [keyword for keyword in financial_keywords if keyword in all_responses]
        self.assertGreater(len(found_keywords), 3)
    
    def test_cli_conversation_flow(self):
        """Test typical CLI conversation flow."""
        bot = FinancialBot()
        user_id = "cli_test"
        
        # Test greeting
        response = bot.process_message("Hello", user_id)
        self.assertIn("financial", response.lower())
        
        # Test income input
        response = bot.process_message("I make $5000 per month", user_id)
        self.assertIn("5,000", response)
        
        # Test advice request
        response = bot.process_message("How should I budget this?", user_id)
        self.assertTrue(len(response) > 30)
        
        # Test goodbye
        response = bot.process_message("Thanks, goodbye!", user_id)
        self.assertTrue(any(word in response.lower() for word in ['goodbye', 'thanks', 'take care']))
    
    def test_error_handling_in_cli(self):
        """Test error handling for edge cases."""
        bot = FinancialBot()
        user_id = "error_test"
        
        # Test with unusual input
        unusual_inputs = [
            "",  # Empty string
            "   ",  # Whitespace only
            "I make $-5000 per month",  # Negative income
            "My debt is $999999999999",  # Very large number
            "I'm -5 years old",  # Invalid age
        ]
        
        for input_text in unusual_inputs:
            try:
                response = bot.process_message(input_text, user_id)
                # Should always get some response
                self.assertIsInstance(response, str)
                self.assertTrue(len(response) > 0)
            except Exception as e:
                self.fail(f"Bot failed on input '{input_text}' with error: {e}")
    
    def test_help_command_simulation(self):
        """Test help functionality."""
        bot = FinancialBot()
        user_id = "help_test"
        
        help_inputs = ["help", "what can you do", "how do you work"]
        
        for help_input in help_inputs:
            response = bot.process_message(help_input, user_id)
            # Help responses should be informative
            self.assertGreater(len(response), 100)
            self.assertTrue(any(keyword in response.lower() for keyword in ['help', 'can', 'advice', 'financial']))
    
    def test_state_persistence_across_messages(self):
        """Test that bot maintains state across multiple messages."""
        bot = FinancialBot()
        user_id = "persistence_test"
        
        # Send income information
        bot.process_message("I make $4000 per month", user_id)
        
        # Send expenses information in separate message
        bot.process_message("I spend $3000 per month", user_id)
        
        # Ask for advice - should use both pieces of information
        response = bot.process_message("What's my savings rate?", user_id)
        
        # Check that bot has access to both income and expenses
        user_data = bot.get_user_summary(user_id)
        profile = user_data['profile']
        
        self.assertIn('monthly_income', profile)
        self.assertEqual(profile['monthly_income'], 4000)
        
        # Response should reference the savings calculation
        self.assertTrue(any(keyword in response.lower() for keyword in ['save', 'rate', 'percent', '%']))


if __name__ == '__main__':
    unittest.main()
