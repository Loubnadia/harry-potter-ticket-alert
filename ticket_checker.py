import os
import smtplib
from email.message import EmailMessage
from playwright.sync_api import sync_playwright

URL = "https://book.wbstudiotour.com/visit?language_id=1"

def send_email(subject, body):
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = os.environ["GMAIL_USER"]
    msg["To"] = os.environ["NOTIFY_EMAIL"]
    msg.set_content(body)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
smtp.login(
    os.environ["GMAIL_USER"].replace("\u200b", "").strip(),
    os.environ["GMAIL_APP_PASSWORD"].replace("\u200b", "").replace(" ", "").strip()
)
        smtp.send_message(msg)

def check_tickets():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        page.goto(URL, timeout=60000)
        page.wait_for_timeout(10000)

        page.screenshot(path="booking-page.png", full_page=True)

        print("Page title:", page.title())
        print("Page URL:", page.url())
        print(page.locator("body").inner_text())

        browser.close()

if __name__ == "__main__":
    send_email(
        "Harry Potter Ticketalarm - Test",
        "Der E-Mail-Versand deines Ticket-Bots funktioniert!"
    )
    check_tickets()
