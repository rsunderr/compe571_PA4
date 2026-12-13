import argparse

# ryry branch
DEBUG = True

def parse_cli() -> argparse.Namespace:
    """
    Parses command line arguments using argparse library
    """

    parser = argparse.ArgumentParser()

    parser.add_argument("infile")
    parser.add_argument("algorithm", choices=["RAND", "FIFO", "LRU", "PER"])

    return parser.parse_args()

def print_table(virt_pg_table: dict) -> None:
    print("\nVirtual Page Table:")

    for process_number, page_table in virt_pg_table.items():
        print(f"\nProcess {process_number}:")

        for vpn, page_entry in page_table.items():
            physical_page = page_entry[0]
            dirty_bit = page_entry[1]
            reference_bit = page_entry[2]

            print(f"  VPN {vpn}: Physical Page = {physical_page}, Dirty = {dirty_bit}, Referenced = {reference_bit}")

def rand():
    pass

def fifo():
    pass

def lru():
    pass

def per():
    pass

def main():
    pg_faults: int = 0
    disk_refs: int = 0
    dirty_writes: int = 0
    
    """
    Format:
    virt_pg_table = {
        process_number: {
            vpn: [phys_pg_number, dirty_bit, ref_bit]
        }
    }
    
    how to reference entry: virt_pg_table[pid][vpn] -> [phys_pg_number, dirty_bit, ref_bit]
    """
    args = parse_cli()    
    virt_pg_table: dict[int, dict[int, list[int | bool | None]]] = {}
    references: list[tuple[int, int, str, int, int]] = []

    with open(args.infile, "r") as file:
        for line in file:
            values = line.split()

            if not values:
                continue

            process_number = int(values[0])
            address = int(values[1])
            operation = values[2]

            # Each page is 512 bytes
            vpn = address // 512
            offset = address % 512

            references.append((process_number, vpn, offset, operation))

            # Create the process entry if necessary
            if process_number not in virt_pg_table:
                virt_pg_table[process_number] = {}

            # Create the vpn entry if necessary
            if vpn not in virt_pg_table[process_number]:
                virt_pg_table[process_number][vpn] = [None, False, False]

            # Get the page entry
            page_entry = virt_pg_table[process_number][vpn]

            # Set the reference bit
            page_entry[2] = True

            # Set the dirty bit for writes
            if operation == "W":
                page_entry[1] = True

    if DEBUG:
        print("Input file:", args.infile)
        print("Algorithm:", args.algorithm)
        print_table(virt_pg_table)
    
    # Select algo based on args
    match(args.algorithm):
        case "RAND":
            rand()
        case "FIFO":
            fifo()
        case "LRU":
            lru()
        case "PER":
            per()

if __name__ == "__main__":
    main()