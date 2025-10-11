# db.py
from sqlalchemy import create_engine, Column, Integer, String, Float, Date
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import pandas as pd
import os

# create a folder for database if not exists
os.makedirs("data", exist_ok=True)

# create or connect to database file
engine = create_engine("sqlite:///data/transactions.db", echo=False)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


# define database table
class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date)
    details = Column(String)
    amount = Column(Float)
    debit_credit = Column(String)
    category = Column(String, default="Uncategorized")


# create table if not exists
def init_db():
    Base.metadata.create_all(bind=engine)


# insert data from dataframe into database
def insert_from_df(df):
    session = SessionLocal()
    for _, row in df.iterrows():
        txn = Transaction(
            date=row["Date"].date() if hasattr(row["Date"], "date") else row["Date"],
            details=row["Details"],
            amount=float(row["Amount"]),
            debit_credit=row.get("Debit/Credit", "Debit"),
            category=row.get("Category", "Uncategorized"),
        )
        session.add(txn)
    session.commit()
    session.close()


# load all transactions back into DataFrame
def load_all():
    session = SessionLocal()
    rows = session.query(Transaction).all()
    session.close()
    return pd.DataFrame(
        [
            {
                "Date": r.date,
                "Details": r.details,
                "Amount": r.amount,
                "Debit/Credit": r.debit_credit,
                "Category": r.category,
            }
            for r in rows
        ]
    )
