import os
import smtplib
from email.message import EmailMessage
from playwright.sync_api import sync_playwright

URL = "https://book.wbstudiotour.com/visit?language_id=1"


def clean(value):
    return value.replace("\u200b", "").replace("\ufeff", "").strip()


def send_email(subject, body):
    user = clean(os.environ["GMAIL_USER"])
    password = clean(os.environ["GMAIL_APP_PASSWORD"])
    password = "".join(password.split())
    recipient = clean(os.environ["NOTIFY_EMAIL"])

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = user
    msg["To"] = recipient
    msg.set_content(body)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(user, password)
        smtp.send_message(msg)

    print("Email sent successfully!")


def check_tickets():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        page.goto(URL, timeout=60000)
        page.wait_for_timeout(60000)
        print("Visible text:", page.locator("body").inner_text())
        print("Number of frames:", len(page.frames))

        page.screenshot(path="booking-page.png", full_page=True)

        print("Page title:", page.title())

        browser.close()


if __name__ == "__main__":
    send_email(
        "Harry Potter Ticketalarm - Test",
        "Der E-Mail-Versand deines Ticket-Bots funktioniert!"
    )
    check_tickets()

