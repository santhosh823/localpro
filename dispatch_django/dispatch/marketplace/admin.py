from django.contrib import admin
from .models import Category, Provider, Review, Booking, CustomerProfile


class ReviewInline(admin.TabularInline):
    model = Review
    extra = 0


class BookingInline(admin.TabularInline):
    model = Booking
    extra = 0
    readonly_fields = ('ticket_id', 'created_at')


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon_key', 'provider_count')
    search_fields = ('name',)

    def provider_count(self, obj):
        return obj.providers.count()


@admin.register(Provider)
class ProviderAdmin(admin.ModelAdmin):
    list_display = ('ticket_code', 'name', 'category', 'area', 'phone', 'rate', 'experience_years', 'avg_rating', 'user')
    list_filter = ('category', 'area')
    search_fields = ('name', 'area', 'bio', 'ticket_code', 'phone', 'email')
    inlines = [ReviewInline, BookingInline]

    def avg_rating(self, obj):
        reviews = obj.reviews.all()
        if not reviews:
            return '—'
        return round(sum(r.rating for r in reviews) / len(reviews), 1)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('provider', 'name', 'rating', 'created_at')
    list_filter = ('rating',)
    search_fields = ('name', 'text', 'provider__name')


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'location', 'created_at')
    search_fields = ('user__username', 'user__email', 'phone', 'location')


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('ticket_id', 'provider', 'customer_name', 'phone', 'day', 'time_slot', 'status', 'created_at')
    list_filter = ('status', 'day')
    search_fields = ('ticket_id', 'customer_name', 'phone', 'provider__name')
    readonly_fields = ('ticket_id', 'created_at')
