from playwright.sync_api import sync_playwright
import time


SUPPORTBOT_URL = "https://support.example.com/helpdesk"


def ask_supportbot(message: str, debug: bool = True) -> list[str]:
    """
    Sends a message to SupportBot chatbot and returns all chat messages.
    """

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        if debug:
            print("🔵 Opening SupportBot page")

        page.goto(SUPPORTBOT_URL, wait_until="domcontentloaded")

        if debug:
            print("⏳ Waiting for chatbot iframe to appear...")

        chat_frame = None
        timeout = time.time() + 40  # max 40 seconds

        while time.time() < timeout:
            for frame in page.frames:
                try:
                    found = frame.evaluate("""
                        () => document.querySelector('textarea.message_input') !== null
                    """)
                    if found:
                        chat_frame = frame
                        break
                except:
                    pass
            if chat_frame:
                break
            time.sleep(1)

        if not chat_frame:
            browser.close()
            raise Exception("❌ Chatbot frame not found")

        if debug:
            print("✅ Chatbot frame FOUND:", chat_frame.url)

        # Send message
        chat_frame.evaluate("""
        (msg) => {
            const textarea = document.querySelector('textarea.message_input');
            textarea.focus();
            textarea.value = msg;
            textarea.dispatchEvent(new Event('input', { bubbles: true }));
            document.querySelector('.send_message').click();
        }
        """, message)

        if debug:
            print("✅ Message sent")

        # Wait for reply
        time.sleep(6)

        # Read messages
        messages = chat_frame.evaluate("""
        () => {
            return Array.from(
                document.querySelectorAll('ul.messages.chat li')
            ).map(li => li.innerText);
        }
        """)

        browser.close()

        return [m.strip() for m in messages if m.strip()]


# 🔥 STANDALONE TEST
if __name__ == "__main__":
    output = ask_supportbot("Hello, I need help with ExampleApp.")
    print("\n--- CHAT OUTPUT ---")
    for i, msg in enumerate(output, 1):
        print(f"{i}. {msg}")
