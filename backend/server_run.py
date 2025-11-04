from main import app
import uvicorn

if __name__ == '__main__':
    # Run the app using the same Python interpreter
    uvicorn.run(app, host='0.0.0.0', port=8000)
