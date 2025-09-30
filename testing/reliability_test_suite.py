#!/usr/bin/env python3
"""
LabMonitor Reliability Testing Suite
Tests for system reliability, fault tolerance, reconnection logic, and offline handling
"""

import asyncio
import websockets
import requests
import json
import time
import threading
import subprocess
import psutil
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
import concurrent.futures
import random
import signal
import socket

logger = logging.getLogger(__name__)

class ReliabilityTestConfig:
    """Configuration for reliability tests"""
    def __init__(self):
        self.backend_url = "http://localhost:4000"
        self.websocket_url = "ws://localhost:4000/ws"
        self.admin_credentials = {"username": "admin", "password": "admin123"}
        self.test_duration = 300  # 5 minutes
        self.reconnection_attempts = 10
        self.offline_duration = 60  # 1 minute offline
        self.stress_connections = 100
        self.chaos_duration = 180  # 3 minutes chaos testing

class NetworkInterruptionSimulator:
    """Simulate network interruptions and connectivity issues"""
    
    def __init__(self):
        self.original_rules = []
        self.is_blocking = False
        
    def block_connection(self, target_host: str = "localhost", target_port: int = 4000):
        """Block network connection to target"""
        try:
            # Use iptables on Linux, pfctl on macOS, or netsh on Windows
            import platform
            system = platform.system()
            
            if system == "Linux":
                # Block outgoing connections
                cmd = f"sudo iptables -A OUTPUT -p tcp --dport {target_port} -j DROP"
                subprocess.run(cmd.split(), check=True)
                
                # Block incoming connections
                cmd = f"sudo iptables -A INPUT -p tcp --sport {target_port} -j DROP"
                subprocess.run(cmd.split(), check=True)
                
            elif system == "Darwin":  # macOS
                # Use pfctl to block connections
                rule = f"block drop proto tcp from any to {target_host} port {target_port}"
                subprocess.run(["sudo", "pfctl", "-a", "labmonitor_test", "-f", "-"], 
                             input=rule.encode(), check=True)
                subprocess.run(["sudo", "pfctl", "-e"], check=True)
                
            elif system == "Windows":
                # Use netsh to block connections
                cmd = f"netsh advfirewall firewall add rule name=\"LabMonitor_Test_Block\" dir=out action=block protocol=TCP localport={target_port}"
                subprocess.run(cmd.split(), check=True, shell=True)
            
            self.is_blocking = True
            logger.info(f"Network connection blocked to {target_host}:{target_port}")
            
        except Exception as e:
            logger.error(f"Failed to block network connection: {e}")
    
    def restore_connection(self, target_host: str = "localhost", target_port: int = 4000):
        """Restore network connection"""
        try:
            import platform
            system = platform.system()
            
            if system == "Linux":
                # Remove blocking rules
                subprocess.run(f"sudo iptables -D OUTPUT -p tcp --dport {target_port} -j DROP".split(), 
                             check=False)
                subprocess.run(f"sudo iptables -D INPUT -p tcp --sport {target_port} -j DROP".split(), 
                             check=False)
                
            elif system == "Darwin":  # macOS
                # Flush pfctl rules
                subprocess.run(["sudo", "pfctl", "-a", "labmonitor_test", "-F", "rules"], check=False)
                
            elif system == "Windows":
                # Remove netsh rule
                cmd = "netsh advfirewall firewall delete rule name=\"LabMonitor_Test_Block\""
                subprocess.run(cmd, check=False, shell=True)
            
            self.is_blocking = False
            logger.info("Network connection restored")
            
        except Exception as e:
            logger.error(f"Failed to restore network connection: {e}")
    
    def simulate_packet_loss(self, loss_percent: float = 20):
        """Simulate packet loss"""
        try:
            import platform
            if platform.system() == "Linux":
                cmd = f"sudo tc qdisc add dev lo root netem loss {loss_percent}%"
                subprocess.run(cmd.split(), check=True)
                logger.info(f"Simulating {loss_percent}% packet loss")
        except Exception as e:
            logger.error(f"Failed to simulate packet loss: {e}")
    
    def simulate_latency(self, delay_ms: int = 1000):
        """Simulate network latency"""
        try:
            import platform
            if platform.system() == "Linux":
                cmd = f"sudo tc qdisc add dev lo root netem delay {delay_ms}ms"
                subprocess.run(cmd.split(), check=True)
                logger.info(f"Simulating {delay_ms}ms latency")
        except Exception as e:
            logger.error(f"Failed to simulate latency: {e}")
    
    def clear_network_rules(self):
        """Clear all network simulation rules"""
        try:
            import platform
            system = platform.system()
            
            if system == "Linux":
                subprocess.run("sudo tc qdisc del dev lo root".split(), check=False)
                subprocess.run("sudo iptables -F".split(), check=False)
            elif system == "Darwin":
                subprocess.run(["sudo", "pfctl", "-F", "rules"], check=False)
            elif system == "Windows":
                subprocess.run("netsh advfirewall firewall delete rule name=\"LabMonitor_Test_Block\"", 
                             check=False, shell=True)
                
            logger.info("Network simulation rules cleared")
        except Exception as e:
            logger.error(f"Failed to clear network rules: {e}")

