from django.db import migrations
from django.utils import timezone
from datetime import datetime

PROVIDERS = [
    {
        'ticket_code': 'ELEC-014', 'name': 'Ramesh Kumar', 'category': 'Electrician', 'area': 'Governorpet',
        'rate': 350, 'experience_years': 9,
        'bio': 'Handles home wiring, fuse box upgrades, and fan/light installations. Carries his own tools and tests every circuit before leaving.',
        'reviews': [
            ('Divya N.', 5, '2026-07-02', 'Fixed a tripping MCB issue in 20 minutes. Very professional.'),
            ('Kiran M.', 4, '2026-06-18', 'Good work, arrived a little late but explained everything clearly.'),
            ('Sowmya R.', 5, '2026-05-30', 'Rewired my kitchen safely. Highly recommend.'),
        ],
    },
    {
        'ticket_code': 'PLUM-021', 'name': 'Suresh Babu', 'category': 'Plumber', 'area': 'Labbipet',
        'rate': 300, 'experience_years': 12,
        'bio': 'Specialist in leak repairs, bathroom fittings and overhead tank plumbing. Available for emergency same-day visits.',
        'reviews': [
            ('Anil K.', 5, '2026-07-10', 'Stopped a bad leak under the sink fast. Fair pricing.'),
            ('Meera S.', 4, '2026-06-05', 'Solid work on the bathroom fitting, took a bit longer than quoted.'),
        ],
    },
    {
        'ticket_code': 'TUTR-033', 'name': 'Lakshmi Priya', 'category': 'Tutor', 'area': 'Patamata',
        'rate': 500, 'experience_years': 7,
        'bio': 'B.Tech + M.Sc Maths. Teaches Class 8-12 Maths and Physics, and first-year engineering fundamentals. Focus on problem-solving practice.',
        'reviews': [
            ('Harika P.', 5, '2026-07-15', "My son's maths marks improved a lot in one semester."),
            ('Chaitanya V.', 5, '2026-06-22', 'Explains concepts patiently, great for exam prep.'),
            ('Ravi Shankar', 5, '2026-06-01', 'Very structured lessons, always on time.'),
        ],
    },
    {
        'ticket_code': 'CARP-009', 'name': 'Venkat Rao', 'category': 'Carpenter', 'area': 'Benz Circle',
        'rate': 400, 'experience_years': 15,
        'bio': 'Custom furniture, modular wardrobes, and door/window repair. Works from measurement to final polish.',
        'reviews': [
            ('Naveen G.', 4, '2026-06-28', 'Built a nice wardrobe, good finish, slightly over budget.'),
            ('Pallavi T.', 5, '2026-05-14', 'Repaired our old teak door — looks brand new.'),
        ],
    },
    {
        'ticket_code': 'CLEA-018', 'name': 'Anitha Reddy', 'category': 'Cleaner', 'area': 'MG Road',
        'rate': 250, 'experience_years': 5,
        'bio': 'Deep home cleaning, sofa and carpet shampooing, move-in/move-out cleaning packages available.',
        'reviews': [
            ('Swathi B.', 5, '2026-07-08', 'House looked spotless after the deep clean. Booking again.'),
            ('Rahul D.', 4, '2026-06-11', 'Thorough job, arrived with all equipment.'),
        ],
    },
    {
        'ticket_code': 'ACRP-027', 'name': 'Prasad Chowdary', 'category': 'AC Repair', 'area': 'Autonagar',
        'rate': 450, 'experience_years': 10,
        'bio': 'Split & window AC servicing, gas refill, and installation. Also handles annual maintenance contracts.',
        'reviews': [
            ('Bhavana K.', 4, '2026-07-01', 'Fixed the cooling issue quickly, reasonable service charge.'),
            ('Srinivas P.', 5, '2026-05-25', 'Installed a new split AC neatly, no mess left behind.'),
        ],
    },
    {
        'ticket_code': 'PAIN-041', 'name': 'Kavya Sharma', 'category': 'Painter', 'area': 'Currency Nagar',
        'rate': 380, 'experience_years': 6,
        'bio': 'Interior and exterior painting, texture finishes, and waterproofing touch-ups. Free color consultation.',
        'reviews': [
            ('Deepthi Y.', 5, '2026-06-19', 'Beautiful texture finish on the living room wall.'),
            ('Vamsi K.', 4, '2026-05-08', 'Neat work, cleaned up well after finishing.'),
        ],
    },
    {
        'ticket_code': 'APPL-052', 'name': 'Ravi Teja', 'category': 'Appliance Repair', 'area': 'One Town',
        'rate': 320, 'experience_years': 8,
        'bio': 'Washing machine, refrigerator and microwave repair. Genuine spare parts with a 30-day service warranty.',
        'reviews': [
            ('Padma L.', 4, '2026-06-30', 'Fixed the washing machine drum issue same day.'),
            ('Ganesh V.', 5, '2026-05-19', "Honest diagnosis, didn't oversell parts."),
        ],
    },
    {
        'ticket_code': 'TUTR-058', 'name': 'Sita Mahalakshmi', 'category': 'Tutor', 'area': 'Gunadala',
        'rate': 550, 'experience_years': 11,
        'bio': 'MCA graduate teaching English, Computer Science fundamentals and DBMS/Java for B.Tech students. Exam-focused sessions.',
        'reviews': [
            ('Yashwanth R.', 5, '2026-07-05', 'Helped me clear DBMS concepts before my exam — excellent!'),
            ('Nikitha S.', 5, '2026-06-14', 'Very clear explanations of Java and JDBC topics.'),
            ('Om Prakash', 4, '2026-05-27', 'Good sessions, sometimes runs a bit long.'),
        ],
    },
    {
        'ticket_code': 'ELEC-063', 'name': 'Naga Raju', 'category': 'Electrician', 'area': 'Payakapuram',
        'rate': 330, 'experience_years': 4,
        'bio': 'New wiring, inverter setup, and smart switch installation. Quick response for small residential jobs.',
        'reviews': [
            ('Tejaswi M.', 4, '2026-06-24', 'Installed smart switches correctly, gave good advice too.'),
            ('Chandu B.', 5, '2026-05-30', 'Fast and affordable, will call again.'),
        ],
    },
]


def seed_providers(apps, schema_editor):
    Category = apps.get_model('marketplace', 'Category')
    Provider = apps.get_model('marketplace', 'Provider')
    Review = apps.get_model('marketplace', 'Review')

    for data in PROVIDERS:
        category, _ = Category.objects.get_or_create(name=data['category'])
        provider, created = Provider.objects.get_or_create(
            ticket_code=data['ticket_code'],
            defaults={
                'name': data['name'],
                'category': category,
                'area': data['area'],
                'rate': data['rate'],
                'experience_years': data['experience_years'],
                'bio': data['bio'],
            }
        )
        if not created:
            continue
        for name, rating, date_str, text in data['reviews']:
            naive = datetime.strptime(date_str, '%Y-%m-%d')
            aware = timezone.make_aware(naive) if timezone.is_naive(naive) else naive
            Review.objects.create(provider=provider, name=name, rating=rating, text=text, created_at=aware)


def unseed_providers(apps, schema_editor):
    Provider = apps.get_model('marketplace', 'Provider')
    codes = [d['ticket_code'] for d in PROVIDERS]
    Provider.objects.filter(ticket_code__in=codes, user__isnull=True).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('marketplace', '0003_seed_categories'),
    ]

    operations = [
        migrations.RunPython(seed_providers, unseed_providers),
    ]
