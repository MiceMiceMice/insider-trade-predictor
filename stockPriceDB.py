import pandas as pd
import sqlite3
from pathlib import Path
stockFolder = Path("stocksNeeded")
connection = sqlite3.connect("dataForTrade.db")

for txt_file in stockFolder.rglob("*.txt"):
    if txt_file.stat().st_size > 20:
        print(f"Doing {txt_file.name}")
        df = pd.read_csv(
            txt_file,
            usecols=["<TICKER>", "<DATE>", "<OPEN>", "<HIGH>", "<LOW>", "<CLOSE>", "<VOL>"]
        ).rename(columns={
            "<TICKER>": "Ticker",
            "<DATE>": "Date",
            "<OPEN>": "OPEN",
            "<HIGH>": "High",
            "<LOW>": "Low",
            "<CLOSE>": "Close",
            "<VOL>": "Vol"
        })
        df.to_sql("StockPrices", connection, if_exists="append", index=False)
    else:
        print(f"failed doing {txt_file.name}")
cursor = connection.cursor()


cursor.execute("CREATE INDEX IF NOT EXISTS idxStocksD ON StockPrices (Ticker, Date)")



connection.close()
print("Everything is done")
