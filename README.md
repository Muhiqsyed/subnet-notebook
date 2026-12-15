# Subnet Notebook

An offline IPv4 study workbook for computer networking. It shows the binary AND calculation, explains usable address counts, and compares child subnet blocks. This AI-generated portfolio demo does subnet arithmetic only: no traffic, DNS, or scanning.

## Run in Windows PowerShell

Requires Python 3.10 or later. No third-party packages.

```powershell
py notebook.py 192.0.2.130/26
py notebook.py 192.0.2.130/26 --split 28 --json
py notebook.py 192.0.2.4/31
py -m unittest -v
```

Use `python` if the `py` launcher is unavailable. In the first example, the input belongs to `192.0.2.128/26`, with 64 addresses (62 usable), a usable range of `192.0.2.129–190`, and broadcast address `192.0.2.191`.

## Explain the result

A /26 leaves six host bits, so the block has 2^6 addresses. The worksheet shows how AND-ing the address with the subnet mask clears those six bits. The /31 example instead shows the two endpoints of a point-to-point link; /32 represents one host. Try explaining why splitting the /26 into /28s produces four blocks. IPv6 and VLSM allocation are out of scope.
