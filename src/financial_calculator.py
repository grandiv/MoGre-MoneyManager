import math
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass


@dataclass
class DebtPayoffPlan:
    """Represents a debt payoff strategy."""
    method: str
    total_time_months: int
    total_interest_paid: float
    monthly_payment: float
    payoff_order: List[Dict]


@dataclass
class InvestmentProjection:
    """Represents investment growth projections."""
    initial_amount: float
    monthly_contribution: float
    annual_return: float
    time_years: int
    final_amount: float
    total_contributions: float
    total_growth: float


class FinancialCalculator:
    """Handles all financial calculations and projections."""
    
    def __init__(self):
        # Standard financial assumptions
        self.EMERGENCY_FUND_MONTHS = 6
        self.RETIREMENT_SAVINGS_RATE = 0.15  # 15% of income
        self.HOUSING_COST_RATIO = 0.28  # 28% of gross income max
        self.DEBT_TO_INCOME_RATIO = 0.36  # 36% of gross income max
        
        # Investment return assumptions (annual)
        self.CONSERVATIVE_RETURN = 0.04  # 4%
        self.MODERATE_RETURN = 0.07     # 7%
        self.AGGRESSIVE_RETURN = 0.10   # 10%
        
        # Risk tolerance mappings
        self.RISK_RETURNS = {
            'conservative': self.CONSERVATIVE_RETURN,
            'moderate': self.MODERATE_RETURN,
            'aggressive': self.AGGRESSIVE_RETURN
        }
    
    def calculate_emergency_fund_target(self, monthly_expenses: float) -> float:
        """Calculate recommended emergency fund amount."""
        return monthly_expenses * self.EMERGENCY_FUND_MONTHS
    
    def calculate_savings_rate(self, income: float, expenses: float) -> float:
        """Calculate current savings rate."""
        if income <= 0:
            return 0.0
        return max(0, (income - expenses) / income)
    
    def recommend_savings_allocation(self, monthly_income: float, 
                                   monthly_expenses: float,
                                   current_savings: float = 0,
                                   has_emergency_fund: bool = False) -> Dict:
        """Recommend how to allocate savings."""
        
        available_savings = monthly_income - monthly_expenses
        if available_savings <= 0:
            return {
                'message': 'You need to reduce expenses or increase income to start saving.',
                'recommendations': ['Review and cut unnecessary expenses', 'Look for additional income sources']
            }
        
        recommendations = {}
        emergency_fund_target = self.calculate_emergency_fund_target(monthly_expenses)
        
        if not has_emergency_fund or current_savings < emergency_fund_target:
            emergency_needed = emergency_fund_target - current_savings
            emergency_priority = min(available_savings * 0.5, emergency_needed)
            recommendations['emergency_fund'] = {
                'monthly_amount': emergency_priority,
                'target': emergency_fund_target,
                'current': current_savings,
                'months_to_target': emergency_needed / emergency_priority if emergency_priority > 0 else 0
            }
            available_savings -= emergency_priority
        
        # Retirement savings (15% of income recommended)
        retirement_target = monthly_income * self.RETIREMENT_SAVINGS_RATE
        retirement_amount = min(available_savings * 0.6, retirement_target)
        recommendations['retirement'] = {
            'monthly_amount': retirement_amount,
            'percentage_of_income': (retirement_amount / monthly_income) * 100
        }
        available_savings -= retirement_amount
        
        # Additional goals savings
        if available_savings > 0:
            recommendations['goals'] = {
                'monthly_amount': available_savings,
                'suggestions': ['Short-term goals', 'Additional investments', 'Extra debt payments']
            }
        
        return recommendations
    
    def calculate_debt_payoff_strategies(self, debts: List[Dict], 
                                       extra_payment: float = 0) -> Dict[str, DebtPayoffPlan]:
        """Calculate debt payoff strategies (avalanche vs snowball)."""
        
        if not debts:
            return {}
        
        strategies = {}
        
        # Debt Avalanche (highest interest rate first)
        avalanche_debts = sorted(debts, key=lambda x: x.get('interest_rate', 0), reverse=True)
        strategies['avalanche'] = self._calculate_payoff_plan(avalanche_debts, extra_payment, 'avalanche')
        
        # Debt Snowball (smallest balance first)
        snowball_debts = sorted(debts, key=lambda x: x.get('balance', 0))
        strategies['snowball'] = self._calculate_payoff_plan(snowball_debts, extra_payment, 'snowball')
        
        return strategies
    
    def _calculate_payoff_plan(self, debts: List[Dict], extra_payment: float, method: str) -> DebtPayoffPlan:
        """Calculate specific debt payoff plan."""
        
        total_months = 0
        total_interest = 0
        total_minimum_payment = sum(debt.get('minimum_payment', 0) for debt in debts)
        payoff_order = []
        
        remaining_debts = [debt.copy() for debt in debts]
        available_extra = extra_payment
        
        while remaining_debts:
            # Focus extra payment on first debt in strategy order
            target_debt = remaining_debts[0]
            monthly_payment = target_debt.get('minimum_payment', 0) + available_extra
            
            # Calculate payoff time for target debt
            balance = target_debt.get('balance', 0)
            rate = target_debt.get('interest_rate', 0) / 100 / 12  # Monthly rate
            
            if rate > 0:
                months = self._calculate_loan_term(balance, monthly_payment, rate)
            else:
                months = balance / monthly_payment if monthly_payment > 0 else float('inf')
            
            months = max(1, math.ceil(months))
            interest_paid = (monthly_payment * months) - balance
            
            payoff_order.append({
                'debt_name': target_debt.get('name', f"Debt {len(payoff_order) + 1}"),
                'balance': balance,
                'monthly_payment': monthly_payment,
                'months': months,
                'interest_paid': max(0, interest_paid)
            })
            
            total_months = max(total_months, months)
            total_interest += max(0, interest_paid)
            
            # Remove paid off debt and redistribute extra payment
            remaining_debts.pop(0)
            available_extra += target_debt.get('minimum_payment', 0)
        
        return DebtPayoffPlan(
            method=method,
            total_time_months=total_months,
            total_interest_paid=total_interest,
            monthly_payment=total_minimum_payment + extra_payment,
            payoff_order=payoff_order
        )
    
    def _calculate_loan_term(self, principal: float, payment: float, monthly_rate: float) -> float:
        """Calculate loan term in months."""
        if monthly_rate == 0:
            return principal / payment
        
        if payment <= principal * monthly_rate:
            return float('inf')  # Payment too small to pay off loan
        
        return -math.log(1 - (principal * monthly_rate) / payment) / math.log(1 + monthly_rate)
    
    def project_investment_growth(self, initial_amount: float,
                                monthly_contribution: float,
                                annual_return: float,
                                years: int) -> InvestmentProjection:
        """Project investment growth over time."""
        
        monthly_rate = annual_return / 12
        months = years * 12
        
        # Future value of initial investment
        fv_initial = initial_amount * (1 + monthly_rate) ** months
        
        # Future value of monthly contributions (annuity)
        if monthly_rate > 0:
            fv_contributions = monthly_contribution * (((1 + monthly_rate) ** months - 1) / monthly_rate)
        else:
            fv_contributions = monthly_contribution * months
        
        final_amount = fv_initial + fv_contributions
        total_contributions = initial_amount + (monthly_contribution * months)
        total_growth = final_amount - total_contributions
        
        return InvestmentProjection(
            initial_amount=initial_amount,
            monthly_contribution=monthly_contribution,
            annual_return=annual_return,
            time_years=years,
            final_amount=final_amount,
            total_contributions=total_contributions,
            total_growth=total_growth
        )
    
    def assess_risk_tolerance(self, age: int, goals: List[str], 
                            current_situation: Dict) -> str:
        """Assess appropriate risk tolerance based on user profile."""
        
        risk_score = 0
        
        # Age factor (younger = higher risk tolerance)
        if age < 30:
            risk_score += 3
        elif age < 40:
            risk_score += 2
        elif age < 50:
            risk_score += 1
        elif age < 60:
            risk_score += 0
        else:
            risk_score -= 1
        
        # Time horizon based on goals
        long_term_goals = ['retirement', 'buy house', 'education']
        short_term_goals = ['vacation', 'emergency fund', 'buy car']
        
        long_term_count = sum(1 for goal in goals if any(lt in goal.lower() for lt in long_term_goals))
        short_term_count = sum(1 for goal in goals if any(st in goal.lower() for st in short_term_goals))
        
        if long_term_count > short_term_count:
            risk_score += 2
        elif short_term_count > long_term_count:
            risk_score -= 1
        
        # Financial stability
        if current_situation.get('emergency_fund_adequate', False):
            risk_score += 1
        
        if current_situation.get('debt_to_income_ratio', 1.0) < 0.2:
            risk_score += 1
        elif current_situation.get('debt_to_income_ratio', 1.0) > 0.4:
            risk_score -= 2
        
        # Determine risk tolerance
        if risk_score >= 4:
            return 'aggressive'
        elif risk_score >= 1:
            return 'moderate'
        else:
            return 'conservative'
    
    def calculate_retirement_needs(self, current_age: int, retirement_age: int,
                                 current_income: float, desired_replacement_ratio: float = 0.8) -> Dict:
        """Calculate retirement savings needs."""
        
        years_to_retirement = retirement_age - current_age
        retirement_years = 25  # Assume 25 years in retirement
        
        # Desired annual retirement income
        desired_annual_income = current_income * desired_replacement_ratio
        
        # Total needed at retirement (assuming 4% withdrawal rate)
        total_needed = desired_annual_income / 0.04
        
        # Monthly savings needed
        annual_return = self.MODERATE_RETURN  # Assume moderate growth
        monthly_rate = annual_return / 12
        months = years_to_retirement * 12
        
        if monthly_rate > 0:
            monthly_savings_needed = total_needed / (((1 + monthly_rate) ** months - 1) / monthly_rate)
        else:
            monthly_savings_needed = total_needed / months
        
        return {
            'total_needed_at_retirement': total_needed,
            'monthly_savings_required': monthly_savings_needed,
            'years_to_retirement': years_to_retirement,
            'desired_annual_income': desired_annual_income,
            'current_savings_rate_needed': (monthly_savings_needed * 12) / current_income
        }
    
    def analyze_budget_health(self, income: float, expenses: Dict) -> Dict:
        """Analyze budget health and provide recommendations."""
        
        total_expenses = sum(expenses.values())
        
        analysis = {
            'total_income': income,
            'total_expenses': total_expenses,
            'surplus_deficit': income - total_expenses,
            'savings_rate': self.calculate_savings_rate(income, total_expenses),
            'recommendations': []
        }
        
        # Housing cost analysis
        housing_cost = expenses.get('housing', 0)
        housing_ratio = housing_cost / income if income > 0 else 0
        
        if housing_ratio > self.HOUSING_COST_RATIO:
            analysis['recommendations'].append(
                f"Your housing costs ({housing_ratio:.1%}) exceed the recommended 28% of income. "
                f"Consider reducing housing expenses by ${housing_cost - (income * self.HOUSING_COST_RATIO):.0f}/month."
            )
        
        # Savings rate analysis
        if analysis['savings_rate'] < 0.1:  # Less than 10% savings rate
            analysis['recommendations'].append(
                "Try to save at least 10-15% of your income. Look for areas to cut expenses."
            )
        elif analysis['savings_rate'] > 0.2:  # Greater than 20% savings rate
            analysis['recommendations'].append(
                "Excellent savings rate! Consider investing the excess for long-term growth."
            )
        
        # Category-specific recommendations
        discretionary_categories = ['entertainment', 'dining_out', 'shopping']
        discretionary_total = sum(expenses.get(cat, 0) for cat in discretionary_categories)
        discretionary_ratio = discretionary_total / income if income > 0 else 0
        
        if discretionary_ratio > 0.15:  # More than 15% on discretionary spending
            analysis['recommendations'].append(
                f"Consider reducing discretionary spending (currently {discretionary_ratio:.1%} of income) "
                "to increase savings."
            )
        
        return analysis

    def calculate_monthly_retirement_contribution(self, target_amount: float, years: int, annual_return: float) -> float:
        """Calculate monthly contribution needed to reach retirement target."""
        if years <= 0:
            return 0
        
        months = years * 12
        monthly_return = annual_return / 12
        
        if monthly_return == 0:
            return target_amount / months
        
        # Future value of annuity formula solved for payment
        # FV = PMT * [((1 + r)^n - 1) / r]
        # PMT = FV / [((1 + r)^n - 1) / r]
        
        factor = ((1 + monthly_return) ** months - 1) / monthly_return
        return target_amount / factor
