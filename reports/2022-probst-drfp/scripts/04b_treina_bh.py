# Scope cut: Table 2 only (Buchwald-Hartwig). The Suzuki-Miyaura block of Table 3 was left
# out because the full run was heading for ~30 h of wall time on this machine.
# Nothing in the authors' file is touched - we import it and call the same two functions
# main() would call, in the same order.
import sys
sys.path.insert(0, "/mnt/e/Ciencia/noturno/2022-probst-drfp/repo-m/scripts/training")
import yield_prediction as yp

yp.predict_buchwald_hartwig_cv()
yp.predict_buchwald_hartwig_tests()
