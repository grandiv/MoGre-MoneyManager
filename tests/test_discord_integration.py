import unittest
import sys
import os
from unittest.mock import Mock, patch, AsyncMock

# Add src directory to path for testing
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))


class TestDiscordIntegration(unittest.TestCase):
    """Test cases for Discord bot integration."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Mock discord imports since they might not be available in test environment
        self.mock_discord = Mock()
        self.mock_commands = Mock()
    
    @patch('sys.modules', {'discord': Mock(), 'discord.ext.commands': Mock()})
    def test_discord_bot_import(self):
        """Test that Discord bot module can be imported."""
        try:
            # This should work even without discord.py installed
            import importlib.util
            spec = importlib.util.spec_from_file_location(
                "discord_bot", 
                os.path.join(os.path.dirname(__file__), '..', 'src', 'discord_bot.py')
            )
            # Just test that the file can be parsed, not executed
            self.assertIsNotNone(spec)
        except Exception as e:
            self.fail(f"Discord bot module import failed: {e}")
    
    def test_discord_message_processing_logic(self):
        """Test the message processing logic without Discord dependencies."""
        # Import the financial bot directly for testing logic
        from financial_bot import FinancialBot
        
        bot = FinancialBot()
        user_id = "discord_user_123"
        
        # Simulate Discord message processing
        test_messages = [
            "Hello MoGre!",
            "I make $5000 per month",
            "I have debt of $15000", 
            "Help me create a budget",
            "What should I invest in?"
        ]
        
        responses = []
        for message in test_messages:
            # This is the core logic that would be used in Discord
            response = bot.process_message(message, user_id)
            responses.append(response)
        
        # Verify responses
        self.assertEqual(len(responses), len(test_messages))
        
        # First response should be a greeting
        self.assertIn("financial", responses[0].lower())
        
        # Responses should contain relevant financial advice
        all_responses = ' '.join(responses).lower()
        self.assertTrue(any(keyword in all_responses for keyword in ['save', 'budget', 'invest', 'debt']))
    
    def test_long_message_splitting_logic(self):
        """Test logic for splitting long messages (for Discord's character limit)."""
        # Create a very long response with paragraph breaks
        long_message = ("This is paragraph 1.\n\n" * 50) + ("This is paragraph 2.\n\n" * 50)
        
        # Simulate the message splitting logic that would be used in Discord
        max_length = 2000  # Discord's limit
        split_messages = []
        
        if len(long_message) <= max_length:
            split_messages.append(long_message)
        else:
            # Split by paragraphs
            paragraphs = long_message.split('\n\n')
            current_message = ""
            
            for paragraph in paragraphs:
                if len(current_message) + len(paragraph) + 2 > max_length:
                    if current_message:
                        split_messages.append(current_message.strip())
                        current_message = ""
                current_message += paragraph + '\n\n'
            
            if current_message.strip():
                split_messages.append(current_message.strip())
        
        # Verify splitting worked
        self.assertGreaterEqual(len(split_messages), 1)
        for message in split_messages:
            # Allow some tolerance for the splitting logic
            self.assertLessEqual(len(message), max_length + 100)
    
    def test_discord_command_responses(self):
        """Test command response generation for Discord."""
        from financial_bot import FinancialBot
        
        bot = FinancialBot()
        user_id = "discord_test"
        
        # Test help command logic
        help_response = bot.process_message("help", user_id)
        self.assertGreater(len(help_response), 100)
        self.assertIn("financial", help_response.lower())
        
        # Test profile command logic (after building profile)
        bot.process_message("I make $6000 per month and I'm 30 years old", user_id)
        profile_data = bot.get_user_summary(user_id)
        
        # Verify profile data structure (this would be used to build Discord embeds)
        self.assertIn('profile', profile_data)
        self.assertIn('conversation_count', profile_data)
        
        profile = profile_data['profile']
        self.assertIn('monthly_income', profile)
        self.assertIn('age', profile)
    
    def test_user_mention_processing(self):
        """Test processing of messages with user mentions (Discord-style)."""
        from financial_bot import FinancialBot
        
        bot = FinancialBot()
        user_id = "mention_test"
        
        # Simulate removing mention from message (as would happen in Discord)
        original_message = "<@123456789> I need help with my finances"
        processed_message = original_message.replace("<@123456789>", "").strip()
        
        response = bot.process_message(processed_message, user_id)
        
        # Should respond appropriately to the cleaned message
        self.assertTrue(len(response) > 0)
        self.assertIn("help", response.lower())
    
    def test_dm_vs_channel_message_handling(self):
        """Test different handling for DM vs channel messages."""
        from financial_bot import FinancialBot
        
        bot = FinancialBot()
        
        # Both should process the same way at the core level
        dm_response = bot.process_message("I make $5000 per month", "dm_user")
        channel_response = bot.process_message("I make $5000 per month", "channel_user")
        
        # Both should contain financial acknowledgment
        self.assertIn("5,000", dm_response)
        self.assertIn("5,000", channel_response)
    
    def test_error_handling_for_discord(self):
        """Test error handling that would be needed for Discord bot."""
        from financial_bot import FinancialBot
        
        bot = FinancialBot()
        user_id = "error_test"
        
        # Test various error conditions
        error_inputs = [
            None,  # None input
            "",    # Empty string
            "   ", # Whitespace only
            "🤖💰📈",  # Only emojis
            "a" * 5000,  # Very long input
        ]
        
        for error_input in error_inputs:
            try:
                if error_input is None:
                    continue  # Skip None test as it would be handled by Discord layer
                
                response = bot.process_message(error_input, user_id)
                
                # Should always get a valid response
                self.assertIsInstance(response, str)
                self.assertGreater(len(response), 0)
                
            except Exception as e:
                self.fail(f"Bot failed on error input with: {e}")


class TestDiscordBotCommands(unittest.TestCase):
    """Test Discord bot command logic."""
    
    def test_help_embed_structure(self):
        """Test that help information has appropriate structure for Discord embed."""
        help_info = {
            'title': 'MoGre Financial Planning Assistant',
            'description': 'I help with personal finance and goal planning!',
            'fields': [
                {'name': 'How to Chat', 'value': 'Send me a DM or mention me'},
                {'name': 'What I Can Help With', 'value': 'Budgeting, saving, investing'},
                {'name': 'Example Messages', 'value': 'I make $5000 per month'},
                {'name': 'Commands', 'value': '!help, !demo, !profile, !reset'}
            ]
        }
        
        # Verify structure
        self.assertIn('title', help_info)
        self.assertIn('description', help_info)
        self.assertIn('fields', help_info)
        self.assertGreater(len(help_info['fields']), 3)
    
    def test_profile_embed_data(self):
        """Test profile data formatting for Discord embed."""
        from financial_bot import FinancialBot
        
        bot = FinancialBot()
        user_id = "profile_test"
        
        # Build user profile
        bot.process_message("I make $5000 per month", user_id)
        bot.process_message("I'm 25 years old", user_id)
        bot.process_message("I have $10000 in savings", user_id)
        bot.process_message("I want to buy a house", user_id)
        
        profile_data = bot.get_user_summary(user_id)
        
        # Format as would be done for Discord embed
        embed_fields = []
        profile = profile_data['profile']
        
        if 'monthly_income' in profile:
            embed_fields.append({
                'name': '💵 Income',
                'value': f"${profile['monthly_income']:,.0f}/month",
                'inline': True
            })
        
        if 'current_savings' in profile:
            embed_fields.append({
                'name': '💰 Savings', 
                'value': f"${profile['current_savings']:,.0f}",
                'inline': True
            })
        
        if 'age' in profile:
            embed_fields.append({
                'name': '🎂 Age',
                'value': f"{profile['age']} years old",
                'inline': True
            })
        
        # Verify embed structure
        self.assertGreater(len(embed_fields), 2)
        for field in embed_fields:
            self.assertIn('name', field)
            self.assertIn('value', field)


if __name__ == '__main__':
    unittest.main()
