# Table 3, Suzuki-Miyaura line (claim C14). Scope was cut on 23/12 and reopened on 24/12
# once the Table 2 run showed the real cost: 86 fits in 15178 s, not the 30 h the probe
# guessed. Same deal as 04b: their file is imported, not edited, and we call the one
# function main() would call for this table.
import sys
sys.path.insert(0, "/mnt/e/Ciencia/noturno/2022-probst-drfp/repo-m/scripts/training")
import yield_prediction as yp

yp.predict_suzuki_miyaura()
