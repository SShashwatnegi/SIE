import pandas as pd
import matplotlib.pyplot as plt

DATA_PATH = "data/telemetry.csv"

df = pd.read_csv(DATA_PATH)

# Drop unused columns
df = df.drop(columns=["cpu_temp", "cpu_freq", "phase", "timestamp"], errors="ignore")

# Convert to numeric
df["cpu_usage"] = pd.to_numeric(df["cpu_usage"], errors="coerce")
df["thread_count"] = pd.to_numeric(df["thread_count"], errors="coerce")
df["ram_usage"] = pd.to_numeric(df["ram_usage"], errors="coerce")

df = df.dropna()

df["time_index"] = range(len(df))

# ---------------- CPU vs Time ----------------
plt.figure()
plt.plot(df["time_index"], df["cpu_usage"])
plt.title("CPU Usage vs Time")
plt.xlabel("Time Index")
plt.ylabel("CPU Usage (%)")
plt.show()

# ---------------- Threads vs Time ----------------
plt.figure()
plt.plot(df["time_index"], df["thread_count"])
plt.title("Thread Count vs Time")
plt.xlabel("Time Index")
plt.ylabel("Threads")
plt.show()

# ---------------- RAM vs Time ----------------
plt.figure()
plt.plot(df["time_index"], df["ram_usage"])
plt.title("RAM Usage vs Time")
plt.xlabel("Time Index")
plt.ylabel("RAM Usage (%)")
plt.show()

# ---------------- CPU vs Threads ----------------
plt.figure()
plt.scatter(df["thread_count"], df["cpu_usage"])
plt.title("CPU Usage vs Thread Count")
plt.xlabel("Threads")
plt.ylabel("CPU Usage (%)")
plt.show()