"""CNC SVI Nano Service."""
from dataclasses import dataclass
from ipaddress import IPv4Interface

import ncs
from ncs.application import NanoService

@dataclass
class Ipv4Address:
    """Data class representing an IPv4 interface."""
    address: str
    mask: str


# -----------------------------
# NANO SERVICE CALLBACK EXAMPLE
# -----------------------------
class BridgeDomain(NanoService):
    """Service callback handler for the bridge-domain nano service."""

    @NanoService.create
    def cb_nano_create(self, tctx, root, service, plan, component, state,
                       proplist, component_proplist):
        """Nano service create callback"""
        self.log.info(f"Nano create(state={state})")
        template = ncs.template.Template(service)
        tvars = ncs.template.Variables()


        for endpoint in service.endpoint:
            self.log.info(f"Endpoint: {endpoint.name}")
            ip_mask = self.cidr_to_ip_mask(endpoint.ip_address)
            tvars.add("ENDPOINT_NAME", endpoint.name)
            tvars.add("VLAN_ID", endpoint.vlan_id)
            tvars.add("IP_ADDRESS", ip_mask.address)
            tvars.add("SUBNET_MASK", ip_mask.mask)
            template.apply("bridge-domain-template", tvars)


    def cidr_to_ip_mask(self, cidr: str) -> Ipv4Address:
        """Convert CIDR notation to IP address and subnet mask."""
        ipv4_interface = IPv4Interface(cidr)
        return Ipv4Address(address=str(ipv4_interface.ip), mask=str(ipv4_interface.network.netmask))


# ---------------------------------------------
# COMPONENT THREAD THAT WILL BE STARTED BY NCS.
# ---------------------------------------------
class Main(ncs.application.Application):
    """Main class for the bridge-domain application."""

    def setup(self):
        self.log.info("Main RUNNING")

        self.register_nano_service(servicepoint="bridge-domain-servicepoint",
                                   componenttype="ncs:self",
                                   state="bridge-domain-nano-services:configured",
                                   nano_service_cls=BridgeDomain)

    def teardown(self):
        self.log.info("Main FINISHED")