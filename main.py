import os


def solve_instance(u: int, raw_masks: list[int]) -> int:
    full = (1 << u) - 1
    union = 0
    for m in raw_masks:
        union |= m
    if union != full:
        return -1

    # Iterative fixed-point reduction: deduplicate, remove dominated subsets,
    # and pick forced subsets (elements covered by only one subset).
    rem = full
    subsets = raw_masks
    forced = 0

    while rem:
        subsets = sorted(set(subsets), key=int.bit_count, reverse=True)
        nondom: list[int] = []
        for s in subsets:
            if not any((s & k) == s for k in nondom):
                nondom.append(s)
        subsets = nondom

        if subsets[0] == rem:
            return forced + 1

        chosen: set[int] = set()
        tmp = rem
        while tmp:
            bit = tmp & -tmp
            tmp ^= bit
            owner = 0
            cnt = 0
            for s in subsets:
                if s & bit:
                    owner = s
                    cnt += 1
                    if cnt > 1:
                        break
            if cnt == 1:
                chosen.add(owner)

        if not chosen:
            break

        forced += len(chosen)
        covered = 0
        for s in chosen:
            covered |= s
        rem &= ~covered
        if not rem:
            return forced
        subsets = [s & rem for s in subsets if s & rem]

    # Greedy upper bound on the reduced instance.
    uncov = rem
    greedy_cnt = 0
    while uncov:
        best_s = max(subsets, key=lambda s: (s & uncov).bit_count())
        uncov &= ~best_s
        greedy_cnt += 1

    # Since no single subset covers rem, 2 is optimal if greedy found 2.
    if greedy_cnt <= 2:
        return forced + greedy_cnt

    best = greedy_cnt
    subsets_t = tuple(subsets)

    # Precompute packing order (ascending conflict size) and MRV branch order.
    elem_conflicts: list[tuple[int, int]] = []
    elem_covers: list[tuple[int, tuple[int, ...]]] = []
    tmp = rem
    while tmp:
        bit = tmp & -tmp
        tmp ^= bit
        cov = tuple(s for s in subsets_t if s & bit)
        conf = 0
        for s in cov:
            conf |= s
        elem_conflicts.append((bit, conf))
        elem_covers.append((bit, cov))

    elem_order = tuple(sorted(elem_conflicts, key=lambda x: x[1].bit_count()))
    branch_order = tuple(sorted(elem_covers, key=lambda x: len(x[1])))
    seen: dict[int, int] = {}

    def dfs(uncovered: int, count: int) -> None:
        nonlocal best
        if not uncovered:
            if count < best:
                best = count
            return
        if count + 1 >= best:
            return

        # Memoize the smallest depth reached for each uncovered bitmask.
        prev = seen.get(uncovered)
        if prev is not None and count >= prev:
            return
        if len(seen) < 200_000:
            seen[uncovered] = count

        # Lower bound 1: maximal packing of pairwise-uncoverable elements.
        packing = 0
        avail = uncovered
        limit = best - count
        for bit, conf in elem_order:
            if avail & bit:
                packing += 1
                if packing >= limit:
                    return
                avail &= ~conf
                if not avail:
                    break

        # Lower bound 2: ceil(|uncovered| / max_subset_coverage).
        max_cov = max((s & uncovered).bit_count() for s in subsets_t)
        rem_cnt = uncovered.bit_count()
        if max_cov == rem_cnt:
            best = count + 1
            return
        if (rem_cnt + max_cov - 1) // max_cov >= limit:
            return

        # Branch on the uncovered element with the fewest covering subsets.
        for bit, cov in branch_order:
            if uncovered & bit:
                chosen_cov = cov
                break

        if len(chosen_cov) == 1:
            dfs(uncovered & ~chosen_cov[0], count + 1)
            return

        # Try subsets covering the most uncovered elements first, skipping
        # candidates dominated on the current uncovered set.
        scored = sorted((s & uncovered for s in chosen_cov), key=int.bit_count, reverse=True)
        kept: list[int] = []
        for cov_mask in scored:
            if not any((cov_mask & km) == cov_mask for km in kept):
                kept.append(cov_mask)

        for cov_mask in kept:
            if count + 1 >= best:
                return
            dfs(uncovered ^ cov_mask, count + 1)

    dfs(rem, 0)
    return forced + best


def main() -> None:
    input_dir = "/input"
    output_dir = "/output"

    entries = [
        f
        for f in os.listdir(input_dir)
        if os.path.isfile(os.path.join(input_dir, f))
    ]
    in_files = [f for f in entries if f.endswith(".in")]
    filename = in_files[0] if in_files else entries[0]
    stem = filename[:-3] if filename.endswith(".in") else os.path.splitext(filename)[0]

    in_path = os.path.join(input_dir, filename)
    with open(in_path, "r", encoding="utf-8") as f:
        tokens = f.read().split()

    out_lines: list[str] = []
    if tokens:
        it = iter(tokens)
        t = int(next(it))
        for _ in range(t):
            u = int(next(it))
            m = int(next(it))
            masks: list[int] = []
            for _ in range(m):
                k = int(next(it))
                mask = 0
                for _ in range(k):
                    mask |= 1 << int(next(it))
                if mask:
                    masks.append(mask)
            out_lines.append(str(solve_instance(u, masks)))

    os.makedirs(output_dir, exist_ok=True)
    out_path = os.path.join(output_dir, f"{stem}.out")
    content = ("\n".join(out_lines) + "\n") if out_lines else ""
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


if __name__ == "__main__":
    main()
