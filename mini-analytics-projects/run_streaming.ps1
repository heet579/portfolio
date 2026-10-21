$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
python "$projectRoot\streaming-operations\generate_data.py"
streamlit run "$projectRoot\streaming-operations\app.py"

