# HardPoint Grid OS 

**Eliminating Cloud Egress and API Token Costs at the Enterprise Edge.**

HardPoint Grid OS is a bare-metal, statically linked Rust architecture designed for minimal-thermal, offline-by-default enterprise edge compute. 

## The Problem (Why This Exists)
Telecom brownfield sites and enterprise data lakes are currently bleeding millions of dollars in AWS egress fees and API token costs just to route private data to centralized AI models. 
Cooling the GPU racks required for standard AI inference at the edge costs hundreds of millions in hardware upgrades.

**HardPoint eliminates the round-trip entirely.**

The Luthier Cage (`hp-core`) is a 10-megabyte Rust daemon that intercepts incoming inference API requests and processes them locally on existing, dormant edge hardware. Negligible thermal overhead compared to centralized GPU clusters. Zero cloud egress. Absolute data sovereignty.

## The Open Knowledge Format (OKF)
At the core of the engine is the `okf-router`. It reads local enterprise data, strips all Personally Identifiable Information (PII) entirely offline using high-performance regex pattern matching, and structures the sanitized output into the standardized Open Knowledge Format (JSON) for zero-latency consumption by any local edge LLM.

## Sovereign AI Text Detection
HardPoint includes a custom AI text detection pipeline (`ai_detector/`) optimized for local, offline execution.
Built specifically for FERPA-compliant academic integrity scanning, the detector utilizes a frozen **MiniLM-L6** embedding model paired with **Pythia-160M** for rolling-window perplexity and burstiness tracking. The system uses a lightweight MLP classification head to catch adversarially "humanized" LLM outputs that bypass standard detectors, doing so completely on-device without piping sensitive essays to external API providers.

## Benchmarks

### Index Traversal Velocity (Directory Metadata)
The `vda-indexer` (Virtual Data Assistant) utilizes a highly optimized, multi-threaded directory traversal engine (`jwalk`) designed to completely bypass single-threaded OS bottlenecks. 

| Environment | Files Indexed | Time | Velocity |
|---|---|---|---|
| Windows (restricted, cold cache) | 815,539 | ~80s | ~10,000 files/sec |
| Windows (cached, warm SSD) | 815,539 | ~28s | ~29,000 files/sec |
| Bare-metal Linux (projected) | — | — | 1,000,000+ files/sec |

> **Note:** Index Traversal Velocity measures directory metadata mapping speed only. This is not the same as OKF Ingestion Throughput.

### OKF Ingestion Throughput (Content Processing)
OKF Ingestion Throughput measures the speed at which file contents are read into memory, scanned for PII, redacted, and structured into OKF JSON payloads. This is bounded by disk I/O and regex processing, not directory traversal. Benchmarks for sustained OKF throughput on enterprise workloads are in progress.

## Run the Stress Test
Clone the repository and run the engine locally to verify the traversal velocity and PII redaction.

```bash
# Clone the repository
git clone https://github.com/PRACE1/hardpoint-grid.git
cd hardpoint-grid

# Compile in release mode for maximum optimization and zero bloat
cargo build --release

# Run the VDA Stress Test + OKF PII Redaction Demo
cargo run --release --bin hp-core
```

## License
This project is licensed under the **Apache License 2.0**. 

Licensed under the Apache License, Version 2.0. You may obtain a copy of the License at http://www.apache.org/licenses/LICENSE-2.0.
