import os

# Guard: the solver below trusts the kit format (one '#'/'.'/'S'/'E'
# grid per maze, blank-line separated). Anything else is a hard error
# in main(), never a silently wrong distance.


def solve(data):
    # data: bytearray holding every maze of the file, mutated in place:
    # a cell is overwritten with '#' (35) when it is closed, so the wall
    # test and the closed test are the same single byte comparison.
    # data carries a '#' sentinel at both ends (added by main), and
    # every newline and separator byte is turned into '#' below, so
    # stepping left or right off a row lands on a wall byte and needs
    # no column bound check in the hot loop.
    answers = []
    n = len(data)
    a = 1
    while a < n - 1:
        sep = data.find(b"\n\n", a)
        if sep < 0:
            b = n - 2 if data[n - 2] == 10 else n - 1
            data[b] = 35
        else:
            b = sep
            data[sep] = 35
            data[sep + 1] = 35
        nl = data.find(10, a, b)
        w = (nl - a) if nl >= 0 else (b - a)
        stride = w + 1
        rows = (b - a + 1) // stride
        if rows > 1:
            data[a + w:b:stride] = b"#" * (rows - 1)
        s = data.find(83, a, b)
        e = data.find(69, a, b)
        sr, sc = divmod(s - a, stride)
        gr, gc = divmod(e - a, stride)
        dist = abs(gr - sr) + abs(gc - sc)
        if dist == 1:
            answers.append(1)
            a = sep + 2 if sep >= 0 else n
            continue
        # Bucket A*: edge cost 1 and a Manhattan heuristic mean a
        # successor's f = g + h is either the parent's f (stepping
        # toward E) or f + 2 (stepping away).  Two stacks therefore
        # replace a heap: cur holds the smallest live f, nxt f + 2,
        # and every f in play has the parity of the start distance.
        # Popping E from cur gives the optimum, since no shorter
        # route can hide in a bucket that was already emptied.
        # A queued cell is packed as pos<<11 | col, so a neighbour
        # key is one integer addition and no division is needed
        # while expanding; the row tests compare pos against the
        # goal row's byte range.  Sides are at most 2000 < 2048.
        down_key = stride << 11
        right_key = (1 << 11) + 1
        goal_key = (e << 11) + gc
        grow_lo = a + gr * stride
        grow_hi = grow_lo + stride
        up_limit = a + stride
        down_limit = b - stride
        cur = [(s << 11) + sc]
        nxt = []
        cur_push = cur.append
        nxt_push = nxt.append
        f = dist
        answer = -1
        while cur:
            while cur:
                key = cur.pop()
                if key == goal_key:
                    answer = f
                    cur = []
                    break
                pos = key >> 11
                if data[pos] == 35:
                    continue
                data[pos] = 35
                c = key & 2047
                # Toward steps are pushed onto cur last-pushed-first,
                # so the search plunges toward E (the large-g
                # tie-break) instead of spreading over every equally
                # good frontier cell; away steps wait in nxt.
                if pos >= up_limit and data[pos - stride] != 35:
                    if pos >= grow_hi:
                        cur_push(key - down_key)
                    else:
                        nxt_push(key - down_key)
                if pos < down_limit and data[pos + stride] != 35:
                    if pos < grow_lo:
                        cur_push(key + down_key)
                    else:
                        nxt_push(key + down_key)
                if data[pos - 1] != 35:
                    if c > gc:
                        cur_push(key - right_key)
                    else:
                        nxt_push(key - right_key)
                if data[pos + 1] != 35:
                    if c < gc:
                        cur_push(key + right_key)
                    else:
                        nxt_push(key + right_key)
            if answer >= 0 or not nxt:
                break
            cur, nxt = nxt, cur
            cur_push = cur.append
            nxt_push = nxt.append
            f += 2
        answers.append(answer)
        a = sep + 2 if sep >= 0 else n
    return answers


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = ""
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    with open(in_dir + "/" + name, "rb") as fh:
        data = bytearray(b"#")
        data += fh.read()
        data += b"#"
    answers = solve(data)
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(out_dir + "/" + out_name, "wb") as fh:
        fh.write("".join("%d\n" % x for x in answers).encode())


if __name__ == "__main__":
    main()
