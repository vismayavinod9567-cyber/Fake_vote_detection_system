"""
Django models for Student Accommodation Booking System
File: student_accommodation_models.py
This file defines core models: Profile, Property, PropertyImage, Amenity, Room, Booking,
Payment, Contract, Review, Availability, Dispute.

Assumptions:
- Uses default Django User model via settings.AUTH_USER_MODEL.
- You may want to create a custom user model for production; for brevity this uses a Profile
  related to the User.
- Add these models to an app (e.g., `accommodation`) and run makemigrations/migrate.

"""
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.utils import timezone

User = get_user_model()


class Profile(models.Model):
    """Extended profile for students and property owners."""
    ROLE_CHOICES = (
        ("student", "Student"),
        ("owner", "Property Owner"),
    ),
        ("owner", "Property Owner"),
        ("admin", "Administrator"),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="student")
    phone = models.CharField(max_length=20, blank=True, null=True)
    emergency_contact = models.CharField(max_length=20, blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.role})"


class Amenity(models.Model):
    """Amenities like WiFi, AC, Attached Bathroom, Mess etc."""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Property(models.Model):
    """A property listing owned by an owner; visible only after admin approval."""(models.Model):
    """A property listing owned by an owner (could be a PG, hostel, homestay or a house with rooms)."""
    PROPERTY_TYPE_CHOICES = (
        ("pg", "PG"),
        ("hostel", "Hostel"),
        ("homestay", "Homestay"),
        ("room", "Room")
    )
    owner = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="properties",
                              limit_choices_to={"role": "owner"})
    title = models.CharField(max_length=255)
    description = models.TextField()
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100, blank=True)
    pincode = models.CharField(max_length=20, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    property_type = models.CharField(max_length=20, choices=PROPERTY_TYPE_CHOICES)
    total_rooms = models.PositiveIntegerField(default=1)
    base_rent = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    security_deposit = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    approved = models.BooleanField(default=False, help_text="Admin approval required to show property on frontend")
    available = models.BooleanField(default=True)
    amenities = models.ManyToManyField(Amenity, blank=True, related_name="properties")
    rules = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} - {self.city}"


class PropertyImage(models.Model):
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="property_images/")
    caption = models.CharField(max_length=200, blank=True)
    is_feature = models.BooleanField(default=False)

    def __str__(self):
        return f"Image for {self.property.title} ({'feature' if self.is_feature else 'other'})"


class Room(models.Model):
    """Individual room with live availability."""

    RENT_TYPE_CHOICES = (
        ("monthly", "Monthly"),
        ("quarterly", "Quarterly"),
        ("half_year", "Half Year"),
        ("yearly", "Yearly"),
    )

    STATUS_CHOICES = (
        ("available", "Available"),
        ("booked", "Booked"),
        ("maintenance", "Under Maintenance"),
    )

    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name="rooms")
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    capacity = models.PositiveIntegerField(default=1)
    rent = models.DecimalField(max_digits=10, decimal_places=2)
    rent_type = models.CharField(max_length=20, choices=RENT_TYPE_CHOICES, default="monthly")
    furnished = models.BooleanField(default=False)
    attached_bath = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="available")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("property", "name")



class Availability(models.Model):
    """Track availability periods for rooms (useful if owner blocks dates)."""
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name="availability")
    start_date = models.DateField()
    end_date = models.DateField()
    is_available = models.BooleanField(default=True)

    class Meta:
        indexes = [models.Index(fields=["room", "start_date", "end_date"])]

    def __str__(self):
        status = "Available" if self.is_available else "Blocked"
        return f"{self.room} | {self.start_date} -> {self.end_date} : {status}"


