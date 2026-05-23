# from airflow import DAG
# from airflow.providers.https.hooks.http import HttpHook # Import HttpHook to make HTTP requests to API
# from airflow.providers.postgres.hooks.postgres import PostgresHook # Import PostgresHook to interact with Postgres database
# from airflow.decorators import task
# from airflow.utils.dates import days_ago
# import requests
# import json


# # Longitude and Latitude for Phnom Penh, Cambodia
# LATITUDE = '11.562108'
# LONGITUDE = '104.888535'
# POSTGRES_CONN_ID = 'postgres_default' # we can set it as we want
# API_CONN_ID = 'open_meteo_api' # API source we're using, set in Airflow Connections

# default_args = {
#     'owner': 'airflow',
#     'start_date': days_ago(1)
# }

# # DAG
# with DAG(dag_id='weather_etl_pipeline',
#          default_args=default_args,
#          schedule_interval='@daily',
#          catchup=False) as dag:
#     @task()
#     def extract_weather_data():
#         """ Extract current weather data from Open-Meteo API using using airflow connection."""
        
#         # use HttpHook to make a GET request to the Open-Meteo API with the specified latitude and longitude
#         http_hook = HttpHook(method='GET', http_conn_id=API_CONN_ID)
        
#         # api ENDPOINT 
#         ## https://api.open-meteo.com/v1/forecast?latitude=11.562108&longitude=104.888535&current_weather=true
#         endpoint = f'/v1/forecast?latitude={LATITUDE}&longitude={LONGITUDE}&current_weather=true'
        
#         # make the request via the http hook 
#         response = http_hook.run(endpoint)
#         if response.status_code == 200: 
#             return response.json()
#         else: 
#             raise Exception(f"API request failed with status code {response.status_code}")
        
#     @task()
#     def transform_weather_data(weather_data: dict) -> dict:
#         """ Transform the raw weather data to extract relevant information. """
#         current_weather = weather_data['current_weather']
#         transformed_data = {
#             'latitude' : LATITUDE,
#             'longitude' : LONGITUDE,
#             'temperature': current_weather.get('temperature'),
#             'windspeed': current_weather.get('windspeed'),
#             'winddirection': current_weather.get('winddirection'),
#             'weathercode': current_weather.get('weathercode')
#         }
#         return transformed_data
    
#     @task()
#     def load_weather_data(transformed_data):
#         """ Load transformed data into PostgresSQL"""
#         pg_hook = PostgresHook(postgres_conn_id = POSTGRES_CONN_ID)
#         conn = pg_hook.get_conn()
#         cursor = conn.cursor()
        
#         # create table if not exists weather_data
#         cursor.execute("""
#             CREATE TABLE IF NOT EXISTS weather_data (
#                 id PRIMARY KEY AUTO_INCREMENT,
#                 latitude FLOAT,
#                 longitude FLOAT,
#                 temperature FLOAT,
#                 windspeed FLOAT,
#                 winddirection FLOAT,
#                 weathercode INT,
#                 timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
#             );
#         """)
        
#         # insert transformed data into weather_data table
#         cursor.execute("""
#             INSERT INTO weather_data (latitude, longitude, temperature, windspeed, winddirection, weathercode) 
#             VALUES (%s, %s, %s, %s, %s, %s);
#         """, (
#             transformed_data['latitude'],
#             transformed_data['longitude'],
#             transformed_data['temperature'], 
#               transformed_data['windspeed'],
#               transformed_data['winddirection'],
#               transformed_data['weathercode']
#               ))
        
#         conn.commit()
#         cursor.close()
    
#     ## DAG workflow - ETL
#     weather_data = extract_weather_data()
#     transformed_data = transform_weather_data(weather_data)
#     load_weather_data(transformed_data)


# from airflow import DAG
# from airflow.providers.http.hooks.http import HttpHook
# from airflow.providers.mysql.hooks.mysql import MySqlHook
# from airflow.sdk import task
# from datetime import datetime, timedelta
# import requests
# import json


# # Longitude and Latitude for Phnom Penh, Cambodia
# LATITUDE = '11.562108'
# LONGITUDE = '104.888535'
# MYSQL_CONN_ID = 'mysql_local'
# API_CONN_ID = 'open_meteo_api'

# default_args = {
#     'owner': 'airflow',
#     'start_date': datetime(2026, 5, 15)
# }

# # with DAG(dag_id='weather_etl_pipeline',
# #          default_args=default_args,
# #          schedule='@daily',
# #          catchup=False) as dag:
# with DAG(dag_id='weather_etl_pipeline',
#          default_args=default_args,
#          schedule=timedelta(minutes=3),
#          catchup=False) as dag:


