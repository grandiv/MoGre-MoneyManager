# MoGre Money Manager - Financial Goal Planning Assistant

A Python rule-based chatbot that helps users with personal finance strategy development and budget optimization. The bot uses regex patterns and pronoun reflection to provide personalized financial advice.

## 🎯 Problem Statement

Many people struggle with:

- Creating effective financial plans
- Understanding investment strategies
- Managing debt effectively
- Setting realistic financial goals
- Optimizing their budgets

This chatbot solves these problems by providing personalized financial guidance through intelligent conversation analysis.

## 🚀 Features

- **Income/Expense Analysis**: Analyzes spending patterns and income sources
- **Goal Prioritization**: Helps prioritize financial goals based on urgency and importance
- **Risk Assessment**: Evaluates user's risk tolerance for investment recommendations
- **Investment Projections**: Calculates potential returns and growth scenarios
- **Debt Payoff Strategies**: Provides debt elimination plans
- **Savings Rate Optimization**: Suggests optimal savings percentages
- **Life Stage Recognition**: Adapts advice based on user's life stage
- **Discord Integration**: Interactive bot for Discord servers

## 📋 Requirements

- Python 3.8+
- discord.py
- python-dotenv
- pytest (for testing)

## 🛠️ Setup & Installation

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd MoGre-MoneyManager
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Environment Configuration

1. Copy `.env.example` to `.env`
2. Add your Discord bot token:

```
DISCORD_TOKEN=your_discord_bot_token_here
```

### 4. Discord Bot Setup

1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Create a new application
3. Create a bot and copy the token
4. Invite the bot to your server with appropriate permissions

## 🏃‍♂️ Running the Bot

### CLI Mode

```bash
python src/cli_bot.py
```

### Discord Integration

```bash
python src/discord_bot.py
```

## 🧪 Testing

Run all tests:

```bash
pytest tests/ -v
```

Run specific test files:

```bash
pytest tests/test_financial_calculator.py -v
```

## 📁 Project Structure

```
MoGre-MoneyManager/
├── src/
│   ├── __init__.py
│   ├── financial_bot.py          # Core bot logic
│   ├── financial_calculator.py   # Financial calculations
│   ├── pattern_matcher.py        # Regex patterns and matching
│   ├── pronoun_reflector.py      # Pronoun reflection logic
│   ├── cli_bot.py               # CLI interface
│   └── discord_bot.py           # Discord integration
├── tests/
│   ├── __init__.py
│   ├── test_financial_bot.py
│   ├── test_financial_calculator.py
│   ├── test_pattern_matcher.py
│   ├── test_pronoun_reflector.py
│   ├── test_cli_bot.py
│   └── test_discord_integration.py
├── logs/
│   └── bot.log
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 💬 Usage Examples

### Income Analysis

```
User: "I make $5000 per month"
Bot: "Based on your monthly income of $5,000, I recommend saving 20% ($1,000) and here's how you can optimize your budget..."
```

### Debt Management

```
User: "I have debt of $25000"
Bot: "With a debt of $25,000, let me calculate the best payoff strategy for you..."
```

### Investment Planning

```
User: "I want to invest for retirement"
Bot: "Great! Let me help you create a retirement investment plan. What's your current age and target retirement age?"
```

## 🔧 Configuration

The bot can be configured through environment variables:

- `DISCORD_TOKEN`: Your Discord bot token
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)

## 📊 Demo

![Bot Demo](demo/bot_demo.gif)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new features
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.
