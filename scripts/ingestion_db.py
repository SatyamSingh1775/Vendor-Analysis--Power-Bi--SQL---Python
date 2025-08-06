import numpy as np
import pandas as pd
import logging
import time
import os  
from sqlalchemy import create_engine  

# Set up logging
logging.basicConfig(
    filename="logs/ingestion_db.log",
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    filemode="a"
)

# Create DB engine
engine = create_engine('sqlite:///intevtory.db')  

# Function to ingest dataframe to DB
def ingest_db(df, table_name, engine):
    '''This Function will ingest the dataframe into the database table'''
    df.to_sql(table_name, con=engine, if_exists='replace', index=False)

# Function to load and ingest all CSVs in /data folder
def load_raw_data():
    '''This Function Will load the CSV as the dataFrame and ingest into the DB'''
    start = time.time()
    for file in os.listdir('data'):
        if file.endswith('.csv'):  
            df = pd.read_csv('data/' + file)
            logging.info(f'Ingesting {file} in DB')
            ingest_db(df, file[:-4], engine)
    end = time.time()
    total_time = (end - start) / 60
    logging.info('----------Ingestion Complete-----------')
    logging.info(f'Total Time: {total_time:.2f} minutes')  

# Entry point
if __name__ == '__main__':
    load_raw_data()
