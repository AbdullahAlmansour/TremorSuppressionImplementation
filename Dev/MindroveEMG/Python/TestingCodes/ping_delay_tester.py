import ping3

IP_Address = "192.168.4.1"

def average_ping(ip_address, count=10):
    total_time = 0
    for _ in range(count):
        delay = ping3.ping(ip_address)
        if delay is not None:
            total_time += delay
        else:
            print(f"Ping to {ip_address} failed.")
            return None
    average_delay = total_time / count
    return average_delay

if __name__ == "__main__":
    avg_delay = average_ping(IP_Address,5)
    if avg_delay is not None:
        print(f"Average ping delay to {IP_Address}: {avg_delay:.4f} seconds")