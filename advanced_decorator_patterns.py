"""
Advanced Decorator Patterns: Real-World Data Engineering Examples
================================================================

This module demonstrates advanced decorator patterns and best practices
for combining multiple decorators in data engineering scenarios.
"""

import time
import functools
import warnings
import logging
import json
import random
from datetime import datetime, timedelta
from typing import Dict, Any, Callable, List

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ==============================================================================
# PRODUCTION-READY DECORATORS
# ==============================================================================

def retry_with_exponential_backoff(
    max_attempts: int = 3, 
    base_delay: float = 1.0, 
    max_delay: float = 60.0,
    exceptions: tuple = (Exception,)
):
    """
    Production-ready retry decorator with exponential backoff
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            attempt = 1
            delay = base_delay
            
            while attempt <= max_attempts:
                try:
                    logger.info(f"Attempt {attempt}/{max_attempts} for {func.__name__}")
                    result = func(*args, **kwargs)
                    if attempt > 1:
                        logger.info(f"Success on attempt {attempt}")
                    return result
                    
                except exceptions as e:
                    if attempt == max_attempts:
                        logger.error(f"All {max_attempts} attempts failed for {func.__name__}: {e}")
                        raise
                    
                    logger.warning(f"Attempt {attempt} failed: {e}. Retrying in {delay:.2f}s...")
                    time.sleep(delay)
                    
                    # Exponential backoff with jitter
                    delay = min(delay * 2 + random.uniform(0, 1), max_delay)
                    attempt += 1
            
        return wrapper
    return decorator


def circuit_breaker_advanced(
    failure_threshold: int = 5,
    recovery_timeout: int = 60,
    expected_exception: tuple = (Exception,)
):
    """
    Advanced circuit breaker with half-open state and failure counting
    """
    def decorator(func):
        state = {
            'status': 'CLOSED',  # CLOSED, OPEN, HALF_OPEN
            'failure_count': 0,
            'last_failure_time': None,
            'success_count': 0
        }
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            current_time = datetime.now()
            
            # Check if circuit should move from OPEN to HALF_OPEN
            if (state['status'] == 'OPEN' and 
                state['last_failure_time'] and
                (current_time - state['last_failure_time']).seconds >= recovery_timeout):
                state['status'] = 'HALF_OPEN'
                state['success_count'] = 0
                logger.info(f"Circuit breaker for {func.__name__} is now HALF_OPEN")
            
            # Block calls if circuit is OPEN
            if state['status'] == 'OPEN':
                logger.warning(f"Circuit breaker OPEN for {func.__name__} - call blocked")
                raise Exception("Service temporarily unavailable - circuit breaker is OPEN")
            
            try:
                result = func(*args, **kwargs)
                
                # Handle success in HALF_OPEN state
                if state['status'] == 'HALF_OPEN':
                    state['success_count'] += 1
                    if state['success_count'] >= 2:  # Require 2 successes to close
                        state['status'] = 'CLOSED'
                        state['failure_count'] = 0
                        logger.info(f"Circuit breaker for {func.__name__} is now CLOSED")
                
                return result
                
            except expected_exception as e:
                state['failure_count'] += 1
                state['last_failure_time'] = current_time
                
                # Open circuit if failure threshold reached
                if state['failure_count'] >= failure_threshold:
                    state['status'] = 'OPEN'
                    logger.error(f"Circuit breaker for {func.__name__} is now OPEN after {state['failure_count']} failures")
                
                raise
        
        # Add circuit breaker status method
        wrapper.get_circuit_status = lambda: dict(state)
        return wrapper
    return decorator


def comprehensive_audit_log(
    log_file: str = "audit.log", 
    include_args: bool = True,
    include_result: bool = False,
    mask_sensitive: List[str] = None
):
    """
    Comprehensive audit logging with sensitive data masking
    """
    if mask_sensitive is None:
        mask_sensitive = ['password', 'token', 'secret', 'key']
    
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start_time = datetime.now()
            
            # Mask sensitive information
            safe_kwargs = {}
            if include_args:
                for k, v in kwargs.items():
                    if any(sensitive in k.lower() for sensitive in mask_sensitive):
                        safe_kwargs[k] = "***MASKED***"
                    else:
                        safe_kwargs[k] = str(v)[:100]  # Truncate long values
            
            audit_entry = {
                'timestamp': start_time.isoformat(),
                'function': func.__name__,
                'module': func.__module__,
                'session_id': getattr(wrapper, '_session_id', 'unknown'),
                'args': str(args)[:200] if include_args else None,
                'kwargs': safe_kwargs if include_args else None,
            }
            
            try:
                result = func(*args, **kwargs)
                execution_time = (datetime.now() - start_time).total_seconds()
                
                audit_entry.update({
                    'status': 'SUCCESS',
                    'execution_time': execution_time,
                    'result': str(result)[:200] if include_result else None
                })
                
                return result
                
            except Exception as e:
                execution_time = (datetime.now() - start_time).total_seconds()
                audit_entry.update({
                    'status': 'ERROR',
                    'execution_time': execution_time,
                    'error': str(e)[:200]
                })
                raise
                
            finally:
                # Write to audit log
                try:
                    with open(log_file, 'a') as f:
                        f.write(json.dumps(audit_entry) + '\n')
                except Exception:
                    logger.error("Failed to write audit log")
        
        return wrapper
    return decorator


def data_quality_validator(
    schema: Dict[str, Any] = None,
    min_records: int = 1,
    max_null_percentage: float = 0.1,
    required_columns: List[str] = None
):
    """
    Comprehensive data quality validation decorator
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            
            # Extract data based on common return patterns
            data = None
            if isinstance(result, dict):
                data = result.get('data') or result.get('records') or result.get('rows')
            elif isinstance(result, list):
                data = result
            
            if data is None:
                logger.warning(f"No data found in {func.__name__} result for validation")
                return result
            
            logger.info(f"Validating data quality for {func.__name__}")
            
            # Record count validation
            record_count = len(data)
            if record_count < min_records:
                raise ValueError(f"Insufficient records: {record_count} < {min_records}")
            
            logger.info(f"✅ Record count validation passed: {record_count} records")
            
            # Column presence validation (for dict-like records)
            if required_columns and data and isinstance(data[0], dict):
                missing_cols = []
                for col in required_columns:
                    if col not in data[0]:
                        missing_cols.append(col)
                
                if missing_cols:
                    raise ValueError(f"Missing required columns: {missing_cols}")
                
                logger.info(f"✅ Required columns validation passed")
            
            # Null percentage validation (for dict-like records)
            if max_null_percentage < 1.0 and data and isinstance(data[0], dict):
                total_fields = len(data) * len(data[0])
                null_count = sum(
                    1 for record in data 
                    for value in record.values() 
                    if value is None or value == ''
                )
                null_percentage = null_count / total_fields
                
                if null_percentage > max_null_percentage:
                    raise ValueError(f"High null percentage: {null_percentage:.2%} > {max_null_percentage:.2%}")
                
                logger.info(f"✅ Null percentage validation passed: {null_percentage:.2%}")
            
            logger.info("✅ All data quality checks passed")
            return result
            
        return wrapper
    return decorator


