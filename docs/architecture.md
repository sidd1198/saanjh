# SAANJH architecture

**Illustrative simulation data.** The running demo reads one local CSV, applies an in-memory decision and offers one CSV download. Everything in the future section remains backlog. No interfaces reach a grid, device, messaging service or payment system.

```mermaid
flowchart TB
    subgraph Now[Offline peak snapshot]
        B[Local F-07 baseline] -->|data| P[Find peak and gap]
        H[Participation and preview skip] -->|data| E[Eligibility and reserve]
        E --> D[Whole-home dispatch]
        P --> D
        D --> C[Console and CSV]
        A[Home battery] ==>|modeled energy via inverter| L[Same home's essential AC load]
        L -->|avoided feeder demand in kW| D
    end
    subgraph Later[Future simulations only]
        T[Synthetic feeder and transformer measurements] --> F[16:00 forecast]
        F --> N[Mock household alert and skips]
        N --> O[Simulated DISCOM approval]
        O --> S[Five-minute scheduling]
        M[Mock MQTT and Wokwi telemetry] --> S
        M --> V[Saathi service view]
        S --> R[Staggered reconnection]
        G[Modeled grid supply] ==>|deferred recharge at 80% efficiency| Q[Home battery model]
        R -->|timing| Q
        S --> W[Pre-event and meter cross-checks]
        T --> W
        W -.->|hypothetical verified units| K[Mock credit ledger]
        K -.->|illustrative bill credit| U[Household statement]
        K -.->|illustrative fees| Y[Service and platform accounts]
    end
```

Thin arrows show data and decisions. Thick arrows show modeled energy. Dotted arrows show potential settlement records. No energy flows out of a home.

The current greedy rule is sufficient because every eligible home offers the same 300 W for one decision. In a time series, selecting a home changes its later charge, daily availability, transformer headroom and recharge demand. The next stages need network power flow and a constrained scheduler that considers those effects jointly. pandapower, LightGBM and OR-Tools currently run only in the environment doctor. Those tiny checks do not validate the F-07 network.

Future integration boundaries include synthetic AMI and feeder data, a mock device registry, approval records and billing exports. Any sandbox messaging or device work stays separate and optional. The offline demo must continue to work without credentials.
