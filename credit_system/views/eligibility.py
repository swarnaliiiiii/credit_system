from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from credit_system.models.customers import Customer
from credit_system.models.loan import Loan
from credit_system.serializers.loan import (
    LoanInput,
    loanOutput
)
from credit_system.services.loan_eligibility import cal_credit, decide_approval
from credit_system.services.emi_cal import calculate_emi
from django.utils import timezone

class CheckEligibilityView(APIView):
    def post(self, request):
        serializer = LoanInput(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        customer = Customer.objects.get(customer_id=data['customer_id'])
        past_loans = Loan.objects.filter(customer=customer)

        score = cal_credit(customer, past_loans)

        emi = calculate_emi(data['loan_amount'], data['interest_rate'], data['tenure'])
        total_current_emi = sum([loan.monthly_installment for loan in past_loans if loan.end_date > timezone.now().date()])

        approved, corrected_rate = decide_approval(score, data['interest_rate'], total_current_emi + emi, customer.monthly_salary)

        response_data = {
            "customer_id": customer.customer_id,
            "approval": approved,
            "interest_rate": data['interest_rate'],
            "corrected_interest_rate": corrected_rate,
            "tenure": data['tenure'],
            "monthly_installment": emi,
        }

        response_serializer = loanOutput(data=response_data)
        return Response(response_serializer.data)
