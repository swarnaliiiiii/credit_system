from django.core.management.base import BaseCommand
from credit_system.tasks.import_data import import_customers, import_loans

class Command(BaseCommand):
    help = "Trigger background task to import customer and loan data"

    def handle(self, *args, **kwargs):
        import_customers.delay()
        import_loans.delay()
        self.stdout.write(self.style.SUCCESS("triggered"))
