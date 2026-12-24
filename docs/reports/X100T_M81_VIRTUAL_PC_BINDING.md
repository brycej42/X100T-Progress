# X100T M81 — virtual PC binding (B-23)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15/16. Code reading of build 9/10 and emulator tests on build 10's tree. Loopback only; no external network.

**Classification: VERIFIED (Rust MCP camera path, in the emulator); HOST-ONLY (Python path, by code).** No new top-level binding was added.

## Correction of M80

M80's B-23 said the Python bindings lacked a virtual-PC input. That was wrong:

* Build 9's `AccessPoint` (`virtual_network.rs:99`) has `pc: Option<crate::pc::PcOptions>`.
* Python `Board.from_inputs(access_point=Mapping)` passes `json.dumps(dict(access_point))` through `BootInputs` into the mt5931 `access_point` value, so a nested `"pc": {"name": …, "bridge": [{"host_port": …, "camera_port": …}]}` reaches the same model the MCP camera uses.
* What Python lacks is a PTP/IP **import client**; upstream's is the Rust crate `fujimod-fuji-wireless` (`Client`, `connect`, `import::receive`, `Destination`).

Following the brief, nothing redundant was added: the nested access-point JSON supplies the binding. The genuine-photo test (X100T_M81_PC_AUTO_SAVE.md) opens the camera with exactly that nested JSON and a loopback bridge.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
