from django.contrib import messages
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.db.models import Avg, Count, Q
from django.db.models.functions import Coalesce
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse

from .forms import BookingForm, ReviewForm, LoginForm, CustomerSignUpForm, WorkerSignUpForm
from .models import Booking, Category, Provider, Review


def _annotated_providers():
    return Provider.objects.select_related('category').annotate(
        avg_rating=Coalesce(Avg('reviews__rating'), 0.0),
        review_count=Count('reviews', distinct=True),
    )


SORT_MAP = {
    'rating': ('-avg_rating', 'name'),
    'reviews': ('-review_count', 'name'),
    'price-low': ('rate', 'name'),
    'price-high': ('-rate', 'name'),
}


def home(request):
    q = request.GET.get('q', '').strip()
    category = request.GET.get('category', '').strip()
    sort = request.GET.get('sort', 'rating')

    providers = _annotated_providers()

    if q:
        providers = providers.filter(
            Q(name__icontains=q)
            | Q(bio__icontains=q)
            | Q(area__icontains=q)
            | Q(category__name__icontains=q)
        )
    if category:
        providers = providers.filter(category__name=category)

    providers = providers.order_by(*SORT_MAP.get(sort, SORT_MAP['rating']))

    categories = Category.objects.annotate(provider_count=Count('providers')).order_by('name')

    context = {
        'providers': providers,
        'categories': categories,
        'q': q,
        'selected_category': category,
        'sort': sort,
        'total_providers': Provider.objects.count(),
        'total_categories': Category.objects.count(),
        'total_reviews': Review.objects.count(),
    }
    return render(request, 'marketplace/home.html', context)


def provider_detail(request, pk):
    provider = get_object_or_404(_annotated_providers(), pk=pk)
    tab = request.GET.get('tab', 'details')
    review_form = ReviewForm()
    booking_form = BookingForm()

    if request.method == 'POST':
        if 'submit_review' in request.POST:
            review_form = ReviewForm(request.POST)
            if review_form.is_valid():
                review = review_form.save(commit=False)
                review.provider = provider
                review.save()
                messages.success(request, 'Review posted \u2014 thanks for the feedback!')
                return redirect(f"{request.path}?tab=reviews")
            tab = 'reviews'
        elif 'submit_booking' in request.POST:
            booking_form = BookingForm(request.POST)
            if booking_form.is_valid():
                booking = booking_form.save(commit=False)
                booking.provider = provider
                booking.save()
                my_bookings = request.session.get('my_bookings', [])
                my_bookings.append(booking.id)
                request.session['my_bookings'] = my_bookings
                messages.success(request, f'Booking confirmed \u2014 ticket {booking.ticket_id}')
                return redirect(f"{request.path}?tab=book&confirmed={booking.ticket_id}")
            tab = 'book'

    confirmed_booking = None
    confirmed_ticket = request.GET.get('confirmed')
    if confirmed_ticket:
        confirmed_booking = Booking.objects.filter(ticket_id=confirmed_ticket, provider=provider).first()

    context = {
        'provider': provider,
        'reviews': provider.reviews.all().order_by('-created_at'),
        'tab': tab,
        'review_form': review_form,
        'booking_form': booking_form,
        'confirmed_booking': confirmed_booking,
    }
    return render(request, 'marketplace/provider_detail.html', context)


def my_bookings(request):
    ids = request.session.get('my_bookings', [])
    bookings = (
        Booking.objects.filter(id__in=ids)
        .select_related('provider', 'provider__category')
        .order_by('-created_at')
    )
    return render(request, 'marketplace/my_bookings.html', {'bookings': bookings})


def cancel_booking(request, pk):
    if request.method == 'POST':
        ids = request.session.get('my_bookings', [])
        if pk in ids:
            Booking.objects.filter(pk=pk).delete()
            ids.remove(pk)
            request.session['my_bookings'] = ids
            messages.success(request, 'Booking cancelled.')
    return redirect('marketplace:my_bookings')


def account_login(request):
    """Single login page with two sections — Customer and Worker."""
    active_tab = request.POST.get('role') if request.method == 'POST' else request.GET.get('role', 'customer')
    if active_tab not in ('customer', 'worker'):
        active_tab = 'customer'

    customer_form = LoginForm(request, prefix='customer')
    worker_form = LoginForm(request, prefix='worker')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST, prefix=active_tab)
        if form.is_valid():
            user = form.get_user()
            is_worker = hasattr(user, 'provider_profile')
            if active_tab == 'worker' and not is_worker:
                form.add_error(None, 'This account is registered as a customer. Use the Customer tab instead.')
            elif active_tab == 'customer' and is_worker and not hasattr(user, 'customer_profile'):
                form.add_error(None, 'This account is registered as a worker. Use the Worker tab instead.')
            else:
                auth_login(request, user)
                messages.success(request, f'Welcome back, {user.first_name or user.username}!')
                if is_worker:
                    return redirect('marketplace:worker_dashboard')
                return redirect('marketplace:home')
        if active_tab == 'customer':
            customer_form = form
        else:
            worker_form = form

    return render(request, 'marketplace/login.html', {
        'active_tab': active_tab,
        'customer_form': customer_form,
        'worker_form': worker_form,
    })


def account_logout(request):
    auth_logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('marketplace:home')


def register_customer(request):
    if request.method == 'POST':
        form = CustomerSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            messages.success(request, f'Account created — welcome, {user.first_name or user.username}!')
            return redirect('marketplace:home')
    else:
        form = CustomerSignUpForm()
    return render(request, 'marketplace/register_customer.html', {'form': form})


def register_worker(request):
    if request.method == 'POST':
        form = WorkerSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            messages.success(request, f'Worker account created — welcome, {user.first_name or user.username}!')
            return redirect('marketplace:worker_dashboard')
    else:
        form = WorkerSignUpForm()
    return render(request, 'marketplace/register_worker.html', {'form': form})


def worker_dashboard(request):
    """Worker-only view — a different interface from the customer's My Bookings page.
    Shows the bookings customers have placed with this worker, with contact details."""
    if not request.user.is_authenticated:
        messages.info(request, 'Please log in with your worker account first.')
        return redirect(f"{reverse('marketplace:login')}?role=worker")

    provider = getattr(request.user, 'provider_profile', None)
    if provider is None:
        messages.error(request, 'That account is not registered as a worker.')
        return redirect('marketplace:home')

    status_filter = request.GET.get('status', '')
    bookings = provider.bookings.all().order_by('-created_at')
    if status_filter in ('confirmed', 'cancelled'):
        bookings = bookings.filter(status=status_filter)

    context = {
        'provider': provider,
        'bookings': bookings,
        'status_filter': status_filter,
        'total_count': provider.bookings.count(),
        'confirmed_count': provider.bookings.filter(status='confirmed').count(),
        'cancelled_count': provider.bookings.filter(status='cancelled').count(),
    }
    return render(request, 'marketplace/worker_dashboard.html', context)
