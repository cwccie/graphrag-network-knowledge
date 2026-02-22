"""Synthetic network engineering knowledge corpus.

Contains RFC-like documents, vendor documentation snippets, and
troubleshooting guides covering BGP, OSPF, MPLS, VXLAN, and related
networking concepts.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

DocCategory = Literal[
    "rfc_summary",
    "vendor_guide",
    "troubleshooting",
    "design_guide",
    "concept_overview",
]


@dataclass(frozen=True)
class Document:
    """A single knowledge corpus document."""

    doc_id: str
    title: str
    category: DocCategory
    content: str
    tags: tuple[str, ...] = field(default_factory=tuple)


def build_corpus() -> list[Document]:
    """Construct the full synthetic knowledge corpus.

    Returns a list of 50+ documents spanning protocol specifications,
    vendor configuration guides, troubleshooting playbooks, design
    guides, and concept overviews.
    """
    docs: list[Document] = []
    docs.extend(_bgp_documents())
    docs.extend(_ospf_documents())
    docs.extend(_mpls_documents())
    docs.extend(_vxlan_documents())
    docs.extend(_general_documents())
    docs.extend(_troubleshooting_documents())
    docs.extend(_design_documents())
    return docs


def _bgp_documents() -> list[Document]:
    return [
        Document(
            doc_id="bgp-overview-001",
            title="BGP Protocol Overview",
            category="rfc_summary",
            content=(
                "Border Gateway Protocol version 4 (BGP-4) is the de facto exterior "
                "gateway protocol used to exchange routing information between autonomous "
                "systems (AS) on the Internet. Defined in RFC 4271, BGP uses TCP port 179 "
                "for peer sessions. BGP is a path-vector protocol that maintains a table of "
                "IP networks (prefixes) and their associated AS paths. Unlike interior gateway "
                "protocols such as OSPF or IS-IS, BGP was designed for inter-domain routing "
                "and supports policy-based route selection through attributes like LOCAL_PREF, "
                "MED, AS_PATH, and COMMUNITY. BGP peers exchange UPDATE messages containing "
                "Network Layer Reachability Information (NLRI) and path attributes. The "
                "decision process evaluates attributes in a defined order: highest weight, "
                "highest LOCAL_PREF, locally originated, shortest AS_PATH, lowest origin type, "
                "lowest MED, eBGP over iBGP, lowest IGP metric, and router ID tiebreaker."
            ),
            tags=("bgp", "routing", "protocol", "rfc4271"),
        ),
        Document(
            doc_id="bgp-communities-002",
            title="BGP Communities and Extended Communities",
            category="rfc_summary",
            content=(
                "BGP communities (RFC 1997) are transitive optional attributes that provide "
                "a mechanism for tagging and grouping routes for policy application. A standard "
                "community is a 32-bit value typically written as AS:VALUE. Well-known "
                "communities include NO_EXPORT (0xFFFFFF01), NO_ADVERTISE (0xFFFFFF02), and "
                "NO_EXPORT_SUBCONFED (0xFFFFFF03). Extended communities (RFC 4360) expand "
                "this to 8 bytes, enabling route targets (RT) and site of origin (SoO) for "
                "MPLS VPN and EVPN deployments. Large communities (RFC 8092) provide a "
                "12-byte format (Global Admin:Local Data 1:Local Data 2) for operators "
                "needing more flexible tagging. Communities are commonly used for blackhole "
                "routing, traffic engineering, selective advertisement, and multi-homing policy."
            ),
            tags=("bgp", "communities", "policy", "rfc1997", "rfc4360"),
        ),
        Document(
            doc_id="bgp-route-reflector-003",
            title="BGP Route Reflectors",
            category="concept_overview",
            content=(
                "In a full-mesh iBGP topology, every iBGP speaker must peer with every "
                "other iBGP speaker, resulting in n*(n-1)/2 sessions. Route reflectors (RR), "
                "defined in RFC 4456, eliminate this requirement. A route reflector receives "
                "iBGP routes from its clients and reflects them to other clients and non-client "
                "peers according to reflection rules. The ORIGINATOR_ID and CLUSTER_LIST "
                "attributes prevent routing loops. Route reflectors are organized into clusters, "
                "each identified by a CLUSTER_ID. Hierarchical route reflector designs place "
                "RRs at aggregation and core layers. Best practice: deploy redundant RRs per "
                "cluster and ensure RR placement does not create suboptimal routing by placing "
                "RRs in the forwarding path."
            ),
            tags=("bgp", "route-reflector", "ibgp", "scalability", "rfc4456"),
        ),
        Document(
            doc_id="bgp-session-states-004",
            title="BGP Finite State Machine",
            category="concept_overview",
            content=(
                "The BGP finite state machine (FSM) defines six states: Idle, Connect, Active, "
                "OpenSent, OpenConfirm, and Established. In Idle state, the router refuses "
                "incoming connections and waits for a Start event. Connect state attempts TCP "
                "connection on port 179. Active state indicates a TCP connection attempt has "
                "failed and the router is listening. OpenSent means an OPEN message has been "
                "sent and the router awaits the peer OPEN. OpenConfirm indicates both OPEN "
                "messages exchanged and KEEPALIVE awaited. Established is the operational state "
                "where UPDATE messages are exchanged. Common troubleshooting: if a peer oscillates "
                "between Active and Connect, check TCP reachability, authentication (MD5), and "
                "update-source configuration."
            ),
            tags=("bgp", "fsm", "troubleshooting", "tcp"),
        ),
        Document(
            doc_id="bgp-config-cisco-005",
            title="Cisco IOS BGP Configuration Guide",
            category="vendor_guide",
            content=(
                "Basic BGP configuration on Cisco IOS requires defining the BGP process with "
                "'router bgp <ASN>', specifying neighbors with 'neighbor <IP> remote-as <ASN>', "
                "and advertising networks with 'network <prefix> mask <mask>'. For iBGP, set "
                "'neighbor <IP> update-source Loopback0' to use a stable source address. Enable "
                "route reflector clients with 'neighbor <IP> route-reflector-client'. Apply "
                "route maps for policy: 'neighbor <IP> route-map <NAME> in|out'. Useful show "
                "commands: 'show ip bgp summary' displays peer states, 'show ip bgp' shows the "
                "BGP table, 'show ip bgp neighbors <IP> advertised-routes' shows what is sent "
                "to a peer. For IPv6, use address-family: 'address-family ipv6 unicast' and "
                "'neighbor <IP> activate'. Soft reconfiguration: 'clear ip bgp <IP> soft in'."
            ),
            tags=("bgp", "cisco", "ios", "configuration", "vendor"),
        ),
        Document(
            doc_id="bgp-config-junos-006",
            title="Junos OS BGP Configuration Guide",
            category="vendor_guide",
            content=(
                "On Junos OS, BGP is configured under 'protocols bgp'. Define groups with "
                "'set protocols bgp group <name> type external|internal'. Add neighbors: "
                "'set protocols bgp group <name> neighbor <IP>'. Set local AS: 'set routing-options "
                "autonomous-system <ASN>'. Apply import/export policies: 'set protocols bgp group "
                "<name> import <policy>' and 'export <policy>'. Policies are defined under "
                "'policy-options policy-statement'. For route reflection: 'set protocols bgp group "
                "<name> cluster <ID>'. Key operational commands: 'show bgp summary' for peer "
                "overview, 'show route protocol bgp' for BGP routes, 'show bgp neighbor <IP> "
                "detail' for session details. Junos uses commit-confirm model: changes are staged "
                "and activated atomically with 'commit'."
            ),
            tags=("bgp", "juniper", "junos", "configuration", "vendor"),
        ),
        Document(
            doc_id="bgp-security-007",
            title="BGP Security Mechanisms",
            category="concept_overview",
            content=(
                "BGP was designed without built-in security, making it vulnerable to prefix "
                "hijacking, route leaks, and session attacks. Key security mechanisms include: "
                "TCP MD5 authentication (RFC 2385) for session protection, TTL Security (GTSM, "
                "RFC 5082) setting TTL to 255 so only directly-connected peers are accepted, "
                "prefix filtering using IRR data and RPKI. Resource Public Key Infrastructure "
                "(RPKI, RFC 6480) enables Route Origin Validation (ROV) where routers validate "
                "that the originating AS is authorized to announce a prefix via Route Origin "
                "Authorizations (ROAs). BGPsec (RFC 8205) provides full path validation but "
                "has limited deployment. Best practices: implement maximum-prefix limits, use "
                "RPKI ROV, filter bogon prefixes, and apply strict customer/peer/transit policies."
            ),
            tags=("bgp", "security", "rpki", "filtering", "rfc6480"),
        ),
        Document(
            doc_id="bgp-evpn-008",
            title="BGP EVPN for Data Center Fabrics",
            category="design_guide",
            content=(
                "Ethernet VPN (EVPN) uses BGP as its control plane for distributing MAC and IP "
                "reachability across VXLAN fabrics. EVPN defines five route types: Type-2 "
                "(MAC/IP advertisement), Type-3 (inclusive multicast), Type-5 (IP prefix), "
                "Type-1 (Ethernet auto-discovery), and Type-4 (Ethernet segment). In a spine-leaf "
                "VXLAN fabric, leaf switches are VXLAN Tunnel Endpoints (VTEPs) that originate "
                "EVPN routes. BGP carries these routes between VTEPs, typically using iBGP with "
                "route reflectors on spine switches. Route targets (RT) and route distinguishers "
                "(RD) isolate tenant traffic. EVPN provides host mobility via MAC move detection, "
                "ARP suppression for flood reduction, and distributed anycast gateway for "
                "optimal east-west traffic."
            ),
            tags=("bgp", "evpn", "vxlan", "datacenter", "fabric"),
        ),
        Document(
            doc_id="bgp-multihoming-009",
            title="BGP Multihoming Design Patterns",
            category="design_guide",
            content=(
                "BGP multihoming connects an autonomous system to multiple upstream providers "
                "for redundancy and traffic engineering. Common patterns: dual-homed single "
                "provider (two links, one AS), dual-homed dual provider (two links, two ASes), "
                "and multi-homed with full/partial/default routes. With full tables (~950K IPv4 "
                "prefixes as of 2025), memory requirements are significant. Partial routing "
                "tables plus default routes balance path selection granularity with resource "
                "usage. Inbound traffic engineering uses AS_PATH prepending, MED, and community "
                "signaling. Outbound engineering uses LOCAL_PREF and weight. Provider Independent "
                "(PI) address space from a Regional Internet Registry enables true multihoming "
                "with portable prefixes."
            ),
            tags=("bgp", "multihoming", "design", "traffic-engineering"),
        ),
        Document(
            doc_id="bgp-troubleshoot-010",
            title="BGP Troubleshooting Methodology",
            category="troubleshooting",
            content=(
                "BGP troubleshooting follows a systematic approach. Step 1: Verify peer state "
                "with 'show bgp summary'. If stuck in Active, check TCP connectivity (telnet "
                "to port 179), ACLs, and MD5 authentication mismatch. Step 2: Verify route "
                "advertisement with 'show bgp neighbors <IP> advertised-routes' and "
                "'received-routes'. Missing routes may indicate filtering, missing network "
                "statement, or redistribution issues. Step 3: Check the BGP decision process. "
                "If a route is in the table but not selected as best, examine path attributes "
                "(LOCAL_PREF, AS_PATH length, MED, origin). Step 4: Verify next-hop "
                "reachability. iBGP learned routes require a valid IGP path to the next-hop. "
                "Use 'next-hop-self' or redistribute connected routes as needed. Step 5: Check "
                "for route dampening, maximum-prefix thresholds, and aggregate-address "
                "configurations that may suppress specific prefixes."
            ),
            tags=("bgp", "troubleshooting", "methodology"),
        ),
    ]


def _ospf_documents() -> list[Document]:
    return [
        Document(
            doc_id="ospf-overview-011",
            title="OSPF Protocol Overview",
            category="rfc_summary",
            content=(
                "Open Shortest Path First version 2 (OSPFv2, RFC 2328) is a link-state "
                "interior gateway protocol that uses Dijkstra's SPF algorithm to compute "
                "shortest paths. OSPF uses IP protocol 89 and operates directly over IP. "
                "Routers exchange Link State Advertisements (LSAs) to build a synchronized "
                "Link State Database (LSDB) within an area. OSPF supports hierarchical design "
                "with Area 0 (backbone) and non-backbone areas. Router types include internal "
                "routers, ABRs (Area Border Routers), ASBRs (Autonomous System Boundary "
                "Routers), and backbone routers. OSPF supports equal-cost multipath (ECMP), "
                "stub areas, totally stubby areas, and NSSAs. Authentication options include "
                "null, simple password, and MD5 cryptographic. OSPFv3 (RFC 5340) extends "
                "support to IPv6 with link-local addressing and per-link flooding scope."
            ),
            tags=("ospf", "routing", "protocol", "link-state", "rfc2328"),
        ),
        Document(
            doc_id="ospf-lsa-types-012",
            title="OSPF LSA Types Reference",
            category="concept_overview",
            content=(
                "OSPF uses different LSA types for different topology elements. Type 1 (Router "
                "LSA): generated by every router, describes connected links within an area. "
                "Type 2 (Network LSA): generated by the DR on broadcast/NBMA segments. Type 3 "
                "(Summary LSA): generated by ABRs, advertises inter-area routes. Type 4 "
                "(ASBR Summary LSA): generated by ABRs, describes path to ASBRs. Type 5 "
                "(External LSA): generated by ASBRs, describes redistributed external routes. "
                "Type 7 (NSSA External LSA): generated in Not-So-Stubby Areas, converted to "
                "Type 5 at the ABR. Opaque LSAs (Types 9, 10, 11) carry extended information "
                "like MPLS TE parameters and segment routing SIDs. Understanding LSA types is "
                "essential for troubleshooting OSPF route propagation between areas."
            ),
            tags=("ospf", "lsa", "routing", "areas"),
        ),
        Document(
            doc_id="ospf-areas-013",
            title="OSPF Area Types and Stub Configuration",
            category="concept_overview",
            content=(
                "OSPF areas reduce LSA flooding and SPF computation scope. Area 0 is the "
                "backbone; all other areas must connect to it (or use virtual links). Stub "
                "areas block Type 5 external LSAs, replacing them with a default route from "
                "the ABR. Totally stubby areas block both Type 3 and Type 5 LSAs, admitting "
                "only a single default route. Not-So-Stubby Areas (NSSA) allow redistribution "
                "within the area using Type 7 LSAs while blocking Type 5 from outside. Totally "
                "NSSA combines NSSA with totally stubby behavior. Configuration on Cisco: "
                "'area <id> stub', 'area <id> stub no-summary' (totally stubby), 'area <id> "
                "nssa', 'area <id> nssa no-summary' (totally NSSA). Virtual links: 'area <id> "
                "virtual-link <router-id>' to transit through a non-backbone area to reach "
                "Area 0."
            ),
            tags=("ospf", "areas", "stub", "nssa", "design"),
        ),
        Document(
            doc_id="ospf-dr-bdr-014",
            title="OSPF DR/BDR Election on Broadcast Segments",
            category="concept_overview",
            content=(
                "On broadcast and NBMA segments, OSPF elects a Designated Router (DR) and "
                "Backup Designated Router (BDR) to reduce adjacency count from n*(n-1)/2 to "
                "2*(n-1). Election criteria: highest OSPF priority (default 1, range 0-255; "
                "priority 0 means ineligible), then highest router ID as tiebreaker. The DR "
                "generates Type 2 Network LSAs. All routers form adjacencies with DR and BDR "
                "only; other routers remain in 2-WAY state with each other. DR/BDR election is "
                "non-preemptive: a higher-priority router joining later does not trigger "
                "re-election. To force a specific router as DR, set 'ip ospf priority 255' and "
                "clear OSPF process. On point-to-point links, no DR/BDR election occurs."
            ),
            tags=("ospf", "dr", "bdr", "election", "broadcast"),
        ),
        Document(
            doc_id="ospf-config-cisco-015",
            title="Cisco OSPF Configuration Best Practices",
            category="vendor_guide",
            content=(
                "Enable OSPF with 'router ospf <process-id>'. Define networks: 'network "
                "<address> <wildcard> area <id>'. Set router ID explicitly: 'router-id "
                "<A.B.C.D>'. For point-to-point links: 'ip ospf network point-to-point' on the "
                "interface to skip DR election. Summarize inter-area routes at ABRs: 'area <id> "
                "range <prefix> <mask>'. Summarize external routes at ASBRs: 'summary-address "
                "<prefix> <mask>'. Reference bandwidth: 'auto-cost reference-bandwidth 100000' "
                "for 100 Gbps links. Authentication: 'ip ospf authentication message-digest' "
                "and 'ip ospf message-digest-key <id> md5 <key>'. Passive interfaces: "
                "'passive-interface default' then 'no passive-interface <intf>' for OSPF-facing "
                "links. Verify: 'show ip ospf neighbor', 'show ip ospf database', 'show ip "
                "route ospf'."
            ),
            tags=("ospf", "cisco", "configuration", "best-practices"),
        ),
        Document(
            doc_id="ospf-troubleshoot-016",
            title="OSPF Troubleshooting Guide",
            category="troubleshooting",
            content=(
                "OSPF neighbor stuck in INIT: receiving hellos but other side not listing your "
                "router ID. Check MTU mismatch ('ip ospf mtu-ignore' as workaround), area ID "
                "mismatch, authentication type mismatch, hello/dead timer mismatch (must match "
                "exactly), and network type mismatch. Neighbor stuck in EXSTART/EXCHANGE: MTU "
                "mismatch is the most common cause. Verify with 'show ip ospf interface' and "
                "check for 'Mismatch' in debug output. Routes missing from routing table: "
                "check LSA types (stub area filtering), verify ABR/ASBR status, check for "
                "duplicate router IDs (causes LSDB corruption). SPF thrashing: frequent "
                "topology changes trigger SPF recalculation. Use 'timers throttle spf' to "
                "dampen. OSPF over GRE tunnels: set 'ip ospf network point-to-point' and "
                "adjust MTU for encapsulation overhead."
            ),
            tags=("ospf", "troubleshooting", "adjacency", "mtu"),
        ),
    ]


def _mpls_documents() -> list[Document]:
    return [
        Document(
            doc_id="mpls-overview-017",
            title="MPLS Architecture Overview",
            category="rfc_summary",
            content=(
                "Multiprotocol Label Switching (MPLS, RFC 3031) operates between Layer 2 and "
                "Layer 3, using 20-bit labels to forward packets along Label Switched Paths "
                "(LSPs). An MPLS header (shim header) contains: label (20 bits), TC/EXP (3 bits "
                "for QoS), S bit (bottom of stack), and TTL (8 bits). Ingress Label Edge Routers "
                "(LERs) push labels; transit Label Switch Routers (LSRs) swap labels; egress "
                "LERs pop labels. Labels are distributed via Label Distribution Protocol (LDP, "
                "RFC 5036) or RSVP-TE (RFC 3209) for traffic-engineered paths. MPLS enables "
                "services including L3VPN (RFC 4364), L2VPN/VPLS (RFC 4761/4762), and traffic "
                "engineering. Penultimate Hop Popping (PHP) allows the second-to-last router "
                "to pop the label, reducing lookup overhead at the egress."
            ),
            tags=("mpls", "label-switching", "lsp", "rfc3031"),
        ),
        Document(
            doc_id="mpls-ldp-018",
            title="LDP Operation and Configuration",
            category="concept_overview",
            content=(
                "Label Distribution Protocol (LDP, RFC 5036) distributes labels for IGP-learned "
                "prefixes. LDP uses UDP port 646 for discovery (hello messages) and TCP port 646 "
                "for sessions. Downstream Unsolicited mode: LSRs advertise labels for all known "
                "FECs without waiting for requests. Liberal Label Retention: LSRs keep labels "
                "from all peers, not just the best next-hop. LDP-IGP synchronization ensures "
                "traffic is not blackholed during convergence by holding down IGP metric until "
                "LDP session is established. Targeted LDP extends sessions to non-adjacent "
                "peers for MPLS TE and L2VPN. Cisco config: 'mpls ldp router-id Loopback0 "
                "force', 'mpls ip' on interfaces. Verify: 'show mpls ldp neighbor', 'show "
                "mpls forwarding-table'."
            ),
            tags=("mpls", "ldp", "label-distribution", "rfc5036"),
        ),
        Document(
            doc_id="mpls-l3vpn-019",
            title="MPLS L3VPN (RFC 4364) Architecture",
            category="rfc_summary",
            content=(
                "MPLS Layer 3 VPN uses BGP to distribute VPN routes between Provider Edge (PE) "
                "routers. Each VPN is associated with one or more VPN Routing and Forwarding "
                "instances (VRFs) on PE routers. Route Distinguishers (RDs) make VPN-IPv4 "
                "routes globally unique. Route Targets (RTs) control route import/export between "
                "VRFs, enabling hub-and-spoke, full-mesh, and extranet topologies. The data "
                "plane uses a two-label stack: the outer label (transport) reaches the egress "
                "PE via LDP/RSVP-TE LSP, and the inner label (VPN) identifies the VRF. "
                "Customer Edge (CE) routers peer with PE routers using eBGP, OSPF, EIGRP, "
                "or static routes. MP-BGP (address-family VPNv4) carries VPN routes between "
                "PEs, typically via route reflectors."
            ),
            tags=("mpls", "l3vpn", "vrf", "bgp", "rfc4364"),
        ),
        Document(
            doc_id="mpls-te-020",
            title="MPLS Traffic Engineering",
            category="concept_overview",
            content=(
                "MPLS Traffic Engineering (MPLS-TE) enables explicit path control beyond "
                "shortest-path IGP routing. RSVP-TE (RFC 3209) establishes constraint-based "
                "LSPs with bandwidth reservations. The Constrained SPF (CSPF) algorithm "
                "computes paths considering bandwidth, administrative groups (affinities), and "
                "explicit hops. IGP extensions (OSPF-TE, IS-IS-TE) flood link attributes "
                "including available bandwidth, TE metric, and admin groups. Fast Reroute (FRR) "
                "provides sub-50ms protection: facility backup creates a bypass tunnel around "
                "a protected link or node; one-to-one backup creates detour LSPs per protected "
                "LSP. Auto-bandwidth adjusts tunnel bandwidth based on measured traffic. "
                "Segment Routing TE (SR-TE) achieves similar goals without per-hop state, using "
                "source-routed segment lists."
            ),
            tags=("mpls", "traffic-engineering", "rsvp-te", "cspf", "frr"),
        ),
        Document(
            doc_id="mpls-sr-021",
            title="Segment Routing with MPLS Data Plane",
            category="concept_overview",
            content=(
                "Segment Routing (SR) encodes forwarding instructions as an ordered list of "
                "segments in the packet header. With the MPLS data plane (SR-MPLS), segments "
                "are represented as MPLS labels. Node segments (prefix SIDs) identify routers "
                "globally within the SR domain. Adjacency segments (adj-SIDs) identify specific "
                "links. SR eliminates LDP and RSVP-TE signaling, relying only on IGP extensions "
                "(IS-IS or OSPF) to distribute SIDs. The Segment Routing Global Block (SRGB) "
                "defines the label range for node SIDs (default 16000-23999). TI-LFA "
                "(Topology-Independent Loop-Free Alternate) provides sub-50ms protection "
                "without pre-computed backup tunnels. SR Policy (SR-TE) defines explicit "
                "segment lists for traffic engineering with on-demand nexthop (ODN) for dynamic "
                "path computation."
            ),
            tags=("mpls", "segment-routing", "sr-mpls", "ti-lfa", "sid"),
        ),
        Document(
            doc_id="mpls-troubleshoot-022",
            title="MPLS Troubleshooting Procedures",
            category="troubleshooting",
            content=(
                "MPLS traceroute uses MPLS echo request/reply (RFC 8029) to validate LSPs "
                "hop-by-hop: 'traceroute mpls ipv4 <prefix/len>'. Verify label bindings: "
                "'show mpls forwarding-table' displays incoming/outgoing labels per prefix. "
                "LDP session down: check TCP connectivity between router IDs, verify 'mpls ldp "
                "router-id' is reachable, check ACLs blocking TCP 646. Label mismatch (wrong "
                "label at egress): verify LDP-IGP sync, check for router-id duplicates. VPN "
                "route not appearing: verify RT import policy matches RT export on remote PE, "
                "check 'show bgp vpnv4 unicast all' for the route. Traffic blackholed: verify "
                "penultimate hop popping behavior, check for MTU issues with label stack "
                "(each label adds 4 bytes), ensure 'mpls ip' is enabled on all transit "
                "interfaces."
            ),
            tags=("mpls", "troubleshooting", "ldp", "vpn", "traceroute"),
        ),
    ]


def _vxlan_documents() -> list[Document]:
    return [
        Document(
            doc_id="vxlan-overview-023",
            title="VXLAN Protocol Overview",
            category="rfc_summary",
            content=(
                "Virtual Extensible LAN (VXLAN, RFC 7348) encapsulates Layer 2 Ethernet frames "
                "in UDP packets for overlay networking. A VXLAN header contains a 24-bit VXLAN "
                "Network Identifier (VNI), supporting up to 16 million logical networks versus "
                "VLAN's 4094 limit. VXLAN uses UDP destination port 4789. VXLAN Tunnel Endpoints "
                "(VTEPs) perform encapsulation and decapsulation. In flood-and-learn mode, "
                "broadcast/unknown unicast/multicast (BUM) traffic is flooded via IP multicast "
                "groups mapped to VNIs. Modern deployments prefer EVPN control plane to eliminate "
                "flooding. VXLAN operates at the access/network edge, typically on leaf switches "
                "in spine-leaf architectures. The underlay provides IP reachability between "
                "VTEPs using OSPF, IS-IS, or eBGP."
            ),
            tags=("vxlan", "overlay", "datacenter", "rfc7348"),
        ),
        Document(
            doc_id="vxlan-evpn-fabric-024",
            title="VXLAN EVPN Fabric Architecture",
            category="design_guide",
            content=(
                "A VXLAN EVPN fabric combines VXLAN data plane with BGP EVPN control plane in "
                "a spine-leaf topology. Leaf switches act as VTEPs and originate EVPN routes. "
                "Spine switches serve as BGP route reflectors. The underlay uses eBGP (one AS "
                "per leaf, one per spine) or OSPF for IP reachability between loopbacks. The "
                "overlay uses iBGP EVPN with route reflectors on spines. Each tenant maps to "
                "a L3VNI (VRF) containing multiple L2VNIs (VLANs/bridge domains). Distributed "
                "anycast gateway uses a shared virtual MAC (e.g., 0000.DEAD.BEEF) and IP across "
                "all leaf switches, enabling seamless host mobility and optimal routing. ARP "
                "suppression at VTEPs reduces BUM flooding. Multi-site EVPN (RFC 9014) extends "
                "the fabric across data centers using border gateway VTEPs."
            ),
            tags=("vxlan", "evpn", "spine-leaf", "fabric", "datacenter"),
        ),
        Document(
            doc_id="vxlan-config-nxos-025",
            title="Cisco NX-OS VXLAN EVPN Configuration",
            category="vendor_guide",
            content=(
                "On Cisco Nexus, enable features: 'feature nv overlay', 'feature bgp', "
                "'feature interface-vlan', 'feature vn-segment-vlan-based'. Create VLAN and "
                "map to VNI: 'vlan 100' then 'vn-segment 10100'. Create NVE interface: "
                "'interface nve1', 'source-interface loopback0', 'host-reachability protocol "
                "bgp'. Add VNI to NVE: 'member vni 10100' with 'ingress-replication protocol "
                "bgp'. Configure BGP EVPN: 'router bgp 65001', 'address-family l2vpn evpn'. "
                "Set RD and RT on VNI: 'evpn', 'vni 10100 l2', 'rd auto', 'route-target "
                "import auto', 'route-target export auto'. For L3VNI: create VRF, associate "
                "VLAN+VNI as L3VNI, configure 'interface Vlan100' in the VRF with 'fabric "
                "forwarding mode anycast-gateway'. Verify: 'show nve peers', 'show bgp l2vpn "
                "evpn', 'show l2route evpn mac all'."
            ),
            tags=("vxlan", "evpn", "cisco", "nxos", "configuration"),
        ),
        Document(
            doc_id="vxlan-troubleshoot-026",
            title="VXLAN EVPN Troubleshooting",
            category="troubleshooting",
            content=(
                "VXLAN tunnel down: verify underlay reachability between VTEP loopbacks (ping "
                "source loopback). Check NVE interface status: 'show nve interface nve1'. Verify "
                "VNI is associated and peers discovered: 'show nve peers'. EVPN routes missing: "
                "check BGP EVPN session is established with route reflectors, verify RD/RT "
                "configuration, check 'show bgp l2vpn evpn' for expected routes. MAC not "
                "learned: verify VLAN-to-VNI mapping, check that host ARP is reaching the VTEP, "
                "examine 'show l2route evpn mac all'. Asymmetric routing issues: ensure "
                "distributed anycast gateway is configured identically on all leaves (same "
                "virtual MAC, same IP). MTU: VXLAN adds 50 bytes overhead (14 outer Ethernet + "
                "20 IP + 8 UDP + 8 VXLAN). Underlay MTU must accommodate: set 9216 on fabric "
                "interfaces."
            ),
            tags=("vxlan", "evpn", "troubleshooting", "mtu", "vtep"),
        ),
    ]


def _general_documents() -> list[Document]:
    return [
        Document(
            doc_id="qos-overview-027",
            title="Quality of Service Fundamentals",
            category="concept_overview",
            content=(
                "Quality of Service (QoS) manages network resources to provide differentiated "
                "treatment for traffic classes. The three QoS models: Best Effort (no QoS), "
                "Integrated Services (IntServ, per-flow RSVP reservation), and Differentiated "
                "Services (DiffServ, per-hop behavior using DSCP). DiffServ markings use the "
                "6-bit DSCP field in the IP header. Common PHBs: EF (Expedited Forwarding, "
                "DSCP 46) for low-latency voice, AF (Assured Forwarding) classes AF1x-AF4x "
                "with drop precedence, and CS (Class Selector) for backward compatibility. "
                "QoS mechanisms: classification (ACL, NBAR), marking (DSCP, CoS), policing "
                "(rate limiting), shaping (buffering to smooth traffic), queuing (WFQ, CBWFQ, "
                "LLQ), and congestion avoidance (WRED). Trust boundaries should be set at "
                "access layer switches."
            ),
            tags=("qos", "diffserv", "dscp", "traffic-management"),
        ),
        Document(
            doc_id="stp-overview-028",
            title="Spanning Tree Protocol Family",
            category="concept_overview",
            content=(
                "Spanning Tree Protocol (STP, IEEE 802.1D) prevents Layer 2 loops by blocking "
                "redundant paths. The root bridge is elected based on lowest bridge ID "
                "(priority + MAC). STP port states: Blocking, Listening, Learning, Forwarding, "
                "Disabled. Convergence time: 30-50 seconds. Rapid STP (RSTP, 802.1w) reduces "
                "convergence to sub-second with proposal/agreement mechanism. Multiple STP "
                "(MSTP, 802.1s) maps VLANs to instances, reducing STP overhead. Per-VLAN STP "
                "(PVST+) is Cisco proprietary, running one STP instance per VLAN. Best "
                "practices: set root bridge explicitly ('spanning-tree vlan <id> root primary'), "
                "enable BPDU Guard on access ports, enable Root Guard on ports facing non-root "
                "switches, use portfast on host-facing ports."
            ),
            tags=("stp", "rstp", "layer2", "switching", "loop-prevention"),
        ),
        Document(
            doc_id="acl-overview-029",
            title="Access Control Lists in Network Security",
            category="concept_overview",
            content=(
                "Access Control Lists (ACLs) filter traffic based on header fields. Standard "
                "ACLs (1-99, 1300-1999) match source IP only. Extended ACLs (100-199, "
                "2000-2699) match source/destination IP, protocol, and ports. Named ACLs use "
                "descriptive names instead of numbers. ACLs are processed top-down; first match "
                "wins. An implicit deny-all exists at the end. Apply ACLs with 'ip access-group "
                "<name> in|out' on interfaces. Best practices: place extended ACLs close to the "
                "source, standard ACLs close to the destination. Use remarks for documentation. "
                "Reflexive ACLs track session state for return traffic. Time-based ACLs use "
                "time ranges. IPv6 ACLs use 'ipv6 access-list'. On Junos, firewall filters "
                "provide equivalent functionality with terms containing match conditions and "
                "actions."
            ),
            tags=("acl", "security", "filtering", "cisco", "firewall"),
        ),
        Document(
            doc_id="dns-networking-030",
            title="DNS in Network Infrastructure",
            category="concept_overview",
            content=(
                "Domain Name System (DNS) resolves hostnames to IP addresses using a "
                "hierarchical distributed database. DNS uses UDP port 53 for queries (TCP for "
                "zone transfers and large responses). Record types: A (IPv4), AAAA (IPv6), "
                "CNAME (alias), MX (mail), NS (nameserver), PTR (reverse), SOA (authority), "
                "SRV (service), TXT (text). Resolution process: client queries recursive "
                "resolver, which queries root, TLD, and authoritative servers iteratively. "
                "DNS security: DNSSEC (RFC 4033) adds cryptographic signatures to DNS records "
                "using RRSIG, DNSKEY, DS, and NSEC records. DNS over HTTPS (DoH, RFC 8484) "
                "and DNS over TLS (DoT, RFC 7858) encrypt DNS traffic. Network infrastructure "
                "relies on DNS for management access, certificate validation, NTP server "
                "resolution, and RADIUS/TACACS+ server lookup."
            ),
            tags=("dns", "infrastructure", "security", "dnssec"),
        ),
        Document(
            doc_id="ipam-031",
            title="IP Address Management and Subnetting",
            category="concept_overview",
            content=(
                "IP Address Management (IPAM) encompasses planning, tracking, and managing IP "
                "address spaces. IPv4 uses 32-bit addresses with CIDR notation (e.g., "
                "10.0.0.0/8). Private ranges: 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16 "
                "(RFC 1918). Subnetting divides networks: a /24 has 254 usable hosts, /25 has "
                "126, /30 has 2 (point-to-point links), /31 (RFC 3021) has 2 without broadcast "
                "(for point-to-point), /32 is a host route (loopbacks). VLSM (Variable Length "
                "Subnet Mask) enables efficient allocation. IPv6 uses 128-bit addresses, with "
                "/48 for sites, /64 for subnets (required for SLAAC). Summarization reduces "
                "routing table size: aggregate contiguous subnets into a single supernet at "
                "area or AS boundaries."
            ),
            tags=("ipam", "subnetting", "ipv4", "ipv6", "addressing"),
        ),
        Document(
            doc_id="netflow-032",
            title="NetFlow and Network Telemetry",
            category="concept_overview",
            content=(
                "NetFlow (Cisco), sFlow, and IPFIX (RFC 7011) provide network traffic "
                "visibility. NetFlow v5 exports fixed 5-tuple flow records (src/dst IP, "
                "src/dst port, protocol). NetFlow v9 and IPFIX use templates for flexible "
                "field definitions. A flow record typically includes: addresses, ports, "
                "protocol, byte/packet counts, timestamps, ToS/DSCP, interfaces, and AS "
                "numbers. Streaming telemetry (gNMI/gRPC) provides model-driven, push-based "
                "monitoring using YANG data models, replacing SNMP polling for modern networks. "
                "sFlow uses statistical sampling (1-in-N packets) for scalability on high-speed "
                "interfaces. Flow data enables capacity planning, security analysis (DDoS "
                "detection), billing, and traffic engineering. Export to collectors like "
                "ntopng, Elastiflow, or cloud-based analytics platforms."
            ),
            tags=("netflow", "telemetry", "monitoring", "ipfix", "sflow"),
        ),
        Document(
            doc_id="nat-overview-033",
            title="Network Address Translation",
            category="concept_overview",
            content=(
                "Network Address Translation (NAT, RFC 3022) modifies IP addresses in packet "
                "headers as they traverse a router. Static NAT: one-to-one mapping between "
                "inside local and inside global addresses. Dynamic NAT: maps from a pool of "
                "global addresses. PAT (Port Address Translation/NAT overload): multiple inside "
                "hosts share one global IP using unique source ports. NAT types from RFC 4787: "
                "Full Cone (any external host can send), Restricted Cone (only hosts the "
                "internal host has contacted), Port Restricted Cone (host+port match), and "
                "Symmetric (unique mapping per destination). NAT traversal for IPsec: NAT-T "
                "(RFC 3947) encapsulates ESP in UDP port 4500. Carrier-Grade NAT (CGN/LSN) "
                "uses shared address space 100.64.0.0/10 (RFC 6598) between provider and "
                "subscriber NAT."
            ),
            tags=("nat", "pat", "addressing", "rfc3022"),
        ),
        Document(
            doc_id="isis-overview-034",
            title="IS-IS Protocol for Service Provider Networks",
            category="rfc_summary",
            content=(
                "Intermediate System to Intermediate System (IS-IS, ISO 10589) is a link-state "
                "routing protocol widely used in service provider networks. Unlike OSPF, IS-IS "
                "runs directly over Layer 2 (not IP), making it protocol-independent. IS-IS "
                "uses a two-level hierarchy: Level 1 (intra-area) and Level 2 (inter-area). "
                "L1/L2 routers connect areas (similar to OSPF ABRs). IS-IS uses TLVs "
                "(Type-Length-Value) for extensibility, enabling easy addition of new features "
                "like IPv6 support (RFC 5308) and segment routing. NET (Network Entity Title) "
                "addresses identify IS-IS routers. SPF computation is similar to OSPF. IS-IS "
                "advantages: simpler area design (no Area 0 requirement), faster convergence "
                "with fewer LSP floods, and native multi-topology support for IPv4/IPv6."
            ),
            tags=("isis", "routing", "service-provider", "link-state"),
        ),
    ]


def _troubleshooting_documents() -> list[Document]:
    return [
        Document(
            doc_id="ts-methodology-035",
            title="Network Troubleshooting Methodology",
            category="troubleshooting",
            content=(
                "Structured troubleshooting follows the OSI model bottom-up or a systematic "
                "process: 1) Define the problem (symptoms, scope, timeline). 2) Gather "
                "information (show commands, logs, SNMP traps, user reports). 3) Analyze "
                "(compare to known-good baseline, isolate variables). 4) Propose hypothesis "
                "and test. 5) Implement solution. 6) Verify and document. Common Layer 1 "
                "issues: cable faults, SFP failures, interface errors (CRC, runts, giants). "
                "Layer 2: STP loops, VLAN mismatch, duplex mismatch, MAC flapping. Layer 3: "
                "routing issues, ACL blocking, MTU problems, ARP failures. Layer 4+: firewall "
                "rules, NAT translation, application-specific issues. Always check recent "
                "changes first -- configuration changes are the number one cause of outages."
            ),
            tags=("troubleshooting", "methodology", "osi-model"),
        ),
        Document(
            doc_id="ts-convergence-036",
            title="Troubleshooting Routing Convergence",
            category="troubleshooting",
            content=(
                "Slow convergence causes traffic loss during topology changes. For OSPF: "
                "tune SPF timers ('timers throttle spf <initial> <hold> <max>'), reduce hello/"
                "dead intervals on point-to-point links (1s/4s with BFD). For BGP: enable "
                "BFD ('neighbor <IP> fall-over bfd'), reduce keepalive/holdtime, use "
                "advertisement-interval 0 for iBGP. Bidirectional Forwarding Detection (BFD) "
                "provides sub-second failure detection independent of routing protocol timers. "
                "BFD operates at ~50ms detection (3x 50ms intervals). For MPLS FRR: "
                "pre-compute backup paths, verify bypass tunnels with 'show mpls traffic-eng "
                "fast-reroute database'. Prefix-independent convergence (PIC) with BGP uses "
                "backup paths to achieve sub-second failover for BGP prefixes."
            ),
            tags=("troubleshooting", "convergence", "bfd", "timers"),
        ),
        Document(
            doc_id="ts-mtu-037",
            title="MTU Troubleshooting Across Network Layers",
            category="troubleshooting",
            content=(
                "MTU mismatches cause silent packet drops, TCP performance degradation, and "
                "PMTUD failures. Standard Ethernet MTU: 1500 bytes. Jumbo frames: 9000-9216 "
                "bytes (common in data centers). MPLS label stack adds 4 bytes per label. "
                "VXLAN encapsulation adds 50 bytes (14+20+8+8). GRE adds 24+ bytes. IPsec "
                "ESP adds 37-73 bytes depending on algorithm. Path MTU Discovery (PMTUD) "
                "relies on ICMP Unreachable (type 3, code 4) with 'Don't Fragment' set. If "
                "firewalls block ICMP, PMTUD fails -- this is a common cause of 'some sites "
                "work, some don't'. TCP MSS clamping: 'ip tcp adjust-mss <value>' forces TCP "
                "SYN MSS to fit the path MTU. Diagnostic: 'ping <dest> size <bytes> df-bit' "
                "with increasing sizes to find the MTU breakpoint."
            ),
            tags=("troubleshooting", "mtu", "pmtud", "tcp-mss"),
        ),
        Document(
            doc_id="ts-packet-capture-038",
            title="Packet Capture and Analysis for Network Engineers",
            category="troubleshooting",
            content=(
                "Packet capture is the definitive diagnostic when logs and show commands are "
                "insufficient. Tools: tcpdump (CLI), Wireshark (GUI), Embedded Packet Capture "
                "(EPC on Cisco IOS-XE). tcpdump filters: 'tcpdump -i eth0 host 10.1.1.1 and "
                "port 179' captures BGP traffic. Cisco EPC: 'monitor capture CAP interface "
                "GigabitEthernet0/0 both' then 'monitor capture CAP match ipv4 any any'. "
                "SPAN/ERSPAN mirrors traffic to analysis ports: 'monitor session 1 source "
                "interface Gi0/1' and 'monitor session 1 destination interface Gi0/2'. Key "
                "Wireshark filters: 'bgp', 'ospf', 'tcp.analysis.retransmission', "
                "'icmp.type==3'. For encrypted traffic, capture at the decryption point. "
                "Capture file rotation: 'tcpdump -C 100 -W 5' creates 5 files of 100MB each."
            ),
            tags=("troubleshooting", "packet-capture", "tcpdump", "wireshark"),
        ),
    ]


def _design_documents() -> list[Document]:
    return [
        Document(
            doc_id="dc-spine-leaf-039",
            title="Data Center Spine-Leaf Architecture",
            category="design_guide",
            content=(
                "Spine-leaf (Clos) topology is the standard data center fabric design. Every "
                "leaf switch connects to every spine switch, providing consistent latency (max "
                "2 hops between any two servers) and predictable bandwidth scaling. Leaf "
                "switches connect to servers (Top-of-Rack/TOR). Spine switches provide "
                "interconnection. Scale-out by adding spines (more bandwidth) or leaves (more "
                "ports). Typical: 4 spines, 20-48 leaves, 25/100GbE server links, 100/400GbE "
                "uplinks. Layer 3 to the leaf with eBGP or OSPF underlay. VXLAN/EVPN overlay "
                "for tenant isolation. Benefits over traditional 3-tier: eliminated STP, "
                "consistent ECMP, non-blocking fabric, horizontal scaling. Super-spine adds a "
                "third tier for multi-pod deployments exceeding single spine radix."
            ),
            tags=("datacenter", "spine-leaf", "clos", "fabric", "design"),
        ),
        Document(
            doc_id="wan-design-040",
            title="Enterprise WAN Design Patterns",
            category="design_guide",
            content=(
                "Enterprise WAN connects branch offices to headquarters and data centers. "
                "Traditional WAN uses MPLS VPN service from providers with dedicated PE-CE "
                "links. SD-WAN overlays application-aware routing on commodity Internet links, "
                "using IPsec tunnels with centralized orchestration. Hybrid WAN combines MPLS "
                "(for latency-sensitive traffic) and Internet/SD-WAN (for bulk traffic). "
                "Key design decisions: single vs dual provider, active/standby vs active/active, "
                "hub-and-spoke vs partial/full mesh, Internet breakout at branch (DIA) vs "
                "centralized. Bandwidth planning: 80th percentile utilization, QoS for voice "
                "(150kbps per call, <150ms one-way delay), video (2-10 Mbps per stream). "
                "DMVPN (Dynamic Multipoint VPN) provides scalable IPsec mesh using multipoint "
                "GRE and NHRP for spoke-to-spoke tunnels."
            ),
            tags=("wan", "sd-wan", "mpls", "design", "enterprise"),
        ),
        Document(
            doc_id="campus-design-041",
            title="Campus Network Design",
            category="design_guide",
            content=(
                "Campus networks use a three-tier model: access, distribution, and core. Access "
                "layer connects endpoints (802.1X authentication, PoE, voice VLAN). Distribution "
                "aggregates access switches (inter-VLAN routing, policy enforcement, ACLs). Core "
                "provides high-speed backbone (minimal policy, maximum throughput). Collapsed "
                "core merges distribution and core for smaller campuses. Modern campus: Wi-Fi 6E "
                "for wireless, 2.5/5GbE access ports for APs, 25GbE uplinks, EVPN-VXLAN "
                "overlay replacing traditional STP domains. Network segmentation: macro-"
                "segmentation with VRFs (IoT, corporate, guest), micro-segmentation with SGTs "
                "(Cisco TrustSec) or group-based policy. Network Access Control: ISE/ClearPass "
                "for 802.1X, MAB fallback, guest portal. DNA Center / campus fabric for "
                "automation and assurance."
            ),
            tags=("campus", "design", "access", "distribution", "core"),
        ),
        Document(
            doc_id="ha-design-042",
            title="High Availability Network Design",
            category="design_guide",
            content=(
                "High availability (HA) design targets five nines (99.999%) uptime -- 5.26 "
                "minutes downtime per year. Redundancy patterns: device redundancy (dual "
                "supervisors, VSS/StackWise, MLAG), link redundancy (LAG/port-channel, dual-"
                "homed), path redundancy (ECMP, FRR/LFA), and geographic redundancy (dual "
                "data centers). First-Hop Redundancy Protocols: HSRP (Cisco), VRRP (RFC 5798), "
                "GLBP (Cisco, load balancing). Graceful restart (GR) and Non-Stop Forwarding "
                "(NSF) maintain forwarding during control plane restarts. BFD provides sub-"
                "second failure detection. Stateful switchover (SSO) for chassis redundancy. "
                "Design principles: eliminate single points of failure, minimize blast radius "
                "(failure domains), automate failover, test failover regularly, monitor with "
                "both active and passive methods."
            ),
            tags=("high-availability", "redundancy", "design", "fhrp", "bfd"),
        ),
        Document(
            doc_id="automation-043",
            title="Network Automation Fundamentals",
            category="concept_overview",
            content=(
                "Network automation replaces manual CLI operations with programmatic workflows. "
                "Configuration management: Ansible (agentless, YAML playbooks), Nornir (Python "
                "framework), NAPALM (vendor-abstracted getters/setters). Data models: YANG "
                "(RFC 7950) defines network configuration and state schema. Protocols: NETCONF "
                "(RFC 6241, XML over SSH), RESTCONF (RFC 8040, JSON/XML over HTTPS), gNMI "
                "(gRPC Network Management Interface for streaming telemetry). Source of truth: "
                "NetBox for IPAM, DCIM, and inventory. CI/CD for network: Git-based config "
                "management, automated testing (Batfish for config analysis, pyATS for "
                "operational verification), staged rollouts with rollback. Infrastructure as "
                "Code: Terraform for cloud/SDN provisioning, Ansible for device configuration. "
                "Key principle: treat network configuration as software."
            ),
            tags=("automation", "ansible", "netconf", "yang", "devops"),
        ),
        Document(
            doc_id="ztn-044",
            title="Zero Trust Network Architecture",
            category="design_guide",
            content=(
                "Zero Trust Architecture (ZTA, NIST SP 800-207) assumes no implicit trust based "
                "on network location. Core principles: verify explicitly (authenticate and "
                "authorize every access request), use least-privilege access, assume breach. "
                "Components: Policy Decision Point (PDP) evaluates access requests against "
                "policy, Policy Enforcement Point (PEP) enforces decisions at the data plane. "
                "Implementation: micro-segmentation (east-west firewall rules per workload), "
                "identity-based access (user + device + context), encrypted communications "
                "(mutual TLS everywhere), continuous monitoring and analytics. Network "
                "segmentation evolves from VLAN-based to identity-based: Cisco TrustSec SGTs, "
                "VMware NSX distributed firewall, cloud security groups. SDP (Software Defined "
                "Perimeter) hides infrastructure from unauthorized users using single-packet "
                "authorization (SPA)."
            ),
            tags=("zero-trust", "security", "segmentation", "design"),
        ),
        Document(
            doc_id="cloud-networking-045",
            title="Cloud Networking Concepts",
            category="concept_overview",
            content=(
                "Cloud networking extends enterprise networks to IaaS/PaaS environments. VPC "
                "(Virtual Private Cloud) provides isolated network segments with subnets, route "
                "tables, and security groups. VPC peering enables inter-VPC communication "
                "without traversing the Internet. Transit Gateway (AWS) or Virtual WAN (Azure) "
                "centralize multi-VPC/VNet connectivity. Hybrid connectivity: AWS Direct "
                "Connect, Azure ExpressRoute, GCP Cloud Interconnect provide dedicated Layer 2 "
                "or Layer 3 links from on-premises. VPN backup over Internet using IPsec. "
                "Cloud load balancing: L4 (NLB/ALB) and L7 (Application Gateway) distribute "
                "traffic across instances. Cloud DNS provides managed authoritative and "
                "recursive resolution. Network security: security groups (stateful L4 ACLs), "
                "NACLs (stateless), WAF, DDoS protection (Shield/Armor)."
            ),
            tags=("cloud", "aws", "azure", "vpc", "hybrid"),
        ),
        Document(
            doc_id="ipv6-transition-046",
            title="IPv6 Transition Mechanisms",
            category="concept_overview",
            content=(
                "IPv6 transition enables gradual migration from IPv4. Dual-stack runs IPv4 and "
                "IPv6 simultaneously on all devices and interfaces -- the preferred approach. "
                "Tunneling encapsulates IPv6 in IPv4: 6to4 (deprecated), ISATAP (deprecated), "
                "6in4 (manual tunnels), 6rd (ISP rapid deployment). Translation: NAT64/DNS64 "
                "translates between IPv6-only clients and IPv4-only servers. XLAT464 combines "
                "CLAT (client-side 464XLAT) and PLAT (provider-side NAT64) for IPv4 application "
                "compatibility on IPv6-only networks. IPv6 addressing: link-local (FE80::/10) "
                "on every interface, GUA (Global Unicast 2000::/3), ULA (FC00::/7 for private). "
                "SLAAC (Stateless Address Autoconfiguration) or DHCPv6 for address assignment. "
                "NDP (Neighbor Discovery Protocol) replaces ARP."
            ),
            tags=("ipv6", "transition", "dual-stack", "nat64"),
        ),
        Document(
            doc_id="multicast-047",
            title="IP Multicast Overview",
            category="concept_overview",
            content=(
                "IP multicast delivers traffic from one source to many receivers efficiently. "
                "Multicast addresses: 224.0.0.0/4 (IPv4), FF00::/8 (IPv6). IGMP (Internet "
                "Group Management Protocol) manages group membership on LAN segments: IGMPv2 "
                "(join/leave), IGMPv3 (source-specific multicast). PIM (Protocol Independent "
                "Multicast) builds distribution trees. PIM-SM (Sparse Mode) uses a Rendezvous "
                "Point (RP) for initial tree building, then can shift to Shortest Path Tree "
                "(SPT) for high-bandwidth sources. PIM-DM (Dense Mode) floods then prunes. "
                "PIM-SSM (Source-Specific Multicast) uses (S,G) joins directly to known sources. "
                "MSDP (Multicast Source Discovery Protocol) shares source information between "
                "PIM domains. Use cases: IPTV, financial market data feeds, video conferencing, "
                "and VXLAN BUM flooding in multi-destination underlay."
            ),
            tags=("multicast", "pim", "igmp", "routing"),
        ),
        Document(
            doc_id="sdwan-architecture-048",
            title="SD-WAN Architecture and Components",
            category="design_guide",
            content=(
                "Software-Defined WAN separates the control plane (centralized controller) from "
                "the data plane (edge devices). Key components: Orchestrator (management plane, "
                "zero-touch provisioning, policy definition), Controller (control plane, route "
                "distribution, key exchange), and Edge (data plane, IPsec tunnels, application "
                "identification, path selection). SD-WAN edge devices build full-mesh or "
                "hub-spoke overlay tunnels across all available transports (MPLS, broadband, "
                "LTE/5G). Application-aware routing selects paths based on loss, latency, and "
                "jitter measurements per application. Forward Error Correction (FEC) and packet "
                "duplication improve application quality over lossy links. Centralized policy "
                "pushes traffic rules: 'voice traffic must use MPLS; web traffic prefers "
                "broadband; failover to LTE if both fail'. Integration with cloud security "
                "(SWG, CASB, ZTNA) forms SASE (Secure Access Service Edge)."
            ),
            tags=("sd-wan", "sase", "wan", "overlay", "design"),
        ),
        Document(
            doc_id="ipsec-vpn-049",
            title="IPsec VPN Architecture",
            category="concept_overview",
            content=(
                "IPsec provides confidentiality, integrity, and authentication for IP packets. "
                "Two modes: Transport (encrypts payload only, host-to-host) and Tunnel "
                "(encrypts entire packet, gateway-to-gateway). Two protocols: AH (Authentication "
                "Header, integrity only, protocol 51) and ESP (Encapsulating Security Payload, "
                "encryption + integrity, protocol 50). IKE (Internet Key Exchange) negotiates "
                "Security Associations (SAs). IKEv1 uses two phases: Phase 1 (ISAKMP SA, "
                "main/aggressive mode) and Phase 2 (IPsec SA, quick mode). IKEv2 (RFC 7296) "
                "simplifies to IKE_SA_INIT and IKE_AUTH exchanges. Common algorithms: "
                "AES-256-GCM (encryption), SHA-256/384 (integrity), DH Group 14/20 (key "
                "exchange). Dead Peer Detection (DPD) detects peer failures. VTI (Virtual "
                "Tunnel Interface) simplifies routing-based VPN configuration."
            ),
            tags=("ipsec", "vpn", "encryption", "security", "ike"),
        ),
        Document(
            doc_id="ntp-infra-050",
            title="NTP and Time Synchronization for Network Infrastructure",
            category="concept_overview",
            content=(
                "Network Time Protocol (NTP, RFC 5905) synchronizes clocks across network "
                "devices. Accurate time is critical for log correlation, certificate validation, "
                "and authentication protocols. NTP uses UDP port 123 with a hierarchical "
                "stratum model: Stratum 0 (atomic clocks, GPS), Stratum 1 (directly connected "
                "to Stratum 0), Stratum 2-15 (synchronized to higher stratum). Best practices: "
                "use at least 3-4 NTP sources for fault tolerance, prefer internal Stratum 1/2 "
                "servers, authenticate NTP with MD5 or SHA1 keys, restrict NTP access with ACLs. "
                "Cisco config: 'ntp server <IP> prefer', 'ntp authentication-key <id> md5 "
                "<key>', 'ntp trusted-key <id>'. PTP (Precision Time Protocol, IEEE 1588) "
                "provides sub-microsecond accuracy for financial trading and mobile backhaul. "
                "Chrony is the modern NTP implementation on Linux replacing ntpd."
            ),
            tags=("ntp", "time", "infrastructure", "synchronization"),
        ),
        Document(
            doc_id="radius-tacacs-051",
            title="RADIUS and TACACS+ for Network Authentication",
            category="concept_overview",
            content=(
                "RADIUS (RFC 2865) and TACACS+ provide AAA (Authentication, Authorization, "
                "Accounting) for network device access. RADIUS uses UDP ports 1812/1813, "
                "encrypts only the password field, and combines authentication and "
                "authorization. TACACS+ (Cisco proprietary) uses TCP port 49, encrypts the "
                "entire payload, and separates authentication, authorization, and accounting. "
                "For network device administration, TACACS+ is preferred because it supports "
                "per-command authorization and granular privilege levels. RADIUS is preferred "
                "for network access (802.1X, VPN) due to widespread vendor support and "
                "integration with EAP methods. Cisco ISE and Aruba ClearPass are common AAA "
                "servers. Configuration: 'aaa new-model', 'aaa authentication login default "
                "group tacacs+ local', 'aaa authorization exec default group tacacs+ local'."
            ),
            tags=("radius", "tacacs", "aaa", "authentication", "security"),
        ),
        Document(
            doc_id="snmp-monitoring-052",
            title="SNMP Network Monitoring",
            category="concept_overview",
            content=(
                "Simple Network Management Protocol (SNMP) is the traditional network monitoring "
                "protocol. SNMPv1/v2c use community strings (plaintext) for authentication. "
                "SNMPv3 (RFC 3414) adds authentication (MD5/SHA) and encryption (DES/AES). SNMP "
                "operations: GET (retrieve single OID), GETNEXT (walk MIB tree), GETBULK "
                "(efficient retrieval of tables), SET (modify values), TRAP (unsolicited event "
                "notification). MIBs (Management Information Bases) define the data hierarchy. "
                "Common OIDs: sysUpTime (.1.3.6.1.2.1.1.3), ifOperStatus (.1.3.6.1.2.1.2.2.1.8), "
                "ifInOctets/ifOutOctets (.1.3.6.1.2.1.2.2.1.10/16). SNMP polling intervals: "
                "typically 5 minutes for capacity metrics, 1 minute for critical interfaces. "
                "Trap destinations: configure 'snmp-server host <IP> version 3 priv <user>' "
                "for secure trap delivery. Modern alternative: streaming telemetry via gNMI."
            ),
            tags=("snmp", "monitoring", "mib", "infrastructure"),
        ),
    ]
