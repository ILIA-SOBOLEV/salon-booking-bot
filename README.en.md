# Beauty Salon Booking Bot

🇷🇺 [Русская версия](README.md)

A Telegram bot for online salon appointments: clients choose a service, date and time, leave their contact details, and the administrator gets an instant notification.

## Features
- Service catalog with prices (inline buttons)
- Date selection for the next 5 days and available time slots
- Booked slots are hidden automatically — double booking is impossible
- If a day is fully booked, the bot offers other dates
- Collects the client's name and phone number
- Instant notification to the administrator about every new booking
- Bookings are stored in an SQLite database

## Screenshots

| Choosing a service | Choosing a date |
|---|---|
| ![Services](screenshots/01_services.png) | ![Date](screenshots/02_date.png) |

| Choosing a time | Booking and notification |
|---|---|
| ![Time](screenshots/03_time.png) | ![Done](screenshots/04_done.png) |

## Tech stack
Python 3, aiogram 3, SQLite, FSM (finite state machine)

## Setup
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```
Copy `.env.example` to `.env`, set your bot token and your Telegram ID, then run:
```bash
python bot.py
```

## Author
Ilia Sobolev — Telegram bot development in Python
