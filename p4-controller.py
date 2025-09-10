

import argparse
import os
from time import sleep

import grpc

import p4runtime_lib.bmv2
import p4runtime_lib.helper
from p4runtime_lib.error_utils import printGrpcError
from p4runtime_lib.switch import ShutdownAllSwitchConnections


def readTableRules(p4info_helper, sw):
    """
    Reads the table entries from all tables on the switch.

    :param p4info_helper: the P4Info helper
    :param sw: the switch connection
    """
    print('\n----- Reading tables rules for %s -----' % sw.name)
    for response in sw.ReadTableEntries():
        for entity in response.entities:
            entry = entity.table_entry
            # TODO For extra credit, you can use the p4info_helper to translate
            #      the IDs in the entry to names
            print(entry)
            print('-----')


def writeTableEntries(p4info_helper, sw, dst_ip_addr, dst_eth_addr, dst_port):
    """
    :param p4info_helper: the P4Info helper
    :param sw: the switch connection
    :param dst_ip_addr: the destination IP to match in the ingress rule
    :param dst_eth_addr: the destination Ethernet address to write in the rule
    :param dst_port: the destination port to write in the rule
    """
    table_entry = p4info_helper.buildTableEntry(
        table_name="MyIngress.ipv4_lpm",
        match_fields={
            "hdr.ipv4.dstAddr": (dst_ip_addr, 32)
        },
        action_name="MyIngress.ipv4_forward",
        action_params={
            "dstAddr": dst_eth_addr,
            "port": dst_port,
        })
    sw.WriteTableEntry(table_entry)


def main(p4info_file_path: str, bmv2_file_path: str, ip_address: str):
    # Instantiate a P4Runtime helper from the p4info file
    p4info_helper = p4runtime_lib.helper.P4InfoHelper(p4info_file_path)

    try:
        # Create a switch connection object for sw;
        # this is backed by a P4Runtime gRPC connection.
        # Also, dump all P4Runtime messages sent to switch to given txt files.
        sw = p4runtime_lib.bmv2.Bmv2SwitchConnection(
            name='sw',
            address=f"{ip_address}:9559",
            device_id=0,
            proto_dump_file='logs/sw-p4runtime-requests.txt')
        
        # Send master arbitration update message to establish this controller as
        # master (required by P4Runtime before performing any other write operation)
        sw.MasterArbitrationUpdate()

        # Install the P4 program on the switches
        sw.SetForwardingPipelineConfig(p4info=p4info_helper.p4info,
                                       bmv2_json_file_path=bmv2_file_path)
        print("Installed P4 Program using SetForwardingPipelineConfig on sw")

        print("Write table entries")
        writeTableEntries(p4info_helper, sw, "192.168.1.1", "08:00:00:11:22:33", 2)
        
        # Print the tunnel counters every 2 seconds
        while True:
            sleep(2)
            print('\n----- Reading table entries -----')
            readTableRules(p4info_helper, sw)


    except KeyboardInterrupt:
        print(" Shutting down.")
    except grpc.RpcError as e:
        printGrpcError(e)
    
    ShutdownAllSwitchConnections()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='P4Runtime Controller')
    parser.add_argument('--p4info', help='p4info proto in text format from p4c',
                        type=str, action="store", required=False,
                        default='./data/basic.p4info.txtpb')
    parser.add_argument('--bmv2-json', help='BMv2 JSON file from p4c',
                        type=str, action="store", required=False,
                        default='./data/basic.json')
    parser.add_argument('--ip', help='IP address ', dest="ip_address",
                        type=str, action="store", required=False,
                        default='100.0.0.1')
    args = parser.parse_args()

    if not os.path.exists(args.p4info):
        parser.print_help()
        print("\np4info file not found: %s\nHave you run 'make'?" % args.p4info)
        parser.exit(1)
    if not os.path.exists(args.bmv2_json):
        parser.print_help()
        print("\nBMv2 JSON file not found: %s\nHave you run 'make'?" % args.bmv2_json)
        parser.exit(1)
    
    main(args.p4info, args.bmv2_json, args.ip_address)
