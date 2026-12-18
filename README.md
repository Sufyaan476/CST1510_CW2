# CST1510_CW2
## CoviTrack App

## Description
A web application developed using Python and Streamlit to visualise, analyse and comapre Covid-19 data.

## Features
- User Login and Registration
- Data table with Covid-19 information
- Interactive Dashboard with graphs
- Explore page with maps and charts
- Database Management
- Ask AI 

## Technologies Used
- Python
- Streamlit
- SQLite
- Pandas
- Matplotlib

## Installation
pip install -r requirements.txt

## How to Run
streamlit run main.py

## Project Structure
- `main.py` – Main file used to run the application.
- `session.py` – Handles user login and logout.
- `users.py` - Handles logging in and registering users
- `db.py` – Manages database operations.
- `pages/` – Contains the different application pages.
- `requirements.txt` – Lists the Python libraries required.
- `.env` – Stores sensitive information such as API keys.

## Security
- API keys and sensitive information are stored in a `.env` file.
- The `.env` file is included in `.gitignore` to prevent it from being uploaded to GitHub.
- User passwords are securely hashed before being stored in the database.
- Parameterised SQL queries are used to prevent SQL injection.

## Repo link
- https://github.com/Sufyaan476/CST1510_CW2

## WebApp link
- https://covitrack.streamlit.app
