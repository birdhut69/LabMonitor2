#!/usr/bin/env python3
"""
LabMonitor Network Performance Testing
Tests WebSocket and API performance under various network conditions (latency, packet loss, bandwidth)
"""

import asyncio
import websockets
import requests
import json
import time
import subprocess
import platform
import logging
import statistics
from datetime import datetime
from typing import Dict, List, Optional
import netifaces
import psutil

logger = logging.getLogger(__name__)

class NetworkConditionSimulator:
    """Simulate various network conditions using tc (traffic control) on Linux/macOS"""
    
    def __init__(self):
        self.interface = self._get_default_interface()
        self.original_rules = []
        self.is_windows = platform.system() == "Windows"
        
    def _get_default_interface(self) -> str:
        """Get the default network interface"""
        try:
            if platform.system() == "Windows":
                # On Windows, we'll use a different approach
                return "Ethernet"
            else:
                # Linux/macOS
                gateways = netifaces.gateways()
                default_gateway = gateways['default'][netifaces.AF_INET]
                return default_gateway[1]
        except:
            # Fallback
            if platform.system() == "Windows":
                return "Ethernet"
            else:
                return "eth0"
    
    def apply_latency(self, latency_ms: int):
        """Apply network latency"""
        if self.is_windows:
            logger.warning("Network simulation not supported on Windows. Install clumsy or similar tool.")
            return
            
        try:
            cmd = f"sudo tc qdisc add dev {self.interface} root netem delay {latency_ms}ms"
            subprocess.run(cmd.split(), check=True, capture_output=True)
            logger.info(f"Applied {latency_ms}ms latency to {self.interface}")
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to apply latency: {e}")
    
    def apply_packet_loss(self, loss_percent: float):
        """Apply packet loss"""
        if self.is_windows:
            logger.warning("Network simulation not supported on Windows")
            return
            
        try:
            cmd = f"sudo tc qdisc add dev {self.interface} root netem loss {loss_percent}%"
            subprocess.run(cmd.split(), check=True, capture_output=True)
            logger.info(f"Applied {loss_percent}% packet loss to {self.interface}")
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to apply packet loss: {e}")
    
    def apply_bandwidth_limit(self, bandwidth_kbps: int):
        """Apply bandwidth limitation"""
        if self.is_windows:
            logger.warning("Network simulation not supported on Windows")
            return
            
        try:
            # Create a class-based queuing discipline
            cmd1 = f"sudo tc qdisc add dev {self.interface} root handle 1: htb default 12"
            cmd2 = f"sudo tc class add dev {self.interface} parent 1: classid 1:1 htb rate {bandwidth_kbps}kbit"
            cmd3 = f"sudo tc class add dev {self.interface} parent 1:1 classid 1:12 htb rate {bandwidth_kbps}kbit ceil {bandwidth_kbps}kbit"
            
            for cmd in [cmd1, cmd2, cmd3]:
                subprocess.run(cmd.split(), check=True, capture_output=True)
            
            logger.info(f"Applied {bandwidth_kbps}kbps bandwidth limit to {self.interface}")
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to apply bandwidth limit: {e}")
    
    def apply_combined_conditions(self, latency_ms: int, loss_percent: float, bandwidth_kbps: int):
        """Apply combined network conditions"""
        if self.is_windows:
            logger.warning("Network simulation not supported on Windows")
            return
            
        try:
            # Combined netem rule
            cmd = (f"sudo tc qdisc add dev {self.interface} root netem "
                  f"delay {latency_ms}ms loss {loss_percent}% rate {bandwidth_kbps}kbit")
            subprocess.run(cmd.split(), check=True, capture_output=True)
            logger.info(f"Applied combined conditions: {latency_ms}ms latency, "
                       f"{loss_percent}% loss, {bandwidth_kbps}kbps bandwidth")
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to apply combined conditions: {e}")
    
    def clear_rules(self):
        """Clear all traffic control rules"""
        if self.is_windows:
            return
            
        try:
            cmd = f"sudo tc qdisc del dev {self.interface} root"
            subprocess.run(cmd.split(), check=True, capture_output=True)
            logger.info(f"Cleared traffic control rules for {self.interface}")
        except subprocess.CalledProcessError:
            # It's OK if there were no rules to delete
            pass

