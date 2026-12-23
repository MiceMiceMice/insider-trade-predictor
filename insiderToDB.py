import pandas as pd
import sqlite3


connection = sqlite3.connect('dataForTrade.db')
cur = connection.cursor()

#reads the text files and puts them in a pandas dataframe
df = pd.read_csv(
    "insider-trades.csv",
    usecols=["filing_date","trade_date","ticker","company","role", "value_over_2b_check_filing","insider_cik","value_usd", "shares", "shares_owned_after", "insider", "transaction"]
)

#filters out for only buys are values that are under 2 billion(typos in the stock filing)
buys = df[(df["transaction"] == "buy") & (df["value_over_2b_check_filing"] != "yes")].copy()
buys["ticker"] = buys["ticker"].astype(str) + ".US"
buys["filing_date"] = buys["filing_date"].str.replace("-", "")
buys["trade_date"] = buys["trade_date"].str.replace("-", "")



buys.sort_values(by="filing_date").to_sql("insiderBuys", connection, if_exists="replace", index=False)
#turns them into a table 

#checks if the stocks from insiderBuys are in the stock price tables
#stock price tables doesn't contain prices for companies that went bankrupt n etc
query2 = "DELETE FROM insiderBuys WHERE insiderBuys.ticker NOT IN ( SELECT DISTINCT Ticker FROM StockPrices)"
cur.execute(query2)
connection.commit()


print("all done")
cur.close()
connection.close()

