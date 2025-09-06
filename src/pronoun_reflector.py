import re
from typing import Dict, List


class PronounReflector:
    """Handles pronoun reflection for natural conversation flow."""
    
    def __init__(self):
        self.reflections = {
            # Personal pronouns
            'i': 'you',
            'me': 'you',
            'my': 'your',
            'mine': 'yours',
            'myself': 'yourself',
            'you': 'I',
            'your': 'my',
            'yours': 'mine',
            'yourself': 'myself',
            
            # Auxiliary verbs
            'am': 'are',
            'are': 'am',
            'was': 'were',
            'were': 'was',
            'have': 'have',  # context dependent
            'has': 'have',
            'had': 'had',
            
            # Modal verbs
            'will': 'will',
            'would': 'would',
            'can': 'can',
            'could': 'could',
            'should': 'should',
            'must': 'must',
            
            # Financial specific terms (maintain context)
            'i make': 'you make',
            'i earn': 'you earn',
            'i have': 'you have',
            'i owe': 'you owe',
            'i want': 'you want',
            'i need': 'you need',
            'i spend': 'you spend',
            'i save': 'you save',
            'i invest': 'you invest',
            
            # Common phrases
            'how much do i': 'how much do you',
            'what should i': 'what should you',
            'can i': 'can you',
            'should i': 'should you',
        }
    
    def reflect(self, text: str) -> str:
        """Reflect pronouns in text for natural conversation."""
        if not text:
            return text
        
        # Convert to lowercase for processing but preserve original case structure
        lower_text = text.lower()
        words = text.split()
        lower_words = lower_text.split()
        
        # Apply reflections
        for i, word in enumerate(lower_words):
            # Clean word of punctuation for matching
            clean_word = re.sub(r'[^\w]', '', word)
            
            if clean_word in self.reflections:
                # Preserve original capitalization pattern
                reflected = self.reflections[clean_word]
                if word[0].isupper() and clean_word == word.lower():
                    # Simple case: word is just capitalized
                    words[i] = reflected.capitalize()
                elif word.isupper():
                    # All caps
                    words[i] = reflected.upper()
                else:
                    # Mixed case or punctuation - try to preserve structure
                    words[i] = self._preserve_case_structure(word, reflected)
        
        # Handle phrase-level reflections
        result = ' '.join(words)
        for phrase, reflection in self.reflections.items():
            if ' ' in phrase:  # Multi-word phrases
                pattern = re.compile(re.escape(phrase), re.IGNORECASE)
                result = pattern.sub(reflection, result)
        
        return result
    
    def _preserve_case_structure(self, original: str, replacement: str) -> str:
        """Preserve the case structure of the original word in the replacement."""
        if len(original) != len(replacement):
            # For different lengths, just match the first character case
            if original and original[0].isupper():
                return replacement.capitalize()
            return replacement.lower()
        
        result = []
        for i, (orig_char, repl_char) in enumerate(zip(original, replacement)):
            if orig_char.isupper():
                result.append(repl_char.upper())
            else:
                result.append(repl_char.lower())
        
        return ''.join(result)
    
    def create_empathetic_response(self, user_input: str, bot_response: str) -> str:
        """Create an empathetic response that acknowledges user's situation."""
        
        # Extract key financial information for empathy
        empathy_triggers = {
            'debt': "I understand dealing with debt can be stressful.",
            'lose': "I know financial losses can be concerning.",
            'worried': "It's natural to feel worried about finances.",
            'confused': "Financial planning can be confusing, and that's okay.",
            'don\'t know': "It's perfectly normal not to know everything about finances.",
            'struggling': "Many people struggle with financial decisions.",
            'overwhelmed': "Financial planning can feel overwhelming sometimes."
        }
        
        # Look for empathy triggers in user input (but skip "help" for specific requests)
        empathy_prefix = ""
        user_lower = user_input.lower()
        
        # Don't add empathy prefix for specific requests like "help me create budget"
        specific_requests = ['help me create', 'help me with', 'create a budget', 'make a budget']
        is_specific_request = any(req in user_lower for req in specific_requests)
        
        if not is_specific_request:
            for trigger, response in empathy_triggers.items():
                if trigger in user_lower:
                    empathy_prefix = response + " "
                    break
        
        return empathy_prefix + bot_response
    
    def reflect_question_back(self, question: str) -> str:
        """Convert a user question into a statement that can be used in bot responses."""
        
        # Common question patterns and their reflections
        question_patterns = {
            r'how much should i save\?': 'how much you should save',
            r'what should i do\?': 'what you should do',
            r'how can i pay off my debt\?': 'how you can pay off your debt',
            r'should i invest\?': 'whether you should invest',
            r'can i afford\?': 'whether you can afford',
            r'what\'s the best way to\?': 'the best way for you to',
            r'how do i\?': 'how you can',
        }
        
        reflected = question.lower()
        for pattern, replacement in question_patterns.items():
            reflected = re.sub(pattern, replacement, reflected)
        
        # Apply general pronoun reflection
        reflected = self.reflect(reflected)
        
        return reflected
    
    def generate_follow_up_question(self, context: Dict, asked_questions: set = None) -> str:
        """Generate appropriate follow-up questions based on context."""
        
        if asked_questions is None:
            asked_questions = set()
        
        follow_ups = []
        
        if 'income' in context or 'monthly_income' in context:
            if 'monthly_expenses' not in context and "expenses" not in asked_questions:
                follow_ups.append("What are your typical monthly expenses?")
            if 'current_savings' not in context and "savings" not in asked_questions:
                follow_ups.append("How much do you currently have in savings?")
        
        if 'debts' in context and context['debts']:
            if "debt_strategy" not in asked_questions:
                follow_ups.append("Would you like help creating a debt payoff strategy?")
            if "interest_rates" not in asked_questions:
                follow_ups.append("What interest rates are you paying on your debts?")
        
        if 'age' in context:
            age = context['age']
            if age < 30 and "emergency_fund" not in asked_questions:
                follow_ups.append("Are you interested in starting an emergency fund?")
            elif age < 50 and "retirement" not in asked_questions:
                follow_ups.append("How are you preparing for retirement?")
            elif age >= 50 and "retirement_planning" not in asked_questions:
                follow_ups.append("Are you thinking about retirement planning?")
        
        if context.get('goals') and "goal_timeline" not in asked_questions:
            follow_ups.append("What's your timeline for achieving these goals?")
        
        # Filter out already asked questions
        available_follow_ups = [q for q in follow_ups if not any(keyword in asked_questions for keyword in self._extract_question_keywords(q))]
        
        # Default follow-ups if no specific ones available
        if not available_follow_ups:
            default_questions = [
                "Would you like help creating a budget?",
                "Are there any specific financial concerns you have?",
                "What financial goals are most important to you right now?",
                "How can I help you improve your financial situation?"
            ]
            available_follow_ups = [q for q in default_questions if not any(keyword in asked_questions for keyword in self._extract_question_keywords(q))]
        
        return available_follow_ups[0] if available_follow_ups else ""
    
    def _extract_question_keywords(self, question: str) -> List[str]:
        """Extract keywords from a question to track what's been asked."""
        keywords = []
        if "expenses" in question.lower():
            keywords.append("expenses")
        if "savings" in question.lower():
            keywords.append("savings")
        if "debt" in question.lower():
            keywords.append("debt_strategy")
        if "interest" in question.lower():
            keywords.append("interest_rates")
        if "emergency" in question.lower():
            keywords.append("emergency_fund")
        if "retirement" in question.lower():
            keywords.append("retirement")
        if "timeline" in question.lower():
            keywords.append("goal_timeline")
        if "budget" in question.lower():
            keywords.append("budget")
        if "goals" in question.lower():
            keywords.append("goals")
        return keywords
