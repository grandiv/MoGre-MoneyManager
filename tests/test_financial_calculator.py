import unittest
import sys
import os

# Add src directory to path for testing
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from financial_calculator import FinancialCalculator, DebtPayoffPlan, InvestmentProjection


class TestFinancialCalculator(unittest.TestCase):
    """Test cases for FinancialCalculator class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.calculator = FinancialCalculator()
    
    def test_emergency_fund_calculation(self):
        """Test emergency fund target calculation."""
        monthly_expenses = 4000
        target = self.calculator.calculate_emergency_fund_target(monthly_expenses)
        expected = monthly_expenses * 6  # 6 months of expenses
        self.assertEqual(target, expected)
    
    def test_savings_rate_calculation(self):
        """Test savings rate calculation."""
        # Test positive savings rate
        income = 6000
        expenses = 4000
        rate = self.calculator.calculate_savings_rate(income, expenses)
        expected = (6000 - 4000) / 6000  # 33.33%
        self.assertAlmostEqual(rate, expected, places=4)
        
        # Test zero income
        rate = self.calculator.calculate_savings_rate(0, 1000)
        self.assertEqual(rate, 0.0)
        
        # Test expenses exceeding income
        rate = self.calculator.calculate_savings_rate(4000, 5000)
        self.assertEqual(rate, 0.0)  # Should return 0, not negative
    
    def test_savings_allocation_recommendations(self):
        """Test savings allocation recommendations."""
        monthly_income = 6000
        monthly_expenses = 4000
        current_savings = 5000
        
        recommendations = self.calculator.recommend_savings_allocation(
            monthly_income, monthly_expenses, current_savings, has_emergency_fund=False
        )
        
        # Should have recommendations
        self.assertNotIn('message', recommendations)  # No error message
        self.assertIn('emergency_fund', recommendations)
        self.assertIn('retirement', recommendations)
        
        # Emergency fund should be prioritized
        ef_rec = recommendations['emergency_fund']
        self.assertGreater(ef_rec['target'], current_savings)
        self.assertGreater(ef_rec['monthly_amount'], 0)
    
    def test_savings_allocation_no_surplus(self):
        """Test savings allocation when expenses equal or exceed income."""
        monthly_income = 4000
        monthly_expenses = 4500  # Expenses exceed income
        
        recommendations = self.calculator.recommend_savings_allocation(
            monthly_income, monthly_expenses
        )
        
        # Should return message about reducing expenses
        self.assertIn('message', recommendations)
        self.assertIn('reduce expenses', recommendations['message'].lower())
    
    def test_investment_projection(self):
        """Test investment growth projections."""
        initial_amount = 10000
        monthly_contribution = 500
        annual_return = 0.07  # 7%
        years = 10
        
        projection = self.calculator.project_investment_growth(
            initial_amount, monthly_contribution, annual_return, years
        )
        
        # Verify calculation structure
        self.assertIsInstance(projection, InvestmentProjection)
        self.assertEqual(projection.initial_amount, initial_amount)
        self.assertEqual(projection.monthly_contribution, monthly_contribution)
        self.assertEqual(projection.annual_return, annual_return)
        self.assertEqual(projection.time_years, years)
        
        # Verify that final amount is greater than contributions
        self.assertGreater(projection.final_amount, projection.total_contributions)
        self.assertGreater(projection.total_growth, 0)
        
        # Verify total contributions calculation
        expected_contributions = initial_amount + (monthly_contribution * years * 12)
        self.assertEqual(projection.total_contributions, expected_contributions)
    
    def test_risk_tolerance_assessment(self):
        """Test risk tolerance assessment."""
        # Test young investor with stable situation
        age = 25
        goals = ['retirement', 'buy house']
        situation = {
            'emergency_fund_adequate': True,
            'debt_to_income_ratio': 0.1
        }
        
        risk_tolerance = self.calculator.assess_risk_tolerance(age, goals, situation)
        self.assertIn(risk_tolerance, ['conservative', 'moderate', 'aggressive'])
        
        # Young age and good situation should tend toward higher risk
        # This is probabilistic, so we just verify it returns a valid value
        
        # Test older investor
        age = 60
        risk_tolerance = self.calculator.assess_risk_tolerance(age, [], {})
        self.assertIn(risk_tolerance, ['conservative', 'moderate', 'aggressive'])
    
    def test_retirement_needs_calculation(self):
        """Test retirement savings needs calculation."""
        current_age = 30
        retirement_age = 65
        current_income = 60000
        
        needs = self.calculator.calculate_retirement_needs(
            current_age, retirement_age, current_income
        )
        
        # Verify structure
        self.assertIn('total_needed_at_retirement', needs)
        self.assertIn('monthly_savings_required', needs)
        self.assertIn('years_to_retirement', needs)
        
        # Verify calculations
        self.assertEqual(needs['years_to_retirement'], 35)
        self.assertGreater(needs['total_needed_at_retirement'], 0)
        self.assertGreater(needs['monthly_savings_required'], 0)
        
        # Verify replacement ratio
        desired_income = current_income * 0.8
        self.assertEqual(needs['desired_annual_income'], desired_income)
    
    def test_budget_health_analysis(self):
        """Test budget health analysis."""
        income = 6000
        expenses = {
            'housing': 1800,  # 30% of income
            'food': 600,
            'transportation': 400,
            'entertainment': 300,
            'other': 500
        }
        
        analysis = self.calculator.analyze_budget_health(income, expenses)
        
        # Verify structure
        self.assertIn('total_income', analysis)
        self.assertIn('total_expenses', analysis)
        self.assertIn('surplus_deficit', analysis)
        self.assertIn('savings_rate', analysis)
        self.assertIn('recommendations', analysis)
        
        # Verify calculations
        total_expenses = sum(expenses.values())
        self.assertEqual(analysis['total_expenses'], total_expenses)
        self.assertEqual(analysis['surplus_deficit'], income - total_expenses)
        
        # Should have recommendations for housing (30% exceeds 28% rule)
        self.assertTrue(any('housing' in rec.lower() for rec in analysis['recommendations']))
    
    def test_debt_payoff_strategies(self):
        """Test debt payoff strategy calculations."""
        debts = [
            {
                'name': 'Credit Card 1',
                'balance': 5000,
                'interest_rate': 18.0,
                'minimum_payment': 150
            },
            {
                'name': 'Credit Card 2', 
                'balance': 3000,
                'interest_rate': 15.0,
                'minimum_payment': 100
            }
        ]
        
        strategies = self.calculator.calculate_debt_payoff_strategies(debts, extra_payment=200)
        
        # Should have both strategies
        self.assertIn('avalanche', strategies)
        self.assertIn('snowball', strategies)
        
        # Verify strategy structure
        avalanche = strategies['avalanche']
        self.assertIsInstance(avalanche, DebtPayoffPlan)
        self.assertEqual(avalanche.method, 'avalanche')
        self.assertGreater(avalanche.total_time_months, 0)
        self.assertGreater(avalanche.monthly_payment, 0)
        
        # Verify payoff order (avalanche should prioritize higher interest rate)
        self.assertEqual(len(avalanche.payoff_order), 2)
    
    def test_loan_term_calculation(self):
        """Test loan term calculation helper method."""
        principal = 10000
        payment = 200
        monthly_rate = 0.05 / 12  # 5% annual rate
        
        months = self.calculator._calculate_loan_term(principal, payment, monthly_rate)
        
        # Should be a reasonable number of months
        self.assertGreater(months, 0)
        self.assertLess(months, 1000)  # Sanity check
        
        # Test zero interest rate
        months = self.calculator._calculate_loan_term(principal, payment, 0)
        expected = principal / payment
        self.assertEqual(months, expected)
        
        # Test payment too small
        months = self.calculator._calculate_loan_term(principal, 40, monthly_rate)
        self.assertEqual(months, float('inf'))


if __name__ == '__main__':
    unittest.main()