class Booking(models.Model):
    """Booking record for a room/space. Auto-updates room status."""
    DURATION_CHOICES = (
        (1, "1 month"),
        (3, "3 months"),
        (6, "6 months"),
        (12, "12 months"),
    )

    STATUS_CHOICES = (
        ("pending", "Pending"),
        ("confirmed", "Confirmed"),
        ("cancelled", "Cancelled"),
        ("checked_out", "Checked Out"),
    )

    student = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="bookings",
                                limit_choices_to={"role": "student"})
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name="bookings")
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name="bookings")
    booked_at = models.DateTimeField(auto_now_add=True)
    start_date = models.DateField()
    duration_months = models.PositiveSmallIntegerField(choices=DURATION_CHOICES)
    end_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    number_of_occupants = models.PositiveSmallIntegerField(default=1)
    remarks = models.TextField(blank=True)

    class Meta:
        indexes = [models.Index(fields=["student", "room", "start_date"])]

    def save(self, *args, **kwargs):
        # auto-calc end-date
        if not self.end_date and self.start_date and self.duration_months:
            year = self.start_date.year
            month = self.start_date.month + self.duration_months
            year += (month - 1) // 12
            month = ((month - 1) % 12) + 1
            from calendar import monthrange
            day = min(self.start_date.day, monthrange(year, month)[1])
            self.end_date = self.start_date.replace(year=year, month=month, day=day)
        super().save(*args, **kwargs)

    def confirm_booking(self):
        self.status = "confirmed"
        self.room.status = "booked"
        self.room.save()
        self.save()

    def checkout(self):
        self.status = "checked_out"
        self.room.status = "available"
        self.room.save()
        self.save()

    def __str__(self):
        return f"Booking {self.id} by {self.student.user.username} ({self.status})"(models.Model):
    """Booking record for a room/space. Duration stored in months, and derived start/end dates."""
    DURATION_CHOICES = (
        (1, "1 month"),
        (3, "3 months"),
        (6, "6 months"),
        (12, "12 months"),
    )

    STATUS_CHOICES = (
        ("pending", "Pending"),
        ("confirmed", "Confirmed"),
        ("cancelled", "Cancelled"),
        ("completed", "Completed"),
    )

    student = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="bookings",
                                limit_choices_to={"role": "student"})
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name="bookings")
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name="bookings")
    booked_at = models.DateTimeField(auto_now_add=True)
    start_date = models.DateField()
    duration_months = models.PositiveSmallIntegerField(choices=DURATION_CHOICES)
    end_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    number_of_occupants = models.PositiveSmallIntegerField(default=1)
    remarks = models.TextField(blank=True)

    class Meta:
        indexes = [models.Index(fields=["student", "room", "start_date"])]

    def save(self, *args, **kwargs):
        # auto-calc end_date if not provided
        if not self.end_date and self.start_date and self.duration_months:
            # naive calculation: add months
            year = self.start_date.year
            month = self.start_date.month + self.duration_months
            day = self.start_date.day
            # compute year/month rollover
            year += (month - 1) // 12
            month = ((month - 1) % 12) + 1
            # adjust day for month length
            try:
                self.end_date = self.start_date.replace(year=year, month=month)
            except ValueError:
                # handle end of month cases (set to last day of month)
                from calendar import monthrange

                last_day = monthrange(year, month)[1]
                self.end_date = self.start_date.replace(year=year, month=month, day=last_day)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Booking {self.id} by {self.student.user.username} for {self.room} ({self.status})"


class Payment(models.Model):
    """Payments including deposit, first month, recurring rents, refunds."""
    PAYMENT_TYPE = (
        ("deposit", "Security Deposit"),
        ("rent", "Rent"),
        ("refund", "Refund"),
        ("other", "Other"),
    )

    PAYMENT_STATUS = (
        ("initiated", "Initiated"),
        ("success", "Success"),
        ("failed", "Failed"),
        ("refunded", "Refunded"),
    )

    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name="payments")
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    payment_type = models.CharField(max_length=20, choices=PAYMENT_TYPE)
    status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default="initiated")
    provider_transaction_id = models.CharField(max_length=255, blank=True, null=True)
    metadata = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Payment {self.id} ({self.payment_type}) - {self.status}"


class Contract(models.Model):
    """Digital rental agreement between tenant and owner."""
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name="contract")
    signed_by_student = models.BooleanField(default=False)
    signed_by_owner = models.BooleanField(default=False)
    signed_at = models.DateTimeField(blank=True, null=True)
    document = models.FileField(upload_to="contracts/", blank=True, null=True)
    student_signature_file = models.FileField(upload_to="signatures/", blank=True, null=True)
    owner_signature_file = models.FileField(upload_to="signatures/", blank=True, null=True)

    def __str__(self):
        return f"Contract for booking {self.booking.id}"


class Review(models.Model):
    """Review left by students for a property/owner after or during occupancy."""\    
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name="review")
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name="reviews")
    student = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="reviews",
                                limit_choices_to={"role": "student"})
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    title = models.CharField(max_length=200, blank=True)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("booking", "student")

    def __str__(self):
        return f"Review {self.rating} for {self.property.title} by {self.student.user.username}"


class Dispute(models.Model):
    """Dispute raised by student or owner for a booking/payment."""
    RAISED_BY_CHOICES = (
        ("student", "Student"),
        ("owner", "Owner"),
        ("admin", "Admin"),
    )

    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name="disputes")
    raised_by = models.CharField(max_length=20, choices=RAISED_BY_CHOICES)
    raised_by_profile = models.ForeignKey(Profile, on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField(max_length=255)
    description = models.TextField()
    resolved = models.BooleanField(default=False)
    resolution_note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(blank=True, null=True)

    def mark_resolved(self, note: str = ""):
        self.resolved = True
        self.resolution_note = note
        self.resolved_at = timezone.now()
        self.save()

    def __str__(self):
        return f"Dispute for booking {self.booking.id} - {'Resolved' if self.resolved else 'Open'}"


# Signals (optional): create Profile when User is created
from django.db.models.signals import post_save
from django.dispatch import receiver


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    try:
        instance.profile.save()
    except Profile.DoesNotExist:
        Profile.objects.create(user=instance)
