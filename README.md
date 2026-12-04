
# Lostit – Smart Lost and Found Platform

Lostit is a web-based lost and found platform designed to help people recover lost belongings and report found items.

The platform allows users to publish lost or found item reports, search for items, submit ownership claims, and review claims securely.

Lostit also includes a smart matching system that compares item details and images to identify potential matches between lost and found reports.

## Project Goals

- Make reporting lost and found belongings easier.
- Help users identify potentially matching items.
- Provide a secure ownership claim process.
- Reduce the time and effort needed to recover lost belongings.

## Features

### User Authentication
- User registration and login.
- Secure password hashing.
- Session-based authentication.
- Protected routes for authenticated users.

### Lost and Found Reports
- Create lost and found item reports.
- Upload images of reported items.
- Edit and delete your own reports.
- Browse lost and found items.
- Search and filter by keyword, category, and location.

### Ownership Claims
- Submit claims for found items.
- Provide private ownership explanations.
- Prevent duplicate claims.
- Allow item owners to accept or reject claims.
- Automatically reject other pending claims when one is accepted.

### Smart Matching System
- Compare item categories, colors, keywords, locations, and dates.
- Calculate an overall matching score.
- Classify potential matches by confidence level.

### Image Comparison
- Use OpenCV to compare item images.
- Apply ORB feature detection and matching.
- Combine text-based and image-based matching scores when images are available.

### Testing
- Automated tests using pytest.
- Tests for authentication, item management, claims, and matching.
- Error handling and validation tests.

## Technologies Used

### Backend
- Python
- Flask
- Flask-SQLAlchemy
- SQLite

### Frontend
- HTML5
- CSS3
- Jinja2 Templates

### Image Processing
- OpenCV
- NumPy

### Testing
- Pytest

### Development Tools
- Visual Studio Code
- Git
- GitHub

## Installation and Setup

Follow these steps to run Lostit locally.

### 1. Clone the Repository

```bash
git clone https://github.com/takwaboukhaddeja/Lostit.git
cd Lostit
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Virtual Environment

**Windows (PowerShell):**

```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the Application

```bash
python run.py
```

Open your browser and visit:

http://127.0.0.1:5000


## Running Tests

Lostit includes an automated test suite built with Pytest.

To run all tests:

```bash
python -m pytest -v
```

The test suite covers:

- User authentication and authorization.
- Lost and found item management.
- Image upload validation.
- Ownership claim submission and review.
- Smart matching algorithms.
- Image comparison.
- Input validation and error handling.

All tests passed successfully during development.


## Project Structure

```text
Lostit/
│
├── app/
│   ├── __init__.py
│   ├── models.py
│   ├── routes.py
│   ├── matching.py
│   ├── image_matching.py
│   │
│   ├── templates/
│   │   ├── index.html
│   │   ├── items.html
│   │   ├── item_detail.html
│   │   ├── edit_item.html
│   │   ├── login.html
│   │   ├── register.html
│   │   └── report.html
│   │
│   └── static/
│       ├── css/
│       └── js/
│
├── instance/
├── uploads/
├── test_images/
│
├── run.py
├── test_app.py
├── test_matching.py
├── test_matching_unit.py
├── requirements.txt
├── .gitignore
└── README.md
```

### Important Files

- `app/__init__.py` – Initializes the Flask application and database.
- `app/models.py` – Defines the database models.
- `app/routes.py` – Contains application routes and business logic.
- `app/matching.py` – Implements the text-based matching system.
- `app/image_matching.py` – Handles image comparison using OpenCV.
- `run.py` – Starts the Flask application.
- `test_app.py` – Tests application functionality.
- `test_matching.py` and `test_matching_unit.py` – Test matching functionality.
- `requirements.txt` – Lists project dependencies.


### Important Files

- `app/__init__.py` – Initializes the Flask application and database.
- `app/models.py` – Defines the database models.
- `app/routes.py` – Contains application routes and business logic.
- `app/matching.py` – Implements the smart matching system.
- `run.py` – Starts the Flask application.
- `test_app.py` – Tests application functionality.
- `test_matching_unit.py` – Tests the matching algorithms.
- `requirements.txt` – Lists project dependencies.
```

## Privacy and Security

Lostit is designed with user privacy in mind.

- Passwords are securely hashed before being stored.
- Users can only edit or delete their own item reports.
- Only the owner of a found item can review its ownership claims.
- Ownership explanations are submitted privately through the application.
- Personal contact details and distinctive identifying information are not publicly exposed in item listings.

## Project Status

Lostit is an implemented full-stack web application.

The current version includes:
- User authentication and item management.
- Ownership claims and review workflow.
- Text-based smart matching.
- OpenCV image comparison.
- Automated testing with Pytest.

Further improvements and features may be added in future versions.

## Author

Developed as a personal full-stack learning project.

