import argparse

# ryry branch
DEBUG = False

def parse_cli() -> argparse.Namespace:
    """
    Parses command line arguments using argparse library
    """

    parser = argparse.ArgumentParser()

    parser.add_argument("infile")
    parser.add_argument("algorithm", choices=["RAND", "FIFO", "LRU", "PER"])

    return parser.parse_args()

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
    
    args = parse_cli()

    references: list[tuple[int, int, str, int, int]] = []

    with open(args.infile, "r") as file:
        for line in file:
            values = line.split()

            # Ignore blank lines
            if not values:
                continue

            process_number = int(values[0])
            address = int(values[1])
            operation = values[2]

            # Each page is 512 bytes
            page_number = address // 512
            offset = address % 512

            references.append((process_number, address, operation, page_number, offset))

    print("Input file:", args.infile)
    print("Algorithm:", args.algorithm)

    print("Number of references:", len(references))
    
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

    # Display the parsed data
    if DEBUG:
        for reference in references:
            process, address, operation, page, offset = reference

            print(f"Process: {process}, Address: {address}, Operation: {operation}, Page: {page}, Offset: {offset}")

if __name__ == "__main__":
    main()