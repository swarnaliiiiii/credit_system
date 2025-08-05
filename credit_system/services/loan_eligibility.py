from credit_system.models import Customer, Loan
from credit_system.serializers.loan import LoanInput, loanOutput
from django.db.models import Q, Sum, Count
from datetime import date

def cal_credit(customer, loans):
    # customer = Customer.objects.get(customer_id=customer_id)
    # loans = Loan.objects.filter(customer=customer)
    today = date.today()
    score = 100

    if not loans.exists():
        return 0

    current_loans_sum = loans.filter(end_date__gt=today).aggregate(Sum('loan_amount'))['loan_amount__sum'] or 0
    if current_loans_sum > customer.approved_limit:
        return 0

    total_emis_paid = loans.aggregate(Sum('emis_paid_on_time'))['emis_paid_on_time__sum'] or 0
    score -= max(0, 20 - total_emis_paid)

    total_loans = loans.count()
    score -= total_loans * 2

    recent_loans = loans.filter(date_of_approval__year=today.year).count()
    score -= recent_loans * 3

    total_volume = loans.aggregate(Sum('loan_amount'))['loan_amount__sum'] or 0
    score -= int(total_volume // 100000)

    return max(0, min(score, 100))

def decide_approval(score, interest_rate, emi_total, monthly_salary):
    corrected_interest_rate = interest_rate

    if score > 50:
        approval = True
    elif 30 < score <= 50:
        approval = interest_rate >= 12
        corrected_interest_rate = max(12, interest_rate)
    elif 10 < score <= 30:
        approval = interest_rate >= 16
        corrected_interest_rate = max(16, interest_rate)
    else:
        approval = False
        corrected_interest_rate = max(16, interest_rate)

    if emi_total > 0.5 * float(monthly_salary):
        approval = False

    return approval, corrected_interest_rate
