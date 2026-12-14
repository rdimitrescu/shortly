from sqlalchemy import create_engine, select, func, Row, MetaData, Table, Column, BigInteger, Text, CHAR, Integer, TIMESTAMP
from sqlalchemy.dialects.postgresql import insert
import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://dev:password@localhost:5432/shortly_db",
)

# Implement sql transactions with the sqlalchemy Core package
engine = create_engine(DATABASE_URL)

# Metadata object for Table init
metadata = MetaData()

# Only defines the table, initiation is done by docker
entries = Table(
    "link_entries", 
    metadata,
    Column("id", BigInteger, primary_key=True),
    Column("long_url", Text),
    Column("url_hash", CHAR(5)),
    Column("created_at", TIMESTAMP(timezone=True)),
    Column("last_updated", TIMESTAMP(timezone=True)),
    Column("click_count", Integer),
    )

def db_block_insert(links : list[dict]) -> None:
    with engine.begin() as conn:
        conn.execute(insert(entries).on_conflict_do_nothing(index_elements=["long_url"]), links)

def db_single_url_read(key : str) -> Row | None:
    with engine.connect() as conn:
        return conn.execute(select(entries).where(entries.columns.long_url == key)).first()

def db_reserve_id_block() -> int:
    with engine.connect() as conn:
        id_sequence = func.pg_get_serial_sequence("link_entries", "id")
        return conn.execute(select(func.nextval(id_sequence))).scalar_one()