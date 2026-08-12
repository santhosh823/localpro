from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm
from .models import Review, Booking, Category, CustomerProfile, Provider

User = get_user_model()


class LoginForm(AuthenticationForm):
    """Shared login form used by both the customer and worker tabs."""
    username = forms.CharField(widget=forms.TextInput(attrs={'placeholder': 'Username'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Password'}))


class CustomerSignUpForm(forms.Form):
    full_name = forms.CharField(max_length=100, label='Full name',
                                 widget=forms.TextInput(attrs={'placeholder': 'e.g. Priya Menon'}))
    username = forms.CharField(max_length=150, label='Choose a username',
                                widget=forms.TextInput(attrs={'placeholder': 'e.g. priya123'}))
    email = forms.EmailField(label='Email address',
                              widget=forms.EmailInput(attrs={'placeholder': 'you@example.com'}))
    phone = forms.CharField(max_length=10, label='Phone number',
                             widget=forms.TextInput(attrs={'placeholder': '10-digit mobile number'}))
    location = forms.CharField(max_length=150, label='Location / address',
                                widget=forms.TextInput(attrs={'placeholder': 'Area, city'}))
    password1 = forms.CharField(label='Password', widget=forms.PasswordInput(attrs={'placeholder': 'Create a password'}))
    password2 = forms.CharField(label='Confirm password', widget=forms.PasswordInput(attrs={'placeholder': 'Re-enter password'}))

    def clean_username(self):
        username = self.cleaned_data['username'].strip()
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError('That username is already taken.')
        return username

    def clean_email(self):
        email = self.cleaned_data['email'].strip()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with that email already exists.')
        return email

    def clean_phone(self):
        phone = self.cleaned_data['phone'].strip()
        if not phone.isdigit() or len(phone) != 10:
            raise forms.ValidationError('Enter a valid 10-digit phone number.')
        return phone

    def clean(self):
        cleaned = super().clean()
        p1, p2 = cleaned.get('password1'), cleaned.get('password2')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', 'Passwords do not match.')
        return cleaned

    def save(self):
        data = self.cleaned_data
        first, _, last = data['full_name'].partition(' ')
        user = User.objects.create_user(
            username=data['username'], email=data['email'], password=data['password1'],
            first_name=first, last_name=last,
        )
        CustomerProfile.objects.create(user=user, phone=data['phone'], location=data['location'])
        return user


class WorkerSignUpForm(forms.Form):
    full_name = forms.CharField(max_length=100, label='Full name',
                                 widget=forms.TextInput(attrs={'placeholder': 'e.g. Ramesh Kumar'}))
    username = forms.CharField(max_length=150, label='Choose a username',
                                widget=forms.TextInput(attrs={'placeholder': 'e.g. ramesh_elec'}))
    email = forms.EmailField(label='Email address',
                              widget=forms.EmailInput(attrs={'placeholder': 'you@example.com'}))
    phone = forms.CharField(max_length=10, label='Phone number',
                             widget=forms.TextInput(attrs={'placeholder': '10-digit mobile number'}))
    location = forms.CharField(max_length=150, label='Service area / location',
                                widget=forms.TextInput(attrs={'placeholder': 'Area, city you work in'}))
    category = forms.ModelChoiceField(queryset=Category.objects.all(), label='Trade / category',
                                       empty_label='Select a category')
    experience_years = forms.IntegerField(min_value=0, label='Years of experience',
                                           widget=forms.NumberInput(attrs={'placeholder': 'e.g. 3'}))
    rate = forms.IntegerField(min_value=0, label='Hourly rate (₹)',
                               widget=forms.NumberInput(attrs={'placeholder': 'e.g. 300'}))
    bio = forms.CharField(label='About your work', widget=forms.Textarea(
        attrs={'placeholder': 'Skills, specialities, past work…', 'rows': 3}))
    password1 = forms.CharField(label='Password', widget=forms.PasswordInput(attrs={'placeholder': 'Create a password'}))
    password2 = forms.CharField(label='Confirm password', widget=forms.PasswordInput(attrs={'placeholder': 'Re-enter password'}))

    def clean_username(self):
        username = self.cleaned_data['username'].strip()
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError('That username is already taken.')
        return username

    def clean_email(self):
        email = self.cleaned_data['email'].strip()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with that email already exists.')
        return email

    def clean_phone(self):
        phone = self.cleaned_data['phone'].strip()
        if not phone.isdigit() or len(phone) != 10:
            raise forms.ValidationError('Enter a valid 10-digit phone number.')
        return phone

    def clean(self):
        cleaned = super().clean()
        p1, p2 = cleaned.get('password1'), cleaned.get('password2')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', 'Passwords do not match.')
        return cleaned

    def save(self):
        data = self.cleaned_data
        first, _, last = data['full_name'].partition(' ')
        user = User.objects.create_user(
            username=data['username'], email=data['email'], password=data['password1'],
            first_name=first, last_name=last,
        )
        last_id = (Provider.objects.count() or 0) + 1
        prefix = ''.join(c for c in data['category'].name.upper() if c.isalpha())[:4] or 'PRO'
        ticket_code = f'{prefix}-{last_id:03d}'
        while Provider.objects.filter(ticket_code=ticket_code).exists():
            last_id += 1
            ticket_code = f'{prefix}-{last_id:03d}'
        Provider.objects.create(
            user=user, ticket_code=ticket_code, name=data['full_name'], category=data['category'],
            area=data['location'], phone=data['phone'], email=data['email'],
            rate=data['rate'], experience_years=data['experience_years'], bio=data['bio'],
        )
        return user


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['name', 'rating', 'text']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'e.g. Priya M.'}),
            'rating': forms.RadioSelect,
            'text': forms.Textarea(attrs={'placeholder': "How did the job go?", 'rows': 3}),
        }
        labels = {
            'name': 'Your name',
            'rating': 'Your rating',
            'text': 'Your review',
        }


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['customer_name', 'phone', 'day', 'time_slot', 'note']
        widgets = {
            'customer_name': forms.TextInput(attrs={'placeholder': 'Full name'}),
            'phone': forms.TextInput(attrs={'placeholder': '10-digit mobile number'}),
            'day': forms.RadioSelect,
            'time_slot': forms.RadioSelect,
            'note': forms.Textarea(attrs={'placeholder': 'Describe the job briefly\u2026', 'rows': 3}),
        }
        labels = {
            'customer_name': 'Your name',
            'phone': 'Phone number',
            'day': 'Pick a day',
            'time_slot': 'Pick a slot',
            'note': 'Job note (optional)',
        }
