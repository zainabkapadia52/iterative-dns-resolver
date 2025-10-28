from mininet.net import Mininet
from mininet.node import Node
from mininet.link import TCLink
from mininet.log import setLogLevel, info
from mininet.cli import CLI
from mininet.nodelib import NAT
from mininet.topo import Topo


class DNSLinearSetup(Topo):
    def add_host_with_switch(self, switch_id, host_ip, delay):
        """Utility to create a host-switch pair with uniform parameters."""
        switch = self.addSwitch(f"s{switch_id}")
        host = self.addHost(f"h{switch_id}", ip=f"{host_ip}/24")
        self.addLink(host, switch, cls=TCLink, bw=100, delay=delay)
        return switch

    def build(self):
        # Create hosts and switches linearly
        sw1 = self.add_host_with_switch(1, "10.0.0.1", "2ms")
        sw2 = self.add_host_with_switch(2, "10.0.0.2", "2ms")
        sw3 = self.add_host_with_switch(3, "10.0.0.3", "2ms")
        sw4 = self.add_host_with_switch(4, "10.0.0.4", "2ms")

        # Add DNS host and connect to middle switch
        dns= self.addHost("dns", ip="10.0.0.5/24")
        self.addLink(dns, sw2, cls=TCLink, bw=100, delay="1ms")

        # Linear inter-switch connections
        links = [(sw1, sw2, "5ms"), (sw2, sw3, "8ms"), (sw3, sw4, "10ms")]
        for src, dest, d in links:
            self.addLink(src, dest, cls=TCLink, bw=100, delay=d)



def build_topology():
    return DNSLinearSetup()
topos = {"dnsline": build_topology}
def start_network():
    info("Initializing DNS Linear Topology\n")
    network = Mininet(topo=DNSLinearSetup(), link=TCLink, controller=None)
    # add NAT Gateway
    info("Configuring NAT Gateway on switch s_two\n")
    nat_gateway= network.addNAT(name="nat_gateway", connectTo="s_two")
    nat_gateway.configDefault()
    # Start network and open CLI
    network.start()
    info("Network is live.\n")
    CLI(network)
    network.stop()

if __name__ == "__main__":
    setLogLevel("info")
    start_network()

