import pandas as pd

from database import get_engine

engine = get_engine()

query = """
SELECT
    current_database() AS database,
    current_user AS username,
    current_schema() AS schema,
    inet_server_port() AS port;
"""

try:
    with engine.connect() as conn:
        df = pd.read_sql(query,conn)

    print("Database connection successful!")
    print(df.to_string(index=False))

finally:
    engine.dispose()