class WebSocketReconnectionTester:
    """Test WebSocket reconnection logic"""
    
    def __init__(self, config: ReliabilityTestConfig):
        self.config = config
        self.test_results = []
        self.network_sim = NetworkInterruptionSimulator()
        
    async def test_basic_reconnection(self):
        """Test basic WebSocket reconnection after connection loss"""
        logger.info("Testing basic WebSocket reconnection...")
        
        connection_attempts = []
        reconnection_successful = False
        
        try:
            # Initial connection
            uri = f"{self.config.websocket_url}?deviceId=reliability_test&token=test_token"
            
            # First connection
            async with websockets.connect(uri) as websocket:
                await websocket.send(json.dumps({"type": "ping", "timestamp": time.time()}))
                connection_attempts.append({"attempt": 1, "success": True, "timestamp": time.time()})
                
                # Simulate connection drop by closing WebSocket
                await websocket.close()
            
            # Attempt reconnections
            for attempt in range(2, self.config.reconnection_attempts + 1):
                try:
                    await asyncio.sleep(2)  # Wait before reconnection
                    
                    async with websockets.connect(uri) as websocket:
                        await websocket.send(json.dumps({"type": "ping", "timestamp": time.time()}))
                        connection_attempts.append({
                            "attempt": attempt, 
                            "success": True, 
                            "timestamp": time.time()
                        })
                        reconnection_successful = True
                        break
                        
                except Exception as e:
                    connection_attempts.append({
                        "attempt": attempt, 
                        "success": False, 
                        "error": str(e),
                        "timestamp": time.time()
                    })
            
            result = {
                "test": "basic_reconnection",
                "passed": reconnection_successful,
                "total_attempts": len(connection_attempts),
                "successful_attempts": len([a for a in connection_attempts if a["success"]]),
                "connection_attempts": connection_attempts,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            result = {
                "test": "basic_reconnection",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
        
        self.test_results.append(result)
        return result
    
    async def test_network_interruption_recovery(self):
        """Test reconnection after network interruption"""
        logger.info("Testing network interruption recovery...")
        
        try:
            uri = f"{self.config.websocket_url}?deviceId=network_test&token=test_token"
            
            # Establish initial connection
            async with websockets.connect(uri) as websocket:
                await websocket.send(json.dumps({"type": "ping", "timestamp": time.time()}))
                
                # Simulate network interruption in background
                def interrupt_network():
                    time.sleep(2)
                    self.network_sim.block_connection()
                    time.sleep(10)  # Keep blocked for 10 seconds
                    self.network_sim.restore_connection()
                
                interrupt_thread = threading.Thread(target=interrupt_network)
                interrupt_thread.start()
                
                # Try to maintain connection during interruption
                messages_sent = 0
                connection_errors = 0
                
                for i in range(20):  # Try for 20 seconds
                    try:
                        await websocket.send(json.dumps({
                            "type": "heartbeat", 
                            "sequence": i,
                            "timestamp": time.time()
                        }))
                        messages_sent += 1
                        await asyncio.sleep(1)
                    except Exception as e:
                        connection_errors += 1
                        logger.debug(f"Connection error during interruption: {e}")
                
                interrupt_thread.join()
            
            # Test reconnection after interruption
            await asyncio.sleep(2)
            reconnection_successful = False
            
            try:
                async with websockets.connect(uri) as websocket:
                    await websocket.send(json.dumps({"type": "reconnection_test"}))
                    reconnection_successful = True
            except Exception as e:
                logger.error(f"Reconnection failed: {e}")
            
            result = {
                "test": "network_interruption_recovery",
                "passed": reconnection_successful,
                "messages_sent_during_interruption": messages_sent,
                "connection_errors": connection_errors,
                "reconnection_successful": reconnection_successful,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            result = {
                "test": "network_interruption_recovery",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
        finally:
            self.network_sim.clear_network_rules()
        
        self.test_results.append(result)
        return result
    
    async def test_connection_under_load(self):
        """Test WebSocket connection stability under load"""
        logger.info("Testing WebSocket connection under load...")
        
        try:
            # Create multiple concurrent connections
            connection_tasks = []
            
            async def maintain_connection(connection_id):
                try:
                    uri = f"{self.config.websocket_url}?deviceId=load_test_{connection_id}&token=test_token"
                    
                    async with websockets.connect(uri) as websocket:
                        # Send messages periodically
                        for i in range(30):  # 30 messages over 30 seconds
                            await websocket.send(json.dumps({
                                "type": "load_test",
                                "connection_id": connection_id,
                                "message_id": i,
                                "timestamp": time.time()
                            }))
                            await asyncio.sleep(1)
                    
                    return {"connection_id": connection_id, "success": True, "messages_sent": 30}
                    
                except Exception as e:
                    return {"connection_id": connection_id, "success": False, "error": str(e)}
            
            # Create multiple concurrent connections
            for i in range(min(self.config.stress_connections, 50)):  # Limit for testing
                task = asyncio.create_task(maintain_connection(i))
                connection_tasks.append(task)
            
            # Wait for all connections to complete
            results = await asyncio.gather(*connection_tasks, return_exceptions=True)
            
            successful_connections = len([r for r in results if isinstance(r, dict) and r.get("success")])
            total_connections = len(results)
            
            result = {
                "test": "connection_under_load",
                "passed": successful_connections > total_connections * 0.8,  # 80% success rate
                "total_connections": total_connections,
                "successful_connections": successful_connections,
                "success_rate": (successful_connections / total_connections) * 100,
                "connection_results": results[:10],  # Limit results for readability
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            result = {
                "test": "connection_under_load",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
        
        self.test_results.append(result)
        return result
    
    async def test_message_ordering_reliability(self):
        """Test message ordering and reliability"""
        logger.info("Testing message ordering and reliability...")
        
        try:
            uri = f"{self.config.websocket_url}?deviceId=ordering_test&token=test_token"
            
            sent_messages = []
            received_messages = []
            
            async with websockets.connect(uri) as websocket:
                # Send a sequence of messages
                for i in range(100):
                    message = {
                        "type": "sequence_test",
                        "sequence_id": i,
                        "timestamp": time.time(),
                        "data": f"Message {i}"
                    }
                    sent_messages.append(message)
                    await websocket.send(json.dumps(message))
                    
                    # Add some delay to test ordering
                    if i % 10 == 0:
                        await asyncio.sleep(0.1)
                
                # Try to receive responses (if any)
                try:
                    while True:
                        response = await asyncio.wait_for(websocket.recv(), timeout=1)
                        received_messages.append(json.loads(response))
                except asyncio.TimeoutError:
                    pass  # No more messages
            
            # Analyze message ordering
            out_of_order = 0
            if received_messages:
                for i in range(1, len(received_messages)):
                    if received_messages[i].get("sequence_id", 0) < received_messages[i-1].get("sequence_id", 0):
                        out_of_order += 1
            
            result = {
                "test": "message_ordering_reliability",
                "passed": out_of_order == 0,
                "messages_sent": len(sent_messages),
                "messages_received": len(received_messages),
                "out_of_order_messages": out_of_order,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            result = {
                "test": "message_ordering_reliability",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
        
        self.test_results.append(result)
        return result

class OfflineHandlingTester:
    """Test offline mode and data synchronization"""
    
    def __init__(self, config: ReliabilityTestConfig):
        self.config = config
        self.session = requests.Session()
        self.admin_token = None
        self.test_results = []
        self.network_sim = NetworkInterruptionSimulator()
        
    def authenticate(self):
        """Authenticate as admin"""
        try:
            response = self.session.post(
                f"{self.config.backend_url}/api/auth/login",
                json=self.config.admin_credentials,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                self.admin_token = data["token"]
                self.session.headers.update({"Authorization": f"Bearer {self.admin_token}"})
                return True
            return False
        except Exception as e:
            logger.error(f"Authentication failed: {e}")
            return False
    
    def test_offline_data_storage(self):
        """Test offline data storage when backend is unavailable"""
        logger.info("Testing offline data storage...")
        
        try:
            # Simulate backend unavailability
            self.network_sim.block_connection()
            
            # Try to make API requests that should be stored offline
            offline_requests = []
            
            # Try various API endpoints
            endpoints = [
                ("/api/devices", "GET"),
                ("/api/logs", "GET"),
                ("/api/settings", "GET")
            ]
            
            for endpoint, method in endpoints:
                try:
                    if method == "GET":
                        response = self.session.get(
                            f"{self.config.backend_url}{endpoint}",
                            timeout=5
                        )
                    else:
                        response = self.session.post(
                            f"{self.config.backend_url}{endpoint}",
                            json={},
                            timeout=5
                        )
                    
                    offline_requests.append({
                        "endpoint": endpoint,
                        "method": method,
                        "status": "success",
                        "status_code": response.status_code
                    })
                    
                except requests.exceptions.RequestException as e:
                    offline_requests.append({
                        "endpoint": endpoint,
                        "method": method,
                        "status": "offline",
                        "error": str(e)
                    })
            
            # Restore connection
            self.network_sim.restore_connection()
            time.sleep(5)  # Wait for connection to stabilize
            
            # Test if system can recover
            recovery_successful = False
            try:
                response = self.session.get(
                    f"{self.config.backend_url}/api/health",
                    timeout=10
                )
                recovery_successful = response.status_code == 200
            except Exception:
                pass
            
            result = {
                "test": "offline_data_storage",
                "passed": recovery_successful,
                "offline_requests": offline_requests,
                "recovery_successful": recovery_successful,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            result = {
                "test": "offline_data_storage",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
        finally:
            self.network_sim.clear_network_rules()
        
        self.test_results.append(result)
        return result
    
    def test_data_synchronization(self):
        """Test data synchronization after offline period"""
        logger.info("Testing data synchronization after offline period...")
        
        try:
            # Create some test data before going offline
            test_device_data = {
                "name": "Offline Test Device",
                "platform": "Test Platform",
                "localIP": "192.168.1.123",
                "status": "On"
            }
            
            # Register device while online
            response = self.session.post(
                f"{self.config.backend_url}/api/devices/register",
                json=test_device_data,
                timeout=10
            )
            
            device_created = response.status_code in [200, 201]
            device_id = None
            
            if device_created:
                device_id = response.json().get("deviceId")
            
            # Simulate offline period
            self.network_sim.block_connection()
            time.sleep(10)  # Offline for 10 seconds
            
            # Restore connection
            self.network_sim.restore_connection()
            time.sleep(5)  # Wait for connection to stabilize
            
            # Test if data is still accessible
            data_accessible = False
            if device_id:
                try:
                    response = self.session.get(
                        f"{self.config.backend_url}/api/devices",
                        timeout=10
                    )
                    
                    if response.status_code == 200:
                        devices = response.json()
                        data_accessible = any(d.get("_id") == device_id for d in devices)
                        
                        # Clean up test device
                        self.session.delete(
                            f"{self.config.backend_url}/api/devices/{device_id}",
                            timeout=10
                        )
                        
                except Exception as e:
                    logger.error(f"Error checking data accessibility: {e}")
            
            result = {
                "test": "data_synchronization",
                "passed": data_accessible,
                "device_created": device_created,
                "data_accessible_after_offline": data_accessible,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            result = {
                "test": "data_synchronization",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
        finally:
            self.network_sim.clear_network_rules()
        
        self.test_results.append(result)
        return result
    
    def test_graceful_degradation(self):
        """Test graceful degradation when services are partially available"""
        logger.info("Testing graceful degradation...")
        
        try:
            # Test various scenarios of partial service availability
            scenarios = []
            
            # Test 1: Backend available but slow
            self.network_sim.simulate_latency(2000)  # 2 second delay
            
            try:
                start_time = time.time()
                response = self.session.get(
                    f"{self.config.backend_url}/api/health",
                    timeout=10
                )
                response_time = time.time() - start_time
                
                scenarios.append({
                    "scenario": "high_latency",
                    "success": response.status_code == 200,
                    "response_time": response_time,
                    "graceful": response_time < 10  # Should complete within timeout
                })
                
            except Exception as e:
                scenarios.append({
                    "scenario": "high_latency",
                    "success": False,
                    "error": str(e),
                    "graceful": False
                })
            
            self.network_sim.clear_network_rules()
            time.sleep(2)
            
            # Test 2: Partial connectivity (simulate packet loss)
            self.network_sim.simulate_packet_loss(50)  # 50% packet loss
            
            try:
                successful_requests = 0
                for i in range(5):
                    try:
                        response = self.session.get(
                            f"{self.config.backend_url}/api/health",
                            timeout=5
                        )
                        if response.status_code == 200:
                            successful_requests += 1
                    except Exception:
                        pass
                    time.sleep(1)
                
                scenarios.append({
                    "scenario": "packet_loss",
                    "successful_requests": successful_requests,
                    "total_requests": 5,
                    "success_rate": successful_requests / 5,
                    "graceful": successful_requests > 0  # At least some requests should succeed
                })
                
            except Exception as e:
                scenarios.append({
                    "scenario": "packet_loss",
                    "success": False,
                    "error": str(e),
                    "graceful": False
                })
            
            self.network_sim.clear_network_rules()
            
            # Evaluate overall graceful degradation
            graceful_degradation = all(scenario.get("graceful", False) for scenario in scenarios)
            
            result = {
                "test": "graceful_degradation",
                "passed": graceful_degradation,
                "scenarios": scenarios,
                "overall_graceful": graceful_degradation,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            result = {
                "test": "graceful_degradation",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
        finally:
            self.network_sim.clear_network_rules()
        
        self.test_results.append(result)
        return result

class SystemStabilityTester:
    """Test system stability under various stress conditions"""
    
    def __init__(self, config: ReliabilityTestConfig):
        self.config = config
        self.test_results = []
        
    def test_memory_leak_detection(self):
        """Test for memory leaks during extended operation"""
        logger.info("Testing for memory leaks...")
        
        try:
            # Get initial memory usage
            initial_memory = psutil.virtual_memory().used
            
            # Simulate extended operation with multiple requests
            session = requests.Session()
            
            # Authenticate
            auth_response = session.post(
                f"{self.config.backend_url}/api/auth/login",
                json=self.config.admin_credentials,
                timeout=10
            )
            
            if auth_response.status_code == 200:
                token = auth_response.json().get("token")
                session.headers.update({"Authorization": f"Bearer {token}"})
            
            memory_samples = []
            
            # Make requests continuously for a period
            for i in range(100):  # 100 requests
                try:
                    response = session.get(
                        f"{self.config.backend_url}/api/health",
                        timeout=5
                    )
                    
                    # Sample memory usage every 10 requests
                    if i % 10 == 0:
                        current_memory = psutil.virtual_memory().used
                        memory_samples.append({
                            "request_count": i,
                            "memory_used": current_memory,
                            "memory_increase": current_memory - initial_memory
                        })
                    
                    time.sleep(0.1)  # Small delay between requests
                    
                except Exception as e:
                    logger.debug(f"Request {i} failed: {e}")
            
            # Final memory check
            final_memory = psutil.virtual_memory().used
            memory_increase = final_memory - initial_memory
            
            # Check for significant memory increase (potential leak)
            significant_increase = memory_increase > 100 * 1024 * 1024  # 100MB threshold
            
            result = {
                "test": "memory_leak_detection",
                "passed": not significant_increase,
                "initial_memory_mb": initial_memory / (1024 * 1024),
                "final_memory_mb": final_memory / (1024 * 1024),
                "memory_increase_mb": memory_increase / (1024 * 1024),
                "significant_increase": significant_increase,
                "memory_samples": memory_samples,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            result = {
                "test": "memory_leak_detection",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
        
        self.test_results.append(result)
        return result
    
    def test_concurrent_request_handling(self):
        """Test handling of concurrent requests"""
        logger.info("Testing concurrent request handling...")
        
        try:
            def make_request(request_id):
                session = requests.Session()
                
                try:
                    # Authenticate
                    auth_response = session.post(
                        f"{self.config.backend_url}/api/auth/login",
                        json=self.config.admin_credentials,
                        timeout=10
                    )
                    
                    if auth_response.status_code == 200:
                        token = auth_response.json().get("token")
                        session.headers.update({"Authorization": f"Bearer {token}"})
                    
                    # Make multiple requests
                    start_time = time.time()
                    response = session.get(
                        f"{self.config.backend_url}/api/devices",
                        timeout=15
                    )
                    end_time = time.time()
                    
                    return {
                        "request_id": request_id,
                        "success": response.status_code == 200,
                        "response_time": end_time - start_time,
                        "status_code": response.status_code
                    }
                    
                except Exception as e:
                    return {
                        "request_id": request_id,
                        "success": False,
                        "error": str(e),
                        "response_time": None
                    }
            
            # Execute concurrent requests
            with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
                futures = [executor.submit(make_request, i) for i in range(50)]
                results = [future.result() for future in concurrent.futures.as_completed(futures)]
            
            # Analyze results
            successful_requests = len([r for r in results if r["success"]])
            total_requests = len(results)
            response_times = [r["response_time"] for r in results if r["response_time"] is not None]
            
            avg_response_time = sum(response_times) / len(response_times) if response_times else 0
            max_response_time = max(response_times) if response_times else 0
            
            result = {
                "test": "concurrent_request_handling",
                "passed": successful_requests >= total_requests * 0.9,  # 90% success rate
                "total_requests": total_requests,
                "successful_requests": successful_requests,
                "success_rate": (successful_requests / total_requests) * 100,
                "avg_response_time": avg_response_time,
                "max_response_time": max_response_time,
                "request_results": results[:10],  # Limit for readability
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            result = {
                "test": "concurrent_request_handling",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
        
        self.test_results.append(result)
        return result
    
    def test_resource_exhaustion_recovery(self):
        """Test recovery from resource exhaustion scenarios"""
        logger.info("Testing resource exhaustion recovery...")
        
        try:
            # Create many concurrent connections to exhaust resources
            sessions = []
            connection_results = []
            
            # Create sessions
            for i in range(100):  # Try to create many sessions
                try:
                    session = requests.Session()
                    auth_response = session.post(
                        f"{self.config.backend_url}/api/auth/login",
                        json=self.config.admin_credentials,
                        timeout=5
                    )
                    
                    if auth_response.status_code == 200:
                        sessions.append(session)
                        connection_results.append({"session_id": i, "success": True})
                    else:
                        connection_results.append({"session_id": i, "success": False, "status_code": auth_response.status_code})
                    
                except Exception as e:
                    connection_results.append({"session_id": i, "success": False, "error": str(e)})
            
            successful_sessions = len([r for r in connection_results if r["success"]])
            
            # Test if new connections can still be made
            time.sleep(5)  # Wait a bit
            
            recovery_session = requests.Session()
            recovery_successful = False
            
            try:
                response = recovery_session.post(
                    f"{self.config.backend_url}/api/auth/login",
                    json=self.config.admin_credentials,
                    timeout=10
                )
                recovery_successful = response.status_code == 200
            except Exception as e:
                logger.error(f"Recovery test failed: {e}")
            
            # Clean up sessions
            for session in sessions:
                try:
                    session.close()
                except Exception:
                    pass
            
            result = {
                "test": "resource_exhaustion_recovery",
                "passed": recovery_successful,
                "max_concurrent_sessions": successful_sessions,
                "recovery_successful": recovery_successful,
                "connection_results": connection_results[:20],  # Limit for readability
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            result = {
                "test": "resource_exhaustion_recovery",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
        
        self.test_results.append(result)
        return result

class ReliabilityTestSuite:
    """Main reliability test suite"""
    
    def __init__(self, backend_url: str = "http://localhost:4000"):
        self.config = ReliabilityTestConfig()
        self.config.backend_url = backend_url
        self.config.websocket_url = backend_url.replace('http', 'ws') + '/ws'
        self.test_results = []
        
    async def run_comprehensive_tests(self):
        """Run comprehensive reliability test suite"""
        logger.info("Starting comprehensive reliability test suite...")
        
        # Initialize testers
        websocket_tester = WebSocketReconnectionTester(self.config)
        offline_tester = OfflineHandlingTester(self.config)
        stability_tester = SystemStabilityTester(self.config)
        
        all_results = []
        
        try:
            # WebSocket Reconnection Tests
            logger.info("Running WebSocket reconnection tests...")
            all_results.append(await websocket_tester.test_basic_reconnection())
            all_results.append(await websocket_tester.test_network_interruption_recovery())
            all_results.append(await websocket_tester.test_connection_under_load())
            all_results.append(await websocket_tester.test_message_ordering_reliability())
            
            # Offline Handling Tests
            logger.info("Running offline handling tests...")
            if offline_tester.authenticate():
                all_results.append(offline_tester.test_offline_data_storage())
                all_results.append(offline_tester.test_data_synchronization())
                all_results.append(offline_tester.test_graceful_degradation())
            else:
                all_results.append({
                    "test": "offline_tests_auth",
                    "passed": False,
                    "error": "Failed to authenticate for offline tests",
                    "timestamp": datetime.now().isoformat()
                })
            
            # System Stability Tests
            logger.info("Running system stability tests...")
            all_results.append(stability_tester.test_memory_leak_detection())
            all_results.append(stability_tester.test_concurrent_request_handling())
            all_results.append(stability_tester.test_resource_exhaustion_recovery())
            
        except Exception as e:
            logger.error(f"Error in reliability tests: {e}")
            all_results.append({
                "test": "reliability_test_suite",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            })
        
        self.test_results = all_results
        return all_results
    
    def generate_reliability_report(self):
        """Generate reliability test report"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = f"reliability_test_report_{timestamp}.md"
        
        with open(report_file, 'w') as f:
            f.write("# LabMonitor Reliability Test Report\n\n")
            f.write(f"**Test Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"**Backend URL:** {self.config.backend_url}\n\n")
            
            # Executive Summary
            total_tests = len(self.test_results)
            passed_tests = len([r for r in self.test_results if r.get('passed')])
            failed_tests = total_tests - passed_tests
            
            f.write("## Executive Summary\n\n")
            f.write(f"- **Total Tests:** {total_tests}\n")
            f.write(f"- **Passed:** {passed_tests}\n")
            f.write(f"- **Failed:** {failed_tests}\n")
            f.write(f"- **Success Rate:** {(passed_tests/total_tests)*100:.1f}%\n\n")
            
            # Reliability Score
            reliability_score = (passed_tests / total_tests) * 100
            if reliability_score >= 95:
                reliability_level = "🟢 EXCELLENT"
            elif reliability_score >= 85:
                reliability_level = "🟡 GOOD"
            elif reliability_score >= 75:
                reliability_level = "🟠 MODERATE"
            else:
                reliability_level = "🔴 POOR"
            
            f.write(f"**Reliability Level:** {reliability_level} ({reliability_score:.1f}%)\n\n")
            
            # Test Categories
            categories = {
                'WebSocket Reconnection': ['reconnection', 'websocket', 'connection'],
                'Offline Handling': ['offline', 'synchronization', 'degradation'],
                'System Stability': ['memory', 'concurrent', 'exhaustion']
            }
            
            f.write("## Test Results by Category\n\n")
            
            for category, keywords in categories.items():
                category_tests = [r for r in self.test_results 
                                if any(keyword in r.get('test', '') for keyword in keywords)]
                
                if category_tests:
                    category_passed = len([r for r in category_tests if r.get('passed')])
                    category_total = len(category_tests)
                    
                    f.write(f"### {category}\n")
                    f.write(f"- **Tests:** {category_total}\n")
                    f.write(f"- **Passed:** {category_passed}\n")
                    f.write(f"- **Success Rate:** {(category_passed/category_total)*100:.1f}%\n\n")
            
            # Detailed Results
            f.write("## Detailed Test Results\n\n")
            f.write("| Test | Status | Key Metrics |\n")
            f.write("|------|--------|-------------|\n")
            
            for result in self.test_results:
                test_name = result.get('test', 'Unknown')
                passed = result.get('passed', False)
                status = "✅ PASS" if passed else "❌ FAIL"
                
                # Extract key metrics
                metrics = []
                if 'success_rate' in result:
                    metrics.append(f"Success Rate: {result['success_rate']:.1f}%")
                if 'response_time' in result:
                    metrics.append(f"Response Time: {result['response_time']:.2f}s")
                if 'memory_increase_mb' in result:
                    metrics.append(f"Memory: +{result['memory_increase_mb']:.1f}MB")
                if 'successful_connections' in result:
                    metrics.append(f"Connections: {result['successful_connections']}/{result.get('total_connections', 0)}")
                
                metrics_str = "; ".join(metrics) if metrics else "N/A"
                
                f.write(f"| {test_name.replace('_', ' ').title()} | {status} | {metrics_str} |\n")
            
            f.write("\n## Critical Reliability Issues\n\n")
            
            critical_issues = [r for r in self.test_results if not r.get('passed')]
            if critical_issues:
                for issue in critical_issues:
                    f.write(f"🚨 **{issue['test'].replace('_', ' ').title()}:** ")
                    if 'error' in issue:
                        f.write(f"{issue['error']}\n")
                    else:
                        f.write("Test failed - system may not handle this scenario reliably\n")
            else:
                f.write("No critical reliability issues detected.\n")
            
            f.write("\n## Reliability Recommendations\n\n")
            
            recommendations = [
                "### Immediate Actions",
                "1. **Fix Failed Tests:** Address any failed reliability tests immediately",
                "2. **Connection Handling:** Improve WebSocket reconnection logic if tests failed",
                "3. **Offline Support:** Enhance offline data handling and synchronization",
                "4. **Error Recovery:** Implement better error recovery mechanisms",
                "",
                "### System Improvements",
                "1. **Monitoring:** Implement comprehensive system monitoring",
                "2. **Circuit Breakers:** Add circuit breakers for external dependencies",
                "3. **Health Checks:** Implement detailed health checks for all components",
                "4. **Load Balancing:** Consider load balancing for high availability",
                "",
                "### Operational Excellence",
                "1. **Regular Testing:** Schedule regular reliability testing",
                "2. **Chaos Engineering:** Implement chaos engineering practices",
                "3. **Disaster Recovery:** Develop disaster recovery procedures",
                "4. **Performance Monitoring:** Monitor system performance continuously"
            ]
            
            for rec in recommendations:
                f.write(f"{rec}\n")
        
        logger.info(f"Reliability test report generated: {report_file}")
        return report_file

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='LabMonitor Reliability Test Suite')
    parser.add_argument('--backend-url', default='http://localhost:4000', help='Backend URL')
    parser.add_argument('--duration', type=int, default=300, help='Test duration in seconds')
    parser.add_argument('--quick', action='store_true', help='Run quick tests')
    
    args = parser.parse_args()
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('reliability_test.log'),
            logging.StreamHandler()
        ]
    )
    
    # Initialize test suite
    test_suite = ReliabilityTestSuite(args.backend_url)
    
    if args.quick:
        test_suite.config.test_duration = 60
        test_suite.config.stress_connections = 20
    else:
        test_suite.config.test_duration = args.duration
    
    try:
        # Run comprehensive reliability tests
        results = asyncio.run(test_suite.run_comprehensive_tests())
        
        # Generate report
        report_file = test_suite.generate_reliability_report()
        
        # Print summary
        total_tests = len(results)
        passed_tests = len([r for r in results if r.get('passed')])
        
        print("\n" + "="*60)
        print("🔧 RELIABILITY TEST SUITE COMPLETED!")
        print("="*60)
        print(f"📊 Results: {passed_tests}/{total_tests} tests passed")
        print(f"📄 Report: {report_file}")
        
        reliability_score = (passed_tests / total_tests) * 100
        print(f"🔧 Reliability Score: {reliability_score:.1f}%")
        
        if reliability_score >= 95:
            print("✅ Reliability Level: EXCELLENT - System is highly reliable")
            return 0
        elif reliability_score >= 85:
            print("⚠️  Reliability Level: GOOD - Minor reliability improvements needed")
            return 0
        elif reliability_score >= 75:
            print("⚠️  Reliability Level: MODERATE - Reliability improvements required")
            return 1
        else:
            print("❌ Reliability Level: POOR - Critical reliability issues detected")
            return 2
        
    except Exception as e:
        logger.error(f"Reliability test suite failed: {e}")
        return 1

if __name__ == "__main__":
    import sys
    sys.exit(main())
