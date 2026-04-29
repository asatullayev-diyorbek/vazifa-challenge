"""
Django settings for ranking_project.
"""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'django-insecure-change-this-in-production-use-env-variable'

DEBUG = True

ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    # Unfold must be before django.contrib.admin
    "unfold",
    "unfold.contrib.filters",
    "unfold.contrib.forms",
    "unfold.contrib.inlines",
    "unfold.contrib.import_export",

    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Third party
    'colorfield',

    # Our app
    'ranking_app',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'ranking_project.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'ranking_project.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    },
    # 'default': {
    #     'ENGINE': 'django.db.backends.postgresql',
    #     'NAME': 'ranking_db',
    #     'USER': 'ranking_user',
    #     'PASSWORD': 'ranking_pass',
    #     'HOST': 'localhost',
    #     'PORT': '5432',
    # }
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'uz'
TIME_ZONE = 'Asia/Tashkent'
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ─── UNFOLD CONFIGURATION ─────────────────────────────────────────────────────
UNFOLD = {
    "SITE_TITLE": "Team Ranking Admin",
    "SITE_HEADER": "🏆 Jamoaviy Ranking Tizimi",
    "SITE_SUBHEADER": "O'quvchilar natijalarini boshqarish",
    "SITE_URL": "/",
    "SITE_ICON": {
        "light": lambda request: "/static/icons/logo-light.svg",
        "dark": lambda request: "/static/icons/logo-dark.svg",
    },
    "SITE_LOGO": {
        "light": lambda request: "/static/icons/logo-light.svg",
        "dark": lambda request: "/static/icons/logo-dark.svg",
    },
    "SITE_SYMBOL": "school",
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,
    "ENVIRONMENT": "ranking_project.settings.environment_callback",
    "DASHBOARD_CALLBACK": "ranking_app.admin_dashboard.dashboard_callback",
    "LOGIN": {
        "image": lambda request: "/static/images/login-bg.svg",
    },
    "STYLES": [
        lambda request: "/static/css/admin_custom.css",
    ],
    "COLORS": {
        "primary": {
            "50": "240 249 255",
            "100": "224 242 254",
            "200": "186 230 253",
            "300": "125 211 252",
            "400": "56 189 248",
            "500": "14 165 233",
            "600": "2 132 199",
            "700": "3 105 161",
            "800": "7 89 133",
            "900": "12 74 110",
            "950": "8 47 73",
        },
    },
    "EXTENSIONS": {
        "modeltranslation": {
            "flags": {},
        },
    },
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": False,
        "navigation": [
            {
                "title": "Boshqaruv",
                "separator": False,
                "collapsible": False,
                "items": [
                    {
                        "title": "Dashboard",
                        "icon": "dashboard",
                        "link": "/admin/",
                    },
                ],
            },
            {
                "title": "Asosiy tuzilma",
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": "Guruhlar",
                        "icon": "groups",
                        "link": "/admin/ranking_app/group/",
                    },
                    {
                        "title": "Jamoalar",
                        "icon": "diversity_3",
                        "link": "/admin/ranking_app/team/",
                    },
                    {
                        "title": "O'quvchilar",
                        "icon": "person",
                        "link": "/admin/ranking_app/student/",
                    },
                    {
                        "title": "Jamoa a'zoligi",
                        "icon": "group_add",
                        "link": "/admin/ranking_app/teammembership/",
                    },
                ],
            },
            {
                "title": "O'quv jarayoni",
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": "O'quv oylari",
                        "icon": "calendar_month",
                        "link": "/admin/ranking_app/studymonth/",
                    },
                    {
                        "title": "Darslar",
                        "icon": "menu_book",
                        "link": "/admin/ranking_app/lesson/",
                    },
                ],
            },
            {
                "title": "Natijalar",
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": "Davomat",
                        "icon": "how_to_reg",
                        "link": "/admin/ranking_app/attendance/",
                    },
                    {
                        "title": "Uyga vazifalar",
                        "icon": "assignment",
                        "link": "/admin/ranking_app/homework/",
                    },
                    {
                        "title": "Qo'shimcha ballar",
                        "icon": "star",
                        "link": "/admin/ranking_app/extrapoints/",
                    },
                ],
            },
            {
                "title": "Hisobotlar",
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": "🌐 Ranking sahifasi",
                        "icon": "leaderboard",
                        "link": "/ranking/",
                    },
                ],
            },
        ],
    },
    "TABS": [
        {
            "models": ["ranking_app.group"],
            "items": [
                {"title": "Guruh ma'lumotlari", "link": "/admin/ranking_app/group/"},
                {"title": "Guruh jamoalari", "link": "/admin/ranking_app/team/"},
            ],
        },
    ],
}


def environment_callback(request):
    return ["Ishlab chiqish", "warning"]
