# -*- coding: utf-8 -*-
"""The smallest forest every format can be made from and checked (edgefolio/formats_check.py), for the tests whose
scripts only need to be deliverable: one tree, one split, a buy and a close threshold."""

FOREST = """decision_tree_0_X(a)=>
\tvar float ret = 0
\tif( a <= 1.5 )
\t\tret := 1.0 // buy
\tif( a > 1.5 )
\t\tret := -1.0 // sell
    ret //return
float op_operation = decision_tree_0_X(a)
if (op_operation >= 0.5)
    strategy.entry("x", strategy.long)
if (op_operation <= -0.5)
    strategy.close("x", comment = "under Le1")
"""


def full_script(name: str) -> str:
    return f'//@version=5\nstrategy("{name}")\n{FOREST}'
