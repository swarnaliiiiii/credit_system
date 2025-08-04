from django.db import models
from .customers import Customer

class Loan(models.Model):
    Customer_id = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='loans')
    loan_id = models.IntegerField(primary_key=True)
    loan_amount = models.IntegerField()
    tenure = models.IntegerField()
    interest_rate = models.FloatField()
    monthly_payment = models.IntegerField()
    emis_paid_on_time = models.IntegerField(default=0)
    date_of_approval = models.DateField()
    end_date = models.DateField()

    def __str__(self):
        return f"Loan ID: {self.loan_id} for {self.Customer_id.first_name} {self.Customer_id.last_name}"