def performance_monitor(
    slow_threshold: float = 5.0,
    enable_profiling: bool = False
):
    """
    Performance monitoring with alerting
    """
    def decorator(func):
        stats = {
            'call_count': 0,
            'total_time': 0.0,
            'slow_calls': 0,
            'fastest': float('inf'),
            'slowest': 0.0
        }
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            stats['call_count'] += 1
            start_time = time.time()
            
            try:
                result = func(*args, **kwargs)
                execution_time = time.time() - start_time
                
                # Update statistics
                stats['total_time'] += execution_time
                stats['fastest'] = min(stats['fastest'], execution_time)
                stats['slowest'] = max(stats['slowest'], execution_time)
                
                # Check for slow execution
                if execution_time > slow_threshold:
                    stats['slow_calls'] += 1
                    logger.warning(
                        f"⚠️ Slow execution detected: {func.__name__} took {execution_time:.2f}s "
                        f"(threshold: {slow_threshold}s)"
                    )
                
                if enable_profiling:
                    avg_time = stats['total_time'] / stats['call_count']
                    logger.info(
                        f"📊 {func.__name__}: {execution_time:.3f}s "
                        f"(avg: {avg_time:.3f}s, calls: {stats['call_count']})"
                    )
                
                return result
                
            except Exception:
                execution_time = time.time() - start_time
                stats['total_time'] += execution_time
                raise
        
        wrapper.get_performance_stats = lambda: stats.copy()
        return wrapper
    return decorator


# ==============================================================================
# REAL-WORLD DATA PIPELINE EXAMPLE
# ==============================================================================

