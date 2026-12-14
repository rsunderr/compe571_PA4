import argparse
import math
import random

DEBUG = False

PAGE_FAULTS = 0
MEMORY_REFERENCES = 0
DIRTY_PAGE_WRITES = 0

def parse_cli() -> argparse.Namespace:
    """
    Parses command line arguments using argparse library
    """

    parser = argparse.ArgumentParser()

    parser.add_argument("infile")
    parser.add_argument("algorithm", choices=["RAND", "FIFO", "LRU", "PER", "MOD"])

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

def rand(references, virt_pg_table, physical_pg_table):
    global PAGE_FAULTS, MEMORY_REFERENCES, DIRTY_PAGE_WRITES
    page_queue = []

    for reference in references:
        process_number, vpn, offset, operation = reference

        # Check if the page is already in the physical page table
        if virt_pg_table[process_number][vpn][0] is not None:

            # Set the reference bit to 1 since the page is being accessed
            virt_pg_table[process_number][vpn][2] = 1

            # check if the operation is a write operation
            if operation == 'W':
                virt_pg_table[process_number][vpn][1] = 1  # Set dirty bit to 1
            continue  # Page is already in memory
    
        # Page fault occurs
        PAGE_FAULTS += 1
        MEMORY_REFERENCES += 1

        
        if physical_pg_table.count(0) > 0:
            # There is space in physical memory
            physical_page_number = physical_pg_table.index(0)  # Assign the next available physical page number
            page_queue.append(physical_page_number)  # Add the physical page number to the queue
            virt_pg_table[process_number][vpn][0] = physical_page_number
            physical_pg_table[physical_page_number] = (process_number, vpn)  # Store the process number and VPN in the physical page table
            virt_pg_table[process_number][vpn][2] = 1  # Set reference bit to 1 for the new page

            if operation == 'W':
                virt_pg_table[process_number][vpn][1] = 1  # Set dirty bit to 1 for the new page

        else:
            # Physical memory is full
            random_index = random.randint(0, 31) # Generate a random number between 0 and 31
            evicted_physical_page = page_queue.pop(random_index) # Evict a random page from the queue

            evicted_process, evicted_vpn = physical_pg_table[evicted_physical_page]

            if virt_pg_table[evicted_process][evicted_vpn][1]:  # Check if the evicted page is dirty
                DIRTY_PAGE_WRITES += 1  # Increment dirty page writes counter
                MEMORY_REFERENCES += 1  # Increment memory references counter for writing back to disk

            # Update the virtual page table for the evicted page
            virt_pg_table[evicted_process][evicted_vpn][0] = None
            virt_pg_table[evicted_process][evicted_vpn][1] = 0  # Reset dirty bit
            virt_pg_table[evicted_process][evicted_vpn][2] = 0  # Reset reference bit

            # Load the new page into the freed physical page
            virt_pg_table[process_number][vpn][0] = evicted_physical_page
            virt_pg_table[process_number][vpn][2] = 1  # Set reference bit to 1 for the new page

            if operation == 'W':
                virt_pg_table[process_number][vpn][1] = 1  # Set dirty bit to 1 for the new page

            page_queue.append(evicted_physical_page)
            physical_pg_table[evicted_physical_page] = (process_number, vpn)

