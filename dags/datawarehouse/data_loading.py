import json
from datetime import date
import logging

logger = logging.getLogger(__name__)

def load_data():
    file_path = f"./data/YT_dataa-2026-05-12.json"

    try:
        logger.info(f"Attempting to load data from {file_path}")
        with open(file_path, 'r', encoding='utf-8') as raw_data:
            data = json.load(raw_data)
            logger.info(f"Successfully loaded data from {file_path}")
            return data
    except FileNotFoundError:
        logger.error(f"File not found: {file_path}")
            
    except json.JSONDecodeError:
        logger.error(f"Error decoding JSON from {file_path}")
        raise