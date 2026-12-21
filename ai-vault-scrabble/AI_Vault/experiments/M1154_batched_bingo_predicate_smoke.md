# M1154 native bingo predicate smoke

On 24 public M1153 start views, sampled 16 public-pool refill racks per post-play board (384 exact board/rack pairs). The batched Rust predicate matched `generate_plays` on all 384. Native batch time was 8.79s versus 33.99s for Python full move generation (3.87x speedup). This is a speed/correctness screen only, not strength evidence. The first single-rack wrapper was removed after it proved 6.9x slower; batched patterns share board analysis across racks. Source hashes are in the JSON artifact.
