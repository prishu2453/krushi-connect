# Krushi Connect performance report

- **Production bundle:** JavaScript 264.96 kB (81.63 kB gzip); CSS 26.46 kB (6.62 kB gzip); 55 modules.
- **Build:** successful. Warm rebuild completed in 377 ms; an earlier cold build took about 63 seconds on this workstation.
- **Development startup:** Vite took about 106 seconds to report ready after restart. The first root request took 12.1 seconds; after warmup, the root response took 72 ms and the transformed app module took 16 ms. This cold-start delay is material on this workstation.
- **Param 2:** one clean English sample returned a 2048-value vector in 1,687.7 ms. This is one request, not a latency distribution. Eight language prompts were accepted overall; the API reports embedding latency per response.
- **Local vector retrieval:** not meaningfully benchmarked because the production corpus is empty.
- **PDF open / ingestion:** valid fixture extraction has been exercised locally; no production record was ingested. End-to-end time against a real official multi-page PDF was not measured.
- **Concurrency, memory, throughput, large-corpus query time:** not measured. No optimization or performance guarantee is claimed.
