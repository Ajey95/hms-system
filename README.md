# Hospital Management System

## Overview
The Hospital Management System (HMS) is a web application designed to streamline the management of hospital operations, including patient records, appointments, and user authentication. This project utilizes Flask as the web framework and SQLAlchemy for database management.

## Project Structure
```
hospital-management-system
├── app.py
├── models.py
├── forms.py
├── requirements.txt
├── instance
├── static
│   └── css
│       └── style.css
├── templates
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── dashboard.html
│   ├── patients.html
│   ├── patient_detail.html
│   ├── appointments.html
│   └── 404.html
└── README.md
```

## Installation
1. Clone the repository:
   ```
   git clone <repository-url>
   cd hospital-management-system
   ```

2. Create a virtual environment:
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. Install the required packages:
   ```
   pip install -r requirements.txt
   ```

## Usage
1. Set up the application:
   - Configure your database settings in the `app.py` file.
   - Create the database by running the necessary migrations.

2. Run the application:
   ```
   python app.py
   ```

3. Access the application:
   Open your web browser and go to `http://127.0.0.1:5000`.

## Features
- User authentication (login and registration)
- Patient management (view, add, edit, delete patients)
- Appointment scheduling and management
- User-friendly dashboard for quick access to information

## Contributing
Contributions are welcome! Please submit a pull request or open an issue for any suggestions or improvements.

## License
This project is licensed under the MIT License. See the LICENSE file for more details.