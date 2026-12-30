# Resilience Lab

One dashboard with three systems simulators: inference routing, threat response and grid cascading failures. The three modules share a server and interface but run independently.

## Run
Python 3.8+ and the `openssl` command (1.1.1 or later), no Python packages.
```bash
python server.py
python test_all.py
python test_raft.py
python test_security.py
```
Open http://127.0.0.1:8000

[Demo video](media/demo.mp4)

## Inference Fabric (`fabric.py`)
Routes requests from edge nodes to cloud workers. Compares KV-cache-aware routing with least-load routing, rejects a tampered worker (HMAC stand-in for attestation), survives a partition and fuzzes a request parser.

**Not implemented:** Raft consensus, mTLS, Firecracker/gVisor, real models, adapter swapping, faithfulness scoring, cost curves. All data and timings are simulated.


![fabric](media/fabric.png)

## Threat Mesh (`threat.py`)
Streams synthetic events into a Count-Min sketch, detects a heavy-hitter host, ranks blast radius with personalized PageRank and simulates containment.

**Not implemented:** eBPF collector, WAL/Raft, graph-RAG, zero-trust proxy, parser fuzzing, evasion tests. All data and timings are simulated.


![threat](media/threat.png)

## Grid Twin (`grid.py`)
Simulates cascading substation failures, compares load shedding over 300 Monte Carlo runs and rejects a tampered command using HMAC.

**Not implemented:** vision pipeline, LLM copilot, mTLS gateway, replay-attack protection, partitioned workers, GPU solvers. All data and timings are simulated.


![grid](media/grid.png)

## Live Raft cluster (`/raft`)
Five separate processes talking over local HTTP, with leader election, log replication, persistence to disk, crash/restart and network partitions. `test_raft.py` checks failover, recovery, that a minority cannot commit, and log convergence.

**Limits:** educational implementation, one machine, no membership changes or snapshots. Certificates are short-lived demo certificates. Data is cleared when the app restarts. Nodes use mutual TLS with identity checks. A small router reads model placement from the committed log. The latency simulator on the first tab remains separate.

[Raft demo video](media/raft-demo.mp4)

![Raft](media/raft.png)
![Partition](media/raft-partition.png)

![Routing](media/raft-route.png)

## Status against the original three-project plan
| Built | Simulated | Not built |
|---|---|---|
| Raft, mutual TLS, placement routing, Count-Min sketch, PageRank, Monte Carlo cascade, HMAC command check | Latency, attestation, telemetry events, containment, grid physics | Firecracker/gVisor, eBPF, real LLM or vision models, RAG copilot, GPU solvers |
