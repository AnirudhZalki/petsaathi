import uuid
import qrcode
from io import BytesIO
from django.core.files import File
from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse


class Pet(models.Model):
    PLAN_CHOICES = [('FREE', 'Free'), ('PREMIUM', 'Premium')]

    # Unique public ID for QR code scanning
    public_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='pets')

    # Pet Info
    name = models.CharField(max_length=100)
    photo = models.ImageField(upload_to='pet_photos/', null=True, blank=True)
    breed = models.CharField(max_length=100, blank=True)
    age = models.CharField(max_length=50, blank=True)
    weight = models.CharField(max_length=20, blank=True)

    # Medical & Insurance
    medical_notes = models.TextField(blank=True, help_text="Allergies, medication, etc.")
    vaccination_status = models.CharField(max_length=200, blank=True)
    vet_contact = models.CharField(max_length=100, blank=True)
    insurance_policy = models.CharField(max_length=100, blank=True)

    # Contact Info
    owner_display_name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=20)
    alternate_contact = models.CharField(max_length=20, blank=True)
    address_optional = models.TextField(blank=True)

    # Status & Analytics (Required for Business Model / Dashboard)
    is_lost = models.BooleanField(default=False)
    plan_type = models.CharField(max_length=10, choices=PLAN_CHOICES, default='FREE')
    scan_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    # QR Code Storage
    qr_code = models.ImageField(upload_to='qr_codes/', blank=True)

    def __str__(self):
        return f"{self.name} ({self.owner.username})"

    def get_absolute_url(self):
        return reverse('public_profile', kwargs={'public_id': str(self.public_id)})

    def save(self, *args, **kwargs):
        """Auto-generate QR code pointing to the public profile URL"""
        if not self.qr_code:
            # Note: In production, use a full domain instead of localhost
            url = f"http://127.0.0.1:8000{self.get_absolute_url()}"

            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(url)
            qr.make(fit=True)

            # Generate an Indigo-colored QR for the Business UI look
            qr_image = qr.make_image(fill_color="#4338ca", back_color="white")

            buffer = BytesIO()
            qr_image.save(buffer, format='PNG')

            fname = f'qr-{self.name}-{self.public_id}.png'
            self.qr_code.save(fname, File(buffer), save=False)

        super().save(*args, **kwargs)


class FinderReport(models.Model):
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE, related_name='reports')
    finder_name = models.CharField(max_length=100)
    finder_contact = models.CharField(max_length=50)
    message = models.TextField()

    # AI and GPS Data Fields
    ai_advice = models.TextField(blank=True, null=True)
    lat = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    lng = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    location_text = models.CharField(max_length=255, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Report for {self.pet.name} by {self.finder_name}"