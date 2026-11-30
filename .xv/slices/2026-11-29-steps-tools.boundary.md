# Boundary diagram

From `a5bde0894066` to the working tree. Source: xv boundary (ast and regex). Generated; check it against the diff.

## Shape hints

- an edge between modules was added

## Modules

- touched: scripts/boundary, scripts/orders, scripts/packet, scripts/pairing, scripts/promote, scripts/record, scripts/retro, scripts/run, scripts/xvlib
- added: none
- removed: none
- now calling out of the process: none

## Edges

- added: scripts/pairing → scripts/suite, scripts/retro → scripts/check
- removed: none

```mermaid
flowchart LR
  m0["evals/grade"]
  m1["evals/report"]
  m2["evals/run"]
  m3["scripts/adapt"]
  m4["scripts/agentcli"]
  m5["scripts/boundary"]
  m6["scripts/check"]
  m7["scripts/decisions"]
  m8["scripts/install"]
  m9["scripts/listen"]
  m10["scripts/moves"]
  m11["scripts/names"]
  m12["scripts/orders"]
  m13["scripts/packet"]
  m14["scripts/pairing"]
  m15["scripts/playwright_agents"]
  m16["scripts/promote"]
  m17["scripts/prompt"]
  m18["scripts/prototypes"]
  m19["scripts/record"]
  m20["scripts/recording"]
  m21["scripts/retro"]
  m22["scripts/run"]
  m23["scripts/spend"]
  m24["scripts/suite"]
  m25["scripts/wall"]
  m26["scripts/xvlib"]
  m0 --> m4
  m0 --> m9
  m0 --> m19
  m0 --> m26
  m1 --> m23
  m2 --> m0
  m2 --> m4
  m2 --> m23
  m2 --> m26
  m3 --> m6
  m3 --> m26
  m4 --> m26
  m5 --> m26
  m6 --> m8
  m6 --> m26
  m7 --> m21
  m7 --> m26
  m8 --> m26
  m9 --> m4
  m9 --> m17
  m9 --> m22
  m9 --> m26
  m10 --> m25
  m10 --> m26
  m12 --> m11
  m12 --> m23
  m12 --> m26
  m13 --> m26
  m14 --> m13
  m14 --> m19
  m14 --> m23
  m14 ==> m24
  m14 --> m25
  m14 --> m26
  m15 --> m26
  m16 --> m6
  m16 --> m26
  m17 --> m4
  m17 --> m19
  m17 --> m26
  m18 --> m4
  m18 --> m12
  m18 --> m17
  m18 --> m19
  m18 --> m23
  m18 --> m26
  m19 --> m10
  m19 --> m11
  m19 --> m12
  m19 --> m13
  m19 --> m23
  m19 --> m24
  m19 --> m25
  m19 --> m26
  m20 --> m26
  m21 --> m4
  m21 ==> m6
  m21 --> m16
  m21 --> m17
  m21 --> m23
  m21 --> m26
  m22 --> m4
  m22 --> m5
  m22 --> m11
  m22 --> m12
  m22 --> m13
  m22 --> m17
  m22 --> m18
  m22 --> m19
  m22 --> m21
  m22 --> m23
  m22 --> m24
  m22 --> m25
  m22 --> m26
  m23 --> m26
  m24 --> m26
  m25 --> m26
```

## Tables

- added: none
- removed: none

## Surface paths

- added: none
- removed: none

<details><summary>JSON</summary>

