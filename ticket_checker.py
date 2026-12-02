import os
import re
import smtplib
from email.message import EmailMessage
from playwright.sync_api import sync_playwright

HOME_URL = "https://www.wbstudiotour.co.uk/de/tickets/"
BOOKING_URL = "https://book.wbstudiotour.com/visit?language_id=1"


def clean(value):
    return value.replace("\u200b", "").replace("\ufeff", "").strip()


def send_email(subject, body):
    user = clean(os.environ["GMAIL_USER"])
    password = "".join(clean(os.environ["GMAIL_APP_PASSWORD"]).split())
    recipient = clean(os.environ["NOTIFY_EMAIL"])

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = user
    msg["To"] = recipient
    msg.set_content(body)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(user, password)
        smtp.send_message(msg)


def check_tickets():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        context = browser.new_context(
            viewport={"width": 1700, "height": 1000},
            locale="en-GB",
            timezone_id="Europe/London"
        )

        page = context.new_page()

        try:
            print("Opening official website...")
            page.goto(HOME_URL, timeout=60000)
            page.wait_for_timeout(5000)

            # Accept cookies if necessary
            for label in ["Accept All Cookies", "Accept All", "Accept all"]:
                button = page.get_by_role(
                    "button", name=label, exact=True
                )
                if button.count() and button.first.is_visible():
                    button.first.click()
                    break

            print("Looking for Studio Tour booking link...")

            booking_link = page.locator(
                'a[href*="book.wbstudiotour.com/visit"]'
            ).filter(has_text=re.compile("Book Now", re.I))

            if booking_link.count() == 0:
                raise RuntimeError("Studio Tour booking link not found")

            booking_link.first.scroll_into_view_if_needed()

            booking_link.first.click()
            page.wait_for_timeout(5000)

            # Detect newly opened booking tab
            for tab in context.pages:
                if "book.wbstudiotour.com" in tab.url:
                    page = tab
                    break

            print("Waiting for ticket selection or queue...")

            # Allow the normal loading process and queue
            page.get_by_text(
                "Select Your Tickets", exact=True
            ).wait_for(
                state="visible",
                timeout=480000
            )

            print("Ticket selection loaded successfully")

            # Find the adult ticket row
            adult = page.get_by_text(
                "Adult", exact=True
            ).first

            adult.wait_for(state="visible", timeout=30000)

            row = adult.locator(
                "xpath=ancestor::*[count(.//button)=2][1]"
            )

            buttons = row.locator("button")

            if buttons.count() != 2:
                raise RuntimeError("Adult ticket controls not identified")

            # Increase adult quantity to two
            plus = buttons.nth(1)
            plus.click()
            page.wait_for_timeout(1000)
            plus.click()
            page.wait_for_timeout(2000)

            print("Adult ticket controls clicked twice")

            page.get_by_role(
                "button", name="Continue", exact=True
            ).click(timeout=30000)

            print("Waiting for calendar...")
            page.wait_for_timeout(20000)

            page.screenshot(
                path="booking-page.png",
                full_page=True
            )

            print("Calendar diagnostic screenshot saved")

        except Exception as error:
            page.screenshot(
                path="booking-page.png",
                full_page=True
            )
            print("Diagnostic error type:", type(error).__name__)
            raise RuntimeError(
                "Booking navigation failed. Check screenshot."
            ) from None

        finally:
            context.close()
            browser.close()


if __name__ == "__main__":
    check_tickets()

