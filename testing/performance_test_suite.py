#!/usr/bin/env python3
"""
LabMonitor Performance Testing Suite
Comprehensive performance testing for WebSocket connections, API endpoints, and system load
"""

import asyncio
import websockets
import requests
import json
import time
import threading
import multiprocessing
import psutil
import statistics
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging
import sys
import os
from typing import List, Dict, Any
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('performance_test.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class PerformanceTestConfig:
    """Configuration for performance tests"""
    def __init__(self):
        self.backend_url = "http://localhost:4000"
        self.websocket_url = "ws://localhost:4000/ws"
        self.max_concurrent_connections = 1000
        self.test_duration = 300  # 5 minutes
        self.ramp_up_time = 60  # 1 minute
        self.api_test_requests = 10000
        self.memory_threshold_mb = 1000
        self.cpu_threshold_percent = 80
        self.response_time_threshold_ms = 100
        
        # Test credentials
        self.admin_credentials = {
            "username": "admin",
            "password": "admin123"
        }

class SystemMonitor:
    """Monitor system resources during tests"""
    def __init__(self):
        self.monitoring = False
        self.metrics = []
        self.start_time = None
        
    def start_monitoring(self):
        """Start system monitoring"""
        self.monitoring = True
        self.start_time = time.time()
        self.metrics = []
        
        def monitor_loop():
            while self.monitoring:
                try:
                    cpu_percent = psutil.cpu_percent(interval=1)
                    memory = psutil.virtual_memory()
                    disk = psutil.disk_usage('/')
                    
                    # Network I/O
                    net_io = psutil.net_io_counters()
                    
                    # Process count
                    process_count = len(psutil.pids())
                    
                    self.metrics.append({
                        'timestamp': time.time() - self.start_time,
                        'cpu_percent': cpu_percent,
                        'memory_percent': memory.percent,
                        'memory_used_mb': memory.used / (1024 * 1024),
                        'disk_percent': (disk.used / disk.total) * 100,
                        'bytes_sent': net_io.bytes_sent,
                        'bytes_recv': net_io.bytes_recv,
                        'process_count': process_count
                    })
                    
                except Exception as e:
                    logger.error(f"Error monitoring system: {e}")
                    
                time.sleep(1)
        
        threading.Thread(target=monitor_loop, daemon=True).start()
        logger.info("System monitoring started")
        
    def stop_monitoring(self):
        """Stop system monitoring"""
        self.monitoring = False
        logger.info("System monitoring stopped")
        return self.metrics

class WebSocketLoadTester:
    """WebSocket load testing"""
    
    def __init__(self, config: PerformanceTestConfig):
        self.config = config
        self.connections = []
        self.connection_stats = []
        self.message_stats = []
        
    async def create_connection(self, connection_id: int):
        """Create a single WebSocket connection"""
        try:
            start_time = time.time()
            
            # Simulate device connection with auth token
            uri = f"{self.config.websocket_url}?deviceId=perf_test_{connection_id}&token=test_token"
            
            async with websockets.connect(uri) as websocket:
                connect_time = time.time() - start_time
                
                self.connection_stats.append({
                    'connection_id': connection_id,
                    'connect_time': connect_time,
                    'timestamp': time.time(),
                    'status': 'connected'
                })
                
                # Send periodic messages to simulate agent activity
                message_count = 0
                while True:
                    try:
                        # Send status update
                        message = {
                            'type': 'status_update',
                            'deviceId': f'perf_test_{connection_id}',
                            'data': {
                                'cpu': 50.0,
                                'memory': 60.0,
                                'timestamp': time.time()
                            }
                        }
                        
                        msg_start = time.time()
                        await websocket.send(json.dumps(message))
                        
                        # Wait for response (optional)
                        try:
                            response = await asyncio.wait_for(websocket.recv(), timeout=1.0)
                            msg_time = time.time() - msg_start
                            
                            self.message_stats.append({
                                'connection_id': connection_id,
                                'message_id': message_count,
                                'response_time': msg_time,
                                'timestamp': time.time(),
                                'status': 'success'
                            })
                        except asyncio.TimeoutError:
                            pass
                        
                        message_count += 1
                        await asyncio.sleep(5)  # Send message every 5 seconds
                        
                    except websockets.exceptions.ConnectionClosed:
                        break
                    except Exception as e:
                        logger.error(f"Error in connection {connection_id}: {e}")
                        break
                        
        except Exception as e:
            self.connection_stats.append({
                'connection_id': connection_id,
                'connect_time': None,
                'timestamp': time.time(),
                'status': 'failed',
                'error': str(e)
            })
            logger.error(f"Failed to create connection {connection_id}: {e}")
    
    async def run_load_test(self):
        """Run WebSocket load test"""
        logger.info(f"Starting WebSocket load test with {self.config.max_concurrent_connections} connections")
        
        # Create connections with ramp-up
        tasks = []
        connections_per_second = self.config.max_concurrent_connections / self.config.ramp_up_time
        
        for i in range(self.config.max_concurrent_connections):
            task = asyncio.create_task(self.create_connection(i))
            tasks.append(task)
            
            # Ramp-up delay
            if i % int(connections_per_second) == 0 and i > 0:
                await asyncio.sleep(1)
        
        # Wait for test duration
        logger.info(f"Maintaining connections for {self.config.test_duration} seconds")
        await asyncio.sleep(self.config.test_duration)
        
        # Cancel all tasks
        for task in tasks:
            task.cancel()
        
        # Wait for cleanup
        await asyncio.gather(*tasks, return_exceptions=True)
        
        logger.info("WebSocket load test completed")
        return self.connection_stats, self.message_stats

class APILoadTester:
    """API endpoint load testing"""
    
    def __init__(self, config: PerformanceTestConfig):
        self.config = config
        self.session = requests.Session()
        self.auth_token = None
        self.test_results = []
        
    def authenticate(self):
        """Authenticate and get token"""
        try:
            response = self.session.post(
                f"{self.config.backend_url}/api/auth/login",
                json=self.config.admin_credentials,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                self.auth_token = data["token"]
                self.session.headers.update({"Authorization": f"Bearer {self.auth_token}"})
                logger.info("Authentication successful")
                return True
            else:
                logger.error(f"Authentication failed: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"Authentication error: {e}")
            return False
    
    def test_endpoint(self, endpoint: str, method: str = "GET", data: dict = None):
        """Test a single API endpoint"""
        url = f"{self.config.backend_url}/api/{endpoint}"
        
        start_time = time.time()
        try:
            if method == "GET":
                response = self.session.get(url, timeout=10)
            elif method == "POST":
                response = self.session.post(url, json=data, timeout=10)
            elif method == "PUT":
                response = self.session.put(url, json=data, timeout=10)
            elif method == "DELETE":
                response = self.session.delete(url, timeout=10)
            
            response_time = (time.time() - start_time) * 1000  # Convert to milliseconds
            
            return {
                'endpoint': endpoint,
                'method': method,
                'status_code': response.status_code,
                'response_time': response_time,
                'timestamp': time.time(),
                'success': 200 <= response.status_code < 300,
                'content_length': len(response.content) if response.content else 0
            }
            
        except Exception as e:
            response_time = (time.time() - start_time) * 1000
            return {
                'endpoint': endpoint,
                'method': method,
                'status_code': 0,
                'response_time': response_time,
                'timestamp': time.time(),
                'success': False,
                'error': str(e),
                'content_length': 0
            }
    
    def run_load_test(self, num_threads: int = 50):
        """Run API load test"""
        if not self.authenticate():
            return []
        
        logger.info(f"Starting API load test with {num_threads} threads")
        
        # Define test endpoints
        endpoints = [
            ("health", "GET"),
            ("devices", "GET"),
            ("settings", "GET"),
            ("logs", "GET"),
            ("users", "GET"),
        ]
        
        def worker():
            results = []
            requests_per_thread = self.config.api_test_requests // num_threads
            
            for _ in range(requests_per_thread):
                endpoint, method = endpoints[_ % len(endpoints)]
                result = self.test_endpoint(endpoint, method)
                results.append(result)
                
                # Small delay to prevent overwhelming
                time.sleep(0.01)
            
            return results
        
        # Run concurrent tests
        with ThreadPoolExecutor(max_workers=num_threads) as executor:
            futures = [executor.submit(worker) for _ in range(num_threads)]
            
            for future in as_completed(futures):
                try:
                    results = future.result()
                    self.test_results.extend(results)
                except Exception as e:
                    logger.error(f"Thread execution error: {e}")
        
        logger.info(f"API load test completed. Total requests: {len(self.test_results)}")
        return self.test_results

class PerformanceAnalyzer:
    """Analyze and report performance test results"""
    
    def __init__(self):
        self.results_dir = "performance_results"
        os.makedirs(self.results_dir, exist_ok=True)
    
    def analyze_websocket_results(self, connection_stats: List[Dict], message_stats: List[Dict]):
        """Analyze WebSocket test results"""
        logger.info("Analyzing WebSocket test results...")
        
        # Connection analysis
        successful_connections = [stat for stat in connection_stats if stat['status'] == 'connected']
        failed_connections = [stat for stat in connection_stats if stat['status'] == 'failed']
        
        connection_analysis = {
            'total_attempts': len(connection_stats),
            'successful_connections': len(successful_connections),
            'failed_connections': len(failed_connections),
            'success_rate': len(successful_connections) / len(connection_stats) * 100 if connection_stats else 0
        }
        
        if successful_connections:
            connect_times = [stat['connect_time'] for stat in successful_connections if stat['connect_time']]
            if connect_times:
                connection_analysis.update({
                    'avg_connect_time': statistics.mean(connect_times),
                    'min_connect_time': min(connect_times),
                    'max_connect_time': max(connect_times),
                    'p95_connect_time': self._percentile(connect_times, 95),
                    'p99_connect_time': self._percentile(connect_times, 99)
                })
        
        # Message analysis
        successful_messages = [stat for stat in message_stats if stat['status'] == 'success']
        
        message_analysis = {
            'total_messages': len(message_stats),
            'successful_messages': len(successful_messages),
            'message_success_rate': len(successful_messages) / len(message_stats) * 100 if message_stats else 0
        }
        
        if successful_messages:
            response_times = [stat['response_time'] for stat in successful_messages]
            message_analysis.update({
                'avg_response_time': statistics.mean(response_times),
                'min_response_time': min(response_times),
                'max_response_time': max(response_times),
                'p95_response_time': self._percentile(response_times, 95),
                'p99_response_time': self._percentile(response_times, 99)
            })
        
        return {
            'connection_analysis': connection_analysis,
            'message_analysis': message_analysis
        }
    
    def analyze_api_results(self, api_results: List[Dict]):
        """Analyze API test results"""
        logger.info("Analyzing API test results...")
        
        successful_requests = [result for result in api_results if result['success']]
        failed_requests = [result for result in api_results if not result['success']]
        
        analysis = {
            'total_requests': len(api_results),
            'successful_requests': len(successful_requests),
            'failed_requests': len(failed_requests),
            'success_rate': len(successful_requests) / len(api_results) * 100 if api_results else 0
        }
        
        if successful_requests:
            response_times = [result['response_time'] for result in successful_requests]
            analysis.update({
                'avg_response_time': statistics.mean(response_times),
                'min_response_time': min(response_times),
                'max_response_time': max(response_times),
                'p95_response_time': self._percentile(response_times, 95),
                'p99_response_time': self._percentile(response_times, 99)
            })
        
        # Analyze by endpoint
        endpoint_analysis = {}
        for result in api_results:
            endpoint = result['endpoint']
            if endpoint not in endpoint_analysis:
                endpoint_analysis[endpoint] = []
            endpoint_analysis[endpoint].append(result)
        
        for endpoint, results in endpoint_analysis.items():
            successful = [r for r in results if r['success']]
            if successful:
                response_times = [r['response_time'] for r in successful]
                endpoint_analysis[endpoint] = {
                    'total_requests': len(results),
                    'successful_requests': len(successful),
                    'success_rate': len(successful) / len(results) * 100,
                    'avg_response_time': statistics.mean(response_times),
                    'p95_response_time': self._percentile(response_times, 95)
                }
        
        analysis['endpoint_analysis'] = endpoint_analysis
        return analysis
    
    def analyze_system_metrics(self, metrics: List[Dict]):
        """Analyze system performance metrics"""
        logger.info("Analyzing system metrics...")
        
        if not metrics:
            return {}
        
        cpu_values = [m['cpu_percent'] for m in metrics]
        memory_values = [m['memory_percent'] for m in metrics]
        memory_mb_values = [m['memory_used_mb'] for m in metrics]
        
        analysis = {
            'cpu_stats': {
                'avg': statistics.mean(cpu_values),
                'min': min(cpu_values),
                'max': max(cpu_values),
                'p95': self._percentile(cpu_values, 95)
            },
            'memory_stats': {
                'avg_percent': statistics.mean(memory_values),
                'max_percent': max(memory_values),
                'avg_mb': statistics.mean(memory_mb_values),
                'max_mb': max(memory_mb_values),
                'p95_mb': self._percentile(memory_mb_values, 95)
            },
            'test_duration': metrics[-1]['timestamp'] - metrics[0]['timestamp'] if len(metrics) > 1 else 0
        }
        
        return analysis
    
    def _percentile(self, data: List[float], percentile: int) -> float:
        """Calculate percentile"""
        if not data:
            return 0.0
        sorted_data = sorted(data)
        index = int(len(sorted_data) * percentile / 100)
        return sorted_data[min(index, len(sorted_data) - 1)]
    
    def generate_report(self, websocket_analysis: Dict, api_analysis: Dict, system_analysis: Dict):
        """Generate comprehensive performance report"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = f"{self.results_dir}/performance_report_{timestamp}.md"
        
        with open(report_file, 'w') as f:
            f.write("# LabMonitor Performance Test Report\n\n")
            f.write(f"**Test Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # Executive Summary
            f.write("## Executive Summary\n\n")
            
            # WebSocket Results
            f.write("### WebSocket Performance\n")
            if websocket_analysis:
                conn_analysis = websocket_analysis.get('connection_analysis', {})
                msg_analysis = websocket_analysis.get('message_analysis', {})
                
                f.write(f"- **Connection Success Rate:** {conn_analysis.get('success_rate', 0):.2f}%\n")
                f.write(f"- **Successful Connections:** {conn_analysis.get('successful_connections', 0)}\n")
                f.write(f"- **Average Connection Time:** {conn_analysis.get('avg_connect_time', 0):.3f}s\n")
                f.write(f"- **95th Percentile Connection Time:** {conn_analysis.get('p95_connect_time', 0):.3f}s\n")
                f.write(f"- **Message Success Rate:** {msg_analysis.get('message_success_rate', 0):.2f}%\n")
                f.write(f"- **Average Message Response Time:** {msg_analysis.get('avg_response_time', 0):.3f}s\n\n")
            
            # API Results
            f.write("### API Performance\n")
            if api_analysis:
                f.write(f"- **Request Success Rate:** {api_analysis.get('success_rate', 0):.2f}%\n")
                f.write(f"- **Total Requests:** {api_analysis.get('total_requests', 0)}\n")
                f.write(f"- **Average Response Time:** {api_analysis.get('avg_response_time', 0):.2f}ms\n")
                f.write(f"- **95th Percentile Response Time:** {api_analysis.get('p95_response_time', 0):.2f}ms\n")
                f.write(f"- **99th Percentile Response Time:** {api_analysis.get('p99_response_time', 0):.2f}ms\n\n")
            
            # System Performance
            f.write("### System Performance\n")
            if system_analysis:
                cpu_stats = system_analysis.get('cpu_stats', {})
                memory_stats = system_analysis.get('memory_stats', {})
                
                f.write(f"- **Average CPU Usage:** {cpu_stats.get('avg', 0):.2f}%\n")
                f.write(f"- **Peak CPU Usage:** {cpu_stats.get('max', 0):.2f}%\n")
                f.write(f"- **Average Memory Usage:** {memory_stats.get('avg_percent', 0):.2f}%\n")
                f.write(f"- **Peak Memory Usage:** {memory_stats.get('max_mb', 0):.2f}MB\n")
                f.write(f"- **Test Duration:** {system_analysis.get('test_duration', 0):.2f}s\n\n")
            
            # Detailed Results
            f.write("## Detailed Results\n\n")
            
            # API Endpoint Analysis
            if api_analysis and 'endpoint_analysis' in api_analysis:
                f.write("### API Endpoint Performance\n\n")
                f.write("| Endpoint | Requests | Success Rate | Avg Response Time | 95th Percentile |\n")
                f.write("|----------|----------|--------------|-------------------|------------------|\n")
                
                for endpoint, stats in api_analysis['endpoint_analysis'].items():
                    f.write(f"| {endpoint} | {stats['total_requests']} | {stats['success_rate']:.2f}% | "
                           f"{stats['avg_response_time']:.2f}ms | {stats['p95_response_time']:.2f}ms |\n")
                f.write("\n")
            
            # Recommendations
            f.write("## Recommendations\n\n")
            
            # Performance thresholds check
            config = PerformanceTestConfig()
            
            if api_analysis:
                avg_response = api_analysis.get('avg_response_time', 0)
                if avg_response > config.response_time_threshold_ms:
                    f.write(f"⚠️ **API Response Time:** Average response time ({avg_response:.2f}ms) exceeds threshold ({config.response_time_threshold_ms}ms)\n")
                else:
                    f.write(f"✅ **API Response Time:** Average response time ({avg_response:.2f}ms) is within acceptable limits\n")
                
                success_rate = api_analysis.get('success_rate', 0)
                if success_rate < 99:
                    f.write(f"⚠️ **API Success Rate:** Success rate ({success_rate:.2f}%) should be above 99%\n")
                else:
                    f.write(f"✅ **API Success Rate:** Success rate ({success_rate:.2f}%) is acceptable\n")
            
            if system_analysis:
                cpu_stats = system_analysis.get('cpu_stats', {})
                memory_stats = system_analysis.get('memory_stats', {})
                
                max_cpu = cpu_stats.get('max', 0)
                if max_cpu > config.cpu_threshold_percent:
                    f.write(f"⚠️ **CPU Usage:** Peak CPU usage ({max_cpu:.2f}%) exceeds threshold ({config.cpu_threshold_percent}%)\n")
                else:
                    f.write(f"✅ **CPU Usage:** Peak CPU usage ({max_cpu:.2f}%) is within acceptable limits\n")
                
                max_memory = memory_stats.get('max_mb', 0)
                if max_memory > config.memory_threshold_mb:
                    f.write(f"⚠️ **Memory Usage:** Peak memory usage ({max_memory:.2f}MB) exceeds threshold ({config.memory_threshold_mb}MB)\n")
                else:
                    f.write(f"✅ **Memory Usage:** Peak memory usage ({max_memory:.2f}MB) is within acceptable limits\n")
        
        logger.info(f"Performance report generated: {report_file}")
        return report_file
    
    def save_raw_data(self, websocket_data: Dict, api_data: List[Dict], system_data: List[Dict]):
        """Save raw test data for further analysis"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save as JSON
        data = {
            'timestamp': timestamp,
            'websocket_data': websocket_data,
            'api_data': api_data,
            'system_data': system_data
        }
        
        json_file = f"{self.results_dir}/raw_data_{timestamp}.json"
        with open(json_file, 'w') as f:
            json.dump(data, f, indent=2)
        
        logger.info(f"Raw data saved: {json_file}")
        return json_file

class PerformanceTestSuite:
    """Main performance test suite"""
    
    def __init__(self):
        self.config = PerformanceTestConfig()
        self.system_monitor = SystemMonitor()
        self.analyzer = PerformanceAnalyzer()
        
    async def run_websocket_tests(self):
        """Run WebSocket performance tests"""
        logger.info("Starting WebSocket performance tests...")
        
        websocket_tester = WebSocketLoadTester(self.config)
        connection_stats, message_stats = await websocket_tester.run_load_test()
        
        return connection_stats, message_stats
    
    def run_api_tests(self):
        """Run API performance tests"""
        logger.info("Starting API performance tests...")
        
        api_tester = APILoadTester(self.config)
        return api_tester.run_load_test()
    
    async def run_comprehensive_tests(self):
        """Run comprehensive performance test suite"""
        logger.info("Starting comprehensive performance test suite...")
        
        # Start system monitoring
        self.system_monitor.start_monitoring()
        
        try:
            # Run WebSocket tests
            logger.info("Running WebSocket load tests...")
            connection_stats, message_stats = await self.run_websocket_tests()
            
            # Run API tests
            logger.info("Running API load tests...")
            api_results = self.run_api_tests()
            
            # Stop monitoring
            system_metrics = self.system_monitor.stop_monitoring()
            
            # Analyze results
            logger.info("Analyzing test results...")
            websocket_analysis = self.analyzer.analyze_websocket_results(connection_stats, message_stats)
            api_analysis = self.analyzer.analyze_api_results(api_results)
            system_analysis = self.analyzer.analyze_system_metrics(system_metrics)
            
            # Generate reports
            report_file = self.analyzer.generate_report(websocket_analysis, api_analysis, system_analysis)
            
            # Save raw data
            raw_data_file = self.analyzer.save_raw_data(
                {'connection_stats': connection_stats, 'message_stats': message_stats},
                api_results,
                system_metrics
            )
            
            logger.info("Performance test suite completed successfully!")
            
            return {
                'websocket_analysis': websocket_analysis,
                'api_analysis': api_analysis,
                'system_analysis': system_analysis,
                'report_file': report_file,
                'raw_data_file': raw_data_file
            }
            
        except Exception as e:
            logger.error(f"Error in performance tests: {e}")
            self.system_monitor.stop_monitoring()
            raise

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='LabMonitor Performance Test Suite')
    parser.add_argument('--backend-url', default='http://localhost:4000', help='Backend URL')
    parser.add_argument('--max-connections', type=int, default=1000, help='Maximum concurrent WebSocket connections')
    parser.add_argument('--test-duration', type=int, default=300, help='Test duration in seconds')
    parser.add_argument('--api-requests', type=int, default=10000, help='Number of API requests')
    parser.add_argument('--quick-test', action='store_true', help='Run quick test with reduced parameters')
    
    args = parser.parse_args()
    
    # Initialize test suite
    test_suite = PerformanceTestSuite()
    
    # Update config based on arguments
    test_suite.config.backend_url = args.backend_url
    test_suite.config.websocket_url = args.backend_url.replace('http', 'ws') + '/ws'
    test_suite.config.max_concurrent_connections = args.max_connections
    test_suite.config.test_duration = args.test_duration
    test_suite.config.api_test_requests = args.api_requests
    
    # Quick test mode
    if args.quick_test:
        test_suite.config.max_concurrent_connections = 100
        test_suite.config.test_duration = 60
        test_suite.config.api_test_requests = 1000
        test_suite.config.ramp_up_time = 10
    
    logger.info(f"Performance test configuration:")
    logger.info(f"  Backend URL: {test_suite.config.backend_url}")
    logger.info(f"  Max WebSocket connections: {test_suite.config.max_concurrent_connections}")
    logger.info(f"  Test duration: {test_suite.config.test_duration}s")
    logger.info(f"  API requests: {test_suite.config.api_test_requests}")
    
    try:
        # Run comprehensive tests
        results = asyncio.run(test_suite.run_comprehensive_tests())
        
        print("\n" + "="*60)
        print("🎉 PERFORMANCE TEST COMPLETED SUCCESSFULLY!")
        print("="*60)
        print(f"📊 Report: {results['report_file']}")
        print(f"📁 Raw Data: {results['raw_data_file']}")
        
        # Print summary
        if results['api_analysis']:
            api = results['api_analysis']
            print(f"\n📈 API Performance Summary:")
            print(f"  Success Rate: {api.get('success_rate', 0):.2f}%")
            print(f"  Average Response Time: {api.get('avg_response_time', 0):.2f}ms")
            print(f"  95th Percentile: {api.get('p95_response_time', 0):.2f}ms")
        
        if results['websocket_analysis']:
            ws = results['websocket_analysis']
            conn = ws.get('connection_analysis', {})
            print(f"\n🔌 WebSocket Performance Summary:")
            print(f"  Connection Success Rate: {conn.get('success_rate', 0):.2f}%")
            print(f"  Average Connection Time: {conn.get('avg_connect_time', 0):.3f}s")
        
        if results['system_analysis']:
            sys_stats = results['system_analysis']
            cpu = sys_stats.get('cpu_stats', {})
            mem = sys_stats.get('memory_stats', {})
            print(f"\n💻 System Performance Summary:")
            print(f"  Peak CPU: {cpu.get('max', 0):.2f}%")
            print(f"  Peak Memory: {mem.get('max_mb', 0):.2f}MB")
        
        return 0
        
    except Exception as e:
        logger.error(f"Performance test failed: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
