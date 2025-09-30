# LabMonitor Comprehensive Testing Framework

This directory contains a comprehensive testing suite for the LabMonitor system, designed to meet industry standards for enterprise software testing.

## 🎯 Testing Overview

The LabMonitor testing framework provides comprehensive coverage across multiple testing dimensions:

- **Performance Testing**: Load testing with 1000+ concurrent connections
- **Security Testing**: Vulnerability assessment and penetration testing
- **Functional Testing**: End-to-end testing of core features
- **Reliability Testing**: Fault tolerance and recovery testing
- **Integration Testing**: API and WebSocket testing

## 📁 Framework Structure

```
testing/
├── README.md                          # This file
├── requirements.txt                   # Python dependencies
├── test_orchestrator.py              # Main test orchestrator
├── performance_test_suite.py         # Performance & load testing
├── network_performance_test.py       # Network condition testing
├── security_test_suite.py           # Security testing
├── vulnerability_scanner.py         # Automated vulnerability scanning
├── functional_test_suite.py         # Functional testing
├── reliability_test_suite.py        # Reliability & fault tolerance
└── run_performance_tests.py         # Performance test runner
```

## 🚀 Quick Start

### Prerequisites

1. **Python 3.8+** with pip
2. **LabMonitor backend** running (default: http://localhost:4000)
3. **Admin access** to the system

### Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Verify installation
python test_orchestrator.py --help
```

### Running Tests

#### Comprehensive Test Suite (Recommended)
```bash
# Run all tests with industry-standard parameters
python test_orchestrator.py

# Quick test run (reduced parameters for faster execution)
python test_orchestrator.py --quick

# Run specific test suites
python test_orchestrator.py --suites performance security functional
```

#### Individual Test Suites
```bash
# Performance testing
python performance_test_suite.py

# Security testing
python security_test_suite.py

# Vulnerability scanning
python vulnerability_scanner.py http://localhost:4000

# Functional testing
python functional_test_suite.py

# Reliability testing
python reliability_test_suite.py
```

## 📊 Test Suites

### 1. Performance Testing (`performance_test_suite.py`)

**Purpose**: Validate system performance under various load conditions

**Key Tests**:
- WebSocket load testing (up to 1000+ concurrent connections)
- API endpoint load testing (10,000+ requests)
- Memory usage monitoring
- CPU utilization tracking
- Response time analysis

**Success Criteria**:
- 95% of requests complete within 100ms
- System handles 1000+ concurrent WebSocket connections
- Memory usage remains stable under load
- CPU utilization stays below 80%

**Sample Output**:
```
📈 API Performance Summary:
  Success Rate: 99.8%
  Average Response Time: 45.2ms
  95th Percentile: 89.1ms

🔌 WebSocket Performance Summary:
  Connection Success Rate: 99.9%
  Average Connection Time: 0.234s
```

### 2. Security Testing (`security_test_suite.py`)

**Purpose**: Comprehensive security assessment

**Key Tests**:
- Authentication bypass attempts
- Authorization testing
- Input validation testing
- Session management validation
- JWT token security
- Rate limiting validation

**Success Criteria**:
- No authentication bypasses possible
- Proper authorization enforcement
- All inputs properly validated
- Secure session management
- No privilege escalation vulnerabilities

### 3. Vulnerability Scanner (`vulnerability_scanner.py`)

**Purpose**: Automated vulnerability detection

**Key Tests**:
- SQL injection testing
- Cross-site scripting (XSS)
- Command injection
- Path traversal
- Information disclosure
- Business logic flaws

**Vulnerability Scoring**:
- **Critical**: Immediate security threat
- **High**: Significant security risk
- **Medium**: Moderate security concern
- **Low**: Minor security issue

### 4. Functional Testing (`functional_test_suite.py`)

**Purpose**: End-to-end testing of core features

**Key Tests**:
- Screen viewing functionality
- Exam mode operations
- Device management
- User workflows
- WebSocket communications
- Broadcast features

**Success Criteria**:
- All core features work as expected
- Proper error handling
- Consistent user experience
- Cross-platform compatibility

### 5. Reliability Testing (`reliability_test_suite.py`)

**Purpose**: System reliability and fault tolerance

**Key Tests**:
- WebSocket reconnection logic
- Network interruption recovery
- Offline data handling
- System stability under stress
- Memory leak detection
- Resource exhaustion recovery

**Success Criteria**:
- Automatic reconnection after network issues
- Graceful degradation during outages
- No memory leaks during extended operation
- Recovery from resource exhaustion

### 6. Network Performance Testing (`network_performance_test.py`)

**Purpose**: Performance under various network conditions

**Key Tests**:
- High latency scenarios (100ms, 500ms)
- Packet loss conditions (1%, 5%)
- Bandwidth limitations (256kbps, 64kbps)
- Combined poor conditions

**Success Criteria**:
- Graceful performance degradation
- Maintained functionality under stress
- Reasonable response times

## 📈 Test Reports

### Unified Report (`unified_test_report_YYYYMMDD_HHMMSS.md`)

Comprehensive report covering all test suites:
- Executive summary with quality score
- Detailed results for each test suite
- Critical issues identification
- Industry standards compliance
- Actionable recommendations

### Individual Reports

Each test suite generates its own detailed report:
- `performance_report_YYYYMMDD_HHMMSS.md`
- `security_test_report_YYYYMMDD_HHMMSS.md`
- `vulnerability_scan_report_YYYYMMDD_HHMMSS.md`
- `functional_test_report_YYYYMMDD_HHMMSS.md`
- `reliability_test_report_YYYYMMDD_HHMMSS.md`

### JSON Results (`test_results_YYYYMMDD_HHMMSS.json`)

Machine-readable results for CI/CD integration:
```json
{
  "quality_score": 87.5,
  "compliance": {
    "OWASP Top 10": {"compliant": true},
    "Performance Standards": {"compliant": true}
  },
  "test_results": {
    "performance": {"status": "success", "metrics": {...}},
    "security": {"status": "success", "metrics": {...}}
  }
}
```

## 🎯 Quality Scoring

The framework provides an overall quality score (0-100) based on:

- **Performance (25%)**: Response times, throughput, resource usage
- **Security (25%)**: Vulnerability assessment, security tests
- **Vulnerability (20%)**: Critical and high-risk vulnerabilities
- **Functional (15%)**: Feature completeness and reliability
- **Reliability (10%)**: Fault tolerance and recovery
- **Network (5%)**: Performance under network stress

### Quality Levels
- **🟢 EXCELLENT (90-100)**: Production-ready, industry standards
- **🟡 GOOD (80-89)**: Minor improvements needed
- **🟠 MODERATE (70-79)**: Significant improvements required
- **🔴 POOR (60-69)**: Major issues need addressing
- **🔴 CRITICAL (<60)**: Not suitable for production

## 🏭 Industry Standards Compliance

The framework validates compliance with:

### OWASP Top 10
- Injection vulnerabilities
- Broken authentication
- Sensitive data exposure
- XML external entities (XXE)
- Broken access control
- Security misconfiguration
- Cross-site scripting (XSS)
- Insecure deserialization
- Using components with known vulnerabilities
- Insufficient logging & monitoring

### Performance Standards
- **Response Time**: 95% of requests < 100ms
- **Throughput**: Support 1000+ concurrent users
- **Availability**: 99.9% uptime target
- **Scalability**: Linear performance scaling

### Security Standards
- **Authentication**: Multi-factor support
- **Authorization**: Role-based access control
- **Encryption**: Data in transit and at rest
- **Audit**: Comprehensive logging

## 🔧 Configuration

### Environment Variables
```bash
# Backend configuration
export LABMONITOR_BACKEND_URL="http://localhost:4000"
export LABMONITOR_ADMIN_USER="admin"
export LABMONITOR_ADMIN_PASS="admin123"

# Test configuration
export TEST_TIMEOUT="3600"
export TEST_CONCURRENT_CONNECTIONS="1000"
export TEST_QUICK_MODE="false"
```

### Test Parameters

Modify test parameters in the respective test files:

```python
# performance_test_suite.py
self.config.max_concurrent_connections = 1000
self.config.test_duration = 300  # 5 minutes
self.config.api_test_requests = 10000

# security_test_suite.py
self.config.sql_injection_payloads = [...]
self.config.rate_limit_requests = 1000

# reliability_test_suite.py
self.config.reconnection_attempts = 10
self.config.offline_duration = 60  # 1 minute
```

## 🚨 Troubleshooting

### Common Issues

#### Backend Not Accessible
```bash
# Check if backend is running
curl http://localhost:4000/api/health

# Verify network connectivity
ping localhost

# Check firewall settings
sudo ufw status
```

#### Dependencies Missing
```bash
# Install all dependencies
pip install -r requirements.txt

# Install specific missing packages
pip install requests websockets psutil pandas matplotlib
```

#### Permission Errors (Network Testing)
```bash
# Network simulation requires root privileges on Linux/macOS
sudo python network_performance_test.py

# Alternative: run without network simulation
python network_performance_test.py --no-simulation
```

#### Memory/Resource Issues
```bash
# Reduce test parameters for lower-spec systems
python test_orchestrator.py --quick

# Monitor system resources
htop  # or top on macOS
```

### Log Files

Test execution logs are saved to:
- `test_orchestrator.log` - Main orchestrator logs
- `performance_test.log` - Performance test logs
- `security_test.log` - Security test logs
- `vulnerability_scan.log` - Vulnerability scanner logs
- `functional_test.log` - Functional test logs
- `reliability_test.log` - Reliability test logs

## 🔄 CI/CD Integration

### GitHub Actions Example
```yaml
name: LabMonitor Tests
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.9'
      
      - name: Install dependencies
        run: |
          pip install -r testing/requirements.txt
      
      - name: Start LabMonitor
        run: |
          docker-compose up -d
          sleep 30  # Wait for services to start
      
      - name: Run comprehensive tests
        run: |
          cd testing
          python test_orchestrator.py --quick
      
      - name: Upload test reports
        uses: actions/upload-artifact@v2
        with:
          name: test-reports
          path: testing/test_results/
```

### Jenkins Pipeline Example
```groovy
pipeline {
    agent any
    stages {
        stage('Setup') {
            steps {
                sh 'pip install -r testing/requirements.txt'
            }
        }
        
        stage('Start Services') {
            steps {
                sh 'docker-compose up -d'
                sleep 30
            }
        }
        
        stage('Run Tests') {
            steps {
                sh 'cd testing && python test_orchestrator.py'
            }
        }
        
        stage('Publish Results') {
            steps {
                publishHTML([
                    allowMissing: false,
                    alwaysLinkToLastBuild: true,
                    keepAll: true,
                    reportDir: 'testing/test_results',
                    reportFiles: '*.md',
                    reportName: 'Test Report'
                ])
            }
        }
    }
}
```

## 📚 Best Practices

### Test Development
1. **Write Clear Test Names**: Use descriptive names that explain what is being tested
2. **Independent Tests**: Each test should be independent and not rely on others
3. **Cleanup Resources**: Always clean up test data and resources
4. **Use Assertions**: Make clear assertions about expected behavior
5. **Document Edge Cases**: Document known limitations and edge cases

### Test Execution
1. **Run in Isolation**: Run tests in isolated environments
2. **Monitor Resources**: Monitor system resources during testing
3. **Regular Execution**: Run tests regularly, not just before releases
4. **Version Control**: Keep test code in version control
5. **Review Results**: Always review test results and investigate failures

### Test Maintenance
1. **Update Tests**: Update tests when features change
2. **Remove Obsolete Tests**: Remove tests for deprecated features
3. **Refactor Tests**: Refactor tests to improve maintainability
4. **Document Changes**: Document test changes and their rationale
5. **Performance Tuning**: Optimize test execution time

## 🤝 Contributing

### Adding New Tests

1. **Create Test File**: Create a new test file following naming conventions
2. **Follow Structure**: Use the existing test structure and patterns
3. **Add Documentation**: Document test purpose and success criteria
4. **Update Orchestrator**: Add the new test to the orchestrator
5. **Test Locally**: Verify tests work locally before submitting

### Test File Template
```python
#!/usr/bin/env python3
"""
LabMonitor [Test Type] Testing Suite
[Description of what this test suite covers]
"""

import logging
from datetime import datetime
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

class [TestType]Tester:
    """[Description of tester class]"""
    
    def __init__(self, config):
        self.config = config
        self.test_results = []
    
    def test_[feature_name](self):
        """Test [specific feature]"""
        logger.info("Testing [feature]...")
        
        try:
            # Test implementation
            result = {
                "test": "[test_name]",
                "passed": True,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            result = {
                "test": "[test_name]",
                "passed": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
        
        self.test_results.append(result)
        return result

def main():
    """Main function"""
    # Test execution logic
    pass

if __name__ == "__main__":
    import sys
    sys.exit(main())
```

## 📞 Support

For questions or issues with the testing framework:

1. **Check Logs**: Review log files for detailed error information
2. **Verify Setup**: Ensure all prerequisites are met
3. **Test Dependencies**: Verify all dependencies are installed
4. **Check Documentation**: Review this README and inline documentation
5. **Report Issues**: Report bugs or enhancement requests

## 📄 License

This testing framework is part of the LabMonitor project and follows the same licensing terms.

---

**Last Updated**: 2025-01-30  
**Framework Version**: 1.0.0  
**Compatibility**: LabMonitor v2.0.0+
