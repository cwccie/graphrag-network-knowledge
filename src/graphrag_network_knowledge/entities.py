"""Network entity extraction from knowledge corpus documents.

Extracts typed entities (protocols, devices, interfaces, IP ranges,
commands, concepts) using pattern-based and keyword-based methods.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from graphrag_network_knowledge.corpus import Document


class EntityType(Enum):
    """Types of network engineering entities."""

    PROTOCOL = "protocol"
    DEVICE = "device"
    INTERFACE = "interface"
    IP_RANGE = "ip_range"
    COMMAND = "command"
    CONCEPT = "concept"
    STANDARD = "standard"
    VENDOR = "vendor"
    PORT = "port"
    METRIC = "metric"


@dataclass(frozen=True)
class Entity:
    """A single extracted entity."""

    name: str
    entity_type: EntityType
    source_doc_id: str
    context: str = ""


@dataclass
class EntityIndex:
    """Index of all extracted entities, keyed by canonical name."""

    entities: dict[str, list[Entity]] = field(default_factory=dict)

    def add(self, entity: Entity) -> None:
        """Add an entity to the index."""
        key = entity.name.lower()
        if key not in self.entities:
            self.entities[key] = []
        self.entities[key].append(entity)

    def get(self, name: str) -> list[Entity]:
        """Retrieve entities by canonical name."""
        return self.entities.get(name.lower(), [])

    def all_names(self) -> list[str]:
        """Return all unique entity names."""
        return list(self.entities.keys())

    def count(self) -> int:
        """Return total entity count (including duplicates across docs)."""
        return sum(len(v) for v in self.entities.values())

    def unique_count(self) -> int:
        """Return unique entity name count."""
        return len(self.entities)


# Protocol names and their canonical forms
PROTOCOL_PATTERNS: dict[str, str] = {
    r"\bBGP(?:-4|v4)?\b": "BGP",
    r"\bOSPF(?:v[23])?\b": "OSPF",
    r"\bIS-IS\b": "IS-IS",
    r"\bMPLS\b": "MPLS",
    r"\bVXLAN\b": "VXLAN",
    r"\bEVPN\b": "EVPN",
    r"\bLDP\b": "LDP",
    r"\bRSVP(?:-TE)?\b": "RSVP-TE",
    r"\bTCP\b": "TCP",
    r"\bUDP\b": "UDP",
    r"\bICMP\b": "ICMP",
    r"\bSTP\b": "STP",
    r"\bRSTP\b": "RSTP",
    r"\bMSTP\b": "MSTP",
    r"\bIGMP(?:v[23])?\b": "IGMP",
    r"\bPIM(?:-SM|-DM|-SSM)?\b": "PIM",
    r"\bDNS(?:SEC)?\b": "DNS",
    r"\bDHCP(?:v6)?\b": "DHCP",
    r"\bNTP\b": "NTP",
    r"\bSNMP(?:v[123c]+)?\b": "SNMP",
    r"\bRADIUS\b": "RADIUS",
    r"\bTACACS\+?\b": "TACACS+",
    r"\bIPsec\b": "IPsec",
    r"\bIKE(?:v[12])?\b": "IKE",
    r"\bGRE\b": "GRE",
    r"\bNETCONF\b": "NETCONF",
    r"\bRESTCONF\b": "RESTCONF",
    r"\bgNMI\b": "gNMI",
    r"\bHTTPS?\b": "HTTP",
    r"\bSSH\b": "SSH",
    r"\bBFD\b": "BFD",
    r"\bHSRP\b": "HSRP",
    r"\bVRRP\b": "VRRP",
    r"\bGLBP\b": "GLBP",
    r"\bARP\b": "ARP",
    r"\bNDP\b": "NDP",
    r"\bSLAAC\b": "SLAAC",
    r"\bNetFlow\b": "NetFlow",
    r"\bIPFIX\b": "IPFIX",
    r"\bsFlow\b": "sFlow",
    r"\bEAP\b": "EAP",
    r"\b802\.1[XQDws]+\b": "802.1X",
    r"\bNHRP\b": "NHRP",
    r"\bMSDP\b": "MSDP",
    r"\bMP-BGP\b": "MP-BGP",
}

DEVICE_PATTERNS: dict[str, str] = {
    r"\brouter[s]?\b": "router",
    r"\bswitch(?:es)?\b": "switch",
    r"\bfirewall[s]?\b": "firewall",
    r"\bload balancer[s]?\b": "load-balancer",
    r"\b(?:PE|Provider Edge)\s*router[s]?\b": "PE-router",
    r"\b(?:CE|Customer Edge)\s*router[s]?\b": "CE-router",
    r"\b(?:ABR|Area Border Router)[s]?\b": "ABR",
    r"\b(?:ASBR|AS Boundary Router)[s]?\b": "ASBR",
    r"\b(?:DR|Designated Router)\b": "DR",
    r"\b(?:BDR|Backup Designated Router)\b": "BDR",
    r"\b(?:LER|Label Edge Router)[s]?\b": "LER",
    r"\b(?:LSR|Label Switch Router)[s]?\b": "LSR",
    r"\b(?:VTEP|VXLAN Tunnel Endpoint)[s]?\b": "VTEP",
    r"\broute reflector[s]?\b": "route-reflector",
    r"\bspine switch(?:es)?\b": "spine-switch",
    r"\bleaf switch(?:es)?\b": "leaf-switch",
    r"\bNexus\b": "Cisco-Nexus",
    r"\bCatalyst\b": "Cisco-Catalyst",
}

CONCEPT_KEYWORDS: dict[str, str] = {
    "autonomous system": "autonomous-system",
    "route target": "route-target",
    "route distinguisher": "route-distinguisher",
    "local_pref": "LOCAL_PREF",
    "local-pref": "LOCAL_PREF",
    "as_path": "AS_PATH",
    "as-path": "AS_PATH",
    "as path": "AS_PATH",
    "community": "BGP-community",
    "prefix filtering": "prefix-filtering",
    "rpki": "RPKI",
    "ecmp": "ECMP",
    "lsa": "OSPF-LSA",
    "link state advertisement": "OSPF-LSA",
    "link state database": "LSDB",
    "spf algorithm": "SPF-algorithm",
    "dijkstra": "SPF-algorithm",
    "label switched path": "LSP",
    "penultimate hop popping": "PHP",
    "vrf": "VRF",
    "vni": "VNI",
    "anycast gateway": "anycast-gateway",
    "arp suppression": "ARP-suppression",
    "spine-leaf": "spine-leaf-topology",
    "clos": "Clos-topology",
    "full mesh": "full-mesh",
    "hub-and-spoke": "hub-and-spoke",
    "traffic engineering": "traffic-engineering",
    "fast reroute": "fast-reroute",
    "ti-lfa": "TI-LFA",
    "segment routing": "segment-routing",
    "segment id": "SID",
    "zero trust": "zero-trust",
    "micro-segmentation": "micro-segmentation",
    "sd-wan": "SD-WAN",
    "sase": "SASE",
    "dual-stack": "dual-stack",
    "nat64": "NAT64",
    "qos": "QoS",
    "dscp": "DSCP",
    "diffserv": "DiffServ",
    "mtu": "MTU",
    "pmtud": "PMTUD",
    "bfd": "BFD",
    "convergence": "convergence",
    "graceful restart": "graceful-restart",
    "nonstop forwarding": "NSF",
    "yang": "YANG",
    "infrastructure as code": "IaC",
    "automation": "network-automation",
}

VENDOR_KEYWORDS: dict[str, str] = {
    "cisco": "Cisco",
    "juniper": "Juniper",
    "arista": "Arista",
    "junos": "Junos-OS",
    "ios-xe": "IOS-XE",
    "nx-os": "NX-OS",
    "nxos": "NX-OS",
    "ios": "Cisco-IOS",
}

RFC_PATTERN = re.compile(r"RFC\s*(\d{3,5})")
IP_RANGE_PATTERN = re.compile(
    r"\b(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}(?:/\d{1,2})?)\b"
)
PORT_PATTERN = re.compile(r"(?:port|Port)\s+(\d{2,5})")
COMMAND_PATTERN = re.compile(
    r"'((?:show|clear|set|router|interface|neighbor|network|ip|ipv6|"
    r"area|address-family|monitor|ntp|aaa|snmp|mpls|traceroute|ping|"
    r"feature|vlan|member|evpn|spanning-tree)\s[^']{5,80})'"
)


def extract_entities(doc: Document) -> list[Entity]:
    """Extract all entities from a single document.

    Uses pattern matching for protocols, devices, IP ranges, commands,
    and keyword matching for concepts, vendors, and standards.
    """
    results: list[Entity] = []
    text = doc.content
    seen: set[tuple[str, str]] = set()

    def _add(name: str, etype: EntityType, context: str = "") -> None:
        key = (name.lower(), etype.value)
        if key not in seen:
            seen.add(key)
            results.append(
                Entity(
                    name=name,
                    entity_type=etype,
                    source_doc_id=doc.doc_id,
                    context=context[:200] if context else "",
                )
            )

    # Protocols
    for pattern, canonical in PROTOCOL_PATTERNS.items():
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            start = max(0, match.start() - 40)
            end = min(len(text), match.end() + 40)
            _add(canonical, EntityType.PROTOCOL, text[start:end])

    # Devices
    for pattern, canonical in DEVICE_PATTERNS.items():
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            start = max(0, match.start() - 40)
            end = min(len(text), match.end() + 40)
            _add(canonical, EntityType.DEVICE, text[start:end])

    # Concepts
    text_lower = text.lower()
    for keyword, canonical in CONCEPT_KEYWORDS.items():
        if keyword in text_lower:
            idx = text_lower.index(keyword)
            start = max(0, idx - 40)
            end = min(len(text), idx + len(keyword) + 40)
            _add(canonical, EntityType.CONCEPT, text[start:end])

    # Vendors
    for keyword, canonical in VENDOR_KEYWORDS.items():
        if keyword in text_lower:
            _add(canonical, EntityType.VENDOR)

    # RFCs
    for match in RFC_PATTERN.finditer(text):
        rfc_num = match.group(1)
        _add(f"RFC-{rfc_num}", EntityType.STANDARD)

    # IP ranges
    for match in IP_RANGE_PATTERN.finditer(text):
        ip = match.group(1)
        # Filter out version-like numbers
        if "/" in ip or not ip.startswith(("0.", "1.")):
            _add(ip, EntityType.IP_RANGE)

    # Ports
    for match in PORT_PATTERN.finditer(text):
        port_num = match.group(1)
        _add(f"port-{port_num}", EntityType.PORT)

    # Commands
    for match in COMMAND_PATTERN.finditer(text):
        cmd = match.group(1).strip()
        if len(cmd) > 10:
            _add(cmd, EntityType.COMMAND, cmd)

    return results


def build_entity_index(docs: list[Document]) -> EntityIndex:
    """Extract entities from all documents and build a unified index."""
    index = EntityIndex()
    for doc in docs:
        for entity in extract_entities(doc):
            index.add(entity)
    return index
