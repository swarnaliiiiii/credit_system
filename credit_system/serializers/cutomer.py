from rest_framework import serializers
from credit_system.models.customers import Customer

class CustReg(serializers.ModelSerializer):
    monthly_income = serializers.IntegerField(source='monthly_salary', write_only=True)

    class Meta:
        model = Customer
        fields = ['customer_id', 'first_name', 'last_name', 'age', 'phone_number', 'monthly_income', 'approved_limit']
        read_only_fields = ['customer_id', 'approved_limit']
    
    def create(self, validated_data):
        monthly_salary = validated_data.pop('monthly_salary')
        approved_limit = round(36 * (float(monthly_salary)) / 100000) * 100000

        customer = Customer.objects.create(
            **validated_data,
            monthly_salary=monthly_salary,
            approved_limit=approved_limit
        )
        return customer

    def to_representation(self, instance):
        rep = super().to_representation(instance)
        rep["monthly_income"] = float(instance.monthly_salary)
        rep["name"] = f"{instance.first_name} {instance.last_name}"
        return rep