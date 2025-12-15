#!/usr/bin/env python3

"""
map_consensus.py: map reads and generate a consensus sequence
"""

import argparse
import subprocess
import sys
import os
import tempfile
from magnumopus.sam import SAM

# run minimap2 with assignment settings
def run_minimap2(ref_path: str, r1_path: str, r2_path: str, sam_output_path: str):
    command = [
        'minimap2',
        '-ax', 'sr',
        '-B', '1',
        '--score-N', '0',
        '-k', '10',
        ref_path,
        r1_path,
        r2_path
    ]
    try:
        with open(sam_output_path, 'w') as sam_out_file:
            subprocess.run(
                command,
                stdout=sam_out_file,
                stderr=subprocess.DEVNULL,
                check=True
            )
    except FileNotFoundError:
        sys.stderr.write("Error: minimap2 not found\n")
        sys.exit(1)
    except subprocess.CalledProcessError as e:
        sys.stderr.write(f"Error running minimap2: {e}\n")
        sys.exit(1)
    except Exception as e:
        sys.stderr.write(f"Unexpected error: {e}\n")
        sys.exit(1)

# print fasta with wrapped lines
def print_fasta(header: str, sequence: str, line_width: int = 80):
    print(header)
    for i in range(0, len(sequence), line_width):
        print(sequence[i:i + line_width])

# main execution
def main():
    parser = argparse.ArgumentParser(description="map reads to reference and generate consensus")
    parser.add_argument('-1', dest='read1', required=True, help="path to read 1 fastq")
    parser.add_argument('-2', dest='read2', required=True, help="path to read 2 fastq")
    parser.add_argument('-r', dest='reference', required=True, help="path to reference fasta")
    parser.add_argument('-s', dest='sequence_name', required=False, default=None, help="optional reference sequence name")

    args = parser.parse_args()

    with tempfile.NamedTemporaryFile(mode='w', delete=False) as temp_sam:
        sam_file_path = temp_sam.name

    try:
        run_minimap2(args.reference, args.read1, args.read2, sam_file_path)
        sam_data = SAM.from_sam(sam_file_path)

        ref_name = None
        consensus_seq = ""

        if args.sequence_name:
            ref_name = args.sequence_name
            consensus_seq = sam_data.consensus(ref_name)
        else:
            ref_name = sam_data.get_best_ref_name()
            if ref_name:
                consensus_seq = sam_data.consensus(ref_name)

        if ref_name:
            fasta_header = f">{ref_name}_consensus"
            print_fasta(fasta_header, consensus_seq)
        else:
            sys.stderr.write("Error: no consensus generated\n")

    finally:
        if os.path.exists(sam_file_path):
            os.remove(sam_file_path)

if __name__ == "__main__":
    main()
