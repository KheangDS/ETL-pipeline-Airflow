import pandas as pd
from sqlalchemy import create_engine
from config import DB_CONFIG

def get_engine():
    connection_string = (
        f"mysql+mysqlconnector://{DB_CONFIG['user']}:{DB_CONFIG['password']}"
        f"@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
    )
    return create_engine(connection_string)

def fetch_weather_data():
    engine = get_engine()
    query = "SELECT * FROM weather_data ORDER BY timestamp DESC"
    df = pd.read_sql(query, engine)
    return df