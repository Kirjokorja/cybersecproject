import os
import secrets
import uuid

from cryptography import fernet
from django.core.management.base import BaseCommand
from django.conf import settings

class Command(BaseCommand):
    help = "Creates a minimal .env file for the projecct."

    def handle(self, *args, **options):
        file_path = os.path.join(settings.BASE_DIR, "..", ".env")
        print(settings.BASE_DIR)
        print(file_path)
        with open(file_path, "w", encoding="utf-8") as file:
            file.write(f"SECRET_KEY={secrets.token_hex(32)}\n")
            file.write(f"SECURED_FIELDS_KEY={fernet.Fernet.generate_key().decode()}\n")
            file.write(f"SECURED_FIELDS_HASH_SALT={str(uuid.uuid4()).split("-")[0]}\n")
        self.stdout.write(
            self.style.SUCCESS(f"Enviroment file created to {file_path}.")
        )
