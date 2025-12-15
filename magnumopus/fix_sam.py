import os

# The updated, logic-corrected code for sam.py
sam_code =r'''#!/usr/bin/env python3
"""
sam.py: A module for parsing SAM files and calculating consensus sequences.
"""
# print(">>> LOADING CORRECT SAM MODULE <<<") # Commented out for final submission

import re
import collections
import sys
from typing import List, Tuple, Union, Dict

def parse_cigar(cigar_str: str) -> List[Tuple[int, str]]:
    if cigar_str == '*':
        return []
    return [
        (int(length), op) 
        for length, op in re.findall(r'(\d+)([MIDNSHP=X])', cigar_str)
    ]

class Read:
    def __init__(self, sam_fields: list[str]):
        self.qname = sam_fields[0]
        self.flag = int(sam_fields[1])
        self.rname = sam_fields[2]
        self.pos = int(sam_fields[3])
        self.mapq = int(sam_fields[4])
        self.cigar = sam_fields[5]
        self.rnext = sam_fields[6]
        self.pnext = int(sam_fields[7])
        self.tlen = int(sam_fields[8])
        self.seq = sam_fields[9]
        self.qual = sam_fields[10]
        self.fields = sam_fields

        self.is_paired = (self.flag & 0x1) != 0
        self.is_proper_pair = (self.flag & 0x2) != 0
        self.is_unmapped = (self.flag & 0x4) != 0
        self.mate_is_unmapped = (self.flag & 0x8) != 0
        self.is_reverse = (self.flag & 0x10) != 0
        self.mate_is_reverse = (self.flag & 0x20) != 0
        self.is_read1 = (self.flag & 0x40) != 0
        self.is_read2 = (self.flag & 0x80) != 0
        self.is_secondary = (self.flag & 0x100) != 0
        self.is_qcfail = (self.flag & 0x200) != 0
        self.is_duplicate = (self.flag & 0x400) != 0
        self.is_supplementary = (self.flag & 0x800) != 0

    def get_reference_length(self) -> int:
        length = 0
        for l, op in parse_cigar(self.cigar):
            if op in ('M', 'D', 'N', '=', 'X'):
                length += l
        return length

    def __repr__(self) -> str:
        return f"Read({self.qname} @ {self.rname}:{self.pos})"


class SAM:
    def __init__(self):
        self.reads_by_ref: Dict[str, List[Read]] = collections.defaultdict(list)
        self.ref_lengths: Dict[str, int] = {}

    @classmethod
    def from_sam(cls, sam_path: str) -> 'SAM':
        sam_instance = cls()
        try:
            with open(sam_path, 'r') as f:
                for line in f:
                    if not line.strip():
                        continue
                    if line.startswith('@'):
                        if line.startswith('@SQ'):
                            parts = {p.split(':', 1)[0]: p.split(':', 1)[1] for p in line.strip().split('\t')[1:]}
                            if 'SN' in parts and 'LN' in parts:
                                sam_instance.ref_lengths[parts['SN']] = int(parts['LN'])
                    else:
                        fields = line.strip().split('\t')
                        if len(fields) < 11:
                            continue
                        read = Read(fields)
                        if (not read.is_unmapped and 
                            not read.is_secondary and 
                            not read.is_supplementary):
                            sam_instance.reads_by_ref[read.rname].append(read)
        except FileNotFoundError:
            sys.stderr.write(f"Error: SAM file not found at {sam_path}\n")
            sys.exit(1)
        except Exception as e:
            sys.stderr.write(f"Error parsing SAM file {sam_path}: {e}\n")
            sys.exit(1)
        return sam_instance

    def reads_at_pos(self, rname: str, pos: int) -> List[Read]:
        mapping_reads = []
        target_pos = int(pos)
        for read in self.reads_by_ref.get(rname, []):
            current_ref_pos = read.pos
            for length, op in parse_cigar(read.cigar):
                if op in ('M', 'D', 'N', '=', 'X'):
                    ref_end_pos = current_ref_pos + length - 1
                    if current_ref_pos <= target_pos <= ref_end_pos:
                        if op in ('M', 'D', '=', 'X'):
                            mapping_reads.append(read)
                        break 
                    current_ref_pos += length
                elif op in ('I', 'S'):
                    pass
                if current_ref_pos > target_pos:
                    break
        return mapping_reads

    def pileup_at_pos(self, rname: str, pos: int) -> Tuple[List[str], List[str]]:
        bases: List[str] = []
        quals: List[str] = []
        target_pos = int(pos)
        
        for read in self.reads_by_ref.get(rname, []):
            current_ref_pos = read.pos
            current_read_pos = 0
            
            cigar_ops = parse_cigar(read.cigar)
            
            for i, (length, op) in enumerate(cigar_ops):
                if current_ref_pos > target_pos:
                    break

                if op in ('M', '=', 'X'):
                    ref_end_pos = current_ref_pos + length - 1
                    if current_ref_pos <= target_pos <= ref_end_pos:
                        is_insertion_point = False
                        if target_pos == ref_end_pos: 
                            if (i + 1) < len(cigar_ops):
                                next_op_type = cigar_ops[i+1][1]
                                if next_op_type == 'I':
                                    is_insertion_point = True
                        
                        offset = target_pos - current_ref_pos
                        read_index = current_read_pos + offset
                        
                        if read_index >= len(read.seq):
                             break
                             
                        m_base = read.seq[read_index]
                        m_qual = read.qual[read_index]
                        
                        if is_insertion_point:
                            next_op_len = cigar_ops[i+1][0]
                            insert_seq_start = current_read_pos + length
                            insertion_seq = read.seq[insert_seq_start : insert_seq_start + next_op_len]
                            insertion_qual = read.qual[insert_seq_start : insert_seq_start + next_op_len]
                            bases.append(m_base + insertion_seq)
                            quals.append(m_qual + insertion_qual)
                        else:
                            bases.append(m_base)
                            quals.append(m_qual)
                        break
                    
                    current_ref_pos += length
                    current_read_pos += length
                    
                elif op in ('D', 'N'):
                    ref_end_pos = current_ref_pos + length - 1
                    if current_ref_pos <= target_pos <= ref_end_pos:
                        break
                    current_ref_pos += length
                    
                elif op == 'S': 
                    current_read_pos += length
                
                elif op == 'I':
                    current_read_pos += length
                    
        return (bases, quals)

    def consensus_at_pos(self, rname: str, pos: int) -> str:
        # Get actual bases (M)
        bases, _ = self.pileup_at_pos(rname, pos)
        
        # Get all reads covering this position (M + D)
        # We need this to detect if Deletion is the majority
        mapped_reads = self.reads_at_pos(rname, pos)
        total_depth = len(mapped_reads)
        
        if total_depth == 0:
            return "" # No coverage
            
        # Calculate how many reads have a deletion here
        deletion_count = total_depth - len(bases)
        
        # If deletions are the simple majority (>50%), return empty string
        if deletion_count > (total_depth / 2):
            return ""
            
        # Otherwise, determine majority from the present bases
        if not bases:
             # Should be covered by deletion logic, but just in case
            return ""

        base_counts = collections.Counter(bases)
        majority_base, count = base_counts.most_common(1)[0]
        
        # Check simple majority among ALL reads (including deletions)
        # Note: prompt says "simple majority of >50% to determine consensus"
        # Usually this means >50% of total depth.
        if count > (total_depth / 2):
            return majority_base
        
        # Handle tie-breaking or mixed insertion cases
        single_bases = [b for b in bases if len(b) == 1]
        
        # If NO insertions exist, return 'N'
        if len(single_bases) == len(bases):
            return 'N'
        
        # If insertions exist, check if single base majority wins against everything
        if single_bases:
            single_base_counts = collections.Counter(single_bases)
            most_common_single, single_count = single_base_counts.most_common(1)[0]
            if single_count > (total_depth / 2):
                return most_common_single
        
        return 'N'

    def get_best_ref_name(self) -> Union[str, None]:
        best_ref = None
        max_covered_positions = -1
        for rname, reads in self.reads_by_ref.items():
            if not reads:
                continue
            covered_positions = set()
            for read in reads:
                current_ref_pos = read.pos
                for length, op in parse_cigar(read.cigar):
                    if op in ('M', 'D', 'N', '=', 'X'):
                        covered_positions.update(range(current_ref_pos, current_ref_pos + length))
                        current_ref_pos += length
            num_covered = len(covered_positions)
            if num_covered > max_covered_positions:
                max_covered_positions = num_covered
                best_ref = rname
        return best_ref

    def consensus(self, rname: str) -> str:
        reads = self.reads_by_ref.get(rname, [])
        if not reads:
            return ""
            
        min_pos = float('inf')
        max_pos = 0
        for read in reads:
            min_pos = min(min_pos, read.pos)
            ref_len = read.get_reference_length()
            max_pos = max(max_pos, read.pos + ref_len - 1)
            
        if max_pos == 0:
            return ""

        consensus_seq = []
        for pos in range(min_pos, max_pos + 1):
            base = self.consensus_at_pos(rname, pos)
            if base == "":
                pass 
            else:
                consensus_seq.append(base)
                
        return "".join(consensus_seq)

    def best_consensus(self) -> str:
        best_ref = self.get_best_ref_name()
        if best_ref:
            return self.consensus(best_ref)
        else:
            return ""
'''

# Ensure the directory exists
os.makedirs("magnumopus", exist_ok=True)

# Force write the file
with open("magnumopus/sam.py", "w") as f:
    f.write(sam_code)

print("✅ Successfully updated 'magnumopus/sam.py' with DELETION LOGIC FIX")