def fifo(references, virt_pg_table, physical_pg_table):
    global PAGE_FAULTS, MEMORY_REFERENCES, DIRTY_PAGE_WRITES
    page_queue = []

    for reference in references:
        process_number, vpn, offset, operation = reference

        # Check if the page is already in the physical page table
        if virt_pg_table[process_number][vpn][0] is not None:

            # Set the reference bit to 1 since the page is being accessed
            virt_pg_table[process_number][vpn][2] = 1

            # check if the operation is a write operation
            if operation == 'W':
                virt_pg_table[process_number][vpn][1] = 1  # Set dirty bit to 1
            continue  # Page is already in memory

        # Page fault occurs
        PAGE_FAULTS += 1
        MEMORY_REFERENCES += 1
        if physical_pg_table.count(0) > 0:
            # There is space in physical memory
            physical_page_number = physical_pg_table.index(0)  # Assign the next available physical page number
            page_queue.append(physical_page_number)  # Add the physical page number to the queue
            virt_pg_table[process_number][vpn][0] = physical_page_number
            physical_pg_table[physical_page_number] = (process_number, vpn)  # Store the process number and VPN in the physical page table
            virt_pg_table[process_number][vpn][2] = 1  # Set reference bit to 1 for the new page

            if operation == 'W':
                virt_pg_table[process_number][vpn][1] = 1  # Set dirty bit to 1 for the new page

        else:
            # Physical memory is full, evict the oldest page (FIFO)
            evicted_physical_page = page_queue.pop(0)

            evicted_process, evicted_vpn = physical_pg_table[evicted_physical_page]

            if virt_pg_table[evicted_process][evicted_vpn][1]:  # Check if the evicted page is dirty
                DIRTY_PAGE_WRITES += 1  # Increment dirty page writes counter
                MEMORY_REFERENCES += 1  # Increment memory references counter for writing back to disk

            # Update the virtual page table for the evicted page
            virt_pg_table[evicted_process][evicted_vpn][0] = None
            virt_pg_table[evicted_process][evicted_vpn][1] = 0  # Reset dirty bit
            virt_pg_table[evicted_process][evicted_vpn][2] = 0  # Reset reference bit

            # Load the new page into the freed physical page
            virt_pg_table[process_number][vpn][0] = evicted_physical_page
            virt_pg_table[process_number][vpn][2] = 1  # Set reference bit to 1 for the new page

            if operation == 'W':
                virt_pg_table[process_number][vpn][1] = 1  # Set dirty bit to 1 for the new page

            page_queue.append(evicted_physical_page)
            physical_pg_table[evicted_physical_page] = (process_number, vpn)

def lru(references, virt_pg_table, physical_pg_table):
    global PAGE_FAULTS, MEMORY_REFERENCES, DIRTY_PAGE_WRITES
    page_queue = []

    for reference in references:
        process_number, vpn, offset, operation = reference

        # Check if the page is already in the physical page table
        if virt_pg_table[process_number][vpn][0] is not None:

            page_queue.remove(virt_pg_table[process_number][vpn][0])  # Remove the page from its current position in the queue
            page_queue.append(virt_pg_table[process_number][vpn][0])  # Add the page to the end of the queue to mark it as most recently used

            # Set the reference bit to 1 since the page is being accessed
            virt_pg_table[process_number][vpn][2] = 1

            # check if the operation is a write operation
            if operation == 'W':
                virt_pg_table[process_number][vpn][1] = 1  # Set dirty bit to 1
            continue  # Page is already in memory

        # Page fault occurs
        PAGE_FAULTS += 1
        MEMORY_REFERENCES += 1
        if physical_pg_table.count(0) > 0:
            # There is space in physical memory
            physical_page_number = physical_pg_table.index(0)  # Assign the next available physical page number
            page_queue.append(physical_page_number)  # Add the physical page number to the queue
            virt_pg_table[process_number][vpn][0] = physical_page_number
            physical_pg_table[physical_page_number] = (process_number, vpn)  # Store the process number and VPN in the physical page table
            virt_pg_table[process_number][vpn][2] = 1  # Set reference bit to 1 for the new page

            if operation == 'W':
                virt_pg_table[process_number][vpn][1] = 1  # Set dirty bit to 1 for the new page

        else:
            # Physical memory is full: evict the least recently used page.
            evicted_physical_page = page_queue.pop(0)

            evicted_process, evicted_vpn = physical_pg_table[evicted_physical_page]

            if virt_pg_table[evicted_process][evicted_vpn][1]:  # Check if the evicted page is dirty
                DIRTY_PAGE_WRITES += 1  # Increment dirty page writes counter
                MEMORY_REFERENCES += 1  # Increment memory references counter for writing back to disk

            # Update the virtual page table for the evicted page
            virt_pg_table[evicted_process][evicted_vpn][0] = None
            virt_pg_table[evicted_process][evicted_vpn][1] = 0  # Reset dirty bit
            virt_pg_table[evicted_process][evicted_vpn][2] = 0  # Reset reference bit

            # Load the new page into the freed physical page
            virt_pg_table[process_number][vpn][0] = evicted_physical_page
            virt_pg_table[process_number][vpn][2] = 1  # Set reference bit to 1 for the new page

            if operation == 'W':
                virt_pg_table[process_number][vpn][1] = 1  # Set dirty bit to 1 for the new page

            page_queue.append(evicted_physical_page)
            physical_pg_table[evicted_physical_page] = (process_number, vpn)

