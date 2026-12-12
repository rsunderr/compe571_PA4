import argparse
from copy import copy
from math import ceil
from copy import deepcopy

def parse_cli() -> argparse.Namespace:
    """
    Parses command line arguments using argparse library
    """
    
    parser = argparse.ArgumentParser()
    
    parser.add_argument("infile")
    parser.add_argument("schedule", choices=["EDF", "RM"])
    parser.add_argument("ee", nargs="?", choices=["EE"], default=None) # EE is optional

    return parser.parse_args()

def main():
    pg_faults: int = 0
    args = parse_cli()

    print("Input file:", args.infile)
    print("Scheduling algorithm:", args.schedule)

    if args.ee == "EE":
        print("EE option enabled")

    try:
        with open(args.infile, "r") as file:
            for line_number, line in enumerate(file, start=1):
                values = line.split()

                # Skip blank lines
                if not values:
                    continue

                # Each line contains: process number, memory address, operation
                if len(values) != 3:
                    print(f"Skipping invalid line {line_number}: {line.strip()}")
                    continue

                process_number = int(values[0])
                address = int(values[1])
                operation = values[2]

                print(f"Process: {process_number}, Address: {address}, Operation: {operation}")

                if operation == "W":
                    print("  Address was written to")
                elif operation == "R":
                    print("  Address was read from")

    except FileNotFoundError:
        print(f"Error: Could not open {args.infile}")

if __name__ == "__main__":
    main()