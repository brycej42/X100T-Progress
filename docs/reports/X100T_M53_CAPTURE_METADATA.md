# X100T M53: capture metadata (recipe EXIF)

*X100T research and development by Bryce Joles.*

2026-12-01. **Native recipe EXIF stays BLOCKED.** M53 ran no new probe. The milestone's time went to its higher priorities (the persistence cause, then duplicate and delete), as its time box allowed.

## Established (M48, M50; unchanged)

| Item | Value | Kind |
|---|---|---|
| APP1 (EXIF) block | fixed 65,468 bytes | measured in captures |
| Segment headroom | 67 bytes below the 65,535 APP1 limit | JPEG format arithmetic, **not** writable capacity |
| Construction order | header measured and written first (`0x1caf794` → `0x1cb58b8`), then thumbnail and stream placed after it | traced |
| Tag set | still-overlay routine `0x1ca36d0` | traced |
| Destination | word 0 of the request context: the JPEG request's buffer | traced |
| Allocation, reservation, capacity, owner, lifetime | **unknown** | — |

## What remains between us and native recipe EXIF

1. **The destination's allocator.** Tracing the request context's word 0 back to where it is allocated or reserved, and its size.
2. **Whether the fixed block holds unused reserved space.** About 56 KB of the 65,468 bytes is unreferenced, purpose unknown (M50). Nothing may be written there until the format and its readers are known.
3. **A format contract** for any field we would fill (no MakerNote reuse without one).

**Unchanged rules:**
- No stock metadata is overwritten, no image data is moved and no buffer is grown speculatively.
- 67 bytes of segment headroom is not treated as writable space.
- Host-side recipe metadata (`recipe_exif.py`) is unchanged.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
