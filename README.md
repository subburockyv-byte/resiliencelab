# Resilience Lab

One dashboard with three systems simulators: inference routing, threat response and grid cascading failures. The three modules share a server and interface but run independently.

## Project summary
An AI-assisted educational prototype exploring how connected systems behave when something fails.

### What is done
| Area | Working now |
|---|---|
| Raft (real processes) | Leader election, log replication, persistence, crash recovery, partitions, mutual TLS |
| Routing | Reads model placement from the committed Raft log |
| Inference Fabric (simulation) | Cache-aware and least-load routing, tamper and partition scenarios, parser fuzzing |
| Threat Mesh (simulation) | Count-Min sketch detection, PageRank risk ranking, containment |
| Grid Twin (toy model) | Cascading failures, Monte Carlo comparison, HMAC command check |

### Problems and how they were solved
| Problem | Solution | Check |
|---|---|---|
| Leadership was only the first healthy node | Added a separate five-node Raft cluster | `test_raft.py` |
| Routing did not use consensus data | Added a router that reads committed placement | `test_security.py` |
| Raft nodes had no authentication | Added mutual TLS and identity checks | `test_security.py` |
| A test treated leader node 0 as no leader | Compared with `None` and `False` by identity | Repeated test runs |

### Still open
- In the default simulation run, cache-aware routing has a worse p99 time to first token (206 ms) than least-load routing (198 ms). The cause has not been investigated.
- The parser fuzzing uses only random bytes, so it does not explore well-formed but hostile input.
- The grid command check detects tampering but does not stop a valid command being replayed.
- The latency simulator does not use the Raft cluster.
- Firecracker or gVisor, eBPF, real language or vision models, a RAG copilot and GPU solvers are not built.

## Run
Python 3.8+ and the `openssl` command (1.1.1 or later), no Python packages.
```bash
python server.py
python test_all.py
python test_raft.py
python test_security.py
```
Open http://127.0.0.1:8000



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


https://github.com/user-attachments/assets/90d6c06d-0875-4dc9-bfa3-6372052af277




![Raft](media/raft.png)
![Partition](media/raft-partition.png)

![Routing](media/raft-route.png)

## Status against the original three-project plan
| Built | Simulated | Not built |
|---|---|---|
| Raft, mutual TLS, placement routing, Count-Min sketch, PageRank, Monte Carlo cascade, HMAC command check | Latency, attestation, telemetry events, containment, grid physics | Firecracker/gVisor, eBPF, real LLM or vision models, RAG copilot, GPU solvers |
