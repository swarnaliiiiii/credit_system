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
        #  Receive loan creation request
        serializer = CreateLoanInput(data=request.data)
        if not serializer.is_valid():
            # Invalid input data
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        customer = Customer.objects.get(customer_id=data['customer_id'])
        past_loans = Loan.objects.filter(Customer_id=customer)

        # Calculate credit score
        score = cal_credit(customer, past_loans)

        # Calculate EMI for requested loan
        emi = calculate_emi(data['loan_amount'], data['interest_rate'], data['tenure'])

        # Calculate total current EMI burden
        active_loans = past_loans.filter(end_date__gt=timezone.now().date())
        current_emi_total = sum([loan.monthly_payment for loan in active_loans])

        # Decide approval and correct interest rate
        approved, corrected_rate = decide_approval(
            score,
            data['interest_rate'],
            current_emi_total + float(emi),
            float(customer.monthly_salary)
        )

        if not approved:
            #  Loan not approved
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

        # Loan approved, create loan record
        # Fixed: Removed the loan_id assignment since it's not in the input data
        # The model should auto-generate this if it's a primary key
        loan = Loan.objects.create(
            Customer_id=customer,
            loan_amount=data['loan_amount'],
            tenure=data['tenure'],
            interest_rate=corrected_rate,
            monthly_payment=emi,
            emis_paid_on_time=0,
            date_of_approval=timezone.now().date(),
            end_date=timezone.now().date().replace(
                month=(timezone.now().date().month + data['tenure']) % 12 or 12
            )
        )

        #  Loan created successfully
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
    # View details of a specific loan
    queryset = Loan.objects.all()
    serializer_class = LoanDetailSerializer
    lookup_field = 'loan_id'

class ViewCustomerLoansView(ListAPIView):
    # View all loans for a customer
    serializer_class = LoanDetailSerializer

    def get_queryset(self):
        customer_id = self.kwargs['customer_id']
        return Loan.objects.filter(Customer_id__customer_id=customer_id)