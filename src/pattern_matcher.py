import re
from typing import Dict, List, Tuple, Optional


class PatternMatcher:
    """Handles regex pattern matching for financial conversations."""
    
    def __init__(self):
        self.patterns = {
            # Income patterns
            'income_monthly': r'(?:i )?(?:make|earn) \$?(\d+(?:,\d{3})*(?:\.\d{2})?)(?: per)? month(?:ly)?',
            'income_yearly': r'(?:i )?(?:make|earn) \$?(\d+(?:,\d{3})*(?:\.\d{2})?)(?: per)? year(?:ly)?',
            'income_weekly': r'(?:i )?(?:make|earn) \$?(\d+(?:,\d{3})*(?:\.\d{2})?)(?: per)? week(?:ly)?',
            'income_general': r'(?:i )?(?:make|earn) \$?(\d+(?:,\d{3})*(?:\.\d{2})?)(?: per)? (year|month|week)',
            
            # Debt patterns
            'debt_amount': r'(?:i have |have |owe )?(?:\$?(\d+(?:,\d{3})*(?:\.\d{2})?) (?:in )?debt|debt (?:of )?\$?(\d+(?:,\d{3})*(?:\.\d{2})?))',
            'credit_card_debt': r'(?:\$?(\d+(?:,\d{3})*(?:\.\d{2})?) (?:in )?credit card debt|credit card debt (?:of |at )?\$?(\d+(?:,\d{3})*(?:\.\d{2})?))',
            'student_loan': r'(?:\$?(\d+(?:,\d{3})*(?:\.\d{2})?) (?:in )?student loan(?:s)?|student loan(?:s)? (?:of |at )?\$?(\d+(?:,\d{3})*(?:\.\d{2})?))',
            'mortgage': r'(?:\$?(\d+(?:,\d{3})*(?:\.\d{2})?) (?:in )?mortgage|mortgage (?:of )?\$?(\d+(?:,\d{3})*(?:\.\d{2})?))',
            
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
            'monthly_expenses': r'(?:my )?(?:monthly expenses|expenses) (?:are )?(?:around |about )?\$?(\d+(?:,\d{3})*(?:\.\d{2})?)',
            'rent_mortgage': r'(?:rent|mortgage) (?:is |costs )?\$?(\d+(?:,\d{3})*(?:\.\d{2})?)',
            
            # Question patterns
            'how_much_save': r'how much (?:should|can) i save',
            'debt_payoff': r'(?:(?:help|create|need|want).{0,20}(?:debt|payoff)|(?:how to|help) pay (?:off|down) (?:my )?debt|payoff strategy|debt strategy)',
            'investment_advice': r'(?:investment|investing) advice',
            'budget_help': r'(?:(?:help|create|make).{0,20}budget|budget|budgeting)(?:\s+help)?',
            'create_budget': r'(?:create|make|build|help.*with).{0,20}budget',
            
            # New patterns for missing functionality
            'specific_investment_allocation': r'(?:create|make|build|want).{0,20}(?:specific|detailed).{0,10}(?:investment.{0,10}allocation|allocation)',
            'emergency_fund_question': r'(?:how much|what|should|prioritize).{0,30}emergency fund',
            'retirement_savings_amount': r'(?:how much|what).{0,30}(?:save|saving).{0,20}(?:retirement|retire)',
            'risk_tolerance_concern': r'(?:worried|concerned|afraid).{0,30}(?:losing|lose|risk).{0,20}(?:money|investment|investing)',
            'debt_payoff_scenario': r'(?:if|when).{0,20}(?:pay|paying).{0,20}(?:extra|additional).{0,20}\$?(\d+(?:,\d{3})*(?:\.\d{2})?)',
            'car_purchase': r'(?:want to|buy|purchase).{0,20}\$?(\d+(?:,\d{3})*(?:\.\d{2})?).{0,20}car',
            'major_purchase': r'(?:want to|buy|purchase).{0,20}\$?(\d+(?:,\d{3})*(?:\.\d{2})?)',
            'conversation_understanding': r'(?:i think|i understand|understand now|got it)',
            'help_capabilities': r'(?:what else|what can|what do).{0,20}(?:help|you do|capable)',
            
            # Transaction tracking patterns
            'spent_money': r'(?:i )?(?:spent|paid|bought) \$?(\d+(?:,\d{3})*(?:\.\d{2})?)(?:\s+(?:on|for)\s+(.+))?',
            'saved_money': r'(?:i )?(?:saved|put aside|set aside) \$?(\d+(?:,\d{3})*(?:\.\d{2})?)(?:\s+(?:in|into|for|on|towards?)\s+(.+))?',
            'earned_money': r'(?:i )?(?:earned|made|received) \$?(\d+(?:,\d{3})*(?:\.\d{2})?)(?:\s+(?:from|for)\s+(.+))?',
            'track_spending': r'(?:track|show|view) (?:my )?(?:spending|expenses|transactions)',
            'track_savings': r'(?:track|show|view) (?:my )?(?:savings|money saved)',
            'financial_summary': r'(?:financial )?(?:summary|overview|report)',
        }
    
    def match_pattern(self, text: str, pattern_name: str) -> Optional[re.Match]:
        """Match a specific pattern against text."""
        if pattern_name not in self.patterns:
            return None
        return re.search(self.patterns[pattern_name], text.lower(), re.IGNORECASE)
    
    def extract_financial_info(self, text: str) -> Dict:
        """Extract all financial information from text."""
        info = {}
        
        # Extract income information
        for period in ['monthly', 'yearly', 'weekly']:
            match = self.match_pattern(text, f'income_{period}')
            if match:
                amount = self._parse_amount(match.group(1))
                period_clean = period.replace('ly', '') if period != 'weekly' else 'week'
                info['income'] = {'amount': amount, 'period': period_clean}
                break
        
        # Check general income pattern
        if 'income' not in info:
            general_match = self.match_pattern(text, 'income_general')
            if general_match:
                amount = self._parse_amount(general_match.group(1))
                period = general_match.group(2)
                info['income'] = {'amount': amount, 'period': period}
        
        # Extract savings information
        savings_match = self.match_pattern(text, 'current_savings')
        if savings_match:
            amount = self._parse_amount(savings_match.group(1))
            info['savings'] = {'amount': amount}
        
        # Extract age
        age_match = self.match_pattern(text, 'age')
        if age_match:
            info['age'] = int(age_match.group(1))
        
        # Extract expenses
        exp_match = self.match_pattern(text, 'monthly_expenses')
        if exp_match:
            amount = self._parse_amount(exp_match.group(1))
            info['monthly_expenses'] = amount
        
        # Extract debt information
        debt_types = ['debt_amount', 'credit_card_debt', 'student_loan', 'mortgage']
        for debt_type in debt_types:
            match = self.match_pattern(text, debt_type)
            if match:
                # Handle multiple capture groups (some patterns have alternative capture groups)
                amount_str = match.group(1) if match.group(1) else match.group(2)
                amount = self._parse_amount(amount_str)
                if 'debt' not in info:
                    info['debt'] = []
                info['debt'].append({
                    'type': debt_type.replace('_', ' '),
                    'amount': amount
                })
        
        # Extract investment information
        inv_match = self.match_pattern(text, 'investment_amount')
        if inv_match:
            amount = self._parse_amount(inv_match.group(1))
            info['investment'] = {'amount': amount}
        
        # Extract goals
        goal_patterns = ['buy_house', 'buy_car', 'vacation', 'education']
        for goal_pattern in goal_patterns:
            if self.match_pattern(text, goal_pattern):
                if 'goals' not in info:
                    info['goals'] = []
                goal_name = goal_pattern.replace('_', ' ')
                if goal_name not in info['goals']:
                    info['goals'].append(goal_name)
        
        # Extract risk tolerance
        if self.match_pattern(text, 'risk_conservative'):
            info['risk_tolerance'] = 'conservative'
        elif self.match_pattern(text, 'risk_moderate'):
            info['risk_tolerance'] = 'moderate'
        elif self.match_pattern(text, 'risk_aggressive'):
            info['risk_tolerance'] = 'aggressive'
        
        # Extract multiple transactions (enhanced to handle "and" separated expenses)
        transactions = self._extract_multiple_transactions(text)
        if transactions:
            info['transactions'] = transactions
        else:
            # Check for single transaction patterns
            saved_match = self.match_pattern(text, 'saved_money')
            if saved_match:
                amount = self._parse_amount(saved_match.group(1))
                category = saved_match.group(2) if len(saved_match.groups()) > 1 and saved_match.group(2) else 'general'
                info['transaction'] = {'type': 'savings', 'amount': amount, 'category': category}
            
            earned_match = self.match_pattern(text, 'earned_money')
            if earned_match:
                amount = self._parse_amount(earned_match.group(1))
                category = earned_match.group(2) if len(earned_match.groups()) > 1 and earned_match.group(2) else 'general'
                info['transaction'] = {'type': 'income', 'amount': amount, 'category': category}
        
        return info
    
    def identify_intent(self, text: str) -> List[str]:
        """Identify user intents from text."""
        intents = []
        
        intent_patterns = {
            'savings_advice': ['how_much_save', 'budget_help', 'create_budget'],
            'debt_help': ['debt_payoff', 'debt_payoff_scenario'],
            'investment_advice': ['investment_advice', 'retirement_planning', 'specific_investment_allocation'],
            'retirement_planning': ['retirement_savings_amount'],
            'emergency_fund_analysis': ['emergency_fund_question'],
            'risk_assessment': ['risk_tolerance_concern'],
            'major_purchase_analysis': ['car_purchase', 'major_purchase'],
            'conversation_flow': ['conversation_understanding'],
            'help_guidance': ['help_capabilities'],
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
    
    def _extract_multiple_transactions(self, text: str) -> List[Dict]:
        """Extract multiple transactions from text that might contain 'and' separated expenses."""
        transactions = []
        
        # Pattern for "I spent $120 on utilities and $80 on gas"
        multi_expense_pattern = r'(?:i )?(?:spent|paid|bought) \$?(\d+(?:,\d{3})*(?:\.\d{2})?)(?:\s+(?:on|for)\s+([^$\d\s]+(?:\s+[^$\d\s]+)*))?\s+and\s+\$?(\d+(?:,\d{3})*(?:\.\d{2})?)(?:\s+(?:on|for)\s+([^$\d\s]+(?:\s+[^$\d\s]+)*))?'
        
        match = re.search(multi_expense_pattern, text.lower(), re.IGNORECASE)
        if match:
            # First expense
            amount1 = self._parse_amount(match.group(1))
            category1 = match.group(2).strip() if match.group(2) else 'general'
            transactions.append({'type': 'expense', 'amount': amount1, 'category': category1})
            
            # Second expense
            amount2 = self._parse_amount(match.group(3))
            category2 = match.group(4).strip() if match.group(4) else 'general'
            transactions.append({'type': 'expense', 'amount': amount2, 'category': category2})
            return transactions
        
        # Pattern for mixed transactions like "I saved $500 for holiday and I earned $200 from freelancing"
        mixed_pattern = r'(?:i )?(?:saved|put aside|set aside) \$?(\d+(?:,\d{3})*(?:\.\d{2})?)(?:\s+(?:in|into|for|on|towards?)\s+([^$\d\s]+(?:\s+[^$\d\s]+)*))?\s+and\s+(?:i )?(?:earned|made|received) \$?(\d+(?:,\d{3})*(?:\.\d{2})?)(?:\s+(?:from|for)\s+([^$\d\s]+(?:\s+[^$\d\s]+)*))?'
        
        mixed_match = re.search(mixed_pattern, text.lower(), re.IGNORECASE)
        if mixed_match:
            # Savings transaction
            amount1 = self._parse_amount(mixed_match.group(1))
            category1 = mixed_match.group(2).strip() if mixed_match.group(2) else 'general'
            transactions.append({'type': 'savings', 'amount': amount1, 'category': category1})
            
            # Income transaction
            amount2 = self._parse_amount(mixed_match.group(3))
            category2 = mixed_match.group(4).strip() if mixed_match.group(4) else 'general'
            transactions.append({'type': 'income', 'amount': amount2, 'category': category2})
            return transactions
        
        # If no multiple pattern found, try single patterns
        if not transactions:
            spent_match = self.match_pattern(text, 'spent_money')
            if spent_match:
                amount = self._parse_amount(spent_match.group(1))
                category = spent_match.group(2).strip() if len(spent_match.groups()) > 1 and spent_match.group(2) else 'general'
                transactions.append({'type': 'expense', 'amount': amount, 'category': category})
        
        return transactions
    
    def _parse_amount(self, amount_str: str) -> float:
        """Parse amount string to float, handling commas."""
        return float(amount_str.replace(',', ''))