class DataPipelineSimulator:
    """Simulate realistic data pipeline scenarios"""
    
    def __init__(self):
        self.failure_rate = 0.3  # 30% chance of failure
        self.data_quality_issues = 0.2  # 20% chance of data quality issues
    
    def simulate_s3_extraction(self, bucket: str, key: str) -> Dict[str, Any]:
        """Simulate S3 data extraction"""
        # Simulate network issues
        if random.random() < self.failure_rate:
            raise ConnectionError(f"Failed to connect to S3 bucket {bucket}")
        
        # Simulate data extraction
        time.sleep(0.1 + random.uniform(0, 0.2))  # Variable latency
        
        record_count = random.randint(50, 1000)
        records = []
        
        for i in range(record_count):
            record = {
                'id': i + 1,
                'name': f'Customer_{i+1}',
                'email': f'customer{i+1}@example.com',
                'age': random.randint(18, 80),
                'purchase_amount': round(random.uniform(10, 1000), 2)
            }
            
            # Introduce data quality issues
            if random.random() < self.data_quality_issues:
                if random.choice([True, False]):
                    record['email'] = None  # Missing email
                else:
                    record['age'] = -1  # Invalid age
            
            records.append(record)
        
        return {
            'data': records,
            'metadata': {
                'source': f's3://{bucket}/{key}',
                'extracted_at': datetime.now().isoformat(),
                'record_count': record_count
            }
        }
    
    def simulate_data_transformation(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate data transformation"""
        if random.random() < self.failure_rate / 2:  # Lower failure rate for transformation
            raise ValueError("Data transformation failed - invalid data format")
        
        records = data['data']
        
        # Transform data
        transformed_records = []
        for record in records:
            if record.get('age', 0) > 0 and record.get('email'):  # Filter out bad records
                transformed_record = {
                    'customer_id': record['id'],
                    'full_name': record['name'],
                    'email_address': record['email'],
                    'age_group': 'young' if record['age'] < 30 else 'middle' if record['age'] < 60 else 'senior',
                    'purchase_category': 'small' if record['purchase_amount'] < 100 else 'medium' if record['purchase_amount'] < 500 else 'large',
                    'purchase_amount': record['purchase_amount']
                }
                transformed_records.append(transformed_record)
        
        time.sleep(0.05 + len(records) * 0.0001)  # Processing time
        
        return {
            'data': transformed_records,
            'metadata': {
                **data['metadata'],
                'transformed_at': datetime.now().isoformat(),
                'original_count': len(records),
                'cleaned_count': len(transformed_records)
            }
        }
    
    def simulate_redshift_load(self, data: Dict[str, Any], table: str) -> Dict[str, Any]:
        """Simulate Redshift data loading"""
        if random.random() < self.failure_rate / 3:  # Even lower failure rate for loading
            raise Exception(f"Failed to load data to Redshift table {table}")
        
        records = data['data']
        time.sleep(0.2 + len(records) * 0.00005)  # Loading time
        
        return {
            'table': table,
            'rows_loaded': len(records),
            'load_time': datetime.now().isoformat(),
            'status': 'SUCCESS'
        }


# Create simulator instance
simulator = DataPipelineSimulator()

# ==============================================================================
# DECORATED DATA PIPELINE FUNCTIONS
# ==============================================================================

@performance_monitor(slow_threshold=2.0, enable_profiling=True)
@circuit_breaker_advanced(failure_threshold=3, recovery_timeout=10)
@retry_with_exponential_backoff(max_attempts=3, base_delay=1.0)
@comprehensive_audit_log(log_file="pipeline_audit.log", include_result=True)
def extract_customer_data(bucket: str, key: str, **kwargs) -> Dict[str, Any]:
    """Extract customer data from S3 with full monitoring and resilience"""
    logger.info(f"Extracting data from s3://{bucket}/{key}")
    return simulator.simulate_s3_extraction(bucket, key)


@performance_monitor(slow_threshold=1.0)
@data_quality_validator(
    min_records=10,
    max_null_percentage=0.15,
    required_columns=['id', 'name', 'email']
)
@comprehensive_audit_log(log_file="pipeline_audit.log")
def transform_customer_data(raw_data: Dict[str, Any]) -> Dict[str, Any]:
    """Transform customer data with quality validation"""
    logger.info("Transforming customer data")
    return simulator.simulate_data_transformation(raw_data)


@performance_monitor(slow_threshold=3.0)
@circuit_breaker_advanced(failure_threshold=2, recovery_timeout=15)
@retry_with_exponential_backoff(max_attempts=2, base_delay=2.0)
@comprehensive_audit_log(log_file="pipeline_audit.log")
def load_to_redshift(data: Dict[str, Any], table: str = "customers") -> Dict[str, Any]:
    """Load data to Redshift with resilience patterns"""
    logger.info(f"Loading data to Redshift table: {table}")
    return simulator.simulate_redshift_load(data, table)


def run_complete_pipeline(bucket: str, key: str, table: str = "customers"):
    """Run the complete data pipeline with comprehensive monitoring"""
    pipeline_start = time.time()
    logger.info(f"🚀 Starting data pipeline: {bucket}/{key} -> {table}")
    
    try:
        # Extract
        raw_data = extract_customer_data(bucket, key)
        logger.info(f"✅ Extraction completed: {len(raw_data['data'])} records")
        
        # Transform
        transformed_data = transform_customer_data(raw_data)
        logger.info(f"✅ Transformation completed: {len(transformed_data['data'])} records")
        
        # Load
        load_result = load_to_redshift(transformed_data, table)
        logger.info(f"✅ Loading completed: {load_result['rows_loaded']} rows")
        
        total_time = time.time() - pipeline_start
        logger.info(f"🎉 Pipeline completed successfully in {total_time:.2f}s")
        
        return {
            'status': 'SUCCESS',
            'total_time': total_time,
            'records_processed': load_result['rows_loaded'],
            'extraction': raw_data['metadata'],
            'transformation': transformed_data['metadata'],
            'loading': load_result
        }
        
    except Exception as e:
        total_time = time.time() - pipeline_start
        logger.error(f"💥 Pipeline failed after {total_time:.2f}s: {e}")
        raise


# ==============================================================================
# DEMONSTRATION
# ==============================================================================

if __name__ == "__main__":
    print("🔧 ADVANCED DECORATOR PATTERNS DEMONSTRATION")
    print("=" * 60)
    
    # Run pipeline multiple times to demonstrate decorator behaviors
    success_count = 0
    failure_count = 0
    
    for run in range(1, 6):
        print(f"\n📋 Pipeline Run #{run}")
        print("-" * 40)
        
        try:
            result = run_complete_pipeline(
                bucket="customer-data-lake",
                key=f"daily-exports/2024-01-{run:02d}/customers.json"
            )
            success_count += 1
            print(f"✅ Run #{run} succeeded: {result['records_processed']} records in {result['total_time']:.2f}s")
            
        except Exception as e:
            failure_count += 1
            print(f"❌ Run #{run} failed: {e}")
        
        # Show circuit breaker status
        cb_status = extract_customer_data.get_circuit_status()
        print(f"🔌 Circuit breaker status: {cb_status['status']} (failures: {cb_status['failure_count']})")
        
        # Show performance stats
        perf_stats = extract_customer_data.get_performance_stats()
        if perf_stats['call_count'] > 0:
            avg_time = perf_stats['total_time'] / perf_stats['call_count']
            print(f"📊 Performance: {perf_stats['call_count']} calls, avg {avg_time:.2f}s")
        
        time.sleep(1)  # Brief pause between runs
    
    print(f"\n📈 FINAL SUMMARY")
    print("=" * 40)
    print(f"✅ Successful runs: {success_count}")
    print(f"❌ Failed runs: {failure_count}")
    print(f"📊 Success rate: {success_count/(success_count+failure_count)*100:.1f}%")
    
    # Show comprehensive performance statistics
    for func_name, func in [
        ("extract_customer_data", extract_customer_data),
        ("transform_customer_data", transform_customer_data),
        ("load_to_redshift", load_to_redshift)
    ]:
        if hasattr(func, 'get_performance_stats'):
            stats = func.get_performance_stats()
            if stats['call_count'] > 0:
                print(f"\n📊 {func_name} Statistics:")
                print(f"   Calls: {stats['call_count']}")
                print(f"   Total time: {stats['total_time']:.2f}s")
                print(f"   Average: {stats['total_time']/stats['call_count']:.2f}s")
                print(f"   Fastest: {stats['fastest']:.2f}s")
                print(f"   Slowest: {stats['slowest']:.2f}s")
                print(f"   Slow calls: {stats['slow_calls']}")
    
    print("\n🎯 Check 'pipeline_audit.log' for detailed audit trail!")
    print("This demonstrates production-ready decorator patterns for data engineering.")
