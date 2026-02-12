from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    email = models.EmailField(unique=True)
    
    # Add any extra fields here
    
    REQUIRED_FIELDS = ['email']
    
    def __str__(self):
        return self.username
