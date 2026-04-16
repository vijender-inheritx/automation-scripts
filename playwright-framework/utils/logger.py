import logging

def get_logger():
    logger = logging.getLogger("framework")
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        handler = logging.FileHandler("framework.log")
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger