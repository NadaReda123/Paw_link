# PawLink – Pet Care & Veterinary Clinic App

## Overview
PawLink is a desktop application developed using Python to help pet owners find veterinary clinics, explore pet adoption listings, and manage pet-related information.

The application provides a user-friendly interface for browsing clinics, searching for veterinary services, and interacting with adoption listings through different user roles and permissions.

## Features

### Veterinary Clinics
- Browse available veterinary clinics.
- Search for clinics.
- View clinic details and available services.
- Explore clinic locations and contact information.

### Pet Adoption
- Browse pets available for adoption.
- View pet details.
- Add new adoption listings.
- Manage personal listings.
- Add listings to favorites.

### User Management
- User registration and login.
- User profile management.
- Password management.
- Role-based access control.

### Admin Dashboard
- Manage veterinary clinics.
- Add and manage veterinary services.
- Manage clinic locations.
- Moderate adoption listings.
- Manage user permissions.

## Technologies Used
- Python
- Tkinter
- SQLite
- Pillow (PIL)
- Unittest

## Database
The application uses SQLite to manage relational data, including:
- Users
- Clinics
- Services
- Clinic Services
- Adoption Listings
- Pets
- Locations
- Favorites

## User Roles
- **Visitor:** Browse clinics and view adoption listings.
- **User:** Browse services, create adoption listings, manage personal listings, and save favorites.
- **Admin:** Manage clinics, services, locations, and adoption listings.

## Testing
The project includes unit tests covering:
- Database operations.
- User permissions.
- Application settings.

To run the tests:

```bash
python -m unittest discover -s tests -t . -v
```

## Installation

1. Clone the repository.
2. Navigate to the project directory.
3. Install the required dependencies:

```bash
pip install -r requirements.txt
```

4. Run the application:

```bash
python main.py
```

## My Contribution
This project was developed as a team project. My contributions included:
- UI design and implementation.
- Python application development.
- Database implementation and integration.
- System diagrams.
- Team collaboration.

## Project Purpose
PawLink aims to make veterinary services and pet adoption information more accessible through a centralized desktop application.
