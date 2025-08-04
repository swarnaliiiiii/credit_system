from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from rest_framework.generics import RetrieveAPIView, ListAPIView
from credit_system.models.loan import Loan
from credit_system.serializers.loan import LoanDetailSerializer

from credit_system.models.customers import Customer
from credit_system.models.loan import Loan
from credit_system.serializers.loan import (
    CreateLoanInput,
    CreateLoanResponse
)
from credit_system.services.loan_eligibility import cal_credit, decide_approval
from credit_system.services.emi_cal import calculate_emi

class CreateLoanView(APIView):
    def post(self, request):
        # Step 1: Validate input
        serializer = CreateLoanInput(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        customer = Customer.objects.get(customer_id=data['customer_id'])
        past_loans = Loan.objects.filter(customer=customer)
        
        # Step 2: Calculate score
        score = cal_credit(customer, past_loans)

        # Step 3: Calculate EMI
        emi = calculate_emi(data['loan_amount'], data['interest_rate'], data['tenure'])

        # Step 4: Total current EMI burden
        active_loans = past_loans.filter(end_date__gt=timezone.now().date())
        current_emi_total = sum([loan.monthly_installment for loan in active_loans])

        # Step 5: Check approval
        approved, corrected_rate = decide_approval(
            score,
            data['interest_rate'],
            current_emi_total + float(emi),
            float(customer.monthly_salary)
        )

        if not approved:
            response_data = {
                "customer_id": customer.customer_id,
                "loan_approved": False,
                "message": "Loan rejected due to insufficient credit score or EMI burden.",
                "interest_rate": data['interest_rate'],
                "monthly_installment": emi,
                "tenure": data['tenure'],
            }
            response = CreateLoanResponse(response_data)
            return Response(response.data, status=status.HTTP_200_OK)

        # Step 6: Create loan record
        loan = Loan.objects.create(
            customer=customer,
            loan_amount=data['loan_amount'],
            tenure=data['tenure'],
            interest_rate=corrected_rate,
            monthly_installment=emi,
            emis_paid_on_time=0,
            start_date=timezone.now().date(),
            end_date=timezone.now().date().replace(
                month=(timezone.now().date().month + data['tenure']) % 12 or 12
            )
        )

        # Step 7: Return response
        response_data = {
            "loan_id": loan.loan_id,
            "customer_id": customer.customer_id,
            "loan_approved": True,
            "message": "Loan approved and created.",
            "interest_rate": corrected_rate,
            "monthly_installment": emi,
            "tenure": data['tenure'],
        }
        response = CreateLoanResponse(response_data)
        return Response(response.data, status=status.HTTP_201_CREATED)

class ViewLoanDetailView(RetrieveAPIView):
    queryset = Loan.objects.all()
    serializer_class = LoanDetailSerializer
    lookup_field = 'loan_id'


class ViewCustomerLoansView(ListAPIView):
    serializer_class = LoanDetailSerializer

    def get_queryset(self):
        customer_id = self.kwargs['customer_id']
        return Loan.objects.filter(customer__customer_id=customer_id)
