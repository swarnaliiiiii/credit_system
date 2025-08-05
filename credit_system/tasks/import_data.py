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
    from openpyxl import load_workbook
    from credit_system.models.customers import Customer

    wb = load_workbook(path)
    sheet = wb.active
    header = [cell.value for cell in sheet[1]]

    for row in sheet.iter_rows(min_row=2, values_only=True):
        data = dict(zip(header, row))

        # Skip rows with missing customer_id or salary
        if not data.get('Customer ID') or not data.get('Monthly Salary'):
            print(f"⚠️ Skipping bad row: {data}")
            continue

        try:
            Customer.objects.update_or_create(
                customer_id=int(data['Customer ID']),
                defaults={
                    'first_name': data['First Name'],
                    'last_name': data['Last Name'],
                    'age': int(data['Age']),
                    'phone_number': str(data['Phone Number']),
                    'monthly_salary': float(data['Monthly Salary']),
                    'approved_limit': int(data['Approved Limit']),
                }
            )
        except Exception as e:
            print(f"Failed to import customer row: {e}")
            continue

    print("Finished importing customer data.")


@shared_task
def import_loans(path='loan_data.xlsx'):
    from openpyxl import load_workbook
    from credit_system.models.customers import Customer
    from credit_system.models.loan import Loan
    from datetime import datetime

    def parse_excel_date(cell_value):
        if isinstance(cell_value, datetime):
            return cell_value.date()
        return datetime.strptime(cell_value, '%Y-%m-%d').date()

    wb = load_workbook(path)
    sheet = wb.active
    header = [cell.value for cell in sheet[1]]

    for row in sheet.iter_rows(min_row=2, values_only=True):
        data = dict(zip(header, row))

        customer_id = data.get('Customer ID')
        if not customer_id:
            continue

        try:
            customer = Customer.objects.get(customer_id=int(customer_id))
        except Customer.DoesNotExist:
            print(f"Skipping loan row — customer {customer_id} not found.")
            continue

        try:
            Loan.objects.update_or_create(
                loan_id=int(data['Loan ID']),
                defaults={
                    'Customer_id': customer,
                    'loan_amount': float(data['Loan Amount']),
                    'tenure': int(data['Tenure']),
                    'interest_rate': float(data['Interest Rate']),
                    'monthly_payment': float(data['Monthly payment']),
                    'emis_paid_on_time': int(data['EMIs paid on Time']),
                    'date_of_approval': parse_excel_date(data['Date of Approval']),
                    'end_date': parse_excel_date(data['End Date']),
                }
            )
        except Exception as e:
            print(f"Failed to import loan row: {e}")
            continue

    print("Finished importing loan data.")
 
