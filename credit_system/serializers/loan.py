from rest_framework import serializers
from credit_system.models.customers import Customer
from credit_system.serializers.loan import LoanSerializer

class LoanInput(serializers.Serializer):
    customer_id = serializers.IntegerField()
    loan_amount = serializers.IntegerField()
    interest_rate = serializers.FloatField()
    tenure = serializers.IntegerField()

class loanOutput(serializers.Serializer):
    customer_id = serializers.IntegerField()
    approval = serializers.BooleanField()
    interest_rate = serializers.FloatField()
    corrected_interest_rate = serializers.FloatField()
    tenure = serializers.IntegerField()
    monthly_installment = serializers.IntegerField()

class CreateLoanInput(serializers.Serializer):
    customer_id = serializers.IntegerField()
    loan_amount = serializers.IntegerField()
    interest_rate = serializers.FloatField()
    tenure = serializers.IntegerField()

class CreateLoanResponse(serializers.Serializer):
    loan_id = serializers.IntegerField(required=False)
    customer_id = serializers.IntegerField()
    loan_approved = serializers.BooleanField()
    message = serializers.CharField()
    interest_rate = serializers.FloatField()
    monthly_installment = serializers.DecimalField(max_digits=10, decimal_places=2)
    tenure = serializers.IntegerField()

