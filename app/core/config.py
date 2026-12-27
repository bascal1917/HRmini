import os

from dotenv import load_dotenv
from sqlalchemy import URL

load_dotenv()


def database_url() -> URL:
    return URL.create(
        "mysql+pymysql",
        username=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        database=os.getenv("MYSQL_DATABASE", "hrmini"),
        query={"charset": "utf8mb4"},
    )
