@echo off

REM Activate Python virtual environment
if exist "backend\venv\Scripts\activate.bat" (
    call backend\venv\Scripts\activate.bat
) else (
    echo Creating Python virtual environment...
    python -m venv backend\venv
    call backend\venv\Scripts\activate.bat
    cd backend
    pip install -r requirements.txt
    cd ..
)

REM Start the backend server
cd backend
start uvicorn main:app --reload
cd ..