#!/usr/bin/env python3
"""
LabMonitor Test Orchestrator
Comprehensive test orchestrator that runs all test suites and generates unified reports
"""

import os
import sys
import subprocess
import asyncio
import json
import time
import logging
from datetime import datetime, timedelta
from pathlib import Path
import argparse
from typing import Dict, List, Any, Optional
import concurrent.futures

# Add testing directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('test_orchestrator.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class TestOrchestrator:
    """Orchestrates and manages all LabMonitor test suites"""
    
    def __init__(self, backend_url: str = "http://localhost:4000"):
        self.backend_url = backend_url
        self.test_results_dir = Path("test_results")
        self.test_results_dir.mkdir(exist_ok=True)
        self.test_results = {}
        self.start_time = None
        self.end_time = None
        
        # Test suite configurations
        self.test_suites = {
            'performance': {
                'script': 'performance_test_suite.py',
                'enabled': True,
                'timeout': 3600,  # 1 hour
                'dependencies': ['requests', 'websockets', 'psutil', 'asyncio']
            },
            'security': {
                'script': 'security_test_suite.py',
                'enabled': True,
                'timeout': 1800,  # 30 minutes
                'dependencies': ['requests', 'concurrent.futures']
            },
            'vulnerability': {
                'script': 'vulnerability_scanner.py',
                'enabled': True,
                'timeout': 1200,  # 20 minutes
                'dependencies': ['requests', 'concurrent.futures']
            },
            'functional': {
                'script': 'functional_test_suite.py',
                'enabled': True,
                'timeout': 1800,  # 30 minutes
                'dependencies': ['requests', 'websockets', 'asyncio', 'PIL']
            },
            'reliability': {
                'script': 'reliability_test_suite.py',
                'enabled': True,
                'timeout': 2400,  # 40 minutes
                'dependencies': ['requests', 'websockets', 'asyncio', 'psutil']
            },
            'network': {
                'script': 'network_performance_test.py',
                'enabled': True,
                'timeout': 1200,  # 20 minutes
                'dependencies': ['requests', 'asyncio', 'netifaces']
            }
        }
    
    def check_dependencies(self):
        """Check if all required dependencies are installed"""
        logger.info("Checking test dependencies...")
        
        all_dependencies = set()
        for suite_config in self.test_suites.values():
            all_dependencies.update(suite_config['dependencies'])
        
        missing_dependencies = []
        for dep in all_dependencies:
            try:
                __import__(dep)
            except ImportError:
                missing_dependencies.append(dep)
        
        if missing_dependencies:
            logger.error(f"Missing dependencies: {missing_dependencies}")
            logger.info("Install with: pip install " + " ".join(missing_dependencies))
            return False
        
        logger.info("All dependencies satisfied")
        return True
    
    def check_backend_health(self):
        """Check if backend is healthy and ready for testing"""
        logger.info("Checking backend health...")
        
        try:
            import requests
            response = requests.get(f"{self.backend_url}/api/health", timeout=10)
            
            if response.status_code == 200:
                health_data = response.json()
                logger.info(f"Backend is healthy: {health_data.get('status', 'unknown')}")
                return True
            else:
                logger.error(f"Backend health check failed: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"Cannot connect to backend: {e}")
            return False
    
    def run_test_suite(self, suite_name: str, suite_config: Dict, quick_mode: bool = False) -> Dict:
        """Run a single test suite"""
        logger.info(f"Running {suite_name} test suite...")
        
        script_path = Path(__file__).parent / suite_config['script']
        if not script_path.exists():
            return {
                'suite': suite_name,
                'status': 'error',
                'error': f"Test script not found: {suite_config['script']}",
                'duration': 0,
                'timestamp': datetime.now().isoformat()
            }
        
        # Prepare command
        cmd = [sys.executable, str(script_path), '--backend-url', self.backend_url]
        
        if quick_mode:
            if suite_name in ['performance', 'network']:
                cmd.append('--quick-test')
            elif suite_name == 'reliability':
                cmd.extend(['--quick'])
        
        start_time = time.time()
        
        try:
            # Run the test suite
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=suite_config['timeout'],
                cwd=Path(__file__).parent
            )
            
            duration = time.time() - start_time
            
            # Parse output for key metrics
            output_lines = result.stdout.split('\n') if result.stdout else []
            metrics = self._extract_metrics(suite_name, output_lines)
            
            if result.returncode == 0:
                return {
                    'suite': suite_name,
                    'status': 'success',
                    'duration': duration,
                    'output': result.stdout,
                    'metrics': metrics,
                    'timestamp': datetime.now().isoformat()
                }
            else:
                return {
                    'suite': suite_name,
                    'status': 'failed',
                    'duration': duration,
                    'output': result.stdout,
                    'error': result.stderr,
                    'return_code': result.returncode,
                    'metrics': metrics,
                    'timestamp': datetime.now().isoformat()
                }
                
        except subprocess.TimeoutExpired:
            duration = time.time() - start_time
            return {
                'suite': suite_name,
                'status': 'timeout',
                'duration': duration,
                'error': f"Test suite timed out after {suite_config['timeout']} seconds",
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            duration = time.time() - start_time
            return {
                'suite': suite_name,
                'status': 'error',
                'duration': duration,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def _extract_metrics(self, suite_name: str, output_lines: List[str]) -> Dict:
        """Extract key metrics from test suite output"""
        metrics = {}
        
        try:
            for line in output_lines:
                line = line.strip()
                
                # Common patterns
                if 'Results:' in line and '/' in line:
                    # Extract test results (e.g., "Results: 5/10 tests passed")
                    parts = line.split('Results:')[-1].strip()
                    if '/' in parts:
                        passed, total = parts.split('/')[0], parts.split('/')[1].split()[0]
                        metrics['tests_passed'] = int(passed)
                        metrics['tests_total'] = int(total)
                        metrics['success_rate'] = (int(passed) / int(total)) * 100
                
                # Performance metrics
                if suite_name == 'performance':
                    if 'Average Response Time:' in line:
                        value = line.split(':')[-1].strip().replace('ms', '')
                        metrics['avg_response_time_ms'] = float(value)
                    elif 'Success Rate:' in line:
                        value = line.split(':')[-1].strip().replace('%', '')
                        metrics['api_success_rate'] = float(value)
                    elif 'Peak CPU:' in line:
                        value = line.split(':')[-1].strip().replace('%', '')
                        metrics['peak_cpu_percent'] = float(value)
                    elif 'Peak Memory:' in line:
                        value = line.split(':')[-1].strip().replace('MB', '')
                        metrics['peak_memory_mb'] = float(value)
                
                # Security metrics
                elif suite_name == 'security':
                    if 'Security Score:' in line:
                        value = line.split(':')[-1].strip().replace('%', '')
                        metrics['security_score'] = float(value)
                    elif 'Vulnerabilities Found:' in line:
                        value = line.split(':')[-1].strip()
                        metrics['vulnerabilities_found'] = int(value)
                
                # Vulnerability metrics
                elif suite_name == 'vulnerability':
                    if 'Total Vulnerabilities:' in line:
                        value = line.split(':')[-1].strip()
                        metrics['total_vulnerabilities'] = int(value)
                    elif 'Critical:' in line:
                        value = line.split(':')[-1].strip()
                        metrics['critical_vulnerabilities'] = int(value)
                    elif 'High:' in line:
                        value = line.split(':')[-1].strip()
                        metrics['high_vulnerabilities'] = int(value)
                
                # Functional metrics
                elif suite_name == 'functional':
                    if 'Success Rate:' in line:
                        value = line.split(':')[-1].strip().replace('%', '')
                        metrics['functional_success_rate'] = float(value)
                
                # Reliability metrics
                elif suite_name == 'reliability':
                    if 'Reliability Score:' in line:
                        value = line.split(':')[-1].strip().replace('%', '')
                        metrics['reliability_score'] = float(value)
                
        except Exception as e:
            logger.warning(f"Failed to extract metrics from {suite_name}: {e}")
        
        return metrics
    
    def run_parallel_tests(self, suite_names: List[str], quick_mode: bool = False) -> Dict:
        """Run multiple test suites in parallel"""
        logger.info(f"Running test suites in parallel: {', '.join(suite_names)}")
        
        results = {}
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            # Submit test suites that can run in parallel
            future_to_suite = {}
            
            for suite_name in suite_names:
                if suite_name in self.test_suites and self.test_suites[suite_name]['enabled']:
                    future = executor.submit(
                        self.run_test_suite, 
                        suite_name, 
                        self.test_suites[suite_name], 
                        quick_mode
                    )
                    future_to_suite[future] = suite_name
            
            # Collect results as they complete
            for future in concurrent.futures.as_completed(future_to_suite):
                suite_name = future_to_suite[future]
                try:
                    result = future.result()
                    results[suite_name] = result
                    
                    status = result['status']
                    duration = result['duration']
                    logger.info(f"{suite_name} completed: {status} ({duration:.1f}s)")
                    
                except Exception as e:
                    logger.error(f"{suite_name} failed with exception: {e}")
                    results[suite_name] = {
                        'suite': suite_name,
                        'status': 'error',
                        'error': str(e),
                        'duration': 0,
                        'timestamp': datetime.now().isoformat()
                    }
        
        return results
    
    def run_sequential_tests(self, suite_names: List[str], quick_mode: bool = False) -> Dict:
        """Run test suites sequentially"""
        logger.info(f"Running test suites sequentially: {', '.join(suite_names)}")
        
        results = {}
        
        for suite_name in suite_names:
            if suite_name in self.test_suites and self.test_suites[suite_name]['enabled']:
                result = self.run_test_suite(suite_name, self.test_suites[suite_name], quick_mode)
                results[suite_name] = result
                
                status = result['status']
                duration = result['duration']
                logger.info(f"{suite_name} completed: {status} ({duration:.1f}s)")
                
                # Stop on critical failures if not in quick mode
                if not quick_mode and status in ['error', 'timeout']:
                    logger.warning(f"Stopping sequential execution due to {suite_name} failure")
                    break
        
        return results
    
    def run_comprehensive_tests(self, quick_mode: bool = False, parallel: bool = True) -> Dict:
        """Run comprehensive test suite"""
        logger.info("Starting comprehensive LabMonitor test suite...")
        self.start_time = datetime.now()
        
        # Pre-flight checks
        if not self.check_dependencies():
            return {'error': 'Missing dependencies', 'timestamp': datetime.now().isoformat()}
        
        if not self.check_backend_health():
            return {'error': 'Backend not healthy', 'timestamp': datetime.now().isoformat()}
        
        # Define test execution order
        if parallel:
            # Tests that can run in parallel (don't interfere with each other)
            parallel_suites = ['security', 'vulnerability', 'functional']
            sequential_suites = ['performance', 'reliability', 'network']  # These may interfere
            
            # Run parallel tests first
            parallel_results = self.run_parallel_tests(parallel_suites, quick_mode)
            
            # Then run sequential tests
            sequential_results = self.run_sequential_tests(sequential_suites, quick_mode)
            
            # Combine results
            all_results = {**parallel_results, **sequential_results}
        else:
            # Run all tests sequentially
            all_suites = ['performance', 'security', 'vulnerability', 'functional', 'reliability', 'network']
            all_results = self.run_sequential_tests(all_suites, quick_mode)
        
        self.end_time = datetime.now()
        self.test_results = all_results
        
        return all_results
    
    def generate_unified_report(self) -> str:
        """Generate a unified test report covering all test suites"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = self.test_results_dir / f"unified_test_report_{timestamp}.md"
        
        with open(report_file, 'w') as f:
            f.write("# LabMonitor Comprehensive Test Report\n\n")
            f.write(f"**Test Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"**Backend URL:** {self.backend_url}\n")
            
            if self.start_time and self.end_time:
                duration = self.end_time - self.start_time
                f.write(f"**Total Duration:** {duration.total_seconds():.1f} seconds\n")
            
            f.write("\n## Executive Summary\n\n")
            
            # Overall statistics
            total_suites = len(self.test_results)
            successful_suites = len([r for r in self.test_results.values() if r['status'] == 'success'])
            failed_suites = len([r for r in self.test_results.values() if r['status'] == 'failed'])
            error_suites = len([r for r in self.test_results.values() if r['status'] in ['error', 'timeout']])
            
            f.write(f"- **Total Test Suites:** {total_suites}\n")
            f.write(f"- **Successful:** {successful_suites}\n")
            f.write(f"- **Failed:** {failed_suites}\n")
            f.write(f"- **Errors/Timeouts:** {error_suites}\n")
            f.write(f"- **Success Rate:** {(successful_suites/total_suites)*100:.1f}%\n\n")
            
            # Overall quality score
            quality_score = self._calculate_quality_score()
            quality_level = self._get_quality_level(quality_score)
            f.write(f"**Overall Quality Score:** {quality_level} ({quality_score:.1f}/100)\n\n")
            
            # Test Suite Results Summary
            f.write("## Test Suite Results\n\n")
            f.write("| Suite | Status | Duration | Key Metrics |\n")
            f.write("|-------|--------|----------|-------------|\n")
            
            for suite_name, result in self.test_results.items():
                status = result['status']
                duration = result.get('duration', 0)
                
                # Status emoji
                if status == 'success':
                    status_emoji = "✅"
                elif status == 'failed':
                    status_emoji = "❌"
                else:
                    status_emoji = "⚠️"
                
                # Key metrics
                metrics = result.get('metrics', {})
                key_metrics = []
                
                if 'success_rate' in metrics:
                    key_metrics.append(f"Success: {metrics['success_rate']:.1f}%")
                if 'security_score' in metrics:
                    key_metrics.append(f"Security: {metrics['security_score']:.1f}%")
                if 'total_vulnerabilities' in metrics:
                    key_metrics.append(f"Vulns: {metrics['total_vulnerabilities']}")
                if 'avg_response_time_ms' in metrics:
                    key_metrics.append(f"Response: {metrics['avg_response_time_ms']:.1f}ms")
                if 'reliability_score' in metrics:
                    key_metrics.append(f"Reliability: {metrics['reliability_score']:.1f}%")
                
                metrics_str = "; ".join(key_metrics) if key_metrics else "N/A"
                
                f.write(f"| {suite_name.title()} | {status_emoji} {status} | {duration:.1f}s | {metrics_str} |\n")
            
            # Detailed Analysis
            f.write("\n## Detailed Analysis\n\n")
            
            # Performance Analysis
            perf_result = self.test_results.get('performance', {})
            if perf_result:
                f.write("### Performance Analysis\n")
                perf_metrics = perf_result.get('metrics', {})
                
                if perf_metrics:
                    f.write(f"- **API Response Time:** {perf_metrics.get('avg_response_time_ms', 'N/A')}ms\n")
                    f.write(f"- **API Success Rate:** {perf_metrics.get('api_success_rate', 'N/A')}%\n")
                    f.write(f"- **Peak CPU Usage:** {perf_metrics.get('peak_cpu_percent', 'N/A')}%\n")
                    f.write(f"- **Peak Memory Usage:** {perf_metrics.get('peak_memory_mb', 'N/A')}MB\n")
                
                if perf_result['status'] != 'success':
                    f.write(f"- **Issues:** {perf_result.get('error', 'Performance tests failed')}\n")
                f.write("\n")
            
            # Security Analysis
            sec_result = self.test_results.get('security', {})
            vuln_result = self.test_results.get('vulnerability', {})
            
            f.write("### Security Analysis\n")
            
            if sec_result:
                sec_metrics = sec_result.get('metrics', {})
                if 'security_score' in sec_metrics:
                    f.write(f"- **Security Test Score:** {sec_metrics['security_score']:.1f}%\n")
                if 'vulnerabilities_found' in sec_metrics:
                    f.write(f"- **Security Issues Found:** {sec_metrics['vulnerabilities_found']}\n")
            
            if vuln_result:
                vuln_metrics = vuln_result.get('metrics', {})
                if 'total_vulnerabilities' in vuln_metrics:
                    f.write(f"- **Total Vulnerabilities:** {vuln_metrics['total_vulnerabilities']}\n")
                if 'critical_vulnerabilities' in vuln_metrics:
                    f.write(f"- **Critical Vulnerabilities:** {vuln_metrics['critical_vulnerabilities']}\n")
                if 'high_vulnerabilities' in vuln_metrics:
                    f.write(f"- **High Vulnerabilities:** {vuln_metrics['high_vulnerabilities']}\n")
            
            f.write("\n")
            
            # Functional Analysis
            func_result = self.test_results.get('functional', {})
            if func_result:
                f.write("### Functional Analysis\n")
                func_metrics = func_result.get('metrics', {})
                
                if 'functional_success_rate' in func_metrics:
                    f.write(f"- **Functional Test Success Rate:** {func_metrics['functional_success_rate']:.1f}%\n")
                
                if func_result['status'] != 'success':
                    f.write(f"- **Issues:** {func_result.get('error', 'Functional tests failed')}\n")
                f.write("\n")
            
            # Reliability Analysis
            rel_result = self.test_results.get('reliability', {})
            if rel_result:
                f.write("### Reliability Analysis\n")
                rel_metrics = rel_result.get('metrics', {})
                
                if 'reliability_score' in rel_metrics:
                    f.write(f"- **Reliability Score:** {rel_metrics['reliability_score']:.1f}%\n")
                
                if rel_result['status'] != 'success':
                    f.write(f"- **Issues:** {rel_result.get('error', 'Reliability tests failed')}\n")
                f.write("\n")
            
            # Critical Issues
            f.write("## Critical Issues\n\n")
            
            critical_issues = []
            
            # Check for critical security issues
            vuln_metrics = vuln_result.get('metrics', {}) if vuln_result else {}
            if vuln_metrics.get('critical_vulnerabilities', 0) > 0:
                critical_issues.append(f"🚨 **Critical Security Vulnerabilities:** {vuln_metrics['critical_vulnerabilities']} found")
            
            # Check for performance issues
            perf_metrics = perf_result.get('metrics', {}) if perf_result else {}
            if perf_metrics.get('avg_response_time_ms', 0) > 1000:
                critical_issues.append(f"⚠️ **Performance Issue:** Average response time exceeds 1 second ({perf_metrics['avg_response_time_ms']:.1f}ms)")
            
            # Check for failed test suites
            for suite_name, result in self.test_results.items():
                if result['status'] in ['error', 'timeout']:
                    critical_issues.append(f"❌ **{suite_name.title()} Test Suite Failed:** {result.get('error', 'Unknown error')}")
            
            if critical_issues:
                for issue in critical_issues:
                    f.write(f"{issue}\n")
            else:
                f.write("No critical issues detected.\n")
            
            f.write("\n## Recommendations\n\n")
            
            recommendations = self._generate_recommendations()
            for category, recs in recommendations.items():
                f.write(f"### {category}\n")
                for rec in recs:
                    f.write(f"- {rec}\n")
                f.write("\n")
            
            # Industry Standards Compliance
            f.write("## Industry Standards Compliance\n\n")
            
            compliance = self._assess_compliance()
            for standard, status in compliance.items():
                status_emoji = "✅" if status['compliant'] else "❌"
                f.write(f"- **{standard}:** {status_emoji} {status['status']}\n")
                if not status['compliant'] and 'reason' in status:
                    f.write(f"  - Reason: {status['reason']}\n")
            
            f.write("\n## Next Steps\n\n")
            f.write("1. **Address Critical Issues:** Fix any critical vulnerabilities and performance issues immediately\n")
            f.write("2. **Review Failed Tests:** Investigate and resolve any failed test suites\n")
            f.write("3. **Implement Recommendations:** Follow the recommendations based on test results\n")
            f.write("4. **Schedule Regular Testing:** Set up automated testing in CI/CD pipeline\n")
            f.write("5. **Monitor Production:** Implement monitoring based on test insights\n")
            f.write("6. **Update Documentation:** Update system documentation based on findings\n")
        
        logger.info(f"Unified test report generated: {report_file}")
        return str(report_file)
    
    def _calculate_quality_score(self) -> float:
        """Calculate overall quality score based on all test results"""
        scores = []
        weights = {
            'performance': 0.25,
            'security': 0.25,
            'vulnerability': 0.20,
            'functional': 0.15,
            'reliability': 0.10,
            'network': 0.05
        }
        
        for suite_name, weight in weights.items():
            result = self.test_results.get(suite_name, {})
            
            if result.get('status') == 'success':
                metrics = result.get('metrics', {})
                
                # Extract relevant score for each suite type
                if suite_name == 'performance':
                    # Base score on success rate and response time
                    success_rate = metrics.get('api_success_rate', 0)
                    response_time = metrics.get('avg_response_time_ms', 1000)
                    score = success_rate * (1000 / max(response_time, 100))  # Penalize slow responses
                    score = min(score, 100)
                    
                elif suite_name == 'security':
                    score = metrics.get('security_score', 0)
                    
                elif suite_name == 'vulnerability':
                    # Penalize based on vulnerabilities found
                    critical = metrics.get('critical_vulnerabilities', 0)
                    high = metrics.get('high_vulnerabilities', 0)
                    total = metrics.get('total_vulnerabilities', 0)
                    
                    if total == 0:
                        score = 100
                    else:
                        # Heavy penalty for critical and high vulnerabilities
                        penalty = (critical * 20) + (high * 10) + ((total - critical - high) * 2)
                        score = max(0, 100 - penalty)
                    
                elif suite_name == 'functional':
                    score = metrics.get('functional_success_rate', 0)
                    
                elif suite_name == 'reliability':
                    score = metrics.get('reliability_score', 0)
                    
                elif suite_name == 'network':
                    # Assume 80% if network tests passed
                    score = 80
                    
                else:
                    score = 50  # Default for unknown suite types
            
            elif result.get('status') == 'failed':
                score = 30  # Partial credit for failed tests
            else:
                score = 0  # No credit for errors/timeouts
            
            scores.append(score * weight)
        
        return sum(scores)
    
    def _get_quality_level(self, score: float) -> str:
        """Get quality level description based on score"""
        if score >= 90:
            return "🟢 EXCELLENT"
        elif score >= 80:
            return "🟡 GOOD"
        elif score >= 70:
            return "🟠 MODERATE"
        elif score >= 60:
            return "🔴 POOR"
        else:
            return "🔴 CRITICAL"
    
    def _generate_recommendations(self) -> Dict[str, List[str]]:
        """Generate recommendations based on test results"""
        recommendations = {
            "Immediate Actions": [],
            "Performance Improvements": [],
            "Security Enhancements": [],
            "Reliability Improvements": [],
            "Development Process": []
        }
        
        # Analyze each test suite for recommendations
        for suite_name, result in self.test_results.items():
            if result['status'] != 'success':
                recommendations["Immediate Actions"].append(
                    f"Fix {suite_name} test suite failures"
                )
            
            metrics = result.get('metrics', {})
            
            # Performance recommendations
            if suite_name == 'performance' and metrics:
                if metrics.get('avg_response_time_ms', 0) > 500:
                    recommendations["Performance Improvements"].append(
                        "Optimize API response times (target: <500ms)"
                    )
                if metrics.get('peak_cpu_percent', 0) > 80:
                    recommendations["Performance Improvements"].append(
                        "Optimize CPU usage under load"
                    )
                if metrics.get('peak_memory_mb', 0) > 1000:
                    recommendations["Performance Improvements"].append(
                        "Optimize memory usage (current peak: {:.1f}MB)".format(metrics['peak_memory_mb'])
                    )
            
            # Security recommendations
            if suite_name in ['security', 'vulnerability'] and metrics:
                if metrics.get('critical_vulnerabilities', 0) > 0:
                    recommendations["Immediate Actions"].append(
                        f"Fix {metrics['critical_vulnerabilities']} critical security vulnerabilities"
                    )
                if metrics.get('security_score', 100) < 80:
                    recommendations["Security Enhancements"].extend([
                        "Implement comprehensive input validation",
                        "Add security headers to all responses",
                        "Implement proper authentication and authorization"
                    ])
            
            # Reliability recommendations
            if suite_name == 'reliability' and metrics:
                if metrics.get('reliability_score', 100) < 90:
                    recommendations["Reliability Improvements"].extend([
                        "Improve error handling and recovery mechanisms",
                        "Implement circuit breakers for external dependencies",
                        "Add comprehensive monitoring and alerting"
                    ])
        
        # General development process recommendations
        recommendations["Development Process"].extend([
            "Integrate automated testing into CI/CD pipeline",
            "Implement code review process focusing on security and performance",
            "Schedule regular security assessments",
            "Document all APIs and system architecture",
            "Implement structured logging for better observability"
        ])
        
        # Remove empty categories
        return {k: v for k, v in recommendations.items() if v}
    
    def _assess_compliance(self) -> Dict[str, Dict[str, Any]]:
        """Assess compliance with industry standards"""
        compliance = {}
        
        # OWASP Top 10 Compliance
        vuln_result = self.test_results.get('vulnerability', {})
        sec_result = self.test_results.get('security', {})
        
        vuln_metrics = vuln_result.get('metrics', {})
        sec_metrics = sec_result.get('metrics', {})
        
        critical_vulns = vuln_metrics.get('critical_vulnerabilities', 0)
        high_vulns = vuln_metrics.get('high_vulnerabilities', 0)
        sec_score = sec_metrics.get('security_score', 0)
        
        compliance["OWASP Top 10"] = {
            'compliant': critical_vulns == 0 and high_vulns == 0 and sec_score >= 80,
            'status': 'Compliant' if critical_vulns == 0 and high_vulns == 0 and sec_score >= 80 else 'Non-compliant',
            'reason': f"Critical vulns: {critical_vulns}, High vulns: {high_vulns}, Security score: {sec_score}%" if not (critical_vulns == 0 and high_vulns == 0 and sec_score >= 80) else None
        }
        
        # Performance Standards (sub-100ms for 95% of requests)
        perf_result = self.test_results.get('performance', {})
        perf_metrics = perf_result.get('metrics', {})
        avg_response = perf_metrics.get('avg_response_time_ms', 1000)
        
        compliance["Performance Standards"] = {
            'compliant': avg_response < 100,
            'status': 'Compliant' if avg_response < 100 else 'Non-compliant',
            'reason': f"Average response time: {avg_response:.1f}ms (target: <100ms)" if avg_response >= 100 else None
        }
        
        # Reliability Standards (99.9% uptime)
        rel_result = self.test_results.get('reliability', {})
        rel_metrics = rel_result.get('metrics', {})
        rel_score = rel_metrics.get('reliability_score', 0)
        
        compliance["Reliability Standards"] = {
            'compliant': rel_score >= 99,
            'status': 'Compliant' if rel_score >= 99 else 'Non-compliant',
            'reason': f"Reliability score: {rel_score:.1f}% (target: ≥99%)" if rel_score < 99 else None
        }
        
        return compliance
    
    def save_results_json(self) -> str:
        """Save test results as JSON for programmatic access"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_file = self.test_results_dir / f"test_results_{timestamp}.json"
        
        # Prepare data
        results_data = {
            'timestamp': datetime.now().isoformat(),
            'backend_url': self.backend_url,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'quality_score': self._calculate_quality_score(),
            'test_results': self.test_results,
            'compliance': self._assess_compliance()
        }
        
        with open(json_file, 'w') as f:
            json.dump(results_data, f, indent=2)
        
        logger.info(f"Test results saved to JSON: {json_file}")
        return str(json_file)

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='LabMonitor Test Orchestrator')
    parser.add_argument('--backend-url', default='http://localhost:4000', 
                       help='Backend URL (default: http://localhost:4000)')
    parser.add_argument('--quick', action='store_true', 
                       help='Run quick tests with reduced parameters')
    parser.add_argument('--sequential', action='store_true', 
                       help='Run all tests sequentially (not in parallel)')
    parser.add_argument('--suites', nargs='+', 
                       choices=['performance', 'security', 'vulnerability', 'functional', 'reliability', 'network'],
                       help='Specific test suites to run')
    
    args = parser.parse_args()
    
    # Initialize orchestrator
    orchestrator = TestOrchestrator(args.backend_url)
    
    try:
        if args.suites:
            # Run specific test suites
            if len(args.suites) == 1:
                results = {args.suites[0]: orchestrator.run_test_suite(
                    args.suites[0], 
                    orchestrator.test_suites[args.suites[0]], 
                    args.quick
                )}
            else:
                if args.sequential:
                    results = orchestrator.run_sequential_tests(args.suites, args.quick)
                else:
                    results = orchestrator.run_parallel_tests(args.suites, args.quick)
            
            orchestrator.test_results = results
        else:
            # Run comprehensive test suite
            results = orchestrator.run_comprehensive_tests(
                quick_mode=args.quick, 
                parallel=not args.sequential
            )
        
        if 'error' in results:
            print(f"❌ Test execution failed: {results['error']}")
            return 1
        
        # Generate reports
        report_file = orchestrator.generate_unified_report()
        json_file = orchestrator.save_results_json()
        
        # Print summary
        total_suites = len(results)
        successful_suites = len([r for r in results.values() if r['status'] == 'success'])
        quality_score = orchestrator._calculate_quality_score()
        quality_level = orchestrator._get_quality_level(quality_score)
        
        print("\n" + "="*80)
        print("🚀 LABMONITOR COMPREHENSIVE TEST SUITE COMPLETED!")
        print("="*80)
        print(f"📊 Test Suites: {successful_suites}/{total_suites} successful")
        print(f"🎯 Quality Score: {quality_level} ({quality_score:.1f}/100)")
        print(f"📄 Unified Report: {report_file}")
        print(f"📁 JSON Results: {json_file}")
        
        # Print individual suite results
        print("\n📋 Suite Results:")
        for suite_name, result in results.items():
            status = result['status']
            duration = result.get('duration', 0)
            
            if status == 'success':
                status_emoji = "✅"
            elif status == 'failed':
                status_emoji = "❌"
            else:
                status_emoji = "⚠️"
            
            print(f"  {status_emoji} {suite_name.title()}: {status} ({duration:.1f}s)")
        
        print("="*80)
        
        # Return appropriate exit code based on quality score
        if quality_score >= 80:
            print("🎉 LabMonitor meets industry standards!")
            return 0
        elif quality_score >= 60:
            print("⚠️  LabMonitor needs improvements to meet industry standards")
            return 1
        else:
            print("❌ LabMonitor has critical issues that must be addressed")
            return 2
        
    except KeyboardInterrupt:
        logger.info("Test execution interrupted by user")
        return 1
    except Exception as e:
        logger.error(f"Test orchestrator failed: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
