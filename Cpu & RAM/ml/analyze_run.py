import pandas as pd

DATA_PATH = "data/telemetry.csv"

df = pd.read_csv(DATA_PATH)

# Convert numeric
cols = [
    "cpu_usage", "cpu_temp", "thread_count"
]

for c in cols:
    df[c] = pd.to_numeric(df[c], errors="coerce")

df = df.dropna()

print("\n📊 SIE 20-Minute Run Analysis\n")

peak_cpu = df["cpu_usage"].max()
avg_cpu = df["cpu_usage"].mean()

peak_temp = df["cpu_temp"].max()

# Stabilized region = last 25% of data
stabilized = df.iloc[int(len(df)*0.75):]

stable_cpu = stabilized["cpu_usage"].mean()
stable_temp = stabilized["cpu_temp"].mean()

max_threads = df["thread_count"].max()
min_threads = df["thread_count"].min()

print(f"Peak CPU Usage: {peak_cpu:.2f}%")
print(f"Average CPU Usage: {avg_cpu:.2f}%")
print(f"Stabilized CPU Usage: {stable_cpu:.2f}%\n")

print(f"Peak Temperature: {peak_temp:.2f} °C")
print(f"Stabilized Temperature: {stable_temp:.2f} °C\n")

print(f"Thread Range: {max_threads} → {min_threads}")
print(f"Thread Reduction: {max_threads - min_threads} threads\n")