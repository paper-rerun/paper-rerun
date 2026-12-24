#!/bin/bash
# Does cell 18 run in an environment with exactly what requirements.txt asks for?
set -e
export PATH="/root/.local/bin:$PATH"
cd /mnt/e/Ciencia/noturno/2025-cassol-alphadiv
nice -n 19 uv venv --python 3.11 /root/venv-alphadiv-clean >/dev/null
nice -n 19 uv pip install --python /root/venv-alphadiv-clean/bin/python -r repo/requirements.txt >/dev/null
echo "--- installed:"
/root/venv-alphadiv-clean/bin/python -c "import plotly,pandas;print('plotly',plotly.__version__,'pandas',pandas.__version__)"
/root/venv-alphadiv-clean/bin/python -c "import statsmodels" 2>&1 | tail -1
echo "--- cell 18 in that environment:"
cd repo
nice -n 19 /root/venv-alphadiv-clean/bin/python -I -c "
import pandas as pd, plotly.express as px
d = pd.read_csv('alpha_aggregated.tsv', sep='\t', low_memory=False)
px.scatter(d, x='observed_features', y='singles', color='folder', trendline_color_override='red', trendline='ols', height=600, width=800, title='x')
print('cell 18 built the figure with no error')
" 2>&1 | tail -4
