from lightgbm import LGBMClassifier
from sklearn.metrics import roc_auc_score
import sqlite3
import pandas as pd

connection = sqlite3.connect("dataForTrade.db")
df = pd.read_sql("SELECT * FROM final_train_data", connection)

df = df.dropna(subset=["filing_close_price", "two_weeks_price", "filing_SPY_price", "two_weeks_SPY"])

#checks if it returns higher percentage then spy and spits out either 1, beat spy, or 0, loses to spy
stock_return = (df["two_weeks_price"] - df["filing_close_price"]) / df["filing_close_price"]
spy_return = (df["two_weeks_SPY"] - df["filing_SPY_price"]) / df["filing_SPY_price"]
df["target"] = (stock_return > spy_return).astype(int)


df["filing_date"] = df["filing_date"].astype(int)

#turn the roles into numbers
df.loc[df['role'].str.contains('CEO|CFO|President|COO', case=False, na=False), 'role'] = 1
df.loc[df['role'].str.contains('CTO|CAO|Controller|GC|EVP|SVP', case=False, na=False), 'role'] = 2
df.loc[df['role'].str.contains('Director', case=False, na=False), 'role'] = 3
df.loc[df['role'].str.contains('%', case=False, na=False), 'role'] = 4
df.loc[~df['role'].isin([1, 2, 3, 4]), 'role'] = 5

df['role'] = df['role'].astype(int)


#seeing how much percentage wise their ownership changes
df["ownership_pct_change"] = df["shares"] / df["shares_owned_after"]


#the gap difference between filing and trade
df["trade_to_filing_gap"] = (df["filing_close_price"] - df["trade_close_price"]) / df["trade_close_price"]

#how much of the volume and stuff
df["dollar_vs_vol"] = df["value_usd"] / (df["Vol"] * df["filing_close_price"])

#spliting training and testing data. before 2024 for training post 2024 for testing
train_df = df[df["filing_date"] < 20240101]
test_df  = df[df["filing_date"] >= 20240101]


#seperating the data into test and train
features = ["value_usd", "shares", "shares_owned_after", "Vol", "Low", "trade_close_price", "filing_close_price", "role", "ownership_pct_change", "trade_to_filing_gap", "dollar_vs_vol"]

X_train = train_df[features]
y_train = train_df["target"]
X_test = test_df[features]
y_test = test_df["target"]

#creating the model
model = LGBMClassifier(
    n_estimators=500,
    learning_rate=0.02,
    max_depth=6,
    num_leaves=15,
    random_state=64
)

model.fit(X_train, y_train)

probs = model.predict_proba(X_test)[:, 1]

print("ROC-AUC:", roc_auc_score(y_test, probs))
for name, score in sorted(zip(features, model.feature_importances_), key=lambda x: x[1], reverse=True):
    print(f"{name}: {score}")

connection.close()