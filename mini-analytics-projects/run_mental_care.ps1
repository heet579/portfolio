$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
python "$projectRoot\mental-care-analytics\generate_data.py"
streamlit run "$projectRoot\mental-care-analytics\app.py"

