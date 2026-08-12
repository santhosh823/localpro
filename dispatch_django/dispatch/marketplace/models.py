from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator, RegexValidator
from django.db import models
from django.utils import timezone

phone_validator = RegexValidator(
    regex=r'^\d{10}$',
    message='Enter a valid 10-digit phone number.'
)


class CustomerProfile(models.Model):
    """Basic details collected right after a customer signs up."""
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='customer_profile')
    phone = models.CharField(max_length=10, validators=[phone_validator])
    location = models.CharField(max_length=150)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.get_full_name() or self.user.username} (customer)'


class Category(models.Model):
    name = models.CharField(max_length=50, unique=True)
    icon_key = models.CharField(
        max_length=50, blank=True,
        help_text='Matches an icon defined in marketplace_extras template tags.'
    )

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return self.name


class Provider(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='provider_profile', null=True, blank=True,
        help_text='Worker account this listing belongs to (if self-registered).'
    )
    ticket_code = models.CharField(max_length=20, unique=True, help_text='e.g. ELEC-014')
    name = models.CharField(max_length=100)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='providers')
    area = models.CharField(max_length=100, help_text='Service location')
    phone = models.CharField(max_length=10, validators=[phone_validator], blank=True)
    email = models.EmailField(blank=True)
    rate = models.PositiveIntegerField(help_text='Hourly rate in INR')
    experience_years = models.PositiveIntegerField(default=1)
    bio = models.TextField()

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.category})'

    @property
    def initials(self):
        parts = self.name.split()
        return ''.join(p[0] for p in parts[:2]).upper()


class Review(models.Model):
    RATING_CHOICES = [(i, f'{i} star{"s" if i != 1 else ""}') for i in range(1, 6)]

    provider = models.ForeignKey(Provider, on_delete=models.CASCADE, related_name='reviews')
    name = models.CharField(max_length=100)
    rating = models.PositiveSmallIntegerField(
        choices=RATING_CHOICES,
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    text = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.rating}\u2605 review for {self.provider.name} by {self.name}'

    @property
    def stars_range(self):
        return range(self.rating)

    @property
    def empty_stars_range(self):
        return range(5 - self.rating)


class Booking(models.Model):
    DAY_CHOICES = [('Today', 'Today'), ('Tomorrow', 'Tomorrow'), ('Wed', 'Wed')]
    TIME_CHOICES = [(t, t) for t in ['9:00 AM', '11:30 AM', '2:00 PM', '4:30 PM', '6:00 PM']]
    STATUS_CHOICES = [('confirmed', 'Confirmed'), ('cancelled', 'Cancelled')]

    ticket_id = models.CharField(max_length=20, unique=True, blank=True)
    provider = models.ForeignKey(Provider, on_delete=models.CASCADE, related_name='bookings')
    customer_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=10, validators=[phone_validator])
    day = models.CharField(max_length=20, choices=DAY_CHOICES)
    time_slot = models.CharField(max_length=20, choices=TIME_CHOICES)
    note = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='confirmed')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.ticket_id or "pending"} \u2014 {self.provider.name} for {self.customer_name}'

    def save(self, *args, **kwargs):
        is_new = self._state.adding
        super().save(*args, **kwargs)
        if is_new and not self.ticket_id:
            self.ticket_id = f'BK-{1000 + self.pk}'
            super().save(update_fields=['ticket_id'])
