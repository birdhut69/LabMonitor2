#!/usr/bin/env python3
"""
LabMonitor Performance Test Runner
Orchestrates comprehensive performance testing including load tests, stress tests, and network tests
"""

import os
import sys
import subprocess
import time
import json
import logging
from datetime import datetime
from pathlib import Path
import argparse

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('test_runner.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class PerformanceTestRunner:
    """Orchestrates and runs all performance tests"""
    
    def __init__(self, backend_url: str = "http://localhost:4000"):
        self.backend_url = backend_url
        self.test_results_dir = Path("performance_results")
        self.test_results_dir.mkdir(exist_ok=True)
        self.test_results = {}
        
    def check_dependencies(self):
        """Check if all required dependencies are installed"""
        logger.info("Checking dependencies...")
        
        required_packages = [
            'requests', 'websockets', 'psutil', 'pandas', 'matplotlib', 
            'seaborn', 'netifaces', 'asyncio'
        ]
        
        missing_packages = []
        for package in required_packages:
            try:
                __import__(package)
            except ImportError:
                missing_packages.append(package)
        
        if missing_packages:
            logger.error(f"Missing required packages: {missing_packages}")
            logger.info("Install with: pip install " + " ".join(missing_packages))
            return False
        
        logger.info("All dependencies satisfied")
        return True
    
    def check_backend_connectivity(self):
        """Check if backend is accessible"""
        logger.info("Checking backend connectivity...")
        
        try:
            import requests
            response = requests.get(f"{self.backend_url}/api/health", timeout=10)
            if response.status_code == 200:
                logger.info("Backend is accessible")
                return True
            else:
                logger.error(f"Backend returned status {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"Cannot connect to backend: {e}")
            return False
    
    def run_load_tests(self, quick_mode: bool = False):
        """Run comprehensive load tests"""
        logger.info("Starting load tests...")
        
        try:
            cmd = [
                sys.executable, "performance_test_suite.py",
                "--backend-url", self.backend_url
            ]
            
            if quick_mode:
                cmd.append("--quick-test")
            
            result = subprocess.run(
                cmd,
                cwd=self.test_results_dir.parent / "testing",
                capture_output=True,
                text=True,
                timeout=3600  # 1 hour timeout
            )
            
            if result.returncode == 0:
                logger.info("Load tests completed successfully")
                self.test_results['load_tests'] = {
                    'status': 'success',
                    'output': result.stdout,
                    'timestamp': datetime.now().isoformat()
                }
                return True
            else:
                logger.error(f"Load tests failed: {result.stderr}")
                self.test_results['load_tests'] = {
                    'status': 'failed',
                    'error': result.stderr,
                    'timestamp': datetime.now().isoformat()
                }
                return False
                
        except subprocess.TimeoutExpired:
            logger.error("Load tests timed out")
            return False
        except Exception as e:
            logger.error(f"Error running load tests: {e}")
            return False
    
    def run_network_tests(self, quick_mode: bool = False):
        """Run network performance tests"""
        logger.info("Starting network tests...")
        
        try:
            cmd = [
                sys.executable, "network_performance_test.py",
                "--backend-url", self.backend_url
            ]
            
            if quick_mode:
                cmd.append("--quick-test")
            
            result = subprocess.run(
                cmd,
                cwd=self.test_results_dir.parent / "testing",
                capture_output=True,
                text=True,
                timeout=1800  # 30 minutes timeout
            )
            
            if result.returncode == 0:
                logger.info("Network tests completed successfully")
                self.test_results['network_tests'] = {
                    'status': 'success',
                    'output': result.stdout,
                    'timestamp': datetime.now().isoformat()
                }
                return True
            else:
                logger.error(f"Network tests failed: {result.stderr}")
                self.test_results['network_tests'] = {
                    'status': 'failed',
                    'error': result.stderr,
                    'timestamp': datetime.now().isoformat()
                }
                return False
                
        except subprocess.TimeoutExpired:
            logger.error("Network tests timed out")
            return False
        except Exception as e:
            logger.error(f"Error running network tests: {e}")
            return False
    
    def run_stress_tests(self):
        """Run stress tests to find system limits"""
        logger.info("Starting stress tests...")
        
        try:
            # Run multiple load test iterations with increasing load
            stress_results = []
            
            connection_counts = [100, 500, 1000, 2000, 5000]
            
            for count in connection_counts:
                logger.info(f"Running stress test with {count} connections...")
                
                cmd = [
                    sys.executable, "performance_test_suite.py",
                    "--backend-url", self.backend_url,
                    "--max-connections", str(count),
                    "--test-duration", "120",  # 2 minutes
                    "--api-requests", str(count * 10)
                ]
                
                result = subprocess.run(
                    cmd,
                    cwd=self.test_results_dir.parent / "testing",
                    capture_output=True,
                    text=True,
                    timeout=600  # 10 minutes timeout
                )
                
                stress_results.append({
                    'connections': count,
                    'success': result.returncode == 0,
                    'output': result.stdout if result.returncode == 0 else result.stderr,
                    'timestamp': datetime.now().isoformat()
                })
                
                # If test failed, we've likely found the limit
                if result.returncode != 0:
                    logger.warning(f"Stress test failed at {count} connections")
                    break
                
                # Brief pause between tests
                time.sleep(30)
            
            self.test_results['stress_tests'] = stress_results
            logger.info("Stress tests completed")
            return True
            
        except Exception as e:
            logger.error(f"Error running stress tests: {e}")
            return False
    
    def run_memory_leak_tests(self):
        """Run tests to detect memory leaks"""
        logger.info("Starting memory leak tests...")
        
        try:
            cmd = [
                sys.executable, "performance_test_suite.py",
                "--backend-url", self.backend_url,
                "--max-connections", "500",
                "--test-duration", "1800",  # 30 minutes
                "--api-requests", "50000"
            ]
            
            result = subprocess.run(
                cmd,
                cwd=self.test_results_dir.parent / "testing",
                capture_output=True,
                text=True,
                timeout=2400  # 40 minutes timeout
            )
            
            if result.returncode == 0:
                logger.info("Memory leak tests completed successfully")
                self.test_results['memory_leak_tests'] = {
                    'status': 'success',
                    'output': result.stdout,
                    'timestamp': datetime.now().isoformat()
                }
                return True
            else:
                logger.error(f"Memory leak tests failed: {result.stderr}")
                self.test_results['memory_leak_tests'] = {
                    'status': 'failed',
                    'error': result.stderr,
                    'timestamp': datetime.now().isoformat()
                }
                return False
                
        except subprocess.TimeoutExpired:
            logger.error("Memory leak tests timed out")
            return False
        except Exception as e:
            logger.error(f"Error running memory leak tests: {e}")
            return False
    
    def run_concurrent_user_simulation(self):
        """Simulate concurrent users with realistic usage patterns"""
        logger.info("Starting concurrent user simulation...")
        
        # This would simulate real user behavior patterns
        # For now, we'll run a scaled version of the load test
        
        try:
            cmd = [
                sys.executable, "performance_test_suite.py",
                "--backend-url", self.backend_url,
                "--max-connections", "1000",
                "--test-duration", "900",  # 15 minutes
                "--api-requests", "10000"
            ]
            
            result = subprocess.run(
                cmd,
                cwd=self.test_results_dir.parent / "testing",
                capture_output=True,
                text=True,
                timeout=1200  # 20 minutes timeout
            )
            
            if result.returncode == 0:
                logger.info("Concurrent user simulation completed successfully")
                self.test_results['concurrent_user_simulation'] = {
                    'status': 'success',
                    'output': result.stdout,
                    'timestamp': datetime.now().isoformat()
                }
                return True
            else:
                logger.error(f"Concurrent user simulation failed: {result.stderr}")
                self.test_results['concurrent_user_simulation'] = {
                    'status': 'failed',
                    'error': result.stderr,
                    'timestamp': datetime.now().isoformat()
                }
                return False
                
        except subprocess.TimeoutExpired:
            logger.error("Concurrent user simulation timed out")
            return False
        except Exception as e:
            logger.error(f"Error running concurrent user simulation: {e}")
            return False
    
    def generate_comprehensive_report(self):
        """Generate a comprehensive test report"""
        logger.info("Generating comprehensive test report...")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = self.test_results_dir / f"comprehensive_performance_report_{timestamp}.md"
        
        with open(report_file, 'w') as f:
            f.write("# LabMonitor Comprehensive Performance Test Report\n\n")
            f.write(f"**Test Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"**Backend URL:** {self.backend_url}\n\n")
            
            # Executive Summary
            f.write("## Executive Summary\n\n")
            
            total_tests = len(self.test_results)
            successful_tests = sum(1 for result in self.test_results.values() 
                                 if isinstance(result, dict) and result.get('status') == 'success')
            
            f.write(f"- **Total Test Suites:** {total_tests}\n")
            f.write(f"- **Successful Test Suites:** {successful_tests}\n")
            f.write(f"- **Success Rate:** {(successful_tests/total_tests)*100:.1f}%\n\n")
            
            # Test Results Summary
            f.write("## Test Results Summary\n\n")
            f.write("| Test Suite | Status | Timestamp |\n")
            f.write("|------------|--------|----------|\n")
            
            for test_name, result in self.test_results.items():
                if isinstance(result, dict):
                    status = result.get('status', 'unknown')
                    timestamp = result.get('timestamp', 'N/A')
                    status_emoji = "✅" if status == 'success' else "❌"
                    f.write(f"| {test_name.replace('_', ' ').title()} | {status_emoji} {status} | {timestamp} |\n")
                elif isinstance(result, list):
                    # Stress test results
                    successful_stress = sum(1 for r in result if r.get('success', False))
                    total_stress = len(result)
                    status_emoji = "✅" if successful_stress == total_stress else "⚠️"
                    f.write(f"| {test_name.replace('_', ' ').title()} | {status_emoji} {successful_stress}/{total_stress} | - |\n")
            
            f.write("\n")
            
            # Detailed Results
            f.write("## Detailed Results\n\n")
            
            for test_name, result in self.test_results.items():
                f.write(f"### {test_name.replace('_', ' ').title()}\n\n")
                
                if isinstance(result, dict):
                    if result.get('status') == 'success':
                        f.write("**Status:** ✅ Success\n\n")
                        if result.get('output'):
                            # Extract key metrics from output
                            output_lines = result['output'].split('\n')
                            for line in output_lines:
                                if 'Summary:' in line or 'Rate:' in line or 'Time:' in line:
                                    f.write(f"- {line.strip()}\n")
                    else:
                        f.write("**Status:** ❌ Failed\n\n")
                        if result.get('error'):
                            f.write(f"**Error:** {result['error']}\n\n")
                
                elif isinstance(result, list):
                    # Stress test results
                    f.write("**Stress Test Results:**\n\n")
                    f.write("| Connections | Status | Notes |\n")
                    f.write("|-------------|--------|-------|\n")
                    
                    for stress_result in result:
                        connections = stress_result.get('connections', 0)
                        success = stress_result.get('success', False)
                        status_emoji = "✅" if success else "❌"
                        notes = "Success" if success else "Failed/Limit reached"
                        f.write(f"| {connections} | {status_emoji} | {notes} |\n")
                    f.write("\n")
            
            # Recommendations
            f.write("## Performance Recommendations\n\n")
            
            # Analyze results for recommendations
            if self.test_results.get('load_tests', {}).get('status') == 'success':
                f.write("✅ **Load Tests:** System handles expected load well\n")
            else:
                f.write("⚠️ **Load Tests:** System may struggle under expected load. Consider optimization.\n")
            
            if self.test_results.get('network_tests', {}).get('status') == 'success':
                f.write("✅ **Network Tests:** System performs well under various network conditions\n")
            else:
                f.write("⚠️ **Network Tests:** System performance degrades significantly under poor network conditions\n")
            
            stress_results = self.test_results.get('stress_tests', [])
            if stress_results:
                max_successful = max((r.get('connections', 0) for r in stress_results if r.get('success', False)), default=0)
                if max_successful >= 1000:
                    f.write(f"✅ **Stress Tests:** System can handle up to {max_successful} concurrent connections\n")
                else:
                    f.write(f"⚠️ **Stress Tests:** System limit appears to be around {max_successful} connections. Consider scaling improvements.\n")
            
            f.write("\n### Optimization Suggestions\n\n")
            f.write("1. **WebSocket Optimization:**\n")
            f.write("   - Implement message compression\n")
            f.write("   - Add connection pooling\n")
            f.write("   - Optimize heartbeat intervals\n\n")
            
            f.write("2. **API Performance:**\n")
            f.write("   - Add response caching\n")
            f.write("   - Implement database query optimization\n")
            f.write("   - Use CDN for static assets\n\n")
            
            f.write("3. **System Scalability:**\n")
            f.write("   - Consider horizontal scaling\n")
            f.write("   - Implement load balancing\n")
            f.write("   - Add monitoring and alerting\n\n")
            
            f.write("4. **Network Resilience:**\n")
            f.write("   - Implement retry mechanisms\n")
            f.write("   - Add circuit breakers\n")
            f.write("   - Use adaptive timeouts\n\n")
        
        logger.info(f"Comprehensive report generated: {report_file}")
        return report_file
    
    def save_test_results(self):
        """Save test results as JSON"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results_file = self.test_results_dir / f"test_results_{timestamp}.json"
        
        with open(results_file, 'w') as f:
            json.dump(self.test_results, f, indent=2)
        
        logger.info(f"Test results saved: {results_file}")
        return results_file
    
    def run_comprehensive_tests(self, quick_mode: bool = False, include_stress: bool = True):
        """Run the complete performance test suite"""
        logger.info("Starting comprehensive performance test suite...")
        
        start_time = time.time()
        
        # Pre-flight checks
        if not self.check_dependencies():
            return False
        
        if not self.check_backend_connectivity():
            return False
        
        success_count = 0
        total_tests = 0
        
        # Run load tests
        total_tests += 1
        if self.run_load_tests(quick_mode):
            success_count += 1
        
        # Run network tests
        total_tests += 1
        if self.run_network_tests(quick_mode):
            success_count += 1
        
        # Run stress tests (only if not in quick mode)
        if include_stress and not quick_mode:
            total_tests += 1
            if self.run_stress_tests():
                success_count += 1
        
        # Run memory leak tests (only in full mode)
        if not quick_mode:
            total_tests += 1
            if self.run_memory_leak_tests():
                success_count += 1
        
        # Run concurrent user simulation
        total_tests += 1
        if self.run_concurrent_user_simulation():
            success_count += 1
        
        # Generate reports
        report_file = self.generate_comprehensive_report()
        results_file = self.save_test_results()
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Print summary
        print("\n" + "="*80)
        print("🎯 COMPREHENSIVE PERFORMANCE TEST SUITE COMPLETED!")
        print("="*80)
        print(f"📊 Test Results: {success_count}/{total_tests} test suites passed")
        print(f"⏱️  Total Duration: {duration/60:.1f} minutes")
        print(f"📄 Comprehensive Report: {report_file}")
        print(f"📁 Raw Results: {results_file}")
        
        success_rate = (success_count / total_tests) * 100
        
        if success_rate >= 80:
            print("✅ Overall Status: PASS - System performance meets requirements")
        elif success_rate >= 60:
            print("⚠️  Overall Status: MARGINAL - Some performance issues identified")
        else:
            print("❌ Overall Status: FAIL - Significant performance issues detected")
        
        print("="*80)
        
        return success_rate >= 80

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='LabMonitor Performance Test Runner')
    parser.add_argument('--backend-url', default='http://localhost:4000', 
                       help='Backend URL (default: http://localhost:4000)')
    parser.add_argument('--quick', action='store_true', 
                       help='Run quick tests with reduced parameters')
    parser.add_argument('--no-stress', action='store_true', 
                       help='Skip stress tests')
    parser.add_argument('--load-only', action='store_true', 
                       help='Run only load tests')
    parser.add_argument('--network-only', action='store_true', 
                       help='Run only network tests')
    
    args = parser.parse_args()
    
    # Initialize test runner
    runner = PerformanceTestRunner(args.backend_url)
    
    try:
        if args.load_only:
            success = runner.run_load_tests(args.quick)
        elif args.network_only:
            success = runner.run_network_tests(args.quick)
        else:
            success = runner.run_comprehensive_tests(
                quick_mode=args.quick, 
                include_stress=not args.no_stress
            )
        
        return 0 if success else 1
        
    except KeyboardInterrupt:
        logger.info("Test execution interrupted by user")
        return 1
    except Exception as e:
        logger.error(f"Test execution failed: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
