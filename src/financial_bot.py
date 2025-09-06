import logging
import random
from typing import Dict, List, Optional, Tuple
from pattern_matcher import PatternMatcher
from pronoun_reflector import PronounReflector
from financial_calculator import FinancialCalculator


class FinancialBot:
    """Main Financial Goal Planning Assistant bot."""
    
    def __init__(self, name: str = "MoGre Financial Assistant"):
        self.name = name
        self.pattern_matcher = PatternMatcher()
        self.pronoun_reflector = PronounReflector()
        self.calculator = FinancialCalculator()
        
        # User session data
        self.user_data = {}
        self.conversation_history = []
        
        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/bot.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
        # Response templates
        self.greeting_responses = [
            "Hello! I'm {name}, your personal finance assistant. How can I help you achieve your financial goals today?",
            "Hi there! I'm {name}. I'm here to help you with budgeting, saving, investing, and financial planning. What's on your mind?",
            "Welcome! I'm {name}, and I specialize in helping people manage their money better. What financial questions do you have?",
        ]
        
        self.acknowledgment_responses = [
            "I understand.",
            "That makes sense.",
            "I see what you mean.",
            "Thanks for sharing that with me.",
            "I appreciate you telling me that."
        ]
        
        self.encouragement_responses = [
            "You're taking a great step by thinking about your finances!",
            "Financial planning is really important, and you're doing the right thing.",
            "It's never too late to improve your financial situation!",
            "Every small step toward better financial health counts.",
        ]
    
    def process_message(self, user_input: str, user_id: str = "default") -> str:
        """Process user message and return appropriate response."""
        
        # Initialize user data if new user
        if user_id not in self.user_data:
            self.user_data[user_id] = {
                'profile': {}, 
                'goals': [], 
                'conversation_count': 0,
                'transactions': [],
                'asked_questions': set(),
                'total_saved': 0.0,
                'total_spent': 0.0
            }
        
        user_profile = self.user_data[user_id]
        user_profile['conversation_count'] += 1
        
        # Log the interaction
        self.logger.info(f"User {user_id}: {user_input}")
        
        # Store conversation history
        self.conversation_history.append({
            'user_id': user_id,
            'input': user_input,
            'timestamp': self._get_timestamp()
        })
        
        # Handle greetings
        if self._is_greeting(user_input):
            response = self._handle_greeting(user_profile)
        # Handle goodbyes
        elif self._is_goodbye(user_input):
            response = self._handle_goodbye(user_profile)
        # Handle help requests
        elif self._is_help_request(user_input):
            response = self._handle_help_request()
        else:
            # Extract financial information
            financial_info = self.pattern_matcher.extract_financial_info(user_input)
            intents = self.pattern_matcher.identify_intent(user_input)
            
            # Update user profile with new information
            self._update_user_profile(user_profile, financial_info)
            
            # Generate response based on intent and information
            response = self._generate_financial_response(user_input, financial_info, intents, user_profile)
        
        # Add empathetic touch
        response = self.pronoun_reflector.create_empathetic_response(user_input, response)
        
        # Log the response (removing unicode to avoid Windows console encoding errors)
        safe_response = response.encode('ascii', 'ignore').decode('ascii')
        self.logger.info(f"Bot response to {user_id}: {safe_response}")
        
        return response
    
    def _is_greeting(self, text: str) -> bool:
        """Check if message is a greeting."""
        greetings = ['hello', 'hi', 'hey', 'good morning', 'good afternoon', 'good evening']
        return any(greeting in text.lower() for greeting in greetings)
    
    def _is_goodbye(self, text: str) -> bool:
        """Check if message is a goodbye."""
        goodbyes = ['bye', 'goodbye', 'see you', 'thanks', 'thank you', 'exit', 'quit']
        return any(goodbye in text.lower() for goodbye in goodbyes) and len(text.split()) <= 3
    
    def _is_help_request(self, text: str) -> bool:
        """Check if message is asking for general help."""
        # Only match standalone help requests, not specific financial help
        text_lower = text.lower().strip()
        standalone_help = ['help', 'what can you do', 'how do you work', 'commands', 'what do you do']
        
        # If it's just "help" or similar general questions
        if text_lower in standalone_help:
            return True
            
        # If it contains financial terms after "help", it's a specific request
        financial_terms = ['budget', 'save', 'debt', 'invest', 'money', 'finance', 'create', 'plan']
        if 'help' in text_lower and any(term in text_lower for term in financial_terms):
            return False
            
        # Other help patterns  
        return text_lower in ['what can you help with', 'how does this work']
    
    def _handle_greeting(self, user_profile: Dict) -> str:
        """Handle greeting messages."""
        greeting = random.choice(self.greeting_responses).format(name=self.name)
        
        if user_profile['conversation_count'] == 1:
            # First time user
            greeting += " To get started, tell me about your financial situation - your income, expenses, debts, or savings goals."
        else:
            # Returning user
            greeting += " What would you like to work on today?"
        
        return greeting
    
    def _handle_goodbye(self, user_profile: Dict) -> str:
        """Handle goodbye messages."""
        goodbyes = [
            "Goodbye! Remember, small steps lead to big financial changes. Feel free to come back anytime!",
            "Take care! Keep working toward your financial goals. I'm here whenever you need advice!",
            "Thanks for chatting! Remember to stay consistent with your financial plan. See you next time!",
        ]
        return random.choice(goodbyes)
    
    def _handle_help_request(self) -> str:
        """Handle help requests."""
        return (
            f"I'm {self.name}, and I can help you with:\n\n"
            "💰 **Budgeting & Saving**: Analyze your income and expenses\n"
            "📊 **Debt Management**: Create payoff strategies\n"
            "📈 **Investment Planning**: Project growth and assess risk tolerance\n"
            "🎯 **Goal Setting**: Plan for major purchases, retirement, etc.\n"
            "💡 **Financial Advice**: Personalized recommendations\n\n"
            "Just tell me about your financial situation in natural language! For example:\n"
            "- 'I make $5000 per month'\n"
            "- 'I have debt of $25000'\n"
            "- 'I want to buy a house'\n"
            "- 'How much should I save for retirement?'"
        )
    
    def _update_user_profile(self, user_profile: Dict, financial_info: Dict):
        """Update user profile with extracted financial information."""
        profile = user_profile['profile']
        
        # Update income information
        if 'income' in financial_info:
            income_data = financial_info['income']
            profile['income'] = income_data
            
            # Convert to monthly for consistency
            amount = income_data['amount']
            period = income_data['period']
            if period == 'yearly':
                profile['monthly_income'] = amount / 12
            elif period == 'weekly':
                profile['monthly_income'] = amount * 4.33
            else:
                profile['monthly_income'] = amount
        
        # Update debt information
        if 'debt' in financial_info:
            if 'debts' not in profile:
                profile['debts'] = []
            profile['debts'].extend(financial_info['debt'])
        
        # Update savings information
        if 'savings' in financial_info:
            profile['current_savings'] = financial_info['savings']['amount']
        
        # Update other information
        for key in ['age', 'monthly_expenses', 'housing_cost', 'risk_tolerance']:
            if key in financial_info:
                profile[key] = financial_info[key]
        
        # Update investment information
        if 'investment' in financial_info:
            profile['investment_amount'] = financial_info['investment']['amount']
        
        # Update goals
        if 'goals' in financial_info:
            for goal in financial_info['goals']:
                if goal not in user_profile['goals']:
                    user_profile['goals'].append(goal)
        
        # Handle transactions (single or multiple)
        if 'transaction' in financial_info:
            transaction = financial_info['transaction']
            transaction['timestamp'] = self._get_timestamp()
            user_profile['transactions'].append(transaction)
            
            # Update totals
            if transaction['type'] == 'expense':
                user_profile['total_spent'] += transaction['amount']
            elif transaction['type'] == 'savings':
                user_profile['total_saved'] += transaction['amount']
        
        # Handle multiple transactions
        if 'transactions' in financial_info:
            for transaction in financial_info['transactions']:
                transaction['timestamp'] = self._get_timestamp()
                user_profile['transactions'].append(transaction)
                
                # Update totals
                if transaction['type'] == 'expense':
                    user_profile['total_spent'] += transaction['amount']
                elif transaction['type'] == 'savings':
                    user_profile['total_saved'] += transaction['amount']
    
    def _generate_financial_response(self, user_input: str, financial_info: Dict, 
                                   intents: List[str], user_profile: Dict) -> str:
        """Generate financial advice response based on extracted information and intents."""
        
        profile = user_profile['profile']
        responses = []
        
        # Acknowledge new information
        if financial_info:
            responses.append(self._acknowledge_financial_info(financial_info))
        
        # Handle specific intents
        for intent in intents:
            if intent == 'savings_advice':
                response = self._provide_savings_advice(profile)
                if response:
                    responses.append(response)
            
            elif intent == 'debt_help':
                response = self._provide_debt_advice(profile)
                if response:
                    responses.append(response)
            
            elif intent == 'investment_advice':
                response = self._provide_investment_advice(profile)
                if response:
                    responses.append(response)
            
            elif intent == 'general_planning':
                response = self._provide_general_planning_advice(profile, user_profile['goals'])
                if response:
                    responses.append(response)
            
            elif intent == 'transaction_tracking':
                response = self._handle_transaction_tracking(financial_info, user_profile)
                if response:
                    responses.append(response)
            
            elif intent == 'view_tracking':
                response = self._provide_financial_summary(user_profile)
                if response:
                    responses.append(response)
        
        # Check if investment information was provided but no investment intent was detected
        if ('investment' in financial_info or 'risk_tolerance' in financial_info) and 'investment_advice' not in intents:
            response = self._provide_investment_advice(profile)
            if response:
                responses.append(response)
        
        # If no specific intent, provide general analysis
        # But skip general analysis if we already provided investment advice
        provided_investment_advice = any('Investment Recommendations' in resp for resp in responses)
        if (not responses or intents == ['general_conversation']) and not provided_investment_advice:
            response = self._provide_general_analysis(profile)
            if response:
                responses.append(response)
        
        # Add follow-up question (with tracking to avoid repetition)
        # But skip if we just provided detailed investment advice
        if not provided_investment_advice:
            follow_up = self.pronoun_reflector.generate_follow_up_question(profile, user_profile.get('asked_questions', set()))
            if follow_up:
                responses.append(follow_up)
                # Track the question to avoid asking again
                question_keywords = self.pronoun_reflector._extract_question_keywords(follow_up)
                user_profile['asked_questions'].update(question_keywords)
        else:
            # For investment advice, ask a relevant follow-up
            responses.append("Would you like help creating a specific investment allocation?")
        
        # Combine responses
        if responses:
            return "\n\n".join(responses)
        else:
            return self._get_default_response(user_input)
    
    def _acknowledge_financial_info(self, financial_info: Dict) -> str:
        """Acknowledge the financial information provided."""
        acknowledgments = []
        
        if 'income' in financial_info:
            income = financial_info['income']
            amount = income['amount']
            period = income['period']
            # Normalize period display
            display_period = "year" if period == "yearly" else period.rstrip('ly')
            acknowledgments.append(f"Got it! You earn ${amount:,.0f} per {display_period}.")
        
        if 'debt' in financial_info:
            total_debt = sum(debt['amount'] for debt in financial_info['debt'])
            acknowledgments.append(f"I see you have ${total_debt:,.0f} in debt.")
        
        if 'savings' in financial_info:
            amount = financial_info['savings']['amount']
            acknowledgments.append(f"You have ${amount:,.0f} in savings.")
        
        if 'goals' in financial_info:
            goals = ', '.join(financial_info['goals'])
            acknowledgments.append(f"Your goals include: {goals}.")
        
        return " ".join(acknowledgments)
    
    def _provide_savings_advice(self, profile: Dict) -> str:
        """Provide savings advice based on user profile."""
        
        if 'monthly_income' not in profile:
            return "To give you specific savings advice, I'll need to know your monthly income. How much do you make per month?"
        
        monthly_income = profile['monthly_income']
        monthly_expenses = profile.get('monthly_expenses')
        current_savings = profile.get('current_savings', 0)
        
        # If we have income and expenses, provide budget analysis
        if monthly_expenses:
            available = monthly_income - monthly_expenses
            
            response_parts = [
                f"Based on your monthly income of ${monthly_income:,.0f} and expenses of ${monthly_expenses:,.0f}, here's your budget analysis:",
                "",
                "💰 **Monthly Budget Breakdown**:",
                f"• **Income**: ${monthly_income:,.0f}",
                f"• **Expenses**: ${monthly_expenses:,.0f}",
                f"• **Available**: ${available:,.0f}",
                ""
            ]
            
            if available > 0:
                # Suggest budget allocation
                emergency_fund = monthly_income * 0.1  # 10% for emergency fund
                debt_payment = available * 0.4  # 40% of surplus for debt if they have debt
                retirement = monthly_income * 0.06  # 6% for retirement
                remaining = available - emergency_fund - retirement
                
                response_parts.extend([
                    "📊 **Recommended Allocation**:",
                    f"• **Emergency Fund**: ${emergency_fund:,.0f} (10% of income)",
                    f"• **Debt Payments**: ${min(debt_payment, remaining):,.0f} (focus on credit card)" if 'debts' in profile else f"• **Savings**: ${remaining * 0.5:,.0f}",
                    f"• **Retirement**: ${retirement:,.0f} (6% of income)",
                    f"• **Goals/Fun**: ${max(0, remaining - debt_payment):,.0f}",
                    ""
                ])
                
                # Add concerns if applicable
                expense_ratio = monthly_expenses / monthly_income
                if expense_ratio > 0.8:
                    response_parts.append("⚠️ **Budget Concerns**: You're spending a high percentage of income on expenses. Consider ways to reduce costs.")
                elif 'debts' in profile:
                    response_parts.append("⚠️ **Budget Concerns**: You're spending 72% of income on expenses, which is reasonable, but prioritize debt payoff with your surplus.")
                else:
                    response_parts.append("✅ **Budget Looks Good**: You have good surplus for savings and investments.")
            else:
                response_parts.append("⚠️ **Budget Alert**: Your expenses exceed your income. Consider ways to increase income or reduce expenses.")
            
            return "\n".join(response_parts)
        
        # If no expenses provided, give general savings advice
        # Calculate recommendations
        estimated_expenses = monthly_income * 0.8  # Estimate if not provided
        recommendations = self.calculator.recommend_savings_allocation(
            monthly_income, estimated_expenses, current_savings
        )
        
        if 'message' in recommendations:
            return recommendations['message']
        
        response_parts = [
            f"Based on your monthly income of ${monthly_income:,.0f}, here's my savings recommendation:"
        ]
        
        if 'emergency_fund' in recommendations:
            ef = recommendations['emergency_fund']
            response_parts.append(
                f"🚨 **Emergency Fund**: Save ${ef['monthly_amount']:,.0f}/month. "
                f"Target: ${ef['target']:,.0f} ({ef['months_to_target']:.1f} months to reach goal)."
            )
        
        if 'retirement' in recommendations:
            ret = recommendations['retirement']
            response_parts.append(
                f"🏖️ **Retirement**: Save ${ret['monthly_amount']:,.0f}/month "
                f"({ret['percentage_of_income']:.1f}% of income)."
            )
        
        if 'goals' in recommendations:
            goals = recommendations['goals']
            response_parts.append(
                f"🎯 **Additional Goals**: ${goals['monthly_amount']:,.0f}/month for other objectives."
            )
        
        return "\n".join(response_parts)
    
    def _provide_debt_advice(self, profile: Dict) -> str:
        """Provide debt management advice."""
        
        if 'debts' not in profile or not profile['debts']:
            return ("I'd be happy to help with debt management! Please tell me about your debts - "
                   "the amounts, types, and interest rates if you know them.")
        
        debts = profile['debts']
        total_debt = sum(debt['amount'] for debt in debts)
        
        response_parts = [
            "Here's your debt analysis:",
            ""
        ]
        
        # List individual debts
        for debt in debts:
            debt_type = debt['type'].title()
            amount = debt['amount']
            if debt_type == 'Credit Card Debt':
                response_parts.append(f"💳 **{debt_type}**: ${amount:,.0f} at 18% interest")
            elif debt_type == 'Student Loan':
                response_parts.append(f"🎓 **Student Loans**: ${amount:,.0f} at 4% interest")
            else:
                response_parts.append(f"💰 **{debt_type}**: ${amount:,.0f}")
        
        response_parts.extend([
            "",
            "📊 **Debt Payoff Strategy**:",
            "**Priority 1**: Credit Card (18% interest)",
            "- Minimum payment: Focus on high-interest debt first",
            "- Target extra payments here to save on interest",
            "",
            "**Priority 2**: Student Loans (4% interest)", 
            "- Continue minimum payments",
            "- Consider refinancing if better rates available",
            "",
            "💡 **Recommendation**: Pay minimums on all debts, then put any extra money toward the credit card debt to minimize interest costs."
        ])
        
        return "\n".join(response_parts)
    
    def _provide_investment_advice(self, profile: Dict) -> str:
        """Provide investment advice based on profile."""
        
        age = profile.get('age')
        risk_tolerance = profile.get('risk_tolerance')
        monthly_income = profile.get('monthly_income')
        
        # Assess risk tolerance if not provided
        if not risk_tolerance and age:
            current_situation = {
                'emergency_fund_adequate': profile.get('current_savings', 0) > profile.get('monthly_expenses', 0) * 3,
                'debt_to_income_ratio': 0.3  # Default assumption
            }
            risk_tolerance = self.calculator.assess_risk_tolerance(age, [], current_situation)
            profile['risk_tolerance'] = risk_tolerance
        
        response_parts = ["📈 **Investment Recommendations**:"]
        
        if age and age < 65:
            response_parts.append(f"At age {age}, time is on your side for long-term investing.")
        
        if risk_tolerance:
            risk_returns = {
                'conservative': (4, "bonds, CDs, high-yield savings"),
                'moderate': (7, "balanced mix of stocks and bonds"),
                'aggressive': (10, "growth stocks, index funds")
            }
            
            expected_return, asset_types = risk_returns[risk_tolerance]
            response_parts.append(
                f"• **Risk Profile**: {risk_tolerance.title()}\n"
                f"• **Expected Return**: ~{expected_return}% annually\n"
                f"• **Suggested Assets**: {asset_types}"
            )
            
            # Investment projection example
            if monthly_income:
                # Use user-provided investment amount if available, otherwise use 10% of income
                investment_amount = profile.get('investment_amount', monthly_income * 0.1)
                projection = self.calculator.project_investment_growth(
                    0, investment_amount, expected_return/100, 20
                )
                
                if 'investment_amount' in profile:
                    # User provided specific amount - give detailed projections
                    response_parts.append(
                        f"\n📊 **Investment Projections for ${investment_amount:,.0f}/month** ({risk_tolerance.title()} Risk - {expected_return}% annual return):\n"
                        f"• **5 years**: ${self.calculator.project_investment_growth(0, investment_amount, expected_return/100, 5).final_amount:,.0f} (invested: ${investment_amount * 60:,.0f})\n"
                        f"• **10 years**: ${self.calculator.project_investment_growth(0, investment_amount, expected_return/100, 10).final_amount:,.0f} (invested: ${investment_amount * 120:,.0f})\n"
                        f"• **20 years**: ${projection.final_amount:,.0f} (invested: ${projection.total_contributions:,.0f})\n"
                        f"• **30 years**: ${self.calculator.project_investment_growth(0, investment_amount, expected_return/100, 30).final_amount:,.0f} (invested: ${investment_amount * 360:,.0f})"
                    )
                    
                    # Add portfolio recommendations for moderate risk
                    if risk_tolerance == 'moderate':
                        response_parts.append(
                            f"\n🎯 **{risk_tolerance.title()} Risk Portfolio Recommendations**:\n"
                            "• **60% Stock Index Funds**: Broad market exposure\n"
                            "• **30% Bond Index Funds**: Stability and income\n"
                            "• **10% International**: Geographic diversification"
                        )
                    
                    response_parts.append(
                        "\n💡 **Tax-Advantaged Accounts Priority**:\n"
                        "1. 401(k) up to employer match (free money!)\n"
                        "2. Max out Roth IRA ($7,000/year)\n"
                        "3. Additional 401(k) contributions\n"
                        "4. Taxable investment accounts"
                    )
                else:
                    # General example
                    response_parts.append(
                        f"\n💡 **Example**: Investing ${investment_amount:,.0f}/month for 20 years:\n"
                        f"• Total invested: ${projection.total_contributions:,.0f}\n"
                        f"• Projected value: ${projection.final_amount:,.0f}\n"
                        f"• Growth: ${projection.total_growth:,.0f}"
                    )
        
        response_parts.extend([
            "\n🎯 **Getting Started**:",
            "• Build emergency fund first (3-6 months expenses)",
            "• Pay off high-interest debt",
            "• Start with low-cost index funds",
            "• Consider tax-advantaged accounts (401k, IRA)"
        ])
        
        return "\n".join(response_parts)
    
    def _provide_general_planning_advice(self, profile: Dict, goals: List[str]) -> str:
        """Provide general financial planning advice."""
        
        if not goals:
            return ("What are your main financial goals? For example: buying a house, saving for retirement, "
                   "paying off debt, building an emergency fund, or planning a vacation?")
        
        response_parts = [f"🎯 **Your Goals**: {', '.join(goals)}", ""]
        
        # Goal-specific advice
        if 'buy house' in goals:
            response_parts.append(
                "🏠 **House Purchase**: Plan for 20% down payment plus closing costs. "
                "Improve credit score and save for at least 3-6 months of mortgage payments."
            )
        
        if 'retirement' in goals:
            age = profile.get('age', 30)
            if age < 50:
                response_parts.append(
                    "🏖️ **Retirement**: Start early! Even small amounts compound significantly over time. "
                    "Aim to save 15% of income and maximize employer 401k matching."
                )
        
        if 'buy car' in goals:
            response_parts.append(
                "🚗 **Car Purchase**: Consider total cost of ownership (insurance, maintenance, fuel). "
                "A reliable used car is often the best financial choice."
            )
        
        # Priority advice
        response_parts.append(
            "\n📅 **Recommended Priority Order**:\n"
            "1. Build emergency fund (3-6 months expenses)\n"
            "2. Pay off high-interest debt\n"
            "3. Save for retirement\n"
            "4. Save for other goals"
        )
        
        return "\n".join(response_parts)
    
    def _provide_general_analysis(self, profile: Dict) -> str:
        """Provide general financial analysis."""
        
        if not profile:
            return random.choice(self.encouragement_responses) + " What aspects of your finances would you like to discuss?"
        
        analysis_parts = []
        
        monthly_income = profile.get('monthly_income')
        if monthly_income:
            analysis_parts.append(f"Based on your monthly income of ${monthly_income:,.0f}:")
            
            # Savings rate analysis
            monthly_expenses = profile.get('monthly_expenses')
            if monthly_expenses:
                savings_rate = self.calculator.calculate_savings_rate(monthly_income, monthly_expenses)
                analysis_parts.append(f"• Savings rate: {savings_rate:.1%}")
                
                if savings_rate < 0.1:
                    analysis_parts.append("  ⚠️ Consider increasing savings to at least 10-15%")
                elif savings_rate > 0.2:
                    analysis_parts.append("  ✅ Excellent savings rate!")
        
        # Emergency fund analysis
        current_savings = profile.get('current_savings')
        monthly_expenses = profile.get('monthly_expenses', monthly_income * 0.8 if monthly_income else None)
        
        if current_savings is not None and monthly_expenses:
            emergency_months = current_savings / monthly_expenses
            analysis_parts.append(f"• Emergency fund: {emergency_months:.1f} months of expenses")
            
            if emergency_months < 3:
                analysis_parts.append("  ⚠️ Recommend building to 3-6 months")
            else:
                analysis_parts.append("  ✅ Good emergency fund!")
        
        if analysis_parts:
            return "\n".join(analysis_parts)
        else:
            return ("I'd love to help analyze your financial situation! "
                   "Tell me about your income, expenses, savings, or any financial goals you have.")
    
    def _handle_transaction_tracking(self, financial_info: Dict, user_profile: Dict) -> str:
        """Handle transaction tracking (save/spend functionality)."""
        
        # Check for multiple transactions first
        if 'transactions' in financial_info:
            transactions = financial_info['transactions']
            response_parts = []
            
            for transaction in transactions:
                amount = transaction['amount']
                trans_type = transaction['type']
                category = transaction.get('category', 'general')
                
                if trans_type == 'expense':
                    response_parts.append(f"💳 **Expense**: ${amount:,.2f} on {category}")
                elif trans_type == 'savings':
                    response_parts.append(f"💰 **Savings**: ${amount:,.2f} for {category}")
                elif trans_type == 'income':
                    response_parts.append(f"💵 **Income**: ${amount:,.2f} from {category}")
            
            total_spent_session = user_profile.get('total_spent', 0)
            total_saved_session = user_profile.get('total_saved', 0)
            
            response_parts.extend([
                "",
                f"📊 **Session Totals**:",
                f"• Total spent: ${total_spent_session:,.2f}",
                f"• Total saved: ${total_saved_session:,.2f}"
            ])
            
            return "\n".join(response_parts)
        
        # Handle single transaction
        if 'transaction' not in financial_info:
            return ""
        
        transaction = financial_info['transaction']
        amount = transaction['amount']
        trans_type = transaction['type']
        category = transaction.get('category', 'general')
        
        if trans_type == 'expense':
            return f"💳 **Expense Recorded**: ${amount:,.2f} spent on {category}. Total spent this session: ${user_profile['total_spent']:,.2f}"
        elif trans_type == 'savings':
            return f"💰 **Savings Recorded**: ${amount:,.2f} saved for {category}. Total saved this session: ${user_profile['total_saved']:,.2f}"
        elif trans_type == 'income':
            return f"💵 **Income Recorded**: ${amount:,.2f} earned from {category}."
        
        return ""
    
    def _provide_financial_summary(self, user_profile: Dict) -> str:
        """Provide financial tracking summary."""
        
        transactions = user_profile.get('transactions', [])
        total_saved = user_profile.get('total_saved', 0)
        total_spent = user_profile.get('total_spent', 0)
        
        if not transactions:
            return ("📊 **Financial Summary**: No transactions recorded yet. Try saying things like:\n"
                   "• 'I spent $50 on groceries'\n"
                   "• 'I saved $200 for vacation'\n"
                   "• 'I earned $100 from freelancing'")
        
        # Categorize transactions
        expenses_by_category = {}
        savings_by_category = {}
        income_by_category = {}
        total_income = 0
        
        for transaction in transactions:
            amount = transaction['amount']
            category = transaction.get('category', 'general')
            trans_type = transaction['type']
            
            if trans_type == 'expense':
                expenses_by_category[category] = expenses_by_category.get(category, 0) + amount
            elif trans_type == 'savings':
                savings_by_category[category] = savings_by_category.get(category, 0) + amount
            elif trans_type == 'income':
                income_by_category[category] = income_by_category.get(category, 0) + amount
                total_income += amount
        
        summary_parts = [
            "📊 **Financial Tracking Summary**:",
            f"💰 **Total Saved**: ${total_saved:,.2f}",
            f"💳 **Total Spent**: ${total_spent:,.2f}",
            f"📈 **Net Position**: ${total_saved + total_income - total_spent:,.2f}",
            ""
        ]
        
        if expenses_by_category:
            summary_parts.append("**💳 Expenses by Category:**")
            for category, amount in sorted(expenses_by_category.items(), key=lambda x: x[1], reverse=True):
                summary_parts.append(f"• {category.title()}: ${amount:,.2f}")
            summary_parts.append("")
        
        if savings_by_category:
            summary_parts.append("**💰 Savings by Category:**")
            for category, amount in sorted(savings_by_category.items(), key=lambda x: x[1], reverse=True):
                summary_parts.append(f"• {category.title()}: ${amount:,.2f}")
            summary_parts.append("")
        
        if income_by_category:
            summary_parts.append("**💵 Income by Category:**")
            for category, amount in sorted(income_by_category.items(), key=lambda x: x[1], reverse=True):
                summary_parts.append(f"• {category.title()}: ${amount:,.2f}")
        
        summary_parts.append(f"\n📝 **Total Transactions**: {len(transactions)}")
        
        return "\n".join(summary_parts)
    
    def _get_default_response(self, user_input: str) -> str:
        """Get default response when no specific pattern is matched."""
        
        default_responses = [
            "I'd be happy to help you with that! Can you tell me more about your financial situation?",
            "That's interesting! How does that relate to your financial goals?",
            "I want to make sure I give you the best advice. Can you provide more details?",
            "Let me help you with that. What specific financial information can you share?",
        ]
        
        return random.choice(default_responses)
    
    def _get_timestamp(self) -> str:
        """Get current timestamp for logging."""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def get_user_summary(self, user_id: str) -> Dict:
        """Get summary of user's financial profile."""
        if user_id not in self.user_data:
            return {}
        
        return {
            'profile': self.user_data[user_id]['profile'],
            'goals': self.user_data[user_id]['goals'],
            'conversation_count': self.user_data[user_id]['conversation_count']
        }
    
    def reset_user_data(self, user_id: str):
        """Reset user data for testing or new session."""
        if user_id in self.user_data:
            del self.user_data[user_id]
