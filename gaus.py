import numpy as np

def solve_gf2(A, b):
    A = A.copy() % 2
    b = b.copy() % 2

    m, n = A.shape
    row = 0

    for col in range(n):
        pivot = None
        for r in range(row, m):
            if A[r, col] == 1:
                pivot = r
                break
        if pivot is None:
            continue

        A[[row, pivot]] = A[[pivot, row]]
        b[row], b[pivot] = b[pivot], b[row]

        for r in range(m):
            if r != row and A[r, col] == 1:
                A[r] ^= A[row]
                b[r] ^= b[row]

        row += 1

    # Check consistency
    for r in range(row, m):
        if b[r] == 1:
            return None  # no solution

    return b[:n]