def per(references, virt_pg_table, physical_pg_table): #ryan
    global PAGE_FAULTS, MEMORY_REFERENCES, DIRTY_PAGE_WRITES
    page_queue = []

    for reference_number, reference in enumerate(references, start=1):
        process_number, vpn, offset, operation = reference

        # Check if the page is already in the physical page table
        if virt_pg_table[process_number][vpn][0] is not None:

            # Set the reference bit to 1 since the page is being accessed
            virt_pg_table[process_number][vpn][2] = 1

            # check if the operation is a write operation
            if operation == 'W':
                virt_pg_table[process_number][vpn][1] = 1  # Set dirty bit to 1

        elif len(page_queue) < len(physical_pg_table):
            PAGE_FAULTS += 1
            MEMORY_REFERENCES += 1
            
            # There is space in physical memory
            physical_page_number = physical_pg_table.index(0)  # Assign the next available physical page number
            page_queue.append(physical_page_number)  # Add the physical page number to the queue
            virt_pg_table[process_number][vpn][0] = physical_page_number
            physical_pg_table[physical_page_number] = (process_number, vpn)  # Store the process number and VPN in the physical page table
            virt_pg_table[process_number][vpn][2] = 1  # Set reference bit to 1 for the new page

            if operation == 'W':
                virt_pg_table[process_number][vpn][1] = 1  # Set dirty bit to 1 for the new page

        else:
            PAGE_FAULTS += 1
            MEMORY_REFERENCES += 1
            
            # Physical memory is full
            
            # Choose by reference bit, then dirty bit, then lowest frame number
            best_priority = None
            evicted_physical_page = None
            
            for frame in page_queue:
                pid, resident_vpn = physical_pg_table[frame]
                _, dirty_bit, ref_bit = virt_pg_table[pid][resident_vpn]
                priority = (ref_bit, dirty_bit, frame)

                if best_priority is None or priority < best_priority:
                    best_priority = priority
                    evicted_physical_page = frame

            page_queue.remove(evicted_physical_page)

            evicted_process, evicted_vpn = physical_pg_table[evicted_physical_page]

            if virt_pg_table[evicted_process][evicted_vpn][1]:  # Check if the evicted page is dirty
                DIRTY_PAGE_WRITES += 1  # Increment dirty page writes counter
                MEMORY_REFERENCES += 1  # Increment memory references counter for writing back to disk

            # Update the virtual page table for the evicted page
            virt_pg_table[evicted_process][evicted_vpn][0] = None
            virt_pg_table[evicted_process][evicted_vpn][1] = 0  # Reset dirty bit
            virt_pg_table[evicted_process][evicted_vpn][2] = 0  # Reset reference bit

            # Load the new page into the freed physical page
            virt_pg_table[process_number][vpn][0] = evicted_physical_page
            virt_pg_table[process_number][vpn][2] = 1  # Set reference bit to 1 for the new page

            if operation == 'W':
                virt_pg_table[process_number][vpn][1] = 1  # Set dirty bit to 1 for the new page

            page_queue.append(evicted_physical_page)
            physical_pg_table[evicted_physical_page] = (process_number, vpn)
        
        if reference_number % 200 == 0:
            for page_table in virt_pg_table.values():
                for entry in page_table.values():
                    entry[2] = 0

