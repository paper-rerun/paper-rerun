#!/bin/bash
set -e
export PATH="/root/.local/bin:$PATH"
cd /mnt/e/Ciencia/noturno/2025-cassol-alphadiv
nice -n 19 uv venv --python 3.11 /root/venv-alphadiv
# requirements.txt pins these; statsmodels is missing from it but plotly's ols trendline needs it
nice -n 19 uv pip install --python /root/venv-alphadiv/bin/python \
  "numpy==1.25.1" "pandas==2.0.3" "plotly==5.15.0" "scipy==1.11.1" "statsmodels==0.14.0"
/root/venv-alphadiv/bin/python -c "import pandas,plotly,statsmodels,numpy,scipy;print(pandas.__version__,plotly.__version__,statsmodels.__version__,numpy.__version__,scipy.__version__)"
