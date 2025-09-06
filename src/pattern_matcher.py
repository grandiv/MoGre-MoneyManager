import re
from typing import Dict, List, Tuple, Optional


class PatternMatcher:
    """Handles regex pattern matching for financial conversations."""
    
    def __init__(self):
        self.patterns = {
            # Income patterns
            'income_monthly': r'(?:i )?(?:make|earn) \$?(\d+(?:,\d{3})*(?:\.\d{2})?)(?: per)? month',
            'income_yearly': r'(?:i )?(?:make|earn) \$?(\d+(?:,\d{3})*(?:\.\d{2})?)(?: per)? year',
            'income_weekly': r'(?:i )?(?:make|earn) \$?(\d+(?:,\d{3})*(?:\.\d{2})?)(?: per)? week',
            'income_general': r'(?:i )?(?:make|earn) \$?(\d+(?:,\d{3})*(?:\.\d{2})?)(?: per)? (year|month|week)',
            
            # Debt patterns
            'debt_amount': r'debt (?:of )?\$?(\d+(?:,\d{3})*)',
            'credit_card_debt': r'credit card debt (?:of )?\$?(\d+(?:,\d{3})*)',
            'student_loan': r'student loan(?:s)? (?:of )?\$?(\d+(?:,\d{3})*)',
            'mortgage': r'mortgage (?:of )?\$?(\d+(?:,\d{3})*)',
            
            # Savings patterns
            'current_savings': r'(?:i have|have) \$?(\d+(?:,\d{3})*(?:\.\d{2})?) (?:in )?savings',
            'want_to_save': r'(?:want to|need to) save \$?(\d+(?:,\d{3})*(?:\.\d{2})?)',
            'emergency_fund': r'emergency fund (?:of )?\$?(\d+(?:,\d{3})*)',
            
            # Investment patterns
            'investment_amount': r'(?:want to|can) invest \$?(\d+(?:,\d{3})*(?:\.\d{2})?)',
            'retirement_planning': r'(?:retirement|retire|401k|ira)',
            'investment_timeline': r'(?:in|for) (\d+) years?',
            
            # Age and life stage patterns
            'age': r'(?:i am|i\'m) (\d+)(?: years old)?',
            'life_stage': r'(?:just graduated|married|divorced|new parent|retired|student)',
            
            # Goals patterns
            'buy_house': r'(?:buy|purchase) (?:a )?house',
            'buy_car': r'(?:buy|purchase) (?:a )?car',
            'vacation': r'(?:vacation|travel|trip)',
            'education': r'(?:college|university|education)',
            
            # Risk tolerance patterns
            'risk_conservative': r'(?:conservative|safe|low risk|don\'t want to lose)',
            'risk_moderate': r'(?:moderate|balanced|some risk)',
            'risk_aggressive': r'(?:aggressive|high risk|maximum return)',
            
            # Expenses patterns
            'monthly_expenses': r'(?:monthly expenses|spend) (?:of )?\$?(\d+(?:,\d{3})*)',
            'rent_mortgage': r'(?:rent|mortgage) (?:is )?\$?(\d+(?:,\d{3})*)',
            
            # Question patterns
            'how_much_save': r'how much (?:should|can) i save',
            'debt_payoff': r'(?:how to|help) pay (?:off|down) (?:my )?debt',
            'investment_advice': r'(?:investment|investing) advice',
            'budget_help': r'(?:budget|budgeting) help',
            
            # Transaction tracking patterns
            'spent_money': r'(?:i )?(?:spent|paid|bought) \$?(\d+(?:,\d{3})*(?:\.\d{2})?)(?:\s+(?:on|for)\s+(.+?))?',
            'saved_money': r'(?:i )?(?:saved|put aside|set aside) \$?(\d+(?:,\d{3})*(?:\.\d{2})?)(?:\s+(?:in|into|for)\s+(.+?))?',
            'earned_money': r'(?:i )?(?:earned|made|received) \$?(\d+(?:,\d{3})*(?:\.\d{2})?)(?:\s+(?:from|for)\s+(.+?))?',
            'track_spending': r'(?:track|show|view) (?:my )?(?:spending|expenses|transactions)',
            'track_savings': r'(?:track|show|view) (?:my )?(?:savings|money saved)',
            'financial_summary': r'(?:financial )?(?:summary|overview|report)',
        }
    
    def match_pattern(self, text: str, pattern_name: str) -> Optional[re.Match]:
        """Match a specific pattern against text."""
        if pattern_name not in self.patterns:
            return None
        
        pattern = self.patterns[pattern_name]
        return re.search(pattern, text.lower(), re.IGNORECASE)
    
    def extract_financial_info(self, text: str) -> Dict:
        """Extract all financial information from text."""
        info = {}
        
        # Extract income information
        for period in ['monthly', 'yearly', 'weekly']:
            match = self.match_pattern(text, f'income_{period}')
            if match:
                amount = self._parse_amount(match.group(1))
                info['income'] = {'amount': amount, 'period': period}
                break
        
        # Extract debt information
        debt_types = ['debt_amount', 'credit_card_debt', 'student_loan', 'mortgage']
        for debt_type in debt_types:
            match = self.match_pattern(text, debt_type)
            if match:
                amount = self._parse_amount(match.group(1))
                if 'debt' not in info:
                    info['debt'] = []
                info['debt'].append({
                    'type': debt_type.replace('_', ' '),
                    'amount': amount
                })
        
        # Extract savings information
        savings_patterns = ['current_savings', 'want_to_save', 'emergency_fund']
        for pattern in savings_patterns:
            match = self.match_pattern(text, pattern)
            if match:
                amount = self._parse_amount(match.group(1))
                info['savings'] = {'amount': amount, 'type': pattern.replace('_', ' ')}
                break
        
        # Extract investment information
        inv_match = self.match_pattern(text, 'investment_amount')
        if inv_match:
            amount = self._parse_amount(inv_match.group(1))
            info['investment'] = {'amount': amount}
        
        # Extract age
        age_match = self.match_pattern(text, 'age')
        if age_match:
            info['age'] = int(age_match.group(1))
        
        # Extract expenses
        exp_match = self.match_pattern(text, 'monthly_expenses')
        if exp_match:
            amount = self._parse_amount(exp_match.group(1))
            info['monthly_expenses'] = amount
        
        rent_match = self.match_pattern(text, 'rent_mortgage')
        if rent_match:
            amount = self._parse_amount(rent_match.group(1))
            info['housing_cost'] = amount
        
        # Extract goals and risk tolerance
        goals = []
        goal_patterns = ['buy_house', 'buy_car', 'vacation', 'education']
        for goal in goal_patterns:
            if self.match_pattern(text, goal):
                goals.append(goal.replace('_', ' '))
        
        if goals:
            info['goals'] = goals
        
        # Risk tolerance
        if self.match_pattern(text, 'risk_conservative'):
            info['risk_tolerance'] = 'conservative'
        elif self.match_pattern(text, 'risk_moderate'):
            info['risk_tolerance'] = 'moderate'
        elif self.match_pattern(text, 'risk_aggressive'):
            info['risk_tolerance'] = 'aggressive'
        
        # Extract transactions
        spent_match = self.match_pattern(text, 'spent_money')
        if spent_match:
            amount = self._parse_amount(spent_match.group(1))
            category = spent_match.group(2) if len(spent_match.groups()) > 1 and spent_match.group(2) else 'general'
            info['transaction'] = {'type': 'expense', 'amount': amount, 'category': category}
        
        saved_match = self.match_pattern(text, 'saved_money')
        if saved_match:
            amount = self._parse_amount(saved_match.group(1))
            category = saved_match.group(2) if len(saved_match.groups()) > 1 and saved_match.group(2) else 'general'
            info['transaction'] = {'type': 'savings', 'amount': amount, 'category': category}
        
        earned_match = self.match_pattern(text, 'earned_money')
        if earned_match:
            amount = self._parse_amount(earned_match.group(1))
            category = earned_match.group(2) if len(earned_match.groups()) > 1 and earned_match.group(2) else 'income'
            info['transaction'] = {'type': 'income', 'amount': amount, 'category': category}
        
        return info
    
    def identify_intent(self, text: str) -> List[str]:
        """Identify user intents from text."""
        intents = []
        
        intent_patterns = {
            'savings_advice': ['how_much_save', 'budget_help'],
            'debt_help': ['debt_payoff'],
            'investment_advice': ['investment_advice', 'retirement_planning'],
            'general_planning': ['buy_house', 'buy_car', 'vacation', 'education'],
            'transaction_tracking': ['spent_money', 'saved_money', 'earned_money'],
            'view_tracking': ['track_spending', 'track_savings', 'financial_summary']
        }
        
        for intent, patterns in intent_patterns.items():
            for pattern in patterns:
                if self.match_pattern(text, pattern):
                    intents.append(intent)
                    break
        
        return intents if intents else ['general_conversation']
    
    def _parse_amount(self, amount_str: str) -> float:
        """Parse amount string to float, handling commas."""
        return float(amount_str.replace(',', ''))
    
    def find_all_patterns(self, text: str) -> Dict[str, List[str]]:
        """Find all matching patterns in text."""
        matches = {}
        
        for pattern_name, pattern in self.patterns.items():
            found = re.findall(pattern, text.lower(), re.IGNORECASE)
            if found:
                matches[pattern_name] = found
        
        return matches
