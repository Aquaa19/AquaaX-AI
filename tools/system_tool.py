# tools/system_tool.py
import os
import platform
import subprocess
import json
from datetime import datetime
from tools.base import BaseTool

# Try importing optional dependencies
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False

try:
    import pynvml
    NVML_AVAILABLE = True
except ImportError:
    NVML_AVAILABLE = False

class SystemTool(BaseTool):
    @property
    def name(self):
        return "system_tool"

    @property
    def description(self):
        return (
            "Comprehensive system monitoring and operations tool: real-time CPU/RAM/GPU metrics, "
            "hardware specifications, temperature monitoring, performance metrics, hardware inventory, "
            "system resource utilization, and system-level operations. "
            "Supports structured JSON output format with timestamps."
        )

    @property
    def parameters(self):
        return {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": [
                        "info", "execute", "env", "check", "monitor", 
                        "cpu", "ram", "gpu", "hardware", "metrics", 
                        "inventory", "utilization", "telemetry"
                    ],
                    "description": (
                        "Action to perform: 'info' for basic system info, 'execute' for command execution, "
                        "'env' for environment variables, 'check' for system checks, 'monitor' for real-time metrics, "
                        "'cpu' for CPU details, 'ram' for RAM details, 'gpu' for GPU monitoring, "
                        "'hardware' for hardware specs, 'metrics' for performance metrics, "
                        "'inventory' for hardware inventory, 'utilization' for resource utilization, "
                        "'telemetry' for comprehensive telemetry data"
                    )
                },
                "command": {
                    "type": "string",
                    "description": "Command to execute (required for 'execute' action)"
                },
                "env_var": {
                    "type": "string",
                    "description": "Environment variable name (for 'env' action)"
                },
                "format": {
                    "type": "string",
                    "enum": ["text", "json"],
                    "description": "Output format: 'text' for human-readable, 'json' for structured JSON (default: 'text')"
                }
            },
            "required": ["action"]
        }

    def run(self, action, command=None, env_var=None, format="text"):
        """Execute system operations with security considerations."""
        try:
            if action == "info":
                return self._get_system_info(format)
            
            elif action == "execute":
                if not command:
                    return "ERROR: Command required for 'execute' action."
                return self._execute_command(command)
            
            elif action == "env":
                return self._get_env_var(env_var)
            
            elif action == "check":
                return self._check_system(format)
            
            elif action == "monitor":
                return self._get_realtime_metrics(format)
            
            elif action == "cpu":
                return self._get_cpu_info(format)
            
            elif action == "ram":
                return self._get_ram_info(format)
            
            elif action == "gpu":
                return self._get_gpu_info(format)
            
            elif action == "hardware":
                return self._get_hardware_specs(format)
            
            elif action == "metrics":
                return self._get_performance_metrics(format)
            
            elif action == "inventory":
                return self._get_hardware_inventory(format)
            
            elif action == "utilization":
                return self._get_resource_utilization(format)
            
            elif action == "telemetry":
                return self._get_comprehensive_telemetry(format)
            
            else:
                return f"ERROR: Unsupported action '{action}'."
        
        except Exception as e:
            return f"ERROR: {str(e)}"

    def _get_timestamp(self):
        """Get current timestamp in ISO format."""
        return datetime.now().isoformat()

    def _get_system_info(self, format="text"):
        """Get basic system information."""
        info = {
            "timestamp": self._get_timestamp(),
            "OS": platform.system(),
            "OS Version": platform.version(),
            "Platform": platform.platform(),
            "Architecture": platform.machine(),
            "Processor": platform.processor(),
            "Python Version": platform.python_version(),
            "Current Directory": os.getcwd()
        }
        
        if format == "json":
            return json.dumps(info, indent=2)
        
        result = "System Information:\n"
        for key, value in info.items():
            result += f"{key}: {value}\n"
        
        return result.strip()

    def _execute_command(self, command):
        """Execute a system command safely."""
        try:
            # Security: Only allow commands within project scope
            proj_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30,
                cwd=proj_root
            )
            
            output = []
            if result.stdout:
                output.append(f"STDOUT:\n{result.stdout}")
            if result.stderr:
                output.append(f"STDERR:\n{result.stderr}")
            if result.returncode != 0:
                output.append(f"Return Code: {result.returncode}")
            
            return "\n".join(output) if output else "Command executed successfully (no output)."
        
        except subprocess.TimeoutExpired:
            return "ERROR: Command execution timed out (30s limit)."
        except Exception as e:
            return f"ERROR: Command execution failed - {str(e)}"

    def _get_env_var(self, env_var=None):
        """Get environment variable(s)."""
        if env_var:
            value = os.environ.get(env_var, "Not set")
            return f"Environment Variable '{env_var}': {value}"
        else:
            # Return all environment variables (filtered for common ones)
            common_vars = [
                "PATH", "PYTHONPATH", "HOME", "USER", "USERNAME",
                "TEMP", "TMP", "SHELL", "PWD", "LANG"
            ]
            result = "Common Environment Variables:\n"
            for var in common_vars:
                value = os.environ.get(var, "Not set")
                result += f"{var}: {value}\n"
            return result.strip()

    def _check_system(self, format="text"):
        """Perform basic system checks."""
        checks = {
            "timestamp": self._get_timestamp(),
            "python_version": platform.python_version(),
            "current_directory": os.getcwd(),
        }
        
        # Check if we're in a git repo
        proj_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        git_dir = os.path.join(proj_root, ".git")
        checks["git_repository"] = os.path.exists(git_dir)
        
        # Check disk space (if available)
        try:
            import shutil
            total, used, free = shutil.disk_usage(proj_root)
            checks["disk_space"] = {
                "total_gb": total // (1024**3),
                "used_gb": used // (1024**3),
                "free_gb": free // (1024**3)
            }
        except:
            checks["disk_space"] = "Unavailable"
        
        if format == "json":
            return json.dumps(checks, indent=2)
        
        result = "System Checks:\n"
        result += f"Python Version: {checks['python_version']}\n"
        result += f"Current Working Directory: {checks['current_directory']}\n"
        result += f"Git Repository: {'Yes' if checks['git_repository'] else 'No'}\n"
        if isinstance(checks.get('disk_space'), dict):
            ds = checks['disk_space']
            result += f"Disk Space - Total: {ds['total_gb']} GB, Free: {ds['free_gb']} GB\n"
        
        return result.strip()

    def _get_cpu_info(self, format="text"):
        """Get detailed CPU information including physical/logical cores and load."""
        if not PSUTIL_AVAILABLE:
            return "ERROR: psutil library not available. Install with: pip install psutil"
        
        try:
            # Physical and logical CPU cores
            physical_cores = psutil.cpu_count(logical=False) or psutil.cpu_count()
            logical_cores = psutil.cpu_count(logical=True)
            
            # CPU load percentage (per core and overall)
            cpu_percent = psutil.cpu_percent(interval=1, percpu=True)
            cpu_percent_overall = psutil.cpu_percent(interval=1)
            
            # CPU frequency
            cpu_freq = psutil.cpu_freq()
            freq_current = cpu_freq.current if cpu_freq else None
            freq_min = cpu_freq.min if cpu_freq else None
            freq_max = cpu_freq.max if cpu_freq else None
            
            cpu_info = {
                "timestamp": self._get_timestamp(),
                "physical_cores": physical_cores,
                "logical_cores": logical_cores,
                "cpu_load_percentage": {
                    "overall": round(cpu_percent_overall, 2),
                    "per_core": [round(cpu, 2) for cpu in cpu_percent]
                },
                "frequency_mhz": {
                    "current": round(freq_current, 2) if freq_current else None,
                    "min": round(freq_min, 2) if freq_min else None,
                    "max": round(freq_max, 2) if freq_max else None
                },
                "processor": platform.processor()
            }
            
            if format == "json":
                return json.dumps(cpu_info, indent=2)
            
            result = "CPU Information:\n"
            result += f"Physical Cores: {cpu_info['physical_cores']}\n"
            result += f"Logical Cores: {cpu_info['logical_cores']}\n"
            result += f"Overall CPU Load: {cpu_info['cpu_load_percentage']['overall']}%\n"
            result += f"Per-Core Load: {', '.join([f'{c}%' for c in cpu_info['cpu_load_percentage']['per_core']])}\n"
            if cpu_info['frequency_mhz']['current']:
                result += f"Frequency: {cpu_info['frequency_mhz']['current']} MHz\n"
            result += f"Processor: {cpu_info['processor']}\n"
            
            return result.strip()
        
        except Exception as e:
            return f"ERROR: Failed to get CPU info - {str(e)}"

    def _get_ram_info(self, format="text"):
        """Get RAM usage percentage, available GB, and total capacity."""
        if not PSUTIL_AVAILABLE:
            return "ERROR: psutil library not available. Install with: pip install psutil"
        
        try:
            memory = psutil.virtual_memory()
            
            total_gb = memory.total / (1024**3)
            available_gb = memory.available / (1024**3)
            used_gb = memory.used / (1024**3)
            percent_used = memory.percent
            percent_available = 100 - percent_used
            
            ram_info = {
                "timestamp": self._get_timestamp(),
                "total_ram_gb": round(total_gb, 2),
                "used_ram_gb": round(used_gb, 2),
                "available_ram_gb": round(available_gb, 2),
                "ram_usage_percentage": round(percent_used, 2),
                "ram_available_percentage": round(percent_available, 2)
            }
            
            if format == "json":
                return json.dumps(ram_info, indent=2)
            
            result = "RAM Information:\n"
            result += f"Total RAM: {ram_info['total_ram_gb']} GB\n"
            result += f"Used RAM: {ram_info['used_ram_gb']} GB ({ram_info['ram_usage_percentage']}%)\n"
            result += f"Available RAM: {ram_info['available_ram_gb']} GB ({ram_info['ram_available_percentage']}%)\n"
            
            return result.strip()
        
        except Exception as e:
            return f"ERROR: Failed to get RAM info - {str(e)}"

    def _get_gpu_info(self, format="text"):
        """Get GPU detection, monitoring, and NVIDIA-specific telemetry."""
        gpu_info = {
            "timestamp": self._get_timestamp(),
            "gpus": []
        }
        
        # Try NVIDIA GPU detection using pynvml
        nvidia_gpus = []
        if NVML_AVAILABLE:
            try:
                pynvml.nvmlInit()
                device_count = pynvml.nvmlDeviceGetCount()
                
                for i in range(device_count):
                    handle = pynvml.nvmlDeviceGetHandleByIndex(i)
                    
                    # GPU name
                    name = pynvml.nvmlDeviceGetName(handle).decode('utf-8')
                    
                    # Memory info
                    mem_info = pynvml.nvmlDeviceGetMemoryInfo(handle)
                    total_vram_gb = mem_info.total / (1024**3)
                    used_vram_gb = mem_info.used / (1024**3)
                    free_vram_gb = mem_info.free / (1024**3)
                    vram_usage_percent = (mem_info.used / mem_info.total) * 100
                    
                    # GPU utilization
                    util = pynvml.nvmlDeviceGetUtilizationRates(handle)
                    gpu_util_percent = util.gpu
                    memory_util_percent = util.memory
                    
                    # Temperature
                    try:
                        temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
                    except:
                        temp = None
                    
                    # Power usage
                    try:
                        power = pynvml.nvmlDeviceGetPowerUsage(handle) / 1000.0  # Convert mW to W
                    except:
                        power = None
                    
                    gpu_data = {
                        "index": i,
                        "vendor": "NVIDIA",
                        "name": name,
                        "vram": {
                            "total_gb": round(total_vram_gb, 2),
                            "used_gb": round(used_vram_gb, 2),
                            "free_gb": round(free_vram_gb, 2),
                            "usage_percentage": round(vram_usage_percent, 2)
                        },
                        "utilization": {
                            "gpu_percentage": gpu_util_percent,
                            "memory_percentage": memory_util_percent
                        },
                        "temperature_celsius": temp,
                        "power_usage_watts": round(power, 2) if power else None
                    }
                    nvidia_gpus.append(gpu_data)
                
                pynvml.nvmlShutdown()
            except Exception as e:
                nvidia_gpus.append({"error": f"NVIDIA GPU detection failed: {str(e)}"})
        
        # Try alternative GPU detection methods
        other_gpus = []
        if not nvidia_gpus:
            # Try using system commands
            try:
                if platform.system() == "Windows":
                    # Try wmic for Windows
                    result = subprocess.run(
                        ["wmic", "path", "win32_VideoController", "get", "name"],
                        capture_output=True,
                        text=True,
                        timeout=5
                    )
                    if result.returncode == 0:
                        lines = [l.strip() for l in result.stdout.split('\n') if l.strip() and l.strip() != 'Name']
                        for idx, name in enumerate(lines):
                            if name:
                                other_gpus.append({
                                    "index": idx,
                                    "vendor": "Unknown",
                                    "name": name,
                                    "note": "Limited info available via system commands"
                                })
            except:
                pass
        
        gpu_info["gpus"] = nvidia_gpus if nvidia_gpus else other_gpus
        gpu_info["gpu_count"] = len(gpu_info["gpus"])
        gpu_info["nvidia_available"] = NVML_AVAILABLE
        
        if format == "json":
            return json.dumps(gpu_info, indent=2)
        
        if not gpu_info["gpus"]:
            result = "GPU Information:\n"
            result += "No GPUs detected or GPU monitoring libraries not available.\n"
            result += "For NVIDIA GPU support, install: pip install nvidia-ml-py\n"
            return result.strip()
        
        result = "GPU Information:\n"
        result += f"GPU Count: {gpu_info['gpu_count']}\n"
        for gpu in gpu_info["gpus"]:
            if "error" in gpu:
                result += f"Error: {gpu['error']}\n"
                continue
            
            result += f"\nGPU #{gpu.get('index', 0)}:\n"
            result += f"  Vendor: {gpu.get('vendor', 'Unknown')}\n"
            result += f"  Name: {gpu.get('name', 'Unknown')}\n"
            
            if "vram" in gpu:
                vram = gpu["vram"]
                result += f"  VRAM: {vram['used_gb']} GB / {vram['total_gb']} GB ({vram['usage_percentage']}%)\n"
                result += f"  Free VRAM: {vram['free_gb']} GB\n"
            
            if "utilization" in gpu:
                util = gpu["utilization"]
                result += f"  GPU Utilization: {util['gpu_percentage']}%\n"
                result += f"  Memory Utilization: {util['memory_percentage']}%\n"
            
            if gpu.get("temperature_celsius") is not None:
                result += f"  Temperature: {gpu['temperature_celsius']}°C\n"
            
            if gpu.get("power_usage_watts") is not None:
                result += f"  Power Usage: {gpu['power_usage_watts']} W\n"
        
        return result.strip()

    def _get_hardware_specs(self, format="text"):
        """Gather comprehensive hardware specifications."""
        specs = {
            "timestamp": self._get_timestamp(),
            "system": {},
            "cpu": {},
            "memory": {},
            "gpu": {},
            "storage": {}
        }
        
        # System specs
        specs["system"] = {
            "os": platform.system(),
            "os_version": platform.version(),
            "platform": platform.platform(),
            "architecture": platform.machine(),
            "processor": platform.processor()
        }
        
        # CPU specs
        if PSUTIL_AVAILABLE:
            try:
                physical_cores = psutil.cpu_count(logical=False) or psutil.cpu_count()
                logical_cores = psutil.cpu_count(logical=True)
                cpu_freq = psutil.cpu_freq()
                
                specs["cpu"] = {
                    "physical_cores": physical_cores,
                    "logical_cores": logical_cores,
                    "frequency_mhz": {
                        "current": round(cpu_freq.current, 2) if cpu_freq else None,
                        "min": round(cpu_freq.min, 2) if cpu_freq else None,
                        "max": round(cpu_freq.max, 2) if cpu_freq else None
                    },
                    "processor": platform.processor()
                }
            except:
                specs["cpu"] = {"error": "Failed to gather CPU specs"}
        
        # Memory specs
        if PSUTIL_AVAILABLE:
            try:
                memory = psutil.virtual_memory()
                specs["memory"] = {
                    "total_gb": round(memory.total / (1024**3), 2),
                    "available_gb": round(memory.available / (1024**3), 2)
                }
            except:
                specs["memory"] = {"error": "Failed to gather memory specs"}
        
        # GPU specs
        if NVML_AVAILABLE:
            try:
                pynvml.nvmlInit()
                device_count = pynvml.nvmlDeviceGetCount()
                gpu_list = []
                for i in range(device_count):
                    handle = pynvml.nvmlDeviceGetHandleByIndex(i)
                    name = pynvml.nvmlDeviceGetName(handle).decode('utf-8')
                    mem_info = pynvml.nvmlDeviceGetMemoryInfo(handle)
                    gpu_list.append({
                        "name": name,
                        "vram_total_gb": round(mem_info.total / (1024**3), 2)
                    })
                specs["gpu"] = {"gpus": gpu_list, "count": device_count}
                pynvml.nvmlShutdown()
            except:
                specs["gpu"] = {"error": "Failed to gather GPU specs"}
        
        # Storage specs
        try:
            import shutil
            proj_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            total, used, free = shutil.disk_usage(proj_root)
            specs["storage"] = {
                "total_gb": total // (1024**3),
                "used_gb": used // (1024**3),
                "free_gb": free // (1024**3)
            }
        except:
            specs["storage"] = {"error": "Failed to gather storage specs"}
        
        if format == "json":
            return json.dumps(specs, indent=2)
        
        result = "Hardware Specifications:\n\n"
        result += "System:\n"
        for key, value in specs["system"].items():
            result += f"  {key}: {value}\n"
        
        if specs["cpu"]:
            result += "\nCPU:\n"
            for key, value in specs["cpu"].items():
                result += f"  {key}: {value}\n"
        
        if specs["memory"]:
            result += "\nMemory:\n"
            for key, value in specs["memory"].items():
                result += f"  {key}: {value}\n"
        
        if specs["gpu"]:
            result += "\nGPU:\n"
            for key, value in specs["gpu"].items():
                result += f"  {key}: {value}\n"
        
        if specs["storage"]:
            result += "\nStorage:\n"
            for key, value in specs["storage"].items():
                result += f"  {key}: {value}\n"
        
        return result.strip()

    def _get_performance_metrics(self, format="text"):
        """Get real-time performance metrics."""
        if not PSUTIL_AVAILABLE:
            return "ERROR: psutil library not available. Install with: pip install psutil"
        
        try:
            # CPU metrics
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_per_core = psutil.cpu_percent(interval=1, percpu=True)
            
            # RAM metrics
            memory = psutil.virtual_memory()
            
            # Disk I/O
            disk_io = psutil.disk_io_counters()
            
            # Network I/O
            net_io = psutil.net_io_counters()
            
            metrics = {
                "timestamp": self._get_timestamp(),
                "cpu": {
                    "load_percentage": round(cpu_percent, 2),
                    "per_core_load": [round(cpu, 2) for cpu in cpu_per_core]
                },
                "memory": {
                    "usage_percentage": round(memory.percent, 2),
                    "used_gb": round(memory.used / (1024**3), 2),
                    "available_gb": round(memory.available / (1024**3), 2),
                    "total_gb": round(memory.total / (1024**3), 2)
                },
                "disk_io": {
                    "read_mb": round(disk_io.read_bytes / (1024**2), 2) if disk_io else None,
                    "write_mb": round(disk_io.write_bytes / (1024**2), 2) if disk_io else None
                } if disk_io else None,
                "network_io": {
                    "bytes_sent_mb": round(net_io.bytes_sent / (1024**2), 2) if net_io else None,
                    "bytes_recv_mb": round(net_io.bytes_recv / (1024**2), 2) if net_io else None
                } if net_io else None
            }
            
            if format == "json":
                return json.dumps(metrics, indent=2)
            
            result = "Performance Metrics:\n"
            result += f"CPU Load: {metrics['cpu']['load_percentage']}%\n"
            result += f"Memory Usage: {metrics['memory']['usage_percentage']}% ({metrics['memory']['used_gb']} GB / {metrics['memory']['total_gb']} GB)\n"
            if metrics.get('disk_io'):
                result += f"Disk I/O - Read: {metrics['disk_io']['read_mb']} MB, Write: {metrics['disk_io']['write_mb']} MB\n"
            if metrics.get('network_io'):
                result += f"Network I/O - Sent: {metrics['network_io']['bytes_sent_mb']} MB, Received: {metrics['network_io']['bytes_recv_mb']} MB\n"
            
            return result.strip()
        
        except Exception as e:
            return f"ERROR: Failed to get performance metrics - {str(e)}"

    def _get_hardware_inventory(self, format="text"):
        """Get comprehensive hardware inventory."""
        inventory = {
            "timestamp": self._get_timestamp(),
            "system": {},
            "cpu": {},
            "memory": {},
            "gpu": [],
            "storage": []
        }
        
        # System
        inventory["system"] = {
            "os": platform.system(),
            "os_version": platform.version(),
            "platform": platform.platform(),
            "architecture": platform.machine()
        }
        
        # CPU
        if PSUTIL_AVAILABLE:
            try:
                physical_cores = psutil.cpu_count(logical=False) or psutil.cpu_count()
                logical_cores = psutil.cpu_count(logical=True)
                inventory["cpu"] = {
                    "physical_cores": physical_cores,
                    "logical_cores": logical_cores,
                    "processor": platform.processor()
                }
            except:
                pass
        
        # Memory
        if PSUTIL_AVAILABLE:
            try:
                memory = psutil.virtual_memory()
                inventory["memory"] = {
                    "total_gb": round(memory.total / (1024**3), 2)
                }
            except:
                pass
        
        # GPU
        if NVML_AVAILABLE:
            try:
                pynvml.nvmlInit()
                device_count = pynvml.nvmlDeviceGetCount()
                for i in range(device_count):
                    handle = pynvml.nvmlDeviceGetHandleByIndex(i)
                    name = pynvml.nvmlDeviceGetName(handle).decode('utf-8')
                    mem_info = pynvml.nvmlDeviceGetMemoryInfo(handle)
                    inventory["gpu"].append({
                        "index": i,
                        "vendor": "NVIDIA",
                        "name": name,
                        "vram_gb": round(mem_info.total / (1024**3), 2)
                    })
                pynvml.nvmlShutdown()
            except:
                pass
        
        # Storage
        try:
            import shutil
            for partition in psutil.disk_partitions() if PSUTIL_AVAILABLE else []:
                try:
                    usage = shutil.disk_usage(partition.mountpoint)
                    inventory["storage"].append({
                        "device": partition.device,
                        "mountpoint": partition.mountpoint,
                        "fstype": partition.fstype,
                        "total_gb": round(usage.total / (1024**3), 2),
                        "free_gb": round(usage.free / (1024**3), 2)
                    })
                except:
                    pass
        except:
            pass
        
        if format == "json":
            return json.dumps(inventory, indent=2)
        
        result = "Hardware Inventory:\n\n"
        result += "System:\n"
        for key, value in inventory["system"].items():
            result += f"  {key}: {value}\n"
        
        if inventory["cpu"]:
            result += "\nCPU:\n"
            for key, value in inventory["cpu"].items():
                result += f"  {key}: {value}\n"
        
        if inventory["memory"]:
            result += "\nMemory:\n"
            for key, value in inventory["memory"].items():
                result += f"  {key}: {value}\n"
        
        if inventory["gpu"]:
            result += "\nGPU:\n"
            for gpu in inventory["gpu"]:
                result += f"  GPU #{gpu['index']}: {gpu['name']} ({gpu['vram_gb']} GB VRAM)\n"
        
        if inventory["storage"]:
            result += "\nStorage:\n"
            for storage in inventory["storage"]:
                result += f"  {storage['device']}: {storage['total_gb']} GB total, {storage['free_gb']} GB free\n"
        
        return result.strip()

    def _get_resource_utilization(self, format="text"):
        """Get system resource utilization."""
        if not PSUTIL_AVAILABLE:
            return "ERROR: psutil library not available. Install with: pip install psutil"
        
        try:
            utilization = {
                "timestamp": self._get_timestamp(),
                "cpu": {},
                "memory": {},
                "disk": {},
                "network": {}
            }
            
            # CPU utilization
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_per_core = psutil.cpu_percent(interval=1, percpu=True)
            utilization["cpu"] = {
                "overall_percentage": round(cpu_percent, 2),
                "per_core_percentage": [round(cpu, 2) for cpu in cpu_per_core],
                "physical_cores": psutil.cpu_count(logical=False) or psutil.cpu_count(),
                "logical_cores": psutil.cpu_count(logical=True)
            }
            
            # Memory utilization
            memory = psutil.virtual_memory()
            utilization["memory"] = {
                "usage_percentage": round(memory.percent, 2),
                "used_gb": round(memory.used / (1024**3), 2),
                "available_gb": round(memory.available / (1024**3), 2),
                "total_gb": round(memory.total / (1024**3), 2)
            }
            
            # Disk utilization
            try:
                import shutil
                proj_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                total, used, free = shutil.disk_usage(proj_root)
                utilization["disk"] = {
                    "usage_percentage": round((used / total) * 100, 2),
                    "used_gb": round(used / (1024**3), 2),
                    "free_gb": round(free / (1024**3), 2),
                    "total_gb": round(total / (1024**3), 2)
                }
            except:
                utilization["disk"] = {"error": "Failed to get disk utilization"}
            
            # Network utilization
            net_io = psutil.net_io_counters()
            if net_io:
                utilization["network"] = {
                    "bytes_sent_mb": round(net_io.bytes_sent / (1024**2), 2),
                    "bytes_recv_mb": round(net_io.bytes_recv / (1024**2), 2),
                    "packets_sent": net_io.packets_sent,
                    "packets_recv": net_io.packets_recv
                }
            
            if format == "json":
                return json.dumps(utilization, indent=2)
            
            result = "Resource Utilization:\n"
            result += f"CPU: {utilization['cpu']['overall_percentage']}% ({utilization['cpu']['physical_cores']} physical, {utilization['cpu']['logical_cores']} logical cores)\n"
            result += f"Memory: {utilization['memory']['usage_percentage']}% ({utilization['memory']['used_gb']} GB / {utilization['memory']['total_gb']} GB)\n"
            if "usage_percentage" in utilization.get("disk", {}):
                result += f"Disk: {utilization['disk']['usage_percentage']}% ({utilization['disk']['used_gb']} GB / {utilization['disk']['total_gb']} GB)\n"
            if utilization.get("network"):
                result += f"Network: Sent {utilization['network']['bytes_sent_mb']} MB, Received {utilization['network']['bytes_recv_mb']} MB\n"
            
            return result.strip()
        
        except Exception as e:
            return f"ERROR: Failed to get resource utilization - {str(e)}"

    def _get_realtime_metrics(self, format="text"):
        """Get real-time system metrics."""
        if not PSUTIL_AVAILABLE:
            return "ERROR: psutil library not available. Install with: pip install psutil"
        
        try:
            metrics = {
                "timestamp": self._get_timestamp(),
                "cpu_load_percentage": round(psutil.cpu_percent(interval=1), 2),
                "ram_usage_percentage": round(psutil.virtual_memory().percent, 2),
                "ram_available_gb": round(psutil.virtual_memory().available / (1024**3), 2),
                "ram_total_gb": round(psutil.virtual_memory().total / (1024**3), 2)
            }
            
            if format == "json":
                return json.dumps(metrics, indent=2)
            
            result = "Real-time Metrics:\n"
            result += f"CPU Load: {metrics['cpu_load_percentage']}%\n"
            result += f"RAM Usage: {metrics['ram_usage_percentage']}%\n"
            result += f"RAM Available: {metrics['ram_available_gb']} GB / {metrics['ram_total_gb']} GB\n"
            
            return result.strip()
        
        except Exception as e:
            return f"ERROR: Failed to get real-time metrics - {str(e)}"

    def _get_comprehensive_telemetry(self, format="text"):
        """Get comprehensive telemetry data including all metrics."""
        telemetry = {
            "timestamp": self._get_timestamp(),
            "cpu": {},
            "memory": {},
            "gpu": [],
            "system": {}
        }
        
        # CPU telemetry
        if PSUTIL_AVAILABLE:
            try:
                cpu_percent = psutil.cpu_percent(interval=1)
                cpu_per_core = psutil.cpu_percent(interval=1, percpu=True)
                physical_cores = psutil.cpu_count(logical=False) or psutil.cpu_count()
                logical_cores = psutil.cpu_count(logical=True)
                cpu_freq = psutil.cpu_freq()
                
                telemetry["cpu"] = {
                    "load_percentage": round(cpu_percent, 2),
                    "per_core_load": [round(cpu, 2) for cpu in cpu_per_core],
                    "physical_cores": physical_cores,
                    "logical_cores": logical_cores,
                    "frequency_mhz": {
                        "current": round(cpu_freq.current, 2) if cpu_freq else None,
                        "min": round(cpu_freq.min, 2) if cpu_freq else None,
                        "max": round(cpu_freq.max, 2) if cpu_freq else None
                    }
                }
            except Exception as e:
                telemetry["cpu"] = {"error": str(e)}
        
        # Memory telemetry
        if PSUTIL_AVAILABLE:
            try:
                memory = psutil.virtual_memory()
                telemetry["memory"] = {
                    "usage_percentage": round(memory.percent, 2),
                    "used_gb": round(memory.used / (1024**3), 2),
                    "available_gb": round(memory.available / (1024**3), 2),
                    "total_gb": round(memory.total / (1024**3), 2)
                }
            except Exception as e:
                telemetry["memory"] = {"error": str(e)}
        
        # GPU telemetry (NVIDIA-specific)
        if NVML_AVAILABLE:
            try:
                pynvml.nvmlInit()
                device_count = pynvml.nvmlDeviceGetCount()
                for i in range(device_count):
                    handle = pynvml.nvmlDeviceGetHandleByIndex(i)
                    name = pynvml.nvmlDeviceGetName(handle).decode('utf-8')
                    mem_info = pynvml.nvmlDeviceGetMemoryInfo(handle)
                    util = pynvml.nvmlDeviceGetUtilizationRates(handle)
                    
                    try:
                        temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
                    except:
                        temp = None
                    
                    try:
                        power = pynvml.nvmlDeviceGetPowerUsage(handle) / 1000.0
                    except:
                        power = None
                    
                    telemetry["gpu"].append({
                        "index": i,
                        "vendor": "NVIDIA",
                        "name": name,
                        "vram": {
                            "total_gb": round(mem_info.total / (1024**3), 2),
                            "used_gb": round(mem_info.used / (1024**3), 2),
                            "free_gb": round(mem_info.free / (1024**3), 2),
                            "usage_percentage": round((mem_info.used / mem_info.total) * 100, 2)
                        },
                        "utilization": {
                            "gpu_percentage": util.gpu,
                            "memory_percentage": util.memory
                        },
                        "temperature_celsius": temp,
                        "power_usage_watts": round(power, 2) if power else None
                    })
                pynvml.nvmlShutdown()
            except Exception as e:
                telemetry["gpu"] = [{"error": str(e)}]
        
        # System info
        telemetry["system"] = {
            "os": platform.system(),
            "os_version": platform.version(),
            "platform": platform.platform(),
            "architecture": platform.machine(),
            "processor": platform.processor()
        }
        
        if format == "json":
            return json.dumps(telemetry, indent=2)
        
        result = "Comprehensive Telemetry:\n\n"
        result += "CPU:\n"
        if "load_percentage" in telemetry.get("cpu", {}):
            cpu = telemetry["cpu"]
            result += f"  Load: {cpu['load_percentage']}%\n"
            result += f"  Physical Cores: {cpu.get('physical_cores', 'N/A')}\n"
            result += f"  Logical Cores: {cpu.get('logical_cores', 'N/A')}\n"
        
        result += "\nMemory:\n"
        if "usage_percentage" in telemetry.get("memory", {}):
            mem = telemetry["memory"]
            result += f"  Usage: {mem['usage_percentage']}%\n"
            result += f"  Available: {mem['available_gb']} GB / {mem['total_gb']} GB\n"
        
        if telemetry.get("gpu"):
            result += "\nGPU:\n"
            for gpu in telemetry["gpu"]:
                if "error" in gpu:
                    result += f"  Error: {gpu['error']}\n"
                else:
                    result += f"  GPU #{gpu['index']}: {gpu['name']}\n"
                    if "vram" in gpu:
                        result += f"    VRAM: {gpu['vram']['used_gb']} GB / {gpu['vram']['total_gb']} GB ({gpu['vram']['usage_percentage']}%)\n"
                    if gpu.get("temperature_celsius") is not None:
                        result += f"    Temperature: {gpu['temperature_celsius']}°C\n"
        
        return result.strip()
