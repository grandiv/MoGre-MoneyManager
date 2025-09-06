import unittest
import sys
import os

# Add src directory to path for testing
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from pattern_matcher import PatternMatcher


class TestPatternMatcher(unittest.TestCase):
    """Test cases for PatternMatcher class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.matcher = PatternMatcher()
    
    def test_income_pattern_matching(self):
        """Test income pattern recognition."""
        # Test monthly income
        text = "I make $5000 per month"
        match = self.matcher.match_pattern(text, 'income_monthly')
        self.assertIsNotNone(match)
        self.assertEqual(match.group(1), '5000')
        
        # Test yearly income
        text = "I earn $75000 per year"
        match = self.matcher.match_pattern(text, 'income_yearly')
        self.assertIsNotNone(match)
        self.assertEqual(match.group(1), '75000')
        
        # Test income with commas
        text = "I make $5,500 per month"
        match = self.matcher.match_pattern(text, 'income_monthly')
        self.assertIsNotNone(match)
        self.assertEqual(match.group(1), '5,500')
    
    def test_debt_pattern_matching(self):
        """Test debt pattern recognition."""
        # Test basic debt pattern
        text = "I have debt of $25000"
        match = self.matcher.match_pattern(text, 'debt_amount')
        self.assertIsNotNone(match)
        self.assertEqual(match.group(1), '25000')
        
        # Test debt without 'of'
        text = "debt $15,000"
        match = self.matcher.match_pattern(text, 'debt_amount')
        self.assertIsNotNone(match)
        self.assertEqual(match.group(1), '15,000')
    
    def test_extract_financial_info(self):
        """Test comprehensive financial information extraction."""
        text = "I make $6000 per month and have debt of $25000. I'm 28 years old and want to buy a house."
        
        info = self.matcher.extract_financial_info(text)
        
        # Check income extraction
        self.assertIn('income', info)
        self.assertEqual(info['income']['amount'], 6000.0)
        self.assertEqual(info['income']['period'], 'monthly')
        
        # Check debt extraction
        self.assertIn('debt', info)
        self.assertEqual(len(info['debt']), 1)
        self.assertEqual(info['debt'][0]['amount'], 25000.0)
        
        # Check age extraction
        self.assertIn('age', info)
        self.assertEqual(info['age'], 28)
        
        # Check goals extraction
        self.assertIn('goals', info)
        self.assertIn('buy house', info['goals'])
    
    def test_intent_identification(self):
        """Test intent identification from user messages."""
        # Test savings advice intent
        text = "How much should I save each month?"
        intents = self.matcher.identify_intent(text)
        self.assertIn('savings_advice', intents)
        
        # Test debt help intent
        text = "help pay off my debt"  # Use exact pattern from implementation
        intents = self.matcher.identify_intent(text)
        self.assertIn('debt_help', intents)
        
        # Test investment advice intent
        text = "I need investment advice for retirement"
        intents = self.matcher.identify_intent(text)
        self.assertIn('investment_advice', intents)
    
    def test_amount_parsing(self):
        """Test amount parsing with different formats."""
        # Test parsing amounts with commas
        amount = self.matcher._parse_amount("5,000")
        self.assertEqual(amount, 5000.0)
        
        # Test parsing amounts with decimals
        amount = self.matcher._parse_amount("5,500.50")
        self.assertEqual(amount, 5500.50)
        
        # Test parsing simple amounts
        amount = self.matcher._parse_amount("1000")
        self.assertEqual(amount, 1000.0)
    
    def test_pattern_edge_cases(self):
        """Test edge cases in pattern matching."""
        # Test empty text
        info = self.matcher.extract_financial_info("")
        self.assertEqual(info, {})
        
        # Test text with no financial information
        text = "Hello, how are you today?"
        info = self.matcher.extract_financial_info(text)
        self.assertEqual(info, {})
        
        # Test case insensitive matching
        text = "I MAKE $5000 PER MONTH"
        match = self.matcher.match_pattern(text, 'income_monthly')
        self.assertIsNotNone(match)


if __name__ == '__main__':
    unittest.main()