#     @task()
#     def extract_weather_data():
#         """Extract current weather data from Open-Meteo API."""
#         http_hook = HttpHook(method='GET', http_conn_id=API_CONN_ID)
#         endpoint = f'/v1/forecast?latitude={LATITUDE}&longitude={LONGITUDE}&current_weather=true'
#         response = http_hook.run(endpoint)
#         if response.status_code == 200:
#             return response.json()
#         else:
#             raise Exception(f"API request failed with status code {response.status_code}")
    
#     @task()
#     def transform_weather_data(weather_data: dict) -> dict:
#         """Transform the raw weather data to extract relevant information."""
#         current_weather = weather_data['current_weather']
#         transformed_data = {
#             'latitude': float(LATITUDE),
#             'longitude': float(LONGITUDE),
#             'temperature': current_weather.get('temperature'),
#             'windspeed': current_weather.get('windspeed'),
#             'winddirection': current_weather.get('winddirection'),
#             'weathercode': current_weather.get('weathercode')
#         }
#         return transformed_data
    
#     @task()
#     def load_weather_data(transformed_data: dict):
#         """Load transformed data into MySQL."""
#         mysql_hook = MySqlHook(mysql_conn_id=MYSQL_CONN_ID)
#         conn = mysql_hook.get_conn()
#         cursor = conn.cursor()
        
#         cursor.execute("CREATE DATABASE IF NOT EXISTS weather_db;")
#         cursor.execute("USE weather_db;")
#         print(mysql_hook.get_uri())
#         # Create table if not exists (MySQL syntax)
#         cursor.execute("""
#             CREATE TABLE IF NOT EXISTS weather_data (
#                 id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
#                 latitude DOUBLE,
#                 longitude DOUBLE,
#                 temperature DOUBLE,
#                 windspeed DOUBLE,
#                 winddirection DOUBLE,
#                 weathercode INT,
#                 timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
#             ) ENGINE=InnoDB;
#         """)
        
#         # Insert transformed data
#         cursor.execute("""
#             INSERT INTO weather_data (latitude, longitude, temperature, windspeed, winddirection, weathercode, timestamp) 
#             VALUES (%s, %s, %s, %s, %s, %s, CONVERT_TZ(NOW(),  @@global.time_zone, '+07:00'));
#         """, (
#             transformed_data['latitude'],
#             transformed_data['longitude'],
#             transformed_data['temperature'],
#             transformed_data['windspeed'],
#             transformed_data['winddirection'],
#             transformed_data['weathercode']
#         ))
        
#         conn.commit()
#         cursor.close()
#         conn.close()
    
#     # DAG workflow - ETL
#     weather_data = extract_weather_data()
#     transformed_data = transform_weather_data(weather_data)
#     load_weather_data(transformed_data)

from airflow import DAG
from airflow.providers.http.hooks.http import HttpHook
from airflow.providers.mysql.hooks.mysql import MySqlHook
from airflow.decorators import task
from datetime import datetime, timedelta
from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col,
    when,
    year,
    month,
    dayofmonth,
    to_timestamp,
    expr
)
import json
import tempfile
import os


LATITUDE = '11.562108'
LONGITUDE = '104.888535'
MYSQL_CONN_ID = 'mysql_local'
API_CONN_ID = 'open_meteo_api'

default_args = {
    'owner': 'airflow',
    'start_date': datetime(2026, 5, 15),
    'retries': 2
}

