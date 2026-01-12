import logging
import os
from from_root import from_root
from datetime import datetime

# Create unique log filename
LOG_FILE = f"{datetime.now().strftime('%m_%d_%Y_%H_%M_%S')}.log"

# Only folder path - NO LOG FILE HERE
logs_path = os.path.join(from_root(), "logs")
os.makedirs(logs_path, exist_ok=True)

# Now create log file inside logs folder
LOG_FILE_PATH = os.path.join(logs_path, LOG_FILE)

logging.basicConfig(
    filename=LOG_FILE_PATH,
    format="[%(asctime)s] %(name)s - %(levelname)s - %(message)s",
    level=logging.DEBUG,
)
