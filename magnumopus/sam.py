#!/usr/bin/env python3

"""
sam.py: a module for parsing SAM files and calculating consensus sequences
"""

from __future__ import annotations

import re
import collections
import sys
from typing import List, Tuple, Union, Dict

# parse cigar string into list of (length, op)
def parse_cigar(cigar_str: str) -> List[Tuple[int, str]]:
    if cigar_str == '*':
        return []
    return [
        (int(length), op)
        for length, op in re.findall(r"(\d+)([MIDNSHP=X])", cigar_str)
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

        # interpret sam flags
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

    # compute reference length consumed by cigar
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
                            parts = {
                                p.split(':', 1)[0]: p.split(':', 1)[1]
                                for p in line.strip().split('\t')[1:]
                            }
                            if 'SN' in parts and 'LN' in parts:
                                sam_instance.ref_lengths[parts['SN']] = int(parts['LN'])
                    else:
                        fields = line.strip().split('\t')
                        if len(fields) < 11:
                            continue
                        read = Read(fields)
                        # keep only primary mapped reads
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

    # return reads covering a reference position
    def reads_at_pos(self, rname: str, pos: int) -> List[Read]:
        mapping_reads = []
        target_pos = int(pos)

        for read in self.reads_by_ref.get(rname, []):
            current_ref_pos = read.pos

            for length, op in parse_cigar(read.cigar):
                ref_end_pos = current_ref_pos + length - 1

                if op in ('M', '=', 'X'):
                    if current_ref_pos <= target_pos <= ref_end_pos:
                        mapping_reads.append(read)
                        break
                    current_ref_pos += length

                elif op in ('D', 'N'):
                    if current_ref_pos <= target_pos <= ref_end_pos:
                        mapping_reads.append(read)
                        break
                    current_ref_pos += length

                elif op in ('I', 'S'):
                    pass

                if current_ref_pos > target_pos:
                    break

        return mapping_reads

    # return bases and quals at a position
    def pileup_at_pos(self, rname: str, pos: int) -> Tuple[List[str], List[str]]:
        bases = []
        quals = []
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
                        is_insertion_point = (
                            target_pos == ref_end_pos and
                            (i + 1) < len(cigar_ops) and
                            cigar_ops[i+1][1] == 'I'
                        )

                        offset = target_pos - current_ref_pos
                        read_index = current_read_pos + offset
                        if read_index >= len(read.seq):
                            break

                        base = read.seq[read_index]
                        qual = read.qual[read_index]

                        if is_insertion_point:
                            next_len = cigar_ops[i+1][0]
                            ins_start = current_read_pos + length
                            ins_seq = read.seq[ins_start: ins_start + next_len]
                            ins_qual = read.qual[ins_start: ins_start + next_len]
                            bases.append(base + ins_seq)
                            quals.append(qual + ins_qual)
                        else:
                            bases.append(base)
                            quals.append(qual)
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

        return bases, quals

    # compute consensus base at a position
    def consensus_at_pos(self, rname: str, pos: int) -> str:
        bases, _ = self.pileup_at_pos(rname, pos)
        mapped = self.reads_at_pos(rname, pos)
        total = len(mapped)

        if total == 0:
            return ""

        deletion_count = total - len(bases)
        if deletion_count > total / 2:
            return ""

        if not bases:
            return ""

        counts = collections.Counter(bases)

        for base_call, count in counts.most_common():
            if count > len(bases) / 2:
                return base_call

        has_ins = any(len(b) > 1 for b in bases)
        return 'N' if not has_ins else 'N'

    # choose reference with greatest coverage
    def get_best_ref_name(self) -> Union[str, None]:
        best = None
        maxcov = -1

        for rname, reads in self.reads_by_ref.items():
            covered = set()
            current_ref_pos = 0
            for read in reads:
                current_ref_pos = read.pos
                for length, op in parse_cigar(read.cigar):
                    if op in ('M', 'D', 'N', '=', 'X'):
                        covered.update(range(current_ref_pos, current_ref_pos + length))
                        current_ref_pos += length

            if len(covered) > maxcov:
                maxcov = len(covered)
                best = rname

        return best

    # build consensus sequence
    def consensus(self, rname: str) -> str:
        reads = self.reads_by_ref.get(rname, [])
        if not reads:
            return ""

        min_pos = float('inf')
        max_pos = 0

        for read in reads:
            min_pos = min(min_pos, read.pos)
            max_pos = max(max_pos, read.pos + read.get_reference_length() - 1)

        if max_pos == 0:
            return ""

        seq = []
        for pos in range(min_pos, max_pos + 1):
            base = self.consensus_at_pos(rname, pos)
            if base != "":
                seq.append(base)

        return "".join(seq)

    def best_consensus(self) -> str:
        ref = self.get_best_ref_name()
        if ref:
            return self.consensus(ref)
        return ""
