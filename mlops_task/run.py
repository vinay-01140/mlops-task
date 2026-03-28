import pandas as pd
import numpy as np
import yaml
import json
import time

start_time = time.time()

try:
    # Load config
    with open("config.yaml", "r") as f:
        config = yaml.safe_load(f)

    seed = config["seed"]
    window = config["window"]
    version = config["version"]

    np.random.seed(seed)

    # Load CSV (fix for your file)
    df = pd.read_csv("data.csv", header=None)
    df = df[0].str.split(",", expand=True)

    # Remove header row
    df = df[1:]

    # Set column names
    df.columns = ['timestamp', 'open', 'high', 'low', 'close', 'volume_btc', 'volume_usd']

    # Convert close to numeric
    df['close'] = pd.to_numeric(df['close'])

    # Rolling mean
    df["rolling_mean"] = df["close"].rolling(window).mean()

    # Signal
    df["signal"] = (df["close"] > df["rolling_mean"]).astype(int)

    df = df.dropna()

    rows = len(df)
    signal_rate = df["signal"].mean()

    latency = int((time.time() - start_time) * 1000)

    result = {
        "version": version,
        "rows_processed": rows,
        "metric": "signal_rate",
        "value": float(round(signal_rate, 4)),
        "latency_ms": latency,
        "seed": seed,
        "status": "success"
    }

except Exception as e:
    result = {
        "version": "v1",
        "status": "error",
        "error_message": str(e)
    }

# Save output
with open("metrics.json", "w") as f:
    json.dump(result, f, indent=4)

print(result)