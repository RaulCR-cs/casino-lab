def shares(total, parts):
    """total split into parts that differ by at most one, so nothing gets left over"""
    q, r = divmod(total, parts)
    return [q + (i < r) for i in range(parts)]
