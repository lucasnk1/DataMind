@echo off

REM Install frontend dependencies if needed
if not exist "frontend\node_modules" (
    cd frontend
    npm install
    cd ..
)

REM Start the frontend development server
cd frontend
npm run dev