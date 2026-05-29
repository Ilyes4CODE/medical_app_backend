import os
import sys
import django

if __name__ == '__main__':
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'medpulse.settings')
    django.setup()
    from django.core.management import call_command
    call_command('seed')
