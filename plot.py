import re
import pandas as pd
import matplotlib.pyplot as plt

logf= "dns_query_report.txt"
pattern = re.compile(
    r"Domain:\s*(\S+).*?ServerIP:\s*([\d.]+).*?Step:\s*(\S+).*?RTT_ms:\s*([\d.]+).*?Total_ms:\s*([\d.]+).*?CacheStatus:\s*(\S+)"
)
records = []
with open(logf, "r") as f:
    for line in f:
        match = pattern.search(line)
        if match:
            domain, server, step, rtt, total, cache = match.groups()
            records.append({
                "Domain": domain,
                "Server": server,
                "Step": step,
                "RTT_ms": float(rtt),
                "Total_ms": float(total),
                "CacheStatus": cache
            })

df= pd.DataFrame(records)
top_domains= df["Domain"].unique()[:10]
df= df[df["Domain"].isin(top_domains)]
server_counts= df.groupby("Domain")["Server"].nunique()
avg_time= df.groupby("Domain")["Total_ms"].max()

# servers contacted per domain 
plt.figure(figsize=(10, 6))
server_counts.plot(kind="bar", color="skyblue")
plt.title("Number of DNS Servers Contacted per Domain")
plt.ylabel("Count of Servers")
plt.xlabel("Domain Name")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.show()

# total resolution latency per domain 
plt.figure(figsize=(10, 6))
avg_time.plot(kind="bar", color="lightcoral")
plt.title("Total Resolution Latency per Domain")
plt.ylabel("Total Time (ms)")
plt.xlabel("Domain Name")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.show()

