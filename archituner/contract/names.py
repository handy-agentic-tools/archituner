from archituner.contract.refusals import reject


def parent_of(name):
    head, dot, _ = name.rpartition(".")
    return head if dot else None


def span_fault(src, tgt, layers):
    if tgt == "*":
        tgt = src
    if src not in layers or tgt not in layers:
        return "a layer the contract does not declare"
    if parent_of(src) != parent_of(tgt):
        return "a non-sibling pair"
    return None


def refuse_undeclared_ancestors(layers):
    for name in layers:
        parent = parent_of(name)
        if parent and parent not in layers:
            reject(f"a dotted name's parent is not declared: {name} names {parent}")


def sibling_sets(layers):
    sets = {}
    for name in layers:
        sets.setdefault(parent_of(name), []).append(name)
    return sets
