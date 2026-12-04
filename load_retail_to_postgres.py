
import pandas as pd
from getpass import getpass
from sqlalchemy import create_engine, URL, text

# 1. Load cleaned retail data
file_path = "data/processed/cleaned_sales.parquet"

print("Loading Online Retail dataset...")
df = pd.read_parquet(file_path)

# Convert Pandas nullable data types for PostgreSQL
for column in df.columns:
    if pd.api.types.is_extension_array_dtype(df[column].dtype):
        df[column] = (
            df[column].astype(object)
            .where(df[column].notna(), None)
        )

print("Dataset shape:", df.shape)

# 2. Get PostgreSQL password
password = getpass("Enter your PostgreSQL password: ")

# 3. Connect to PostgreSQL
connection_url = URL.create(
    drivername="postgresql+psycopg2",
    username="postgres",
    password=password,
    host="localhost",
    port=5433,
    database="sql_practice"
)

engine = create_engine(connection_url)

# 4. Upload data into PostgreSQL
print("Uploading data to PostgreSQL...")

with engine.begin() as connection:
    df.to_sql(
        name="retail_sales",
        con=connection,
        if_exists="replace",
        index=False,
        chunksize=1000,
        method="multi"
    )

    count = connection.execute(
        text("SELECT COUNT(*) FROM retail_sales")
    ).scalar_one()

print("Successfully uploaded!")
print("Records in PostgreSQL:", count)

engine.dispose()
