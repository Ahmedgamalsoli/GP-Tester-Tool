# GP Tester Tool (UDS Automotive Bootloader Tester)

![Language](https://img.shields.io/badge/Language-Python-3776AB?style=flat-square&logo=python&logoColor=white)
![Protocol](https://img.shields.io/badge/Protocol-UDS%20(ISO%2014229--1)-0055A4?style=flat-square)

A Python-based **UDS (Unified Diagnostic Services – ISO 14229-1) testing and validation utility** developed for the Siemens-sponsored graduation project (*Secure Software Download Using MACsec via Ethernet Bootloader*).

## Overview

This tool automates and validates automotive ECU diagnostic and secure firmware flashing workflows, providing modular scripts for individual UDS services and a mock socket layer for local testing without physical ECU hardware.

## Supported UDS Services

| Module | Purpose |
|---|---|
| `DiagnosticSessionControl.py` | Switch ECU diagnostic sessions (e.g., Default, Programming, Extended) |
| `SecurityAccess.py` | Seed & Key authentication flow for protected ECU operations |
| `ReadDiD.py` | Read Data Identifier (DID) values from the ECU |
| `RoutineControl.py` | Trigger and check diagnostic/bootloader routines |
| `RequestDownload.py` | Initiate firmware download session to ECU memory |
| `TransferData.py` | Stream firmware payload blocks to the ECU |
| `RequestTransferExit.py` | Finalize firmware transfer sequence |
| `ECUReset.py` | Request hard/soft ECU resets |
| `Compression.py` | Payload compression helper utilities |
| `MockSocket.py` | Local mock socket interface for offline testing |
| `main.py` | Entry point coordinating tester execution |

## Tech Stack

- **Language:** Python 3
- **Domain:** Automotive Diagnostics, UDS (ISO 14229-1), Bootloader Testing

## Author

**Ahmed Gamal Soliman** — [LinkedIn](https://www.linkedin.com/in/ahmed-gamal-454538281/) | [GitHub](https://github.com/Ahmedgamalsoli)
