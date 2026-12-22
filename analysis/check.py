import pandas as pd

df = pd.read_csv("data/measurements.csv")
summary = df.groupby(["x_m", "y_m", "rx_id"]).agg(
    packets=("seq", "nunique"),
    rssi_mean=("rssi_dbm", "mean"),
    rssi_std=("rssi_dbm", "std"),
    snr_mean=("snr_db", "mean"),
)
print(summary.round(1))