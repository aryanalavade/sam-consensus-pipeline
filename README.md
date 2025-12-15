# SAM Consensus Sequence Generator (Python)

A Python-based tool for parsing SAM alignment files and generating a consensus sequence from mapped short reads.  
This project focuses on robust handling of alignment formats, CIGAR operations, and consensus logic commonly used in genomics pipelines.

---

## Overview

High-throughput sequencing workflows often rely on read mapping to a reference genome, producing SAM files that encode detailed alignment information.  
This project implements utilities to:

- parse SAM alignment records  
- interpret CIGAR strings  
- aggregate aligned bases across reads  
- generate a consensus sequence representing the mapped sample  

The code is designed to be **generalizable to arbitrary SAM inputs** and emphasizes clarity, correctness, and testability.

---

## Features

- 📄 SAM file parsing  
- 🧬 CIGAR string interpretation (matches, insertions, deletions)  
- 🧠 Consensus base calling from aligned reads  
- 🧪 Automated tests for core functionality  
- 🧱 Modular, reusable Python design  

---

## Repository Structure

```text
.
├── magnumopus/ # Core parsing and consensus modules
├── map_consensus.py # Script to generate a consensus sequence
├── tests/ # Unit tests
├── data/ # Small example inputs (kept minimal)
├── README.md
└── .gitignore
```


## Usage

Display available options:
```bash
python map_consensus.py --help
```
## Running Tests
```bash
python -m unittest
```
## Design Notes

This project demonstrates:

- careful handling of real bioinformatics file formats

- correct interpretation of alignment operations

- separation of parsing logic from downstream analysis

- defensive programming around alignment edge cases

- validation of behavior through unit testing

Large sequencing files and compressed archives are intentionally excluded from version control via .gitignore.

## Technologies Used

- Python 3

- Python standard library modules (argparse, collections, re, etc.)

- Domain-specific knowledge of SAM alignment formats

## Author

**Arya Nalavade**  
M.S. Bioinformatics, Georgia Institute of Technology


---


