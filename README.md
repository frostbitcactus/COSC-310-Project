# COSC-310-Project

# Install Instructions:

First clone the COSC-310-Project Repository:

git clone https://github.com/frostbitcactus/COSC-310-Project.git

Then navigate to your cloned repository

cd path\to\your\project
    
# Activation Instructions:

Once in the cloned repository, activate your virtual environment (.venv):

python -m venv .venv

.venv\Scripts\Activate.ps1  // Windows (Powershell)
--------------------------------------------------------------------------------------------
python3 -m venv .venv

source .venv/bin/activate   // Mac or Linux

# Running the Application:

Install all required packages from *requirements.txt*:

pip install -r requirements.txt

To run the application input the following into your terminal:

uvicorn app.main:app --reload

The application will run at: http://127.0.0.1:8000