with DAG(dag_id='weather_etl_pipeline',
         default_args=default_args,
         schedule=timedelta(minutes=3),
         catchup=False,
         tags=['weather']) as dag:

    @task()
    def extract_weather_data():
        """Extract current weather data from Open-Meteo API."""
        http_hook = HttpHook(method='GET', http_conn_id=API_CONN_ID)
        endpoint = f'/v1/forecast?latitude={LATITUDE}&longitude={LONGITUDE}&current_weather=true'
        response = http_hook.run(endpoint)
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"API request failed with status code {response.status_code}")
    
    @task()
    def transform_weather_data_pyspark(weather_data: dict) -> dict:
        """Transform raw weather data using PySpark."""
        
        spark = SparkSession.builder \
            .appName("Weather ETL Transform") \
            .master("local[1]") \
            .config("spark.sql.shuffle.partitions", "1") \
            .getOrCreate()
        
        try:
            current_weather = weather_data['current_weather']
            
            # Create data list for DataFrame - use actual API values
            data = [{
                'latitude': float(weather_data.get('latitude', LATITUDE)),
                'longitude': float(weather_data.get('longitude', LONGITUDE)),
                'temperature': float(current_weather.get('temperature', 0)),
                'windspeed': float(current_weather.get('windspeed', 0)),
                'winddirection': float(current_weather.get('winddirection', 0)),
                'weathercode': int(current_weather.get('weathercode', 0)),
                'is_day': int(current_weather.get('is_day', 0)),
                'interval': int(current_weather.get('interval', 900)),
                'time': current_weather.get('time', '2026-05-15T01:30')
            }]
            
            # Create DataFrame from data
            df = spark.createDataFrame(data)
            
            print("===== RAW DATA =====")
            df.show(truncate=False)
            
            # CLEANING
            df = df.dropna()
            df = df.dropDuplicates()
            
            # Filter unrealistic temperatures (-50 to 60°C range)
            df = df.filter(
                (col("temperature") > -50) &
                (col("temperature") < 60)
            )
            
            # Filter unrealistic wind speeds (0 to 100 km/h)
            df = df.filter(
                (col("windspeed") >= 0) &
                (col("windspeed") < 100)
            )
            
            # CONVERT TIMESTAMP - handle the format correctly
            df = df.withColumn(
                "timestamp", 
                to_timestamp(col("time"), "yyyy-MM-dd'T'HH:mm")
            )
            
            # ADD 7 HOURS FOR TIMEZONE ADJUSTMENT (UTC+7)
            df = df.withColumn(
                "timestamp",
                expr("timestamp + INTERVAL 7 HOURS")
            )
            
            # DATE EXTRACTION
            df = df.withColumn("year", year(col("timestamp")))
            df = df.withColumn("month", month(col("timestamp")))
            df = df.withColumn("day", dayofmonth(col("timestamp")))
            
            # TEMPERATURE CATEGORY (for tropical Cambodia climate)
            df = df.withColumn(
                "temp_category",
                when(col("temperature") >= 35, "very_hot")
                .when(col("temperature") >= 30, "hot")
                .when(col("temperature") >= 25, "warm")
                .otherwise("cool")
            )
            
            # WIND CATEGORY
            df = df.withColumn(
                "wind_category",
                when(col("windspeed") >= 40, "strong")
                .when(col("windspeed") >= 20, "moderate")
                .otherwise("light")
            )
            
            # TIME OF DAY
            df = df.withColumn(
                "time_of_day",
                when(col("is_day") == 1, "day")
                .otherwise("night")
            )
            
            print("===== FINAL TRANSFORMED DATA =====")
            df.show(truncate=False)
            
            # Convert to dictionary
            transformed_record = df.collect()[0].asDict() if df.count() > 0 else {}
            
            return transformed_record
            
        finally:
            spark.stop()
    
    @task()
    def load_weather_data(transformed_data: dict):
        """Load transformed data into MySQL."""
        conn = None
        cursor = None
        try:
            # Connect to MySQL without specifying a database
            mysql_hook = MySqlHook(mysql_conn_id=MYSQL_CONN_ID)
            conn = mysql_hook.get_conn()
            cursor = conn.cursor()
            
            # Create database if not exists
            cursor.execute("CREATE DATABASE IF NOT EXISTS weather_db;")
            conn.commit()
            
            # Select the database
            cursor.execute("USE weather_db;")
            
            # Create table if not exists
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS weather_data (
                    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
                    latitude DOUBLE,
                    longitude DOUBLE,
                    temperature DOUBLE,
                    windspeed DOUBLE,
                    winddirection DOUBLE,
                    weathercode INT,
                    temp_category VARCHAR(50),
                    wind_category VARCHAR(50),
                    year INT,
                    month INT,
                    day INT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                ) ENGINE=InnoDB;
            """)
            conn.commit()
            
            # Insert transformed data
            cursor.execute("""
                INSERT INTO weather_data 
                (latitude, longitude, temperature, windspeed, winddirection, weathercode, 
                 temp_category, wind_category, year, month, day) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                transformed_data.get('latitude'),
                transformed_data.get('longitude'),
                transformed_data.get('temperature'),
                transformed_data.get('windspeed'),
                transformed_data.get('winddirection'),
                transformed_data.get('weathercode'),
                transformed_data.get('temp_category'),
                transformed_data.get('wind_category'),
                transformed_data.get('year'),
                transformed_data.get('month'),
                transformed_data.get('day')
            ))
            
            conn.commit()
            print(f"Data loaded successfully")
            
        except Exception as e:
            print(f"Error loading data: {str(e)}")
            raise
        finally:
            if cursor is not None:
                cursor.close()
            if conn is not None:
                conn.close()
    
    # DAG workflow
    weather_data = extract_weather_data()
    transformed_data = transform_weather_data_pyspark(weather_data)
    load_weather_data(transformed_data)