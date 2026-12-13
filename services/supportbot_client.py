from playwright.sync_api import sync_playwright
import time


SUPPORTBOT_URL = "https://support.example.com/helpdesk"


def ask_supportbot(prompt: str) -> str:
    print("🔵 Opening SupportBot chatbot")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        page.goto(SUPPORTBOT_URL, wait_until="domcontentloaded")
        time.sleep(5)

        print("⏳ Searching for chatbot iframe...")
        chat_frame = None
        timeout = time.time() + 40

        while time.time() < timeout:
            for frame in page.frames:
                try:
                    found = frame.evaluate(
                        "() => document.querySelector('textarea.message_input') !== null"
                    )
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
            raise Exception("❌ SupportBot iframe not found")

        print("✅ SupportBot iframe found")

        # Send prompt
        chat_frame.evaluate(
            """
            (msg) => {
                const textarea = document.querySelector('textarea.message_input');
                textarea.focus();
                textarea.value = msg;
                textarea.dispatchEvent(new Event('input', { bubbles: true }));
                document.querySelector('.send_message').click();
            }
            """,
            prompt,
        )

        print("📨 Prompt sent to SupportBot")

        # Wait for response
        time.sleep(8)

        messages = chat_frame.evaluate(
            """
            () => {
                return Array.from(
                    document.querySelectorAll('ul.messages.chat li')
                ).map(li => li.innerText);
            }
            """
        )

        browser.close()

        # Return last bot message
        return messages[-1] if messages else ""
