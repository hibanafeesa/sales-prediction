import pandas as pd
from sklearn.ensemble import RandomForestRegressor
import numpy as np
import pickle

np.random.seed(42)

data = {
    "marketing": np.random.randint(500, 10000, 300),
    "visits": np.random.randint(50, 500, 300),
    "price": np.random.randint(50, 2000, 300),
}

df = pd.DataFrame(data)

df["sales"] = (
    df["marketing"] * 0.6 +
    df["visits"] * 12 -
    df["price"] * 0.8 +
    np.random.randint(200, 800, 300)
)

df["sales"] = df["sales"].clip(lower=100)

model = RandomForestRegressor(n_estimators=150)
model.fit(df[["marketing", "visits", "price"]], df["sales"])

pickle.dump(model, open("sales_model.pkl", "wb"))
print("Model trained")