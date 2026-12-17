# Fake Vote Detection System

A Django-based voting application designed to support voter verification and help prevent duplicate voting through OTP-based login, face verification, and voting-status tracking.

## Features

- **Voter Registration:** Register users with profile details.
- **Mobile Number Login:** Identify registered voters using their mobile number.
- **OTP Verification:** Verify login using a session-based OTP.
- **Face Verification:** Compare a captured face image with the registered profile photo using the `face_recognition` library.
- **Candidate Management:** Display candidates, their details, photos, and political parties.
- **Secure Voting Flow:** Require face verification before accessing the candidate voting process.
- **Duplicate Vote Prevention:** Track whether a voter has already voted.
- **Voting Status:** Display the voter's voting status.
- **Django Admin:** Manage application data through the Django administration interface.

## Technologies Used

- Python
- Django
- SQLite
- HTML
- CSS
- JavaScript
- Pillow
- face_recognition
- ImageHash
- NumPy

## Project Structure

```text
Fake_vote_detection_history_clean2/
│
├── .gitignore
├── .env
│
└── fake_vote_detection/
    ├── manage.py
    ├── models.py
    │
    ├── candidates/
    ├── page/
    ├── vote/
    │   ├── migrations/
    │   ├── static/
    │   ├── templates/
    │   ├── forms.py
    │   ├── models.py
    │   ├── signals.py
    │   ├── urls.py
    │   └── views.py
    │
    └── fake_vote_detection/
        ├── settings.py
        ├── urls.py
        ├── asgi.py
        └── wsgi.py
```

## Database Models

- **Profile:** Stores voter information and voting status.
- **Department:** Stores department details.
- **Party:** Stores political party information and logos.
- **Candidate:** Stores candidate details, photos, and party information.
- **Vote:** Stores submitted vote records and timestamps.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/vismayavinod9567-cyber/Fake_vote_detection_system.git
cd Fake_vote_detection_system
```

### 2. Create a Virtual Environment

```bash
python -m venv env
```

Activate it on Windows:

```bash
env\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install Django python-dotenv Pillow ImageHash numpy face-recognition django-colorfield django-admin-interface
```

If face-recognition installation fails, install its required native dependencies for your operating system.

### 4. Configure Environment Variables

Create a `.env` file in the repository root:

```env
SECRET_KEY=your-new-secret-key
DEBUG=True
```

Generate your own Django secret key. Never commit the `.env` file.

### 5. Run Database Migrations

```bash
cd fake_vote_detection
python manage.py makemigrations
python manage.py migrate
```

### 6. Create an Admin Account

```bash
python manage.py createsuperuser
```

### 7. Start the Development Server

```bash
python manage.py runserver
```

Open the application:

```text
http://127.0.0.1:8000/
```

Django Admin:

```text
http://127.0.0.1:8000/admin/
```

## Important Notes

- OTP generation currently uses console output. A real SMS gateway is not configured.
- Face verification requires a registered voter profile photo.
- The application uses SQLite for local development.
- Configure a production-grade database, secure hosting, and appropriate security controls before real-world use.
- Do not use real Aadhaar numbers or other sensitive personal information in public demonstrations.

## Future Improvements

- Integrate a real SMS gateway for OTP delivery.
- Improve voter identity verification.
- Add enhanced election result reporting.
- Improve deployment and production security.

## Disclaimer

This project is developed for educational and demonstration purposes. It is not a certified election platform and should not be used for official elections without independent security, privacy, and legal assessments.
