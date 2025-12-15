import replicate
from config import REPLICATE_API_TOKEN

class RClient:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, "initialized"):
            self.initialized = True
            self.client = replicate.Client(api_token=REPLICATE_API_TOKEN)
