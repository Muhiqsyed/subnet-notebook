"""Offline IPv4 subnet study tool. No network operations."""
import argparse
import ipaddress
import json


def calculate(cidr: str, split: int | None = None) -> dict:
    if "/" not in cidr or not cidr.rsplit("/", 1)[1].isdigit():
        raise ValueError("Enter an IPv4 address with a CIDR prefix, such as 192.0.2.130/26.")
    interface = ipaddress.IPv4Interface(cidr)
    network = interface.network
    prefix = network.prefixlen
    low, high = int(network.network_address), int(network.broadcast_address)
    count = network.num_addresses
    def bits(number):
        raw = f"{number:032b}"
        return ".".join(raw[i:i + 8] for i in range(0, 32, 8))
    def ipv4(number):
        return str(ipaddress.IPv4Address(number))
    if split is not None and (not prefix <= split <= 32 or split - prefix > 5):
        raise ValueError("Split prefix must be within this network and produce at most 32 child blocks.")
    return {
        "input": str(interface), "network": str(network),
        "address_bits": bits(int(interface.ip)), "mask_bits": bits(int(network.netmask)),
        "network_bits": bits(low),
        "mask": str(network.netmask),
        "last_address": ipv4(high), "broadcast": ipv4(high) if prefix < 31 else None,
        "host_bits": 32 - prefix, "addresses": count,
        "usable": count - 2 if prefix < 31 else count,
        "first_usable": ipv4(low + (prefix < 31)),
        "last_usable": ipv4(high - (prefix < 31)),
        "note": {31: "A /31 has two endpoints on a point-to-point link.",
                 32: "A /32 represents a single host address."}.get(
                     prefix, "Network and broadcast are reserved in a conventional IPv4 subnet."),
        "children": [] if split is None else [
            str(child) for child in network.subnets(new_prefix=split)
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cidr")
    parser.add_argument("--split", type=int, metavar="PREFIX")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        data = calculate(args.cidr, args.split)
    except ValueError as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(data, indent=2))
        return
    print(f"Subnet Notebook: {data['input']} belongs to {data['network']}")
    print(f"   IP  {data['address_bits']}\n  AND  {data['mask_bits']}\n    =  {data['network_bits']}")
    print(f"Mask: {data['mask']} | Host bits: {data['host_bits']} | Addresses: {data['addresses']}")
    print(f"Usable: {data['first_usable']} to {data['last_usable']} ({data['usable']})")
    print(f"Broadcast: {data['broadcast'] or 'not applicable'}")
    print(data["note"])
    if data["children"]:
        print("Child subnets: " + ", ".join(data["children"]))


if __name__ == "__main__":
    main()
