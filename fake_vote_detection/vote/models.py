from django.db import models
from django.contrib.auth.models import User
from django.utils.html import mark_safe
from django.utils.crypto import get_random_string

class Department(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)

    def __str__(self):
        return f"{self.name} ({self.code})"

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    full_name = models.CharField(max_length=150)
    aadhaar_number = models.CharField(max_length=12, unique=True)
    mobile = models.CharField(max_length=20, unique=True)
    email = models.EmailField(blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    photo = models.ImageField(upload_to='voters/', blank=True, null=True)
    department = models.ForeignKey(Department, on_delete=models.CASCADE, null=True, blank=True)
    has_voted = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.full_name} - {self.mobile}"

class Party(models.Model):
    name = models.CharField(max_length=100, unique=True)
    logo = models.ImageField(upload_to='party_logos/')

    def __str__(self):
        return self.name

    def logo_tag(self):
        if self.logo:
            return mark_safe(f'<img src="{self.logo.url}" width="60" height="60" />')
        return "No Logo"

    logo_tag.short_description = "Logo Preview"

class Candidate(models.Model):
    name = models.CharField(max_length=100)
    details = models.TextField()
    photo = models.ImageField(upload_to='candidates/')
    party = models.ForeignKey(Party, on_delete=models.CASCADE)
    department = models.ForeignKey(Department, on_delete=models.CASCADE, null=True, blank=True)

    def __str__(self):
        return self.name

class Vote(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    department = models.ForeignKey(Department, on_delete=models.CASCADE, null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.full_name} voted for {self.candidate.name}"
