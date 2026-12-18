# iterative-dns-resolver

A custom DNS resolver written in Python that resolves names **iteratively**: it starts at the 13 root servers and follows referrals down through the TLD and authoritative servers, caching what it learns. It runs inside a Mininet topology and is compared with ordinary resolution through `dig`.

## Files

| File | Purpose |
|---|---|
| `test1.py` | Mininet topology: four hosts on a line of switches with set link delays, plus a DNS host at `10.0.0.5` |
| `custom_resolver.py` | The resolver. Listens on `10.0.0.5:53`, resolves each query from the roots with `dnslib`, caches answers and logs every step (server, RTT, total time, cache hit/miss) |
| `resolve.py` | Baseline: resolves a list of domains with `dig` and reports success rate and average latency |
| `plot.py` | Parses the resolver log and plots per-step and total latency |
| `logs/` | Resolver logs from hosts h1–h4 |

## Run it

Requires Linux with Mininet, plus `pip install dnslib pandas matplotlib`.

```bash
sudo python3 test1.py                   # start the topology
# inside the Mininet CLI:
dns python3 custom_resolver.py &        # start the resolver on the DNS host
h1 python3 resolve.py domains.txt       # resolve a list of domains from h1
```

Then run `python3 plot.py` on a resolver log to plot the latencies.
