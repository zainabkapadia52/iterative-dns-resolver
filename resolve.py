import subprocess
import re
import sys
import time

filename= sys.argv[1]
successful_queries= 0
failed_queries= 0
total_latency_ms= 0.0

# read the file of domain names 
try:
    with open(filename, 'r') as f:
        urls= [line.strip() for line in f if line.strip()]
except FileNotFoundError:
    print(f"Error: The file '{filename}' was not found.")
    sys.exit(1)

if not urls:
    print("The URL file is empty.")
    sys.exit(0)

print(f"Starting DNS resolution for {len(urls)} domains from {filename}")

#resolve each domain iteratively using 'dig'
for url in urls:
    try:
        command= f"dig {url}"
        result= subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=10
        )

        if "status: NOERROR" in result.stdout:
            match= re.search(r";; Query time: (\d+)", result.stdout)
            if match:
                latency= int(match.group(1))
                total_latency_ms += latency
                successful_queries += 1
            else:
                failed_queries += 1
        else:
            failed_queries += 1

    except subprocess.TimeoutExpired:
        failed_queries += 1
    except Exception:
        failed_queries += 1


print("\nFinal Metrics")
print(f"Total Queries Attempted:{len(urls)}")
print(f"Number of Successful Resolutions:{successful_queries}")
print(f"Number of Failed Resolutions:{failed_queries}")

if successful_queries > 0:
    average_latency= total_latency_ms / successful_queries
    total_latency_seconds= total_latency_ms / 1000.0
    throughput= successful_queries / total_latency_seconds

    print(f"Average Lookup Latency:{average_latency:.2f} ms")
    print(f"Average Throughput:{throughput:.2f} queries/sec")
else:
    print("\n 0 queries successful.")
