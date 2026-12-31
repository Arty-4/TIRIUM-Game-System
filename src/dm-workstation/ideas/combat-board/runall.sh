for t in t11 t12 t13 t15 t17 t18 t19 t21 t22 t25 t27 t28 t29 t30 t31 t32 t33 t34 t37 t40 t41 t50 t53 t54 t57 t58 t60 t64 t67 t68 t69 t70 t71 t72 t73 t74 t75 t76 t77 t79 t80 t81 t82 t83 t84 t85; do echo "== $t"; timeout 170 python3 $t.py 2>&1 | grep -v "proxy\|google\|Allowed\|If a host\|Use the" | tail -2 | cut -c1-200; done
echo ALLDONE