```json
{
 "base": "a5bde089406641baeea5874541720a4756c6a90a",
 "touched": [
  "scripts/boundary",
  "scripts/orders",
  "scripts/packet",
  "scripts/pairing",
  "scripts/promote",
  "scripts/record",
  "scripts/retro",
  "scripts/run",
  "scripts/xvlib"
 ],
 "modules_added": [],
 "modules_removed": [],
 "edges_added": [
  [
   "scripts/pairing",
   "scripts/suite"
  ],
  [
   "scripts/retro",
   "scripts/check"
  ]
 ],
 "edges_removed": [],
 "outbound_added": [],
 "tables": {
  "added": [],
  "removed": []
 },
 "surfaces": {
  "added": [],
  "removed": []
 },
 "after": {
  "modules": [
   "evals/grade",
   "evals/report",
   "evals/run",
   "scripts/adapt",
   "scripts/agentcli",
   "scripts/boundary",
   "scripts/check",
   "scripts/decisions",
   "scripts/install",
   "scripts/listen",
   "scripts/moves",
   "scripts/names",
   "scripts/orders",
   "scripts/packet",
   "scripts/pairing",
   "scripts/playwright_agents",
   "scripts/promote",
   "scripts/prompt",
   "scripts/prototypes",
   "scripts/record",
   "scripts/recording",
   "scripts/retro",
   "scripts/run",
   "scripts/spend",
   "scripts/suite",
   "scripts/wall",
   "scripts/xvlib"
  ],
  "edges": [
   [
    "evals/grade",
    "scripts/agentcli"
   ],
   [
    "evals/grade",
    "scripts/listen"
   ],
   [
    "evals/grade",
    "scripts/record"
   ],
   [
    "evals/grade",
    "scripts/xvlib"
   ],
   [
    "evals/report",
    "scripts/spend"
   ],
   [
    "evals/run",
    "evals/grade"
   ],
   [
    "evals/run",
    "scripts/agentcli"
   ],
   [
    "evals/run",
    "scripts/spend"
   ],
   [
    "evals/run",
    "scripts/xvlib"
   ],
   [
    "scripts/adapt",
    "scripts/check"
   ],
   [
    "scripts/adapt",
    "scripts/xvlib"
   ],
   [
    "scripts/agentcli",
    "scripts/xvlib"
   ],
   [
    "scripts/boundary",
    "scripts/xvlib"
   ],
   [
    "scripts/check",
    "scripts/install"
   ],
   [
    "scripts/check",
    "scripts/xvlib"
   ],
   [
    "scripts/decisions",
    "scripts/retro"
   ],
   [
    "scripts/decisions",
    "scripts/xvlib"
   ],
   [
    "scripts/install",
    "scripts/xvlib"
   ],
   [
    "scripts/listen",
    "scripts/agentcli"
   ],
   [
    "scripts/listen",
    "scripts/prompt"
   ],
   [
    "scripts/listen",
    "scripts/run"
   ],
   [
    "scripts/listen",
    "scripts/xvlib"
   ],
   [
    "scripts/moves",
    "scripts/wall"
   ],
   [
    "scripts/moves",
    "scripts/xvlib"
   ],
   [
    "scripts/orders",
    "scripts/names"
   ],
   [
    "scripts/orders",
    "scripts/spend"
   ],
   [
    "scripts/orders",
    "scripts/xvlib"
   ],
   [
    "scripts/packet",
    "scripts/xvlib"
   ],
   [
    "scripts/pairing",
    "scripts/packet"
   ],
   [
    "scripts/pairing",
    "scripts/record"
   ],
   [
    "scripts/pairing",
    "scripts/spend"
   ],
   [
    "scripts/pairing",
    "scripts/suite"
   ],
   [
    "scripts/pairing",
    "scripts/wall"
   ],
   [
    "scripts/pairing",
    "scripts/xvlib"
   ],
   [
    "scripts/playwright_agents",
    "scripts/xvlib"
   ],
   [
    "scripts/promote",
    "scripts/check"
   ],
   [
    "scripts/promote",
    "scripts/xvlib"
   ],
   [
    "scripts/prompt",
    "scripts/agentcli"
   ],
   [
    "scripts/prompt",
    "scripts/record"
   ],
   [
    "scripts/prompt",
    "scripts/xvlib"
   ],
   [
    "scripts/prototypes",
    "scripts/agentcli"
   ],
   [
    "scripts/prototypes",
    "scripts/orders"
   ],
   [
    "scripts/prototypes",
    "scripts/prompt"
   ],
   [
    "scripts/prototypes",
    "scripts/record"
   ],
   [
    "scripts/prototypes",
    "scripts/spend"
   ],
   [
    "scripts/prototypes",
    "scripts/xvlib"
   ],
   [
    "scripts/record",
    "scripts/moves"
   ],
   [
    "scripts/record",
    "scripts/names"
   ],
   [
    "scripts/record",
    "scripts/orders"
   ],
   [
    "scripts/record",
    "scripts/packet"
   ],
   [
    "scripts/record",
    "scripts/spend"
   ],
   [
    "scripts/record",
    "scripts/suite"
   ],
   [
    "scripts/record",
    "scripts/wall"
   ],
   [
    "scripts/record",
    "scripts/xvlib"
   ],
   [
    "scripts/recording",
    "scripts/xvlib"
   ],
   [
    "scripts/retro",
    "scripts/agentcli"
   ],
   [
    "scripts/retro",
    "scripts/check"
   ],
   [
    "scripts/retro",
    "scripts/promote"
   ],
   [
    "scripts/retro",
    "scripts/prompt"
   ],
   [
    "scripts/retro",
    "scripts/spend"
   ],
   [
    "scripts/retro",
    "scripts/xvlib"
   ],
   [
    "scripts/run",
    "scripts/agentcli"
   ],
   [
    "scripts/run",
    "scripts/boundary"
   ],
   [
    "scripts/run",
    "scripts/names"
   ],
   [
    "scripts/run",
    "scripts/orders"
   ],
   [
    "scripts/run",
    "scripts/packet"
   ],
   [
    "scripts/run",
    "scripts/prompt"
   ],
   [
    "scripts/run",
    "scripts/prototypes"
   ],
   [
    "scripts/run",
    "scripts/record"
   ],
   [
    "scripts/run",
    "scripts/retro"
   ],
   [
    "scripts/run",
    "scripts/spend"
   ],
   [
    "scripts/run",
    "scripts/suite"
   ],
   [
    "scripts/run",
    "scripts/wall"
   ],
   [
    "scripts/run",
    "scripts/xvlib"
   ],
   [
    "scripts/spend",
    "scripts/xvlib"
   ],
   [
    "scripts/suite",
    "scripts/xvlib"
   ],
   [
    "scripts/wall",
    "scripts/xvlib"
   ]
  ],
  "outbound": [
   "evals/grade",
   "scripts/boundary",
   "scripts/check",
   "scripts/listen",
   "scripts/recording"
  ]
 },
 "source": "xv boundary (ast and regex)",
 "shape_hints": [
  "an edge between modules was added"
 ]
}
```
</details>
