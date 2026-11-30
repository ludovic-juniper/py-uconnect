#!/usr/bin/env python3

from py_uconnect import Client
from py_uconnect.brands import BRANDS
from py_uconnect.command import COMMANDS_BY_NAME
from sys import argv, exit


if len(argv) < 4:
    print(
        "Incorrect arguments. Pass brand, login, password and optionally pin as arguments."
    )
    print("Usage: cli.py BRAND LOGIN PASSWORD [PIN] [--dev] [--vf]")
    print("--vf refreshes via the PIN-authenticated VF (location) command instead of")
    print("DEEPREFRESH, so it also works when the vehicle is not plugged in")
    exit(1)

brand, login, password = argv[1], argv[2], argv[3]
args = argv[4:]
pin = args[0] if args and not args[0].startswith("--") else ""
dev_mode = "--dev" in args
vf_refresh = "--vf" in args

brand = BRANDS.get(brand, None)
if brand is None:
    print(
        f"Incorrect brand. Possible values are: {', '.join([x for x in BRANDS.keys()])}"
    )
    exit(1)

c = Client(login, password, pin, brand=brand, dev_mode=dev_mode)
c.refresh()

if pin:
    vehicles = c.get_vehicles()
    for veh_vin in vehicles:
        if vf_refresh:
            try:
                c.command_verify(veh_vin, COMMANDS_BY_NAME["VF"])
            except Exception as err:
                print(f"VF refresh failed for {veh_vin}: {err}")
            continue
        if vehicles[veh_vin].plugged_in is False:
            print(f"Deep refresh skipped for {veh_vin}: vehicle is not plugged in")
            continue
        try:
            c.force_refresh(veh_vin)
        except Exception as err:
            print(f"Deep refresh failed for {veh_vin}: {err}")
    c.refresh()
elif vf_refresh:
    print("--vf requires a PIN: the VF command is PIN-authenticated")

v = c.get_vehicles()

for veh in v.values():
    print(veh.to_json(indent=2))