def modified_lru(references, virt_pg_table, physical_pg_table):
    global PAGE_FAULTS, MEMORY_REFERENCES, DIRTY_PAGE_WRITES
    page_queue = []

    for reference in references:
        process_number, vpn, offset, operation = reference

        # Check if the page is already in the physical page table
        if virt_pg_table[process_number][vpn][0] is not None:

            page_queue.remove(virt_pg_table[process_number][vpn][0])  # Remove the page from its current position in the queue
            page_queue.append(virt_pg_table[process_number][vpn][0])  # Add the page to the end of the queue to mark it as most recently used

            # Set the reference bit to 1 since the page is being accessed
            virt_pg_table[process_number][vpn][2] = 1

            # check if the operation is a write operation
            if operation == 'W':
                virt_pg_table[process_number][vpn][1] = 1  # Set dirty bit to 1
            continue  # Page is already in memory

        # Page fault occurs
        PAGE_FAULTS += 1
        MEMORY_REFERENCES += 1
        if physical_pg_table.count(0) > 0:
            # There is space in physical memory
            physical_page_number = physical_pg_table.index(0)  # Assign the next available physical page number
            page_queue.append(physical_page_number)  # Add the physical page number to the queue
            virt_pg_table[process_number][vpn][0] = physical_page_number
            physical_pg_table[physical_page_number] = (process_number, vpn)  # Store the process number and VPN in the physical page table
            virt_pg_table[process_number][vpn][2] = 1  # Set reference bit to 1 for the new page

            if operation == 'W':
                virt_pg_table[process_number][vpn][1] = 1  # Set dirty bit to 1 for the new page

        else:
            # Physical memory is full: evict the least recently used page.
            evicted_physical_page = None

            for i in range(4):
                page = page_queue[i]
                pid, resident_vpn = physical_pg_table[page]

                if virt_pg_table[pid][resident_vpn][1] == 0:
                    evicted_physical_page = page_queue.pop(i)
                    break

            # All pages are dirty: evict the least recently used page.
            if evicted_physical_page is None:
                evicted_physical_page = page_queue.pop(0)

            evicted_process, evicted_vpn = physical_pg_table[evicted_physical_page]

            if virt_pg_table[evicted_process][evicted_vpn][1]:  # Check if the evicted page is dirty
                DIRTY_PAGE_WRITES += 1  # Increment dirty page writes counter
                MEMORY_REFERENCES += 1  # Increment memory references counter for writing back to disk

            # Update the virtual page table for the evicted page
            virt_pg_table[evicted_process][evicted_vpn][0] = None
            virt_pg_table[evicted_process][evicted_vpn][1] = 0  # Reset dirty bit
            virt_pg_table[evicted_process][evicted_vpn][2] = 0  # Reset reference bit

            # Load the new page into the freed physical page
            virt_pg_table[process_number][vpn][0] = evicted_physical_page
            virt_pg_table[process_number][vpn][2] = 1  # Set reference bit to 1 for the new page

            if operation == 'W':
                virt_pg_table[process_number][vpn][1] = 1  # Set dirty bit to 1 for the new page

            page_queue.append(evicted_physical_page)
            physical_pg_table[evicted_physical_page] = (process_number, vpn)

def main():
    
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
    physical_pg_table: list[int] = [0] * 32  # Initialize physical page table with 32 entries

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

            references.append((process_number, vpn, offset, operation)) # type: ignore

            # Create the process entry if necessary
            if process_number not in virt_pg_table:
                virt_pg_table[process_number] = {}

            # Create the vpn entry if necessary
            if vpn not in virt_pg_table[process_number]:
                virt_pg_table[process_number][vpn] = [None, False, False]

            # Get the page entry
            page_entry = virt_pg_table[process_number][vpn]

            # Set the reference bit
            page_entry[2] = 0

            # Set the dirty bit to 0 on default
            page_entry[1] = 0

    if DEBUG:
        print("Input file:", args.infile)
        print("Algorithm:", args.algorithm)
        print_table(virt_pg_table)
    
    # Select algo based on args
    if DEBUG:
        print("\nStarting simulation...\n")
    match(args.algorithm):
        case "RAND":
            rand(references, virt_pg_table, physical_pg_table)
        case "FIFO":
            fifo(references, virt_pg_table, physical_pg_table)
        case "LRU":
            lru(references, virt_pg_table, physical_pg_table)
        case "PER":
            per(references, virt_pg_table, physical_pg_table)
        case "MOD":
            modified_lru(references, virt_pg_table, physical_pg_table)

    if DEBUG:
            print_table(virt_pg_table)

    print("Page faults:", PAGE_FAULTS)
    print("Disk references:", MEMORY_REFERENCES)
    print("Dirty page writes:", DIRTY_PAGE_WRITES)

if __name__ == "__main__":
    main()