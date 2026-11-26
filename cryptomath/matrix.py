"""
cryptomath.matrix -- inverse of a square matrix mod n, by Gauss-Jordan elimination.

A matrix is a list of rows, e.g. [[1, 2], [3, 4]].

    matrix_inverse_mod(M, n)    inverse of M modulo n
    mat_mult_mod(A, B, n)       product of two matrices mod n
    mat_vec_mod(A, v, n)        matrix times vector mod n

Method: write the identity matrix next to M, as [M | I], and use row
operations until the left half becomes I. The right half is then M^-1.

"""

from cryptomath.basics import find_mod_inverse, gcd


def check_square(matrix):
    """Raise ValueError unless matrix is a non-empty square list of rows."""
    size = len(matrix)
    if size == 0 or any(len(row) != size for row in matrix):
        raise ValueError("The matrix must be square, e.g. 2 x 2 or 3 x 3.")


def subtract_row(row, other, multiple, n):
    """row - multiple * other, entry by entry, mod n."""
    return [(x - multiple * y) % n for x, y in zip(row, other)]


def matrix_inverse_mod(matrix, n):
    """Inverse of a square matrix modulo n, by Gauss-Jordan elimination on [M | I].

    For each column:
      1. Make the pivot (the diagonal entry) the gcd of the column's entries
         from the diagonal down, by Euclid's algorithm on rows.
      2. If the pivot has no inverse mod n, neither has the matrix.
      3. Scale the pivot row so the pivot is 1.
      4. Subtract multiples of the pivot row to clear the rest of the column.

    >>> matrix_inverse_mod([[1, 2], [3, 4]], 7)
    [[5, 1], [5, 3]]
    >>> matrix_inverse_mod([[2, 13], [13, 2]], 26)   # no pivot works directly
    [[20, 13], [13, 20]]
    """
    check_square(matrix)
    if n < 2:
        raise ValueError("The modulus must be at least 2.")
    size = len(matrix)
    # Augmented matrix [M | I], with every entry reduced mod n.
    rows = [
        [x % n for x in matrix[i]] + [int(i == j) for j in range(size)]
        for i in range(size)
    ]

    for col in range(size):
        # Step 1: Euclid down the column. Each pass is one Euclid step:
        # subtract the lower row q times, then swap, until the lower entry is 0.
        for r in range(col + 1, size):
            while rows[r][col] != 0:
                q = rows[col][col] // rows[r][col]
                rows[col] = subtract_row(rows[col], rows[r], q, n)
                rows[col], rows[r] = rows[r], rows[col]

        # Step 2: the pivot must have an inverse mod n.
        pivot = rows[col][col]
        if gcd(pivot, n) != 1:
            raise ValueError(f"The matrix has no inverse mod {n}.")

        # Step 3: scale the pivot row so the pivot becomes 1.
        pivot_inverse = find_mod_inverse(pivot, n)
        rows[col] = [x * pivot_inverse % n for x in rows[col]]

        # Step 4: clear every other entry in this column.
        for r in range(size):
            if r != col and rows[r][col] != 0:
                rows[r] = subtract_row(rows[r], rows[col], rows[r][col], n)

    return [row[size:] for row in rows]


def mat_mult_mod(a, b, n):
    """Product of two matrices, mod n."""
    return [
        [sum(a[i][k] * b[k][j] for k in range(len(b))) % n for j in range(len(b[0]))]
        for i in range(len(a))
    ]


def mat_vec_mod(a, v, n):
    """Matrix times column vector, mod n."""
    return [sum(a[i][k] * v[k] for k in range(len(v))) % n for i in range(len(a))]