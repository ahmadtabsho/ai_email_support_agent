import logging
from datetime import datetime

logging.basicConfig(
    filename=f"logs/agent_{datetime.now().date()}.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def log(msg):
    print(msg)
    logging.info(msg)
