#!/usr/bin/env python3
"""
OLAF Strands REST API Server
FastAPI-based REST service for OLAF Strands agents
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
import uvicorn
import logging
from pathlib import Path
import sys
import json
from datetime import datetime
import asyncio
from concurrent.futures import ThreadPoolExecutor
import uuid
import time

# Import the agent directly
sys.path.append(str(Path(__file__).parent))
from olaf_strands_agent import OLAFStrandsAgent

app = FastAPI(
    title="OLAF Strands REST API",
    description="REST API for OLAF Strands AI agents",
    version="1.0.0"
)

# Enable CORS for web applications
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state for background tasks
background_tasks = {}
executor = ThreadPoolExecutor(max_workers=10)

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Project root detection
def find_project_root():
    """Find the project root containing .olaf"""
    current_dir = Path(__file__).parent
    test_paths = [
        current_dir / "../../../..",
        current_dir.parent.parent.parent.parent,
        Path.cwd(),
    ]
    
    for parent in Path.cwd().parents:
        test_paths.extend([parent, parent / "olaf"])
    
    for test_path in test_paths:
        test_path = test_path.resolve()
        if (test_path / ".olaf").exists():
            return test_path
    
    return Path.cwd()

PROJECT_ROOT = find_project_root()

# Pydantic models for request/response
class ExecuteRequest(BaseModel):
    prompt: str
    service_provider: str = "aws-bedrock"
    model_name: Optional[str] = None
    context: str = ""
    aws_profile: str = "bedrock"

class SpawnRequest(BaseModel):
    prompt: str
    service_provider: str = "aws-bedrock"
    model_name: Optional[str] = None
    context: str = ""
    aws_profile: str = "bedrock"
    task_id: Optional[str] = None

class TaskResponse(BaseModel):
    task_id: str
    status: str
    message: str

class StatusResponse(BaseModel):
    task_id: str
    status: str
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    execution_time: Optional[float] = None
    error: Optional[str] = None

class OutputResponse(BaseModel):
    task_id: str
    status: str
    result: Optional[Dict[str, Any]] = None
    results_files: Optional[List[str]] = None
    main_result: Optional[str] = None
    error: Optional[str] = None


def execute_agent_sync(prompt: str, service_provider: str, model_name: Optional[str], 
                      context: str, aws_profile: str, timestamp: str) -> Dict[str, Any]:
    """Execute agent synchronously"""
    try:
        agent = OLAFStrandsAgent(
            project_root=PROJECT_ROOT,
            service_provider=service_provider,
            model_name=model_name,
            aws_profile=aws_profile,
            logger=logger
        )
        agent.timestamp = timestamp
        
        result = agent.execute_prompt(
            prompt_input=prompt,
            context=context
        )
        
        return {
            'status': 'completed',
            'result': result,
            'timestamp': timestamp
        }
        
    except Exception as e:
        logger.error(f"Agent execution failed: {e}")
        return {
            'status': 'error',
            'error': str(e),
            'timestamp': timestamp
        }


def execute_agent_background(task_id: str, prompt: str, service_provider: str, 
                           model_name: Optional[str], context: str, aws_profile: str, 
                           timestamp: str):
    """Execute agent in background"""
    try:
        background_tasks[task_id]['status'] = 'running'
        background_tasks[task_id]['started_at'] = datetime.now().isoformat()
        
        result = execute_agent_sync(prompt, service_provider, model_name, context, aws_profile, timestamp)
        
        background_tasks[task_id].update({
            'status': result['status'],
            'completed_at': datetime.now().isoformat(),
            'result': result.get('result'),
            'error': result.get('error')
        })
        
    except Exception as e:
        background_tasks[task_id].update({
            'status': 'error',
            'completed_at': datetime.now().isoformat(),
            'error': str(e)
        })


@app.get("/")
async def root():
    """API root endpoint"""
    return {
        "message": "OLAF Strands REST API",
        "version": "1.0.0",
        "endpoints": {
            "execute": "POST /api/v1/execute - Execute prompt synchronously",
            "spawn": "POST /api/v1/spawn - Spawn background task",
            "status": "GET /api/v1/tasks/{task_id}/status - Check task status",
            "output": "GET /api/v1/tasks/{task_id}/output - Get task output",
            "tasks": "GET /api/v1/tasks - List all tasks",
            "health": "GET /api/v1/health - Health check"
        }
    }


@app.get("/api/v1/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "project_root": str(PROJECT_ROOT),
        "active_tasks": len([t for t in background_tasks.values() if t['status'] == 'running'])
    }


@app.post("/api/v1/execute")
async def execute_prompt(request: ExecuteRequest):
    """Execute a prompt synchronously and return results"""
    # Example: 20251109-103512-123 (YYYYMMDD-HHMMSS-mmm)
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")[:-3]
    
    try:
        # Execute in thread pool to avoid blocking
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            executor,
            execute_agent_sync,
            request.prompt,
            request.service_provider,
            request.model_name,
            request.context,
            request.aws_profile,
            timestamp
        )
        
        if result['status'] == 'error':
            raise HTTPException(status_code=500, detail=result['error'])
        
        return {
            "status": "completed",
            "timestamp": timestamp,
            "result": result['result'],
            "execution_info": {
                "service_provider": request.service_provider,
                "model_name": request.model_name or "default",
                "prompt_preview": request.prompt[:100] + "..." if len(request.prompt) > 100 else request.prompt
            }
        }
        
    except Exception as e:
        logger.error(f"Execute endpoint error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/spawn")
async def spawn_task(request: SpawnRequest):
    """Spawn a background task"""
    # Example: 20251109-103512-123 (YYYYMMDD-HHMMSS-mmm)
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")[:-3]
    
    task_id = request.task_id or f"{timestamp}-{str(uuid.uuid4())[:8]}"
    
    # Initialize task record
    background_tasks[task_id] = {
        'task_id': task_id,
        'status': 'queued',
        'created_at': datetime.now().isoformat(),
        'prompt': request.prompt[:200] + "..." if len(request.prompt) > 200 else request.prompt,
        'service_provider': request.service_provider,
        'model_name': request.model_name,
        'timestamp': timestamp
    }
    
    try:
        # Submit to thread pool
        executor.submit(
            execute_agent_background,
            task_id,
            request.prompt,
            request.service_provider,
            request.model_name,
            request.context,
            request.aws_profile,
            timestamp
        )
        
        return TaskResponse(
            task_id=task_id,
            status="spawned",
            message=f"Task {task_id} spawned successfully"
        )
        
    except Exception as e:
        logger.error(f"Spawn endpoint error: {e}")
        background_tasks[task_id]['status'] = 'error'
        background_tasks[task_id]['error'] = str(e)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/tasks/{task_id}/status")
async def get_task_status(task_id: str):
    """Get status of a background task"""
    if task_id not in background_tasks:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    
    task = background_tasks[task_id]
    
    return StatusResponse(
        task_id=task_id,
        status=task['status'],
        started_at=task.get('started_at'),
        completed_at=task.get('completed_at'),
        error=task.get('error')
    )


@app.get("/api/v1/tasks/{task_id}/output")
async def get_task_output(task_id: str):
    """Get output from a completed task"""
    if task_id not in background_tasks:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    
    task = background_tasks[task_id]
    
    if task['status'] == 'running' or task['status'] == 'queued':
        raise HTTPException(status_code=409, detail=f"Task {task_id} is still {task['status']}")
    
    # Look for output files
    results_files = []
    main_result = None
    
    try:
        timestamp = task.get('timestamp', '')
        if timestamp:
            findings_dir = PROJECT_ROOT / '.olaf' / 'work' / 'staging'
            if findings_dir.exists():
                results_files = [str(f) for f in findings_dir.glob(f"*{timestamp}*")]
                
                # Try to read main result
                for file_path in results_files:
                    file = Path(file_path)
                    if 'results' in file.name and file.suffix == '.md':
                        try:
                            with open(file, 'r', encoding='utf-8') as f:
                                main_result = f.read()
                            break
                        except Exception as e:
                            logger.warning(f"Could not read result file {file}: {e}")
    
    except Exception as e:
        logger.warning(f"Error looking for result files: {e}")
    
    return OutputResponse(
        task_id=task_id,
        status=task['status'],
        result=task.get('result'),
        results_files=results_files,
        main_result=main_result,
        error=task.get('error')
    )


@app.get("/api/v1/tasks")
async def list_tasks():
    """List all tasks"""
    tasks = []
    for task_id, task_info in background_tasks.items():
        tasks.append({
            'task_id': task_id,
            'status': task_info['status'],
            'created_at': task_info.get('created_at'),
            'started_at': task_info.get('started_at'),
            'completed_at': task_info.get('completed_at'),
            'prompt_preview': task_info.get('prompt', '')[:100] + "..." if len(task_info.get('prompt', '')) > 100 else task_info.get('prompt', '')
        })
    
    return {
        "tasks": tasks,
        "total": len(tasks),
        "running": len([t for t in background_tasks.values() if t['status'] == 'running']),
        "completed": len([t for t in background_tasks.values() if t['status'] == 'completed']),
        "failed": len([t for t in background_tasks.values() if t['status'] == 'error'])
    }


@app.delete("/api/v1/tasks/{task_id}")
async def cancel_task(task_id: str):
    """Cancel/delete a task"""
    if task_id not in background_tasks:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    
    # Note: Canceling running threads is complex in Python
    # For now, just mark as cancelled and remove from tracking
    task = background_tasks[task_id]
    
    if task['status'] == 'running':
        task['status'] = 'cancelled'
        task['completed_at'] = datetime.now().isoformat()
    
    del background_tasks[task_id]
    
    return {"message": f"Task {task_id} removed"}

@app.post("/api/v1/tasks/{task_id}/kill")
async def kill_task(task_id: str):
    """Force kill/terminate a running task (equivalent to wrapper --kill)"""
    if task_id not in background_tasks:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    
    task = background_tasks[task_id]
    
    if task['status'] != 'running':
        raise HTTPException(status_code=409, detail=f"Task {task_id} is not running")
    
    try:
        # Attempt to cancel the future if possible
        future = task.get('future')
        if future and not future.done():
            future.cancel()
        
        # Mark as killed
        task['status'] = 'killed'
        task['completed_at'] = datetime.now().isoformat()
        task['error'] = 'Task was forcibly terminated'
        
        return {
            "message": f"Task {task_id} killed successfully",
            "task_id": task_id,
            "status": "killed"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to kill task: {str(e)}")

@app.post("/api/v1/tasks/{task_id}/wait")
async def wait_for_task(task_id: str, max_wait: int = 300, check_interval: int = 5):
    """Wait for a task to complete (equivalent to wrapper --wait)"""
    if task_id not in background_tasks:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    
    task = background_tasks[task_id]
    start_time = time.time()
    
    while task['status'] == 'running' and (time.time() - start_time) < max_wait:
        await asyncio.sleep(check_interval)
    
    if task['status'] == 'running':
        return {
            "task_id": task_id,
            "status": "timeout",
            "message": f"Task did not complete within {max_wait} seconds",
            "waited_time": time.time() - start_time
        }
    else:
        # Get the full output
        output_response = await get_task_output(task_id)
        return {
            "task_id": task_id,
            "status": task['status'],
            "message": "Task completed",
            "waited_time": time.time() - start_time,
            "output": output_response
        }


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="OLAF Strands REST API Server")
    parser.add_argument("--host", default="127.0.0.1", help="Host to bind to")
    parser.add_argument("--port", default=8000, type=int, help="Port to bind to")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload for development")
    
    args = parser.parse_args()
    
    print("🚀 Starting OLAF Strands REST API Server")
    print(f"📍 URL: http://{args.host}:{args.port}")
    print(f"📁 Project Root: {PROJECT_ROOT}")
    print(f"📖 API Docs: http://{args.host}:{args.port}/docs")
    print(f"🔄 Auto-reload: {args.reload}")
    
    uvicorn.run(
        "olaf_strands_rest_api:app",
        host=args.host,
        port=args.port,
        reload=args.reload
    )