from celery import shared_task
from openpyxl import load_workbook
from credit_system.models.customers import Customer
from credit_system.models.loan import Loan
from django.db import transaction
from datetime import datetime

def parse_excel_date(cell_value):
    if isinstance(cell_value, datetime):
        return cell_value.date()
    return datetime.strptime(cell_value, '%Y-%m-%d').date()

@shared_task
def import_customers(path='customer_data.xlsx'):
    try:
        wb = load_workbook(path)
        sheet = wb.active
        header = [cell.value for cell in sheet[1]]

        with transaction.atomic():
            for row in sheet.iter_rows(min_row=2, values_only=True):
                data = dict(zip(header, row))
                customer_id = int(data['Customer ID'])

                Customer.objects.update_or_create(
                    customer_id=customer_id,
                    defaults={
                        'first_name': data['First Name'],
                        'last_name': data['Last Name'],
                        'age': int(data['Age']),
                        'phone_number': str(data['Phone Number']),
                        'monthly_salary': float(data['Monthly Salary']),
                        'approved_limit': int(data['Approved Limit']),
                        'current_debt': float(data.get('Current Debt', 0))
                    }
                )
        print("done importing")
    except Exception as e:
        print(f"Error importing customer data: {e}")


@shared_task
def import_loans(path='loan_data.xlsx'):
    try:
        wb = load_workbook(path)
        sheet = wb.active
        header = [cell.value for cell in sheet[1]]

        with transaction.atomic():
            for row in sheet.iter_rows(min_row=2, values_only=True):
                data = dict(zip(header, row))
                customer_id = int(data['Customer ID'])
                customer = Customer.objects.get(customer_id=customer_id)

                Loan.objects.update_or_create(
                    loan_id=int(data['Loan ID']),
                    defaults={
                        'customer': customer,
                        'loan_amount': float(data['Loan Amount']),
                        'tenure': int(data['Tenure']),
                        'interest_rate': float(data['Interest Rate']),
                        'monthly_installment': float(data['Monthly Repayment']),
                        'emis_paid_on_time': int(data['EMIs Paid On Time']),
                        'start_date': parse_excel_date(data['Start Date']),
                        'end_date': parse_excel_date(data['End Date']),
                    }
                )
        print("done importing")
    except Exception as e:
        print(f"Error importing loan data: {e}")
