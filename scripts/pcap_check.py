#!/usr/bin/env python3
"""Offline check from packet captures (eval-protocol section 3.9). Standard library only.

Reads classic pcap files (Ethernet, Linux cooked v1/v2, raw IP; not pcapng) and reports, for each file:
  - packets whose destination is not local: not loopback, not the internal network's subnet,
    not link-local, not multicast or broadcast;
  - every DNS query, over UDP or TCP: any packet with port 53, or to/from Docker's embedded resolver
    127.0.0.11 on any port (Docker redirects that port), with the names asked for; DNS packets whose
    question cannot be decoded are counted as unparsed;
  - an "error" when the file cannot be trusted: a link type it cannot decode, or no IP packet at all.
The report names each file by its base name only. Exit status 1 if any file has an error.
Usage: pcap_check.py SUBNET FILE.pcap [FILE.pcap ...]   -> JSON on stdout
"""
import ipaddress
import json
import os
import struct
import sys
from collections import Counter

EMBEDDED_DNS = ipaddress.ip_address("127.0.0.11")
PCAP_MAGICS = {0xA1B2C3D4: "<", 0xA1B23C4D: "<", 0xD4C3B2A1: ">", 0x4D3CB2A1: ">"}   # read as little-endian
PCAPNG = 0x0A0D0D0A


def records(path):
    with open(path, "rb") as f:
        gh = f.read(24)
        if len(gh) < 24:
            return
        magic = struct.unpack("<I", gh[:4])[0]
        if magic == PCAPNG:
            raise ValueError(f"{os.path.basename(path)} is pcapng, not pcap; convert it with editcap -F pcap")
        if magic not in PCAP_MAGICS:
            raise ValueError(f"{os.path.basename(path)} is not a pcap file (magic {magic:#010x})")
        e = PCAP_MAGICS[magic]
        linktype = struct.unpack(e + "I", gh[20:24])[0]
        while True:
            rh = f.read(16)
            if len(rh) < 16:
                return
            _, _, incl, _ = struct.unpack(e + "IIII", rh)
            yield linktype, f.read(incl)


def network_layer(linktype, data):
    if linktype == 1:                       # Ethernet
        et, off = struct.unpack(">H", data[12:14])[0], 14
        while et in (0x8100, 0x88A8):
            et, off = struct.unpack(">H", data[off + 2:off + 4])[0], off + 4
        return et, data[off:]
    if linktype == 113:                     # Linux cooked v1
        return struct.unpack(">H", data[14:16])[0], data[16:]
    if linktype == 276:                     # Linux cooked v2
        return struct.unpack(">H", data[0:2])[0], data[20:]
    if linktype in (12, 101):               # raw IP
        v = data[0] >> 4
        return (0x0800 if v == 4 else 0x86DD), data
    return None, b""


def parse_dns(dns):
    """('query', name, qtype), ('response',) or ('unparsed',)."""
    try:
        if len(dns) < 12:
            return ("unparsed",)
        if dns[2] & 0x80:
            return ("response",)
        i, labels = 12, []
        while dns[i]:
            n = dns[i]
            if n & 0xC0:                    # a compression pointer cannot start a question
                return ("unparsed",)
            labels.append(dns[i + 1:i + 1 + n].decode("ascii", "replace"))
            i += 1 + n
        qtype = struct.unpack(">H", dns[i + 1:i + 3])[0]
        return ("query", ".".join(labels), qtype)
    except (IndexError, struct.error):
        return ("unparsed",)


def local(addr, subnet):
    return (addr.is_loopback or addr.is_link_local or addr.is_multicast or addr in subnet
            or str(addr) in ("255.255.255.255", "0.0.0.0", "::"))


def check(path, subnet):
    n, n_ip, unparsed = 0, 0, 0
    nonlocal_, kinds, queries = Counter(), Counter(), Counter()
    for lt, data in records(path):
        n += 1
        et, p = network_layer(lt, data)
        if et == 0x0800 and len(p) >= 20:
            ihl, proto = (p[0] & 15) * 4, p[9]
            src, dst = ipaddress.ip_address(p[12:16]), ipaddress.ip_address(p[16:20])
            l4 = p[ihl:]
        elif et == 0x86DD and len(p) >= 40:
            proto, src, dst, l4 = p[6], ipaddress.ip_address(p[8:24]), ipaddress.ip_address(p[24:40]), p[40:]
        else:
            kinds["non-IP (ARP etc.)" if et else "unknown link"] += 1
            continue
        n_ip += 1
        kinds[f"IPv{dst.version} proto {proto}"] += 1
        if not local(dst, subnet):
            nonlocal_[f"{src} -> {dst} proto {proto}"] += 1
        dns = None
        if proto == 17 and len(l4) >= 8:
            sport, dport = struct.unpack(">HH", l4[:4])
            payload = l4[8:]
        elif proto == 6 and len(l4) >= 20:
            sport, dport = struct.unpack(">HH", l4[:4])
            payload = l4[(l4[12] >> 4) * 4:]
            payload = payload[2:] if len(payload) >= 2 else b""     # DNS over TCP has a 2-byte length prefix
        else:
            continue
        if (53 in (sport, dport) or EMBEDDED_DNS in (src, dst)) and payload:
            dns = parse_dns(payload)
            if dns[0] == "query":
                queries[f"{dns[1]} (type {dns[2]})"] += 1
            elif dns[0] == "unparsed":
                unparsed += 1
    error = None
    if kinds.get("unknown link"):
        error = f"{kinds['unknown link']} packets of a link type this script cannot decode"
    elif n_ip == 0:
        error = "no IP packet in the capture"
    out = {"file": os.path.basename(path), "packets": n, "ip_packets": n_ip,
           "packets_to_non_local_destinations": sum(nonlocal_.values()),
           "non_local_examples": dict(nonlocal_.most_common(20)), "dns_queries": dict(queries),
           "dns_packets_unparsed": unparsed, "by_kind": dict(kinds)}
    if error:
        out["error"] = error
    return out


def main(argv):
    net = ipaddress.ip_network(argv[0], strict=False)
    res = []
    for p in argv[1:]:
        try:
            res.append(check(p, net))
        except (OSError, ValueError) as e:
            res.append({"file": os.path.basename(p), "error": str(e)})
    print(json.dumps(res, indent=1))
    return 1 if any("error" in r for r in res) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
