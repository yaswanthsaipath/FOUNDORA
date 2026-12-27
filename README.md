
# FOUNDORA – Campus Lost & Found Platform

FOUNDORA is a web-based Lost and Found platform designed to help students report missing belongings, discover found items, and reconnect people with their lost items.

## Problem Statement

Students often struggle to recover lost belongings on campus because there is no centralized platform to report and search for missing items.

FOUNDORA provides a simple digital solution to make this process easier.

## Features

- Report Lost Items
- Report Found Items
- Browse all reported items
- Search by item name, description, and location
- Filter by category and item type
- Find possible matching reports
- Mark items as returned
- Store reports using SQLite

## Technologies Used

- Python
- Flask
- SQLite
- HTML
- CSS
- Git & GitHub

## How to Run the Project

1. Clone the repository:

   ```bash
   git clone https://github.com/yaswanthsaipath/FOUNDORA.git
   ```

2. Open the project folder:

   ```bash
   cd FOUNDORA
   ```

3. Create a virtual environment:

   ```bash
   python -m venv .venv
   ```

4. Activate it on Windows:

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

5. Install Flask:

   ```bash
   pip install Flask
   ```

6. Run the application:

   ```bash
   python app.py
   ```

7. Open your browser:

   http://127.0.0.1:5000

## Project Status

Working prototype.

## Developer

**Yaswanth Saipathi**

GitHub: https://github.com/yaswanthsaipath

## Screenshots

### Homepage
![FOUNDORA Homepage](screenshots/homepage.png)

## Screenshots

### 1. Homepage
![FOUNDORA Homepage](screenshots/homepage.png)

### 2. Browse Items
![FOUNDORA Browse Items](screenshots/browse_item.png)

### 3. Report Lost Item
![Report Lost Item](screenshots/report_lost_item.png)

### 4. Report Found Item
![Report Found Item](screenshots/report_found_item.png)
