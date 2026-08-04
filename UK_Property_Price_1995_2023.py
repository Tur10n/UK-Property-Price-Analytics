"""
Upload UK Property Price CSV to SQL Server.
Hardened version: auto-detects ODBC driver, handles named instances,
and inserts in manual chunks instead of relying solely on to_sql
(which can fail silently on large files with mixed dtypes).
"""

import sys
import pandas as pd
import pyodbc
from sqlalchemy import create_engine
from sqlalchemy.types import NVARCHAR, DECIMAL, DATETIME

# ------------------------------------------------------------------
# 1. CONFIG - edit these two if needed
# ------------------------------------------------------------------
csv_file = r'C:\Users\ITHelpDesk\OneDrive\Desktop\Power BI Portofolio\UK Property Price data 1995-2023\UK_Property_Price_1995-2023.csv'
server = r'localhost'          # default instance on this same machine (confirmed via SSMS title bar + registry)
database = 'UK_Property_Prices'
table_name = 'Property_Sales'

# ------------------------------------------------------------------
# 2. AUTO-DETECT AN INSTALLED SQL SERVER ODBC DRIVER
# ------------------------------------------------------------------
print("1. Detecting installed ODBC drivers...")
installed_drivers = [d for d in pyodbc.drivers() if 'SQL Server' in d]
print(f"   Found: {installed_drivers}")

if not installed_drivers:
    print("   FAILED: No SQL Server ODBC driver is installed.")
    print("   FIX: Download and install 'ODBC Driver 18 for SQL Server' from Microsoft:")
    print("   https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server")
    sys.exit(1)

# Prefer the newest driver available
preferred_order = ['ODBC Driver 18 for SQL Server', 'ODBC Driver 17 for SQL Server']
driver = next((d for d in preferred_order if d in installed_drivers), installed_drivers[0])
print(f"   Using driver: {driver}")

driver_query = driver.replace(' ', '+')
extra_params = ""
if "18" in driver:
    # Driver 18 defaults to encrypting the connection and validating the cert,
    # which fails on most local/dev SQL Servers without a real cert.
    extra_params = "&Encrypt=no&TrustServerCertificate=yes"

# ------------------------------------------------------------------
# 3. CONNECT
# ------------------------------------------------------------------
print("\n2. Connecting to SQL Server...")
connection_url = (
    f"mssql+pyodbc://@{server}/{database}"
    f"?driver={driver_query}&Trusted_Connection=yes&Connection+Timeout=60{extra_params}"
)
print(f"   Connecting to: {server}, database: {database}")

engine = create_engine(connection_url, fast_executemany=True)

try:
    with engine.connect() as conn:
        print("   SUCCESS: Connected to SQL Server!")
except Exception as e:
    print(f"   FAILED: {type(e).__name__}: {e}")
    print("\n   Common fixes:")
    print("   - If server name in SSMS has a backslash (e.g. DELL-LP01\\SQLEXPRESS),")
    print("     use that exact name (with the double backslash in Python) as `server` above.")
    print("   - Confirm 'SQL Server Browser' service is running (Win+R -> services.msc).")
    print("   - Confirm TCP/IP is enabled in SQL Server Configuration Manager.")
    print("   - Confirm the database name is spelled exactly as in SSMS.")
    sys.exit(1)

# ------------------------------------------------------------------
# 4. LOAD CSV
# ------------------------------------------------------------------
print("\n3. Loading CSV...")

clean_columns = [
    'TransactionID', 'Price', 'Date', 'Postcode', 'PropertyType',
    'OldNew', 'Duration', 'PAON', 'SAON', 'Street', 'Locality',
    'TownCity', 'District', 'County', 'PPDCategoryType', 'RecordStatus'
]

try:
    df = pd.read_csv(csv_file, header=None, names=clean_columns, low_memory=False)
except UnicodeDecodeError:
    print("   UTF-8 read failed, retrying with latin-1 encoding...")
    df = pd.read_csv(csv_file, header=None, names=clean_columns, low_memory=False, encoding='latin-1')
except FileNotFoundError:
    print(f"   FAILED: File not found at {csv_file}")
    sys.exit(1)

print(f"   Loaded {len(df)} rows.")

# ------------------------------------------------------------------
# 5. CLEAN DATA
# ------------------------------------------------------------------
print("4. Cleaning data...")
df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
df['Price'] = pd.to_numeric(df['Price'], errors='coerce')

string_cols = [c for c in clean_columns if c not in ('Date', 'Price')]
for col in string_cols:
    df[col] = df[col].astype(str).str.strip().replace({'nan': None, 'None': None})

df = df.dropna(subset=['Date', 'Price'])
df = df.where(pd.notnull(df), None)
print(f"   Cleaned data: {len(df)} rows remaining.")

# ------------------------------------------------------------------
# 6. CREATE TABLE + BULK INSERT IN CHUNKS
# ------------------------------------------------------------------
print("\n5. Pushing data to SQL Server...")

sql_types = {
    'TransactionID': NVARCHAR(100),
    'Price': DECIMAL(18, 2),
    'Date': DATETIME,
    'Postcode': NVARCHAR(20),
    'PropertyType': NVARCHAR(10),
    'OldNew': NVARCHAR(5),
    'Duration': NVARCHAR(10),
    'PAON': NVARCHAR(100),
    'SAON': NVARCHAR(100),
    'Street': NVARCHAR(200),
    'Locality': NVARCHAR(100),
    'TownCity': NVARCHAR(100),
    'District': NVARCHAR(100),
    'County': NVARCHAR(100),
    'PPDCategoryType': NVARCHAR(10),
    'RecordStatus': NVARCHAR(10)
}

CHUNK_SIZE = 20000
total_rows = len(df)

try:
    # First chunk creates the table (replace); rest append.
    for i, start in enumerate(range(0, total_rows, CHUNK_SIZE)):
        chunk = df.iloc[start:start + CHUNK_SIZE]
        chunk.to_sql(
            name=table_name,
            con=engine,
            if_exists='replace' if i == 0 else 'append',
            index=False,
            dtype=sql_types,
            method=None,   # let fast_executemany on the engine handle batching
        )
        done = min(start + CHUNK_SIZE, total_rows)
        print(f"   Inserted {done}/{total_rows} rows...")
except Exception as e:
    print(f"\n   FAILED during insert: {type(e).__name__}: {e}")
    print("   If this is a data-type/truncation error, check which column and widen")
    print("   its NVARCHAR length in sql_types above (e.g. Street or PAON).")
    sys.exit(1)

print("\n6. SUCCESS! Data is now in SQL Server.")
print(f"   Open SSMS and run: SELECT COUNT(*) FROM {database}.dbo.{table_name}")