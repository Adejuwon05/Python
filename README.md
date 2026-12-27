# Simple Django User App with SQLite

A beginner project covering Django's built-in User model, registration, login,
logout, and a home page that requires login. Uses Django 5.2 and Python 3.10–3.14.

## Run the downloaded project

Extract the ZIP and open the `simple_django_auth` folder in VS Code.
In the terminal, make sure you are in the folder containing `manage.py`.

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Windows PowerShell (use this activation command instead of `source`):

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/register/ and create an account. Then log in.
Read the displayed password requirements; weak passwords are rejected.
No database server or separate SQLite installation is needed.

## Main files

| File | Purpose |
| --- | --- |
| `manage.py` | Runs Django commands |
| `config/settings.py` | Installed apps, SQLite, authentication redirects |
| `config/urls.py` | Connects the project to the accounts URLs |
| `accounts/urls.py` | Home, registration, login, and logout routes |
| `accounts/views.py` | Registration logic and protected home page |
| `accounts/models.py` | Left unchanged because we use the built-in User model |
| `accounts/templates/accounts/base.html` | Shared layout, navigation, logout form |
| `accounts/templates/accounts/register.html` | Registration form |
| `accounts/templates/accounts/login.html` | Login form |
| `accounts/templates/accounts/home.html` | Logged-in user's home page |
| `accounts/tests.py` | Checks account creation, validation, and authentication |
| `db.sqlite3` | Database file, created when you run migrate |

## 1. User model

A model represents stored data. Django already supplies the User model:

```python
from django.contrib.auth.models import User
```

It includes username, password hash, email, first name, and last name.
This project's registration form asks only for a username, password, and
password confirmation. Email and names remain blank.

Django stores users in the SQLite `auth_user` table. The form's `save()` method
hashes the password before saving. Do not save plain text to `user.password`.

To explore registered users, run:

```bash
python manage.py shell
```

```python
from django.contrib.auth.models import User
User.objects.all()
User.objects.values("id", "username")
exit()
```

## 2. Registration

Read `accounts/views.py`. A GET request shows an empty `UserCreationForm`.
A POST request supplies submitted data. `form.is_valid()` checks the username
and passwords. `form.save()` creates the user and hashes the password. The view
then redirects to login. Invalid submissions redisplay the form with errors.
Registration creates an account; the user signs in separately afterward.

## 3. Login

In `accounts/urls.py`, Django's `LoginView` displays our login template,
checks the supplied credentials, and establishes a session when they are valid.
`LOGIN_REDIRECT_URL = "home"` sends the user to the home page by default.
The hidden `next` field preserves the page originally requested.

## 4. Protected home page

The `@login_required` decorator above `home()` sends visitors without a login
session to the login page. After login, `request.user` identifies the user.
In templates, `{{ user.username }}` displays their username.

## 5. Logout

`LogoutView` ends the login session. The navigation submits a POST form with a
CSRF token. `LOGOUT_REDIRECT_URL = "login"` sends the user back to login.
Logging out leaves the user's account in SQLite so they can log in again later.
Use the Logout button: opening `/logout/` directly is a GET and returns 405.

## 6. SQLite and settings

The generated settings keep SQLite enabled:

```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}
```

`accounts` is added to `INSTALLED_APPS`. The default auth, sessions, middleware,
and template context processors stay enabled. `APP_DIRS=True` discovers templates
inside the accounts app. Authentication redirects are at the bottom of settings.

`python manage.py migrate` creates Django's built-in user and session tables.
No custom model was added, so this project does not require `makemigrations`.

## Re-create the starting folders yourself

In a separate empty folder with your virtual environment active:

```bash
python -m pip install "Django>=5.2,<5.3"
django-admin startproject config .
python manage.py startapp accounts
```

Then copy the accounts views, URLs and templates from this project, add
`accounts` to `INSTALLED_APPS`, add its URL include in `config/urls.py`, and
copy the three authentication redirect settings. Keep Django's generated auth,
session and template settings. Run migrate, then runserver.

## Check the app

1. Open `/` while logged out: you should reach login.
2. Register a new username and matching strong passwords.
3. Log in: the home page should show your username.
4. Click Logout: you should reach login.
5. Open `/` again: it should still require login.
6. Try mismatching passwords, an existing username, and incorrect login details.

Run the automated checks:

```bash
python manage.py check
python manage.py test accounts
```

## Optional: see users in the admin site

Stop the server with Ctrl+C, then run:

```bash
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/admin/ and log in using the superuser account. Select
Users to see accounts. The default User model is already registered in admin.

## Practice

1. Add a sentence to the home page explaining what the app does.
2. Display the user's account creation date with `{{ user.date_joined }}`.
3. Change the page title and button colours in the base template.

This is a local learning project; settings use DEBUG=True and a development key.

References:
- https://docs.djangoproject.com/en/5.2/topics/auth/default/
- https://docs.djangoproject.com/en/5.2/intro/tutorial02/
