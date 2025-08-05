from django.core.management.base import BaseCommand
from credit_system.tasks.import_data import import_customers, import_loans

class Command(BaseCommand):
    help = "Import customer and loan data (ordered)"

    def handle(self, *args, **kwargs):
        print("📥 Starting customer import...")
        import_customers()  # Run synchronously (not delay)

        print("📥 Starting loan import...")
        import_loans.delay()  # Background

        self.stdout.write(self.style.SUCCESS("Import started"))
