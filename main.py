import pandas as pd
import sqlite3
import time

connection = sqlite3.connect('dataForTrade.db')




#function that takes the ticker and date and gives out the exact price
def get_prices(Tick, date_for):
    start_time = time.perf_counter()
    query = 'SELECT Ticker, Date, Close, Vol FROM StockPrices WHERE Ticker = ? AND Date = ?'
    df = pd.read_sql_query(query, connection, params=(Tick, int(date_for)))
    elapsed_time = time.perf_counter() - start_time
    print(f"this took {elapsed_time:.4f} seconds")
    return df



#print(get_prices("AAPL", "20230112"))
for _ in range(5):
    firstRow = pd.read_sql("SELECT ticker, trade_date, filing_date FROM insiderBuys ORDER BY RANDOM() LIMIT 1;", connection)

    print(firstRow["ticker"].iloc[0])
    print(firstRow["trade_date"].iloc[0])
    print(get_prices(firstRow["ticker"].iloc[0], firstRow["trade_date"].iloc[0]))


test_train = pd.read_sql("SELECT * FROM final_train_data ORDER BY RANDOM() LIMIT 1;", connection)
print(test_train)

connection.close()