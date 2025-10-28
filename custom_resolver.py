import socket
import time
import sys
from dnslib import DNSRecord, QTYPE

list_ip= "10.0.0.5"
list_port= 53
servers_dns= [
    "198.41.0.4","199.9.14.201","192.33.4.12","199.7.91.13",
    "192.203.230.10","192.5.5.241","192.112.36.4","198.97.190.53",
    "192.36.148.17","192.58.128.30","193.0.14.129","199.7.83.42","202.12.27.33"
]
cache= {}
logs= "dns_query_report.txt"

def write_log(info: str):
    print(info)
    with open(logs, "a") as f:
        f.write(info + "\n")

#sending dns query to server and getting reply with RTT
def send_dns_request(server_ip: str, query_packet: bytes):
    client= socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    client.settimeout(2)
    t0= time.time()
    try:
        client.sendto(query_packet, (server_ip, 53))
        reply, _ = client.recvfrom(2048)
        rtt= (time.time() - t0) * 1000
        return reply, round(rtt, 3)
    except socket.timeout:
        return None, round((time.time()-t0) * 1000, 3)
    finally:
        client.close()

#iterative dns resolution
def resolve_iteratively(query_packet: bytes):
    parsed_query= DNSRecord.parse(query_packet)
    domain_name= str(parsed_query.q.qname).strip(".")
    start_total= time.time()
    timestamp= time.strftime("%Y-%m-%d %H:%M:%S")

    # checking in cache
    if domain_name in cache:
        total = (time.time() - start_total) * 1000
        write_log(
            f"[{timestamp}] Domain: {domain_name} | Mode: Iterative | ServerIP: CACHE | "
            f"Step: Cache | Response: Cached entry | RTT_ms: 0 | Total_ms: {total:.2f} | CacheStatus: HIT"
        )
        return cache[domain_name]

    servers_to_query= servers_dns[:]
    dns_answer= None
    step_counter= 0

    while servers_to_query:
        step_counter += 1
        current_server= servers_to_query[0]
        response_data, rtt = send_dns_request(current_server, query_packet)
        elapsed_total= (time.time() - start_total) * 1000

        if not response_data:
            write_log(
                f"[{timestamp}] Domain: {domain_name} | Mode: Iterative | ServerIP: {current_server} | "
                f"Step: Timeout | Response: No reply | RTT_ms: {rtt:.2f} | Total_ms: {elapsed_total:.2f} | CacheStatus: MISS"
            )
            servers_to_query.pop(0)
            continue

        parsed_resp= DNSRecord.parse(response_data)
        #resolution stage
        if step_counter == 1:
            stage= "Root"
        elif len(parsed_resp.auth) > 0 and not parsed_resp.rr:
            stage= "TLD"
        else:
            stage= "Authoritative"

        #summary of answers
        summary_lines= []
        for record in parsed_resp.rr + parsed_resp.auth:
            summary_lines.append(f"{record.rname} -> {QTYPE[record.rtype]} -> {record.rdata}")

        if not summary_lines:
            summary_lines= ["Referral/Empty response"]

        write_log(
            f"[{timestamp}] Domain: {domain_name} | Mode: Iterative | ServerIP: {current_server} | "
            f"Step: {stage} | Response: {'; '.join(summary_lines)} | RTT_ms: {rtt:.2f} | "
            f"Total_ms: {elapsed_total:.2f} | CacheStatus: MISS"
        )

        # if resolution is successful at this step
        if parsed_resp.rr:
            dns_answer= response_data
            for ans in parsed_resp.rr:
                if ans.rtype == QTYPE.A:
                    cache[domain_name]= response_data
                    break
            break

        #next iteration
        next_servers= [str(rr.rdata) for rr in parsed_resp.ar if rr.rtype == QTYPE.A]
        if not next_servers:
            ns_domains= [str(rr.rdata) for rr in parsed_resp.auth if rr.rtype == QTYPE.NS]
            for ns in ns_domains:
                sub_query= DNSRecord.question(ns)
                sub_reply= resolve_iteratively(sub_query.pack())
                if sub_reply:
                    ns_records= DNSRecord.parse(sub_reply)
                    for rr in ns_records.rr:
                        if rr.rtype == QTYPE.A:
                            next_servers.append(str(rr.rdata))
        if not next_servers:
            break
        servers_to_query = next_servers

    #if resolution failed
    if not dns_answer:
        total= (time.time() - start_total) * 1000
        write_log(
            f"[{timestamp}] Domain: {domain_name} | Mode: Iterative | ServerIP: Root Servers | "
            f"Step: Failed | Response: NXDOMAIN/No Answer | RTT_ms: 0 | Total_ms: {total:.2f} | CacheStatus: MISS"
        )
    return dns_answer


def start_resolver():
    open(logs, "w").close()
    print(f"\nCustom DNS Resolver active at {list_ip}:{list_port}\n")
    server_sock= socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server_sock.bind((list_ip, list_port))
    while True:
        query_data, client_addr= server_sock.recvfrom(512)
        print(f"Received DNS query from {client_addr[0]}")
        answer_packet= resolve_iteratively(query_data)
        if answer_packet:
            server_sock.sendto(answer_packet, client_addr)
            print(f"Response sent to {client_addr[0]}")
        else:
            print(f"Failed to resolve for {client_addr[0]}")

if __name__ == "__main__":
    start_resolver()
