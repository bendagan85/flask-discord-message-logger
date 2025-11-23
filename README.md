Flask Discord Message Logger

A small Flask app that:

Receives a message from a form

Saves it into a local SQLite database (project.db)

Sends the message to a Discord channel using a webhook

Displays all messages from the last 30 minutes

How to run

Install dependencies:
pip install -r requirements.txt

Set your Discord webhook URL:
Linux / Mac: export DISCORD_WEBHOOK_URL="YOUR_WEBHOOK_URL_HERE"
Windows PowerShell: $env:DISCORD_WEBHOOK_URL="YOUR_WEBHOOK_URL_HERE"

Run the app:
python app.py

Open in your browser:
http://localhost:5000

Requirements

Python 3

Flask

requests