class NetworkPerformanceTester:
    """Test performance under various network conditions"""
    
    def __init__(self, backend_url: str = "http://localhost:4000"):
        self.backend_url = backend_url
        self.websocket_url = backend_url.replace('http', 'ws') + '/ws'
        self.simulator = NetworkConditionSimulator()
        self.test_results = []
        
    async def test_websocket_latency(self, num_messages: int = 100) -> Dict:
        """Test WebSocket message latency"""
        try:
            uri = f"{self.websocket_url}?deviceId=latency_test&token=test_token"
            
            async with websockets.connect(uri) as websocket:
                latencies = []
                
                for i in range(num_messages):
                    # Send ping message
                    message = {
                        'type': 'ping',
                        'timestamp': time.time(),
                        'sequence': i
                    }
                    
                    start_time = time.time()
                    await websocket.send(json.dumps(message))
                    
                    # Wait for response
                    try:
                        response = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                        end_time = time.time()
                        
                        latency = (end_time - start_time) * 1000  # Convert to milliseconds
                        latencies.append(latency)
                        
                        # Small delay between messages
                        await asyncio.sleep(0.1)
                        
                    except asyncio.TimeoutError:
                        logger.warning(f"Message {i} timed out")
                        continue
                
                if latencies:
                    return {
                        'avg_latency': statistics.mean(latencies),
                        'min_latency': min(latencies),
                        'max_latency': max(latencies),
                        'p95_latency': self._percentile(latencies, 95),
                        'p99_latency': self._percentile(latencies, 99),
                        'total_messages': len(latencies),
                        'success_rate': len(latencies) / num_messages * 100
                    }
                else:
                    return {'error': 'No successful messages'}
                    
        except Exception as e:
            return {'error': str(e)}
    
    def test_api_latency(self, num_requests: int = 100) -> Dict:
        """Test API request latency"""
        session = requests.Session()
        latencies = []
        
        for i in range(num_requests):
            try:
                start_time = time.time()
                response = session.get(f"{self.backend_url}/api/health", timeout=10)
                end_time = time.time()
                
                if response.status_code == 200:
                    latency = (end_time - start_time) * 1000  # Convert to milliseconds
                    latencies.append(latency)
                
                time.sleep(0.1)  # Small delay between requests
                
            except Exception as e:
                logger.warning(f"Request {i} failed: {e}")
                continue
        
        if latencies:
            return {
                'avg_latency': statistics.mean(latencies),
                'min_latency': min(latencies),
                'max_latency': max(latencies),
                'p95_latency': self._percentile(latencies, 95),
                'p99_latency': self._percentile(latencies, 99),
                'total_requests': len(latencies),
                'success_rate': len(latencies) / num_requests * 100
            }
        else:
            return {'error': 'No successful requests'}
    
    def test_throughput(self, duration_seconds: int = 60) -> Dict:
        """Test data throughput"""
        session = requests.Session()
        bytes_transferred = 0
        requests_completed = 0
        start_time = time.time()
        
        while time.time() - start_time < duration_seconds:
            try:
                response = session.get(f"{self.backend_url}/api/devices", timeout=10)
                if response.status_code == 200:
                    bytes_transferred += len(response.content)
                    requests_completed += 1
                
                time.sleep(0.1)
                
            except Exception as e:
                logger.warning(f"Throughput test request failed: {e}")
                continue
        
        actual_duration = time.time() - start_time
        throughput_bps = bytes_transferred / actual_duration if actual_duration > 0 else 0
        throughput_kbps = throughput_bps / 1024
        requests_per_second = requests_completed / actual_duration if actual_duration > 0 else 0
        
        return {
            'bytes_transferred': bytes_transferred,
            'requests_completed': requests_completed,
            'duration': actual_duration,
            'throughput_bps': throughput_bps,
            'throughput_kbps': throughput_kbps,
            'requests_per_second': requests_per_second
        }
    
    async def run_network_condition_tests(self):
        """Run tests under various network conditions"""
        test_scenarios = [
            # Normal conditions
            {'name': 'Normal', 'latency': 0, 'loss': 0, 'bandwidth': 0},
            
            # High latency scenarios
            {'name': 'High Latency (100ms)', 'latency': 100, 'loss': 0, 'bandwidth': 0},
            {'name': 'Very High Latency (500ms)', 'latency': 500, 'loss': 0, 'bandwidth': 0},
            
            # Packet loss scenarios
            {'name': 'Low Packet Loss (1%)', 'latency': 0, 'loss': 1, 'bandwidth': 0},
            {'name': 'High Packet Loss (5%)', 'latency': 0, 'loss': 5, 'bandwidth': 0},
            
            # Bandwidth limitations
            {'name': 'Low Bandwidth (256kbps)', 'latency': 0, 'loss': 0, 'bandwidth': 256},
            {'name': 'Very Low Bandwidth (64kbps)', 'latency': 0, 'loss': 0, 'bandwidth': 64},
            
            # Combined poor conditions
            {'name': 'Poor Connection', 'latency': 200, 'loss': 2, 'bandwidth': 128},
            {'name': 'Very Poor Connection', 'latency': 500, 'loss': 5, 'bandwidth': 64},
        ]
        
        results = []
        
        for scenario in test_scenarios:
            logger.info(f"Testing scenario: {scenario['name']}")
            
            # Clear previous rules
            self.simulator.clear_rules()
            time.sleep(2)
            
            # Apply network conditions
            if scenario['latency'] > 0 or scenario['loss'] > 0 or scenario['bandwidth'] > 0:
                if scenario['latency'] > 0 and scenario['loss'] > 0 and scenario['bandwidth'] > 0:
                    self.simulator.apply_combined_conditions(
                        scenario['latency'], scenario['loss'], scenario['bandwidth']
                    )
                elif scenario['latency'] > 0:
                    self.simulator.apply_latency(scenario['latency'])
                elif scenario['loss'] > 0:
                    self.simulator.apply_packet_loss(scenario['loss'])
                elif scenario['bandwidth'] > 0:
                    self.simulator.apply_bandwidth_limit(scenario['bandwidth'])
                
                # Wait for conditions to take effect
                time.sleep(5)
            
            # Run tests
            logger.info(f"Running WebSocket latency test for {scenario['name']}")
            websocket_results = await self.test_websocket_latency(50)
            
            logger.info(f"Running API latency test for {scenario['name']}")
            api_results = self.test_api_latency(50)
            
            logger.info(f"Running throughput test for {scenario['name']}")
            throughput_results = self.test_throughput(30)
            
            scenario_results = {
                'scenario': scenario,
                'websocket_results': websocket_results,
                'api_results': api_results,
                'throughput_results': throughput_results,
                'timestamp': datetime.now().isoformat()
            }
            
            results.append(scenario_results)
            
            # Clear rules after test
            self.simulator.clear_rules()
            time.sleep(2)
        
        return results
    
    def _percentile(self, data: List[float], percentile: int) -> float:
        """Calculate percentile"""
        if not data:
            return 0.0
        sorted_data = sorted(data)
        index = int(len(sorted_data) * percentile / 100)
        return sorted_data[min(index, len(sorted_data) - 1)]
    
    def generate_network_report(self, results: List[Dict]) -> str:
        """Generate network performance report"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = f"network_performance_report_{timestamp}.md"
        
        with open(report_file, 'w') as f:
            f.write("# LabMonitor Network Performance Report\n\n")
            f.write(f"**Test Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            f.write("## Test Scenarios\n\n")
            
            # Summary table
            f.write("| Scenario | WS Avg Latency | WS Success Rate | API Avg Latency | API Success Rate | Throughput (kbps) |\n")
            f.write("|----------|----------------|-----------------|-----------------|------------------|-------------------|\n")
            
            for result in results:
                scenario = result['scenario']
                ws = result['websocket_results']
                api = result['api_results']
                throughput = result['throughput_results']
                
                ws_latency = ws.get('avg_latency', 0) if 'error' not in ws else 0
                ws_success = ws.get('success_rate', 0) if 'error' not in ws else 0
                api_latency = api.get('avg_latency', 0) if 'error' not in api else 0
                api_success = api.get('success_rate', 0) if 'error' not in api else 0
                tp_kbps = throughput.get('throughput_kbps', 0) if 'error' not in throughput else 0
                
                f.write(f"| {scenario['name']} | {ws_latency:.2f}ms | {ws_success:.1f}% | "
                       f"{api_latency:.2f}ms | {api_success:.1f}% | {tp_kbps:.2f} |\n")
            
            f.write("\n## Detailed Results\n\n")
            
            for result in results:
                scenario = result['scenario']
                f.write(f"### {scenario['name']}\n\n")
                
                if scenario['latency'] > 0 or scenario['loss'] > 0 or scenario['bandwidth'] > 0:
                    f.write("**Network Conditions:**\n")
                    if scenario['latency'] > 0:
                        f.write(f"- Latency: {scenario['latency']}ms\n")
                    if scenario['loss'] > 0:
                        f.write(f"- Packet Loss: {scenario['loss']}%\n")
                    if scenario['bandwidth'] > 0:
                        f.write(f"- Bandwidth Limit: {scenario['bandwidth']}kbps\n")
                    f.write("\n")
                
                # WebSocket results
                ws = result['websocket_results']
                f.write("**WebSocket Performance:**\n")
                if 'error' not in ws:
                    f.write(f"- Average Latency: {ws['avg_latency']:.2f}ms\n")
                    f.write(f"- 95th Percentile: {ws['p95_latency']:.2f}ms\n")
                    f.write(f"- Success Rate: {ws['success_rate']:.1f}%\n")
                else:
                    f.write(f"- Error: {ws['error']}\n")
                f.write("\n")
                
                # API results
                api = result['api_results']
                f.write("**API Performance:**\n")
                if 'error' not in api:
                    f.write(f"- Average Latency: {api['avg_latency']:.2f}ms\n")
                    f.write(f"- 95th Percentile: {api['p95_latency']:.2f}ms\n")
                    f.write(f"- Success Rate: {api['success_rate']:.1f}%\n")
                else:
                    f.write(f"- Error: {api['error']}\n")
                f.write("\n")
                
                # Throughput results
                throughput = result['throughput_results']
                f.write("**Throughput Performance:**\n")
                if 'error' not in throughput:
                    f.write(f"- Throughput: {throughput['throughput_kbps']:.2f} kbps\n")
                    f.write(f"- Requests per Second: {throughput['requests_per_second']:.2f}\n")
                    f.write(f"- Bytes Transferred: {throughput['bytes_transferred']:,}\n")
                else:
                    f.write(f"- Error: {throughput['error']}\n")
                f.write("\n")
            
            # Recommendations
            f.write("## Recommendations\n\n")
            
            # Analyze results for recommendations
            baseline = None
            for result in results:
                if result['scenario']['name'] == 'Normal':
                    baseline = result
                    break
            
            if baseline:
                f.write("**Performance Impact Analysis:**\n\n")
                
                baseline_ws_latency = baseline['websocket_results'].get('avg_latency', 0)
                baseline_api_latency = baseline['api_results'].get('avg_latency', 0)
                baseline_throughput = baseline['throughput_results'].get('throughput_kbps', 0)
                
                for result in results:
                    if result['scenario']['name'] == 'Normal':
                        continue
                    
                    scenario = result['scenario']
                    ws_latency = result['websocket_results'].get('avg_latency', 0)
                    api_latency = result['api_results'].get('avg_latency', 0)
                    throughput = result['throughput_results'].get('throughput_kbps', 0)
                    
                    if baseline_ws_latency > 0:
                        ws_impact = ((ws_latency - baseline_ws_latency) / baseline_ws_latency) * 100
                        if ws_impact > 50:
                            f.write(f"⚠️ **{scenario['name']}**: WebSocket latency increased by {ws_impact:.1f}%\n")
                    
                    if baseline_api_latency > 0:
                        api_impact = ((api_latency - baseline_api_latency) / baseline_api_latency) * 100
                        if api_impact > 50:
                            f.write(f"⚠️ **{scenario['name']}**: API latency increased by {api_impact:.1f}%\n")
                    
                    if baseline_throughput > 0:
                        throughput_impact = ((baseline_throughput - throughput) / baseline_throughput) * 100
                        if throughput_impact > 30:
                            f.write(f"⚠️ **{scenario['name']}**: Throughput decreased by {throughput_impact:.1f}%\n")
                
                f.write("\n**Optimization Recommendations:**\n\n")
                f.write("1. **Connection Management**: Implement connection pooling for HTTP requests\n")
                f.write("2. **WebSocket Optimization**: Add message compression and heartbeat mechanisms\n")
                f.write("3. **Retry Logic**: Implement exponential backoff for failed requests\n")
                f.write("4. **Caching**: Add response caching for frequently requested data\n")
                f.write("5. **Monitoring**: Set up network quality monitoring and alerts\n")
                f.write("6. **Graceful Degradation**: Implement fallback mechanisms for poor network conditions\n")
        
        logger.info(f"Network performance report generated: {report_file}")
        return report_file

async def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='LabMonitor Network Performance Test')
    parser.add_argument('--backend-url', default='http://localhost:4000', help='Backend URL')
    parser.add_argument('--quick-test', action='store_true', help='Run quick test with reduced scenarios')
    
    args = parser.parse_args()
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # Check if running as root (required for traffic control)
    if platform.system() != "Windows" and os.geteuid() != 0:
        logger.warning("Network simulation requires root privileges. Some tests may be skipped.")
    
    # Initialize tester
    tester = NetworkPerformanceTester(args.backend_url)
    
    logger.info("Starting network performance tests...")
    logger.info(f"Backend URL: {args.backend_url}")
    logger.info(f"Platform: {platform.system()}")
    
    try:
        # Run network condition tests
        results = await tester.run_network_condition_tests()
        
        # Generate report
        report_file = tester.generate_network_report(results)
        
        print("\n" + "="*60)
        print("🌐 NETWORK PERFORMANCE TEST COMPLETED!")
        print("="*60)
        print(f"📊 Report: {report_file}")
        
        # Print summary
        print("\n📈 Network Performance Summary:")
        for result in results:
            scenario = result['scenario']
            ws = result['websocket_results']
            api = result['api_results']
            
            ws_latency = ws.get('avg_latency', 0) if 'error' not in ws else 0
            api_latency = api.get('avg_latency', 0) if 'error' not in api else 0
            
            print(f"  {scenario['name']}: WS {ws_latency:.2f}ms, API {api_latency:.2f}ms")
        
        return 0
        
    except Exception as e:
        logger.error(f"Network performance test failed: {e}")
        return 1
    finally:
        # Ensure network rules are cleared
        tester.simulator.clear_rules()

if __name__ == "__main__":
    import sys
    import os
    sys.exit(asyncio.run(main()))
