import os
import smtplib
from email.message import EmailMessage
from playwright.sync_api import sync_playwright

HOME_URL = "https://www.wbstudiotour.co.uk/de/tickets/"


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
            print("STEP 1: Opening official ticket website", flush=True)

            page.goto(
                HOME_URL,
                wait_until="domcontentloaded",
                timeout=60000
            )

            for label in [
                "Accept All Cookies",
                "Accept All",
                "Alle akzeptieren",
                "Alle Cookies akzeptieren"
            ]:
                cookie = page.get_by_role(
                    "button", name=label, exact=True
                )
                if cookie.count() and cookie.first.is_visible():
                    cookie.first.click()
                    break

            print("STEP 2: Finding Studio Tour Book Now", flush=True)

            book_now = page.locator(
                'a[href*="event_type_id=2"][href*="site_id=1"]'
            ).filter(has_text="Book Now").first

            book_now.wait_for(
                state="visible",
                timeout=60000
            )

            book_now.scroll_into_view_if_needed()

            print("STEP 3: Opening new booking tab", flush=True)

            with page.expect_popup(timeout=60000) as popup:
                book_now.click()

            page = popup.value

            print("STEP 4: Waiting for ticket selection", flush=True)

            page.get_by_text(
                "Select Your Tickets",
                exact=True
            ).wait_for(
                state="visible",
                timeout=480000
            )

            print("SUCCESS: Ticket selection reached", flush=True)

            page.screenshot(
                path="booking-page.png",
                full_page=True
            )

            print("STEP 5: Finding Adult ticket controls", flush=True)

            adult = page.get_by_text(
                "Adult",
                exact=True
            ).first

            adult.wait_for(
                state="visible",
                timeout=30000
            )

            row = adult.locator(
                "xpath=ancestor::*[count(.//button)=2][1]"
            )

            buttons = row.locator("button")

            if buttons.count() != 2:
                raise RuntimeError(
                    "Adult ticket controls not identified"
                )

            plus = buttons.nth(1)

            plus.click()
            page.wait_for_timeout(1000)
            plus.click()
            page.wait_for_timeout(2000)

            print("STEP 6: Adult plus clicked twice", flush=True)

            page.get_by_role(
                "button",
                name="Continue",
                exact=True
            ).click(timeout=30000)

            print("STEP 7: Waiting for calendar", flush=True)

            page.wait_for_timeout(20000)

            page.screenshot(
                path="booking-page.png",
                full_page=True
            )

            print("Calendar diagnostic saved", flush=True)

        except Exception as error:
            print(
                "ERROR TYPE:", type(error).__name__,
                flush=True
            )

            if not page.is_closed():
                page.screenshot(
                    path="booking-page.png",
                    full_page=True
                )

            raise RuntimeError(
                "Navigation failed. Check last completed step."
            ) from None

        finally:
            context.close()
            browser.close()


if __name__ == "__main__":
    check_tickets()

