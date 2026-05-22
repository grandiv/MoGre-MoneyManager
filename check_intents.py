import sys
sys.path.append('src')
from pattern_matcher import PatternMatcher

matcher = PatternMatcher()

# Test what intents are detected
text = 'I think I understand now'
intents = matcher.identify_intent(text)
print(f'All intents for "{text}": {intents}')

# Check specific pattern matches
patterns = ['greeting', 'goodbye', 'conversation_understanding', 'conversation_flow']
for pattern in patterns:
    if pattern in matcher.patterns:
        match = matcher.match_pattern(text, pattern)
        print(f'{pattern}: {match}')
    else:
        print(f'{pattern}: pattern not found')

# Check what intent mapping exists
print(f"\nIntent mapping for conversation_flow: {matcher.intent_mapping.get('conversation_flow', 'Not found')}")
