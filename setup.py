#!/usr/bin/env python3
"""
Setup script for the Latency-Aware Load Balancer project
Creates necessary directories and checks dependencies
"""

import os
import sys
import subprocess
from pathlib import Path

def run_command(cmd, cwd=None):
    """Run a command and return success status"""
    try:
        result = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ is required")
        return False
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    return True

def setup_directories():
    """Create necessary directories"""
    dirs = [
        "backend",
        "frontend",
        "trained_models",
        "backend/.venv"
    ]
    
    for dir_path in dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created directory: {dir_path}")

def setup_backend():
    """Setup backend environment and dependencies"""
    print("\n🔧 Setting up backend...")
    
    # Check if virtual environment exists
    venv_path = Path("backend/.venv")
    if not venv_path.exists():
        print("Creating Python virtual environment...")
        success, stdout, stderr = run_command("python -m venv .venv", cwd="backend")
        if not success:
            print(f"❌ Failed to create virtual environment: {stderr}")
            return False
        print("✅ Virtual environment created")
    
    # Install dependencies
    print("Installing Python dependencies...")
    pip_cmd = ".venv/Scripts/pip" if os.name == 'nt' else ".venv/bin/pip"
    success, stdout, stderr = run_command(f"{pip_cmd} install -r requirements.txt", cwd="backend")
    if not success:
        print(f"❌ Failed to install dependencies: {stderr}")
        return False
    print("✅ Python dependencies installed")
    
    return True

def setup_frontend():
    """Setup frontend dependencies"""
    print("\n🔧 Setting up frontend...")
    
    # Check if node_modules exists
    if not Path("frontend/node_modules").exists():
        print("Installing Node.js dependencies...")
        success, stdout, stderr = run_command("npm install", cwd="frontend")
        if not success:
            print(f"❌ Failed to install frontend dependencies: {stderr}")
            return False
        print("✅ Frontend dependencies installed")
    else:
        print("✅ Frontend dependencies already installed")
    
    return True

def check_trained_models():
    """Check if trained models exist"""
    models_dir = Path("trained_models")
    model_files = list(models_dir.glob("*_model.zip"))
    
    if not model_files:
        print("⚠️  No trained RL models found in trained_models/")
        print("   The simulator will use heuristic policies instead")
        print("   To train models, run: python train.py")
    else:
        print(f"✅ Found {len(model_files)} trained models:")
        for model_file in model_files:
            print(f"   - {model_file.name}")

def create_env_files():
    """Create environment configuration files"""
    # Frontend .env
    frontend_env = Path("frontend/.env")
    if not frontend_env.exists():
        with open(frontend_env, 'w') as f:
            f.write("VITE_API_BASE_URL=http://localhost:5000\n")
        print("✅ Created frontend/.env")
    
    # Backend .env
    backend_env = Path("backend/.env")
    if not backend_env.exists():
        with open(backend_env, 'w') as f:
            f.write("FLASK_ENV=development\n")
            f.write("FLASK_DEBUG=True\n")
        print("✅ Created backend/.env")

def main():
    """Main setup function"""
    print("🚀 Setting up Latency-Aware Load Balancer Project")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Setup directories
    setup_directories()
    
    # Setup backend
    if not setup_backend():
        print("❌ Backend setup failed")
        sys.exit(1)
    
    # Setup frontend
    if not setup_frontend():
        print("❌ Frontend setup failed")
        sys.exit(1)
    
    # Check trained models
    check_trained_models()
    
    # Create environment files
    create_env_files()
    
    print("\n🎉 Setup complete!")
    print("\n📋 Next steps:")
    print("1. Start the backend:")
    print("   cd backend")
    print("   .venv\\Scripts\\activate  # Windows")
    print("   python sim_server.py")
    print("\n2. Start the frontend (in a new terminal):")
    print("   cd frontend")
    print("   npm run dev")
    print("\n3. Open http://localhost:5173 in your browser")
    print("\n4. (Optional) Train RL models:")
    print("   python train.py")

if __name__ == "__main__":
    main()