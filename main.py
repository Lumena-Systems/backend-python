from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from datetime import datetime
import os
from dotenv import load_dotenv

from routes import products, orders, admin, reports
from db.database import engine, SessionLocal
from db import models

load_dotenv()

# Create database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="E-commerce Backend API")

PORT = int(os.getenv('PORT', 3000))

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check
@app.get('/health')
async def health_check():
    return {
        'status': 'ok',
        'timestamp': datetime.utcnow().isoformat()
    }


# Routes
app.include_router(products.router, prefix='/products', tags=['products'])
app.include_router(orders.router, prefix='/orders', tags=['orders'])
app.include_router(admin.router, prefix='/admin', tags=['admin'])
app.include_router(reports.router, prefix='/reports', tags=['reports'])


# 404 handler
@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    return JSONResponse(
        status_code=404,
        content={'error': 'Route not found'}
    )


if __name__ == '__main__':
    import uvicorn
    
    print(f"Server running on http://localhost:{PORT}")
    print(f"Environment: {os.getenv('ENVIRONMENT', 'development')}")
    print(f"Database: {os.getenv('DATABASE_URL', 'sqlite:///./ecommerce.db')}")
    
    # Automatic port fallback handled by uvicorn
    try:
        uvicorn.run(app, host='0.0.0.0', port=PORT)
    except OSError as e:
        if e.errno == 48:  # Address already in use
            print(f"Port {PORT} is in use, trying port {PORT + 1}...")
            uvicorn.run(app, host='0.0.0.0', port=PORT + 1)
        else:
            raise

