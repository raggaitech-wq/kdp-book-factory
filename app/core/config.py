import os

class Settings:
    PROJECT_NAME = "kdp-book-factory"
    VERSION = "v1"

    EXPORT_BASE_PATH = os.getenv("EXPORT_BASE_PATH", "data/exports")

    DEFAULT_LANGUAGE = "English"

settings = Settings()