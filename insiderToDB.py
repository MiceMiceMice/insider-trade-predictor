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

#makes everything into one table so its easier for the tree model. soo messy and nothing makes sense
def combine_tables():
    query = """
        SELECT filing_date,
        trade_date,
        StockPrices.ticker,
        company,
        Low,
        Close AS trade_close_price,
        Vol,
        role,
        value_usd,
        shares,
        shares_owned_after,
        insider_cik,
        (SELECT Close 
        FROM StockPrices 
        WHERE filing_date >= Date AND insiderBuys.ticker = StockPrices.Ticker
        ORDER BY Date DESC
        LIMIT 1
        ) AS filing_close_price,
        (SELECT Close
        FROM StockPrices 
        WHERE insiderBuys.ticker = StockPrices.Ticker 
        AND Date >= CAST(REPLACE(date(
            substr(CAST(filing_date AS TEXT), 1, 4) || '-' ||
            substr(CAST(filing_date AS TEXT), 5, 2) || '-' ||
            substr(CAST(filing_date AS TEXT), 7, 2),
            '+14 days'
            ), '-', '') AS INTEGER )
            ORDER BY Date ASC
            LIMIT 1
        ) AS two_weeks_price,
        (SELECT CLOSE
        FROM StockPrices
        WHERE filing_date >= Date AND StockPrices.Ticker = 'SPY.US'
        ORDER BY Date DESC
        LIMIT 1
        ) AS filing_SPY_price,
        (SELECT CLOSE 
        FROM StockPrices
        WHERE StockPrices.Ticker = 'SPY.US'
        AND Date >= CAST(REPLACE(date(
            substr(CAST(filing_date AS TEXT), 1, 4) || '-' ||
            substr(CAST(filing_date AS TEXT), 5, 2) || '-' ||
            substr(CAST(filing_date AS TEXT), 7, 2),
            '+14 days'
            ), '-', '') AS INTEGER )
            ORDER BY Date ASC
            LIMIT 1
        ) AS two_weeks_SPY
        FROM insiderBuys 
        INNER JOIN StockPrices ON insiderBuys.ticker = StockPrices.Ticker 
        AND trade_date = Date 
    """
    #Important life lesson learnt. should have kept the date format
    df = pd.read_sql_query(query, connection)
    print(df.sample(n=5))
    print(df.info())
    df.to_sql("final_train_data", connection, if_exists="replace", index=False)


print("all done")
cur.close()
connection.close()

