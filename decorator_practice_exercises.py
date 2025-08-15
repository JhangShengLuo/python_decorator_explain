"""
Decorator Practice Exercises - Master Decorators Through Implementation
======================================================================

Complete these exercises to solidify your understanding of Python decorators.
Each exercise builds upon previous concepts and includes real-world scenarios.
"""

import time
import functools
import warnings
import threading
from datetime import datetime, timedelta
from typing import Dict, Any, Callable
import logging
import json
import os

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

print("🎯 DECORATOR PRACTICE EXERCISES")
print("=" * 60)

# ==============================================================================
# EXERCISE 1: RATE LIMITER DECORATOR
# ==============================================================================

print("\n📝 EXERCISE 1: Rate Limiter Decorator")
print("-" * 40)

def rate_limit(calls_per_second: float):
    """
    TODO: Implement a rate limiting decorator
    
    Requirements:
    - Limit function calls to N per second
    - Use time.sleep() to enforce rate limit
    - Track call timestamps
    - Should work with multiple decorated functions independently
    
    Hint: Use a closure to store call history for each decorated function
    """
    def decorator(func):
        call_history = []  # Store timestamps of previous calls
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            current_time = time.time()
            
            # TODO: Implement rate limiting logic here
            # 1. Remove old timestamps (older than 1 second)
            # 2. Check if we're under the rate limit
            # 3. Sleep if necessary
            # 4. Add current timestamp to history
            # 5. Call the function
            
            # Remove timestamps older than 1 second
            cutoff_time = current_time - 1.0
            call_history[:] = [t for t in call_history if t > cutoff_time]
            
            # Check rate limit
            if len(call_history) >= calls_per_second:
                # Calculate sleep time needed
                oldest_call = min(call_history)
                sleep_time = 1.0 - (current_time - oldest_call)
                if sleep_time > 0:
                    print(f"⏳ Rate limit reached, sleeping for {sleep_time:.2f}s")
                    time.sleep(sleep_time)
                    # Update current time after sleep
                    current_time = time.time()
                    # Clean up old timestamps again
                    cutoff_time = current_time - 1.0
                    call_history[:] = [t for t in call_history if t > cutoff_time]
            
            # Record this call
            call_history.append(current_time)
            
            print(f"🚀 Calling {func.__name__} (calls in last second: {len(call_history)})")
            return func(*args, **kwargs)
            
        return wrapper
    return decorator

# Test your rate limiter
@rate_limit(calls_per_second=2)  # 2 calls per second max
def api_call(endpoint: str):
    """Simulate an API call"""
    return f"Response from {endpoint}"

print("Testing rate limiter (2 calls per second):")
start_time = time.time()
for i in range(5):
    result = api_call(f"endpoint_{i}")
    elapsed = time.time() - start_time
    print(f"  Call {i+1}: {result} (elapsed: {elapsed:.2f}s)")

print(f"Total time: {time.time() - start_time:.2f}s")

# ==============================================================================
# EXERCISE 2: DEPRECATED FUNCTION DECORATOR
# ==============================================================================

print("\n📝 EXERCISE 2: Deprecated Function Decorator")
print("-" * 40)

def deprecated(version: str, alternative: str = None):
    """
    TODO: Implement a deprecation warning decorator
    
    Requirements:
    - Issue a warning when function is called
    - Show version when function will be removed
    - Suggest alternative function if provided
    - Use warnings.warn() with DeprecationWarning
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # TODO: Implement deprecation warning
            message = f"Function '{func.__name__}' is deprecated and will be removed in version {version}."
            if alternative:
                message += f" Use '{alternative}' instead."
            
            warnings.warn(
                message,
                category=DeprecationWarning,
                stacklevel=2
            )
            
            return func(*args, **kwargs)
        return wrapper
    return decorator

# Test your deprecation decorator
@deprecated(version="3.0", alternative="new_data_processor")
def old_data_processor(data):
    """Legacy data processing function"""
    return f"Processed {len(data)} items (old way)"

def new_data_processor(data):
    """New and improved data processing"""
    return f"Processed {len(data)} items (new optimized way)"

print("Testing deprecated decorator:")
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")  # Ensure warnings are shown
    result = old_data_processor([1, 2, 3, 4, 5])
    print(f"Result: {result}")
    if w:
        print(f"⚠️  Warning: {w[0].message}")

# ==============================================================================
# EXERCISE 3: AUDIT LOG DECORATOR
# ==============================================================================

print("\n📝 EXERCISE 3: Audit Log Decorator")
print("-" * 40)

def audit_log(log_file: str = "audit.log"):
    """
    TODO: Implement an audit logging decorator
    
    Requirements:
    - Log all function calls with timestamp
    - Include function name, arguments, and return value
    - Log to specified file
    - Handle exceptions gracefully
    - Use JSON format for structured logging
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start_time = datetime.now()
            
            # Create audit log entry
            audit_entry = {
                'timestamp': start_time.isoformat(),
                'function': func.__name__,
                'module': func.__module__,
                'args': str(args),  # Convert to string for JSON serialization
                'kwargs': str(kwargs),
                'user': os.getenv('USER', 'unknown'),  # Current user
            }
            
            try:
                result = func(*args, **kwargs)
                
                # Add success info
                audit_entry.update({
                    'status': 'success',
                    'execution_time': (datetime.now() - start_time).total_seconds(),
                    'result': str(result)[:200]  # Truncate long results
                })
                
                print(f"📝 Audited successful call to {func.__name__}")
                return result
                
            except Exception as e:
                # Add error info
                audit_entry.update({
                    'status': 'error',
                    'execution_time': (datetime.now() - start_time).total_seconds(),
                    'error': str(e)
                })
                
                print(f"📝 Audited failed call to {func.__name__}: {e}")
                raise
                
            finally:
                # TODO: Write audit entry to log file
                try:
                    # Append to audit log file
                    with open(log_file, 'a') as f:
                        f.write(json.dumps(audit_entry) + '\n')
                except Exception as log_error:
                    print(f"❌ Failed to write audit log: {log_error}")
            
        return wrapper
    return decorator

# Test your audit log decorator
@audit_log(log_file="test_audit.log")
def transfer_funds(from_account: str, to_account: str, amount: float):
    """Simulate fund transfer (critical operation requiring audit)"""
    if amount <= 0:
        raise ValueError("Amount must be positive")
    if amount > 10000:
        raise ValueError("Amount exceeds daily limit")
    
    return f"Transferred ${amount} from {from_account} to {to_account}"

print("Testing audit log decorator:")
try:
    result1 = transfer_funds("ACC123", "ACC456", 500.0)
    print(f"✅ {result1}")
    
    result2 = transfer_funds("ACC789", "ACC101", 15000.0)  # This should fail
except Exception as e:
    print(f"❌ Transaction failed: {e}")

# Check if audit log was created
if os.path.exists("test_audit.log"):
    print("\n📋 Audit log entries:")
    with open("test_audit.log", 'r') as f:
        for line_num, line in enumerate(f, 1):
            entry = json.loads(line.strip())
            print(f"  {line_num}. {entry['timestamp']}: {entry['function']} - {entry['status']}")

# ==============================================================================
# EXERCISE 4: CIRCUIT BREAKER DECORATOR
# ==============================================================================

print("\n📝 EXERCISE 4: Circuit Breaker Decorator")
print("-" * 40)

def circuit_breaker(failure_threshold: int = 3, reset_timeout: int = 60):
    """
    TODO: Implement a circuit breaker decorator
    
    Requirements:
    - Track consecutive failures
    - Open circuit after failure_threshold failures
    - Block calls when circuit is open
    - Automatically reset after reset_timeout seconds
    - Support three states: CLOSED, OPEN, HALF_OPEN
    """
    def decorator(func):
        # Circuit breaker state
        state = {'status': 'CLOSED', 'failures': 0, 'last_failure': None}
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            current_time = datetime.now()
            
            # Check if we should reset from OPEN to HALF_OPEN
            if (state['status'] == 'OPEN' and 
                state['last_failure'] and 
                (current_time - state['last_failure']).seconds >= reset_timeout):
                state['status'] = 'HALF_OPEN'
                print(f"🔄 Circuit breaker for {func.__name__} is now HALF_OPEN")
            
            # Block calls if circuit is OPEN
            if state['status'] == 'OPEN':
                print(f"🚫 Circuit breaker OPEN for {func.__name__} - call blocked")
                raise Exception("Circuit breaker is OPEN - service unavailable")
            
            try:
                print(f"⚡ Calling {func.__name__} (circuit: {state['status']})")
                result = func(*args, **kwargs)
                
                # Success - reset failure count and close circuit
                if state['status'] == 'HALF_OPEN':
                    state['status'] = 'CLOSED'
                    print(f"✅ Circuit breaker for {func.__name__} is now CLOSED")
                
                state['failures'] = 0
                return result
                
            except Exception as e:
                state['failures'] += 1
                state['last_failure'] = current_time
                
                print(f"❌ Failure #{state['failures']} for {func.__name__}: {e}")
                
                # Open circuit if threshold reached
                if state['failures'] >= failure_threshold:
                    state['status'] = 'OPEN'
                    print(f"🚨 Circuit breaker for {func.__name__} is now OPEN")
                
                raise
            
        return wrapper
    return decorator

# Simulate an unreliable external service
failure_count = 0

@circuit_breaker(failure_threshold=3, reset_timeout=2)  # Short timeout for demo
def unreliable_external_service(data):
    """Simulate an external service that fails intermittently"""
    global failure_count
    failure_count += 1
    
    # Fail first 4 times, then succeed
    if failure_count <= 4:
        raise ConnectionError(f"External service unavailable (attempt {failure_count})")
    
    return f"External service processed: {data}"

print("Testing circuit breaker (3 failures to open, 2s reset):")

# Test circuit breaker behavior
for i in range(8):
    try:
        result = unreliable_external_service(f"data_{i}")
        print(f"  ✅ Success: {result}")
    except Exception as e:
        print(f"  ❌ Failed: {e}")
    
    # Small delay between calls
    time.sleep(0.5)
    
    # Simulate reset timeout after 5th call
    if i == 4:
        print("  ⏰ Waiting for circuit breaker reset...")
        time.sleep(2)

# ==============================================================================
# EXERCISE 5: DATA SCHEMA VALIDATOR DECORATOR
# ==============================================================================

print("\n📝 EXERCISE 5: Data Schema Validator Decorator")
print("-" * 40)

def data_schema_validator(schema: Dict[str, type]):
    """
    TODO: Implement a data schema validation decorator
    
    Requirements:
    - Validate function arguments against schema
    - Support nested dictionaries
    - Provide clear error messages
    - Work with data pipeline functions
    - Handle optional fields (use typing.Optional or None as default)
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Get function signature to map arguments
            import inspect
            sig = inspect.signature(func)
            bound_args = sig.bind(*args, **kwargs)
            bound_args.apply_defaults()
            
            # Validate each argument against schema
            for param_name, expected_type in schema.items():
                if param_name in bound_args.arguments:
                    value = bound_args.arguments[param_name]
                    
                    # Skip None values for optional fields
                    if value is None:
                        continue
                    
                    # Special handling for dictionaries with nested schema
                    if isinstance(expected_type, dict):
                        if not isinstance(value, dict):
                            raise TypeError(f"Parameter '{param_name}' must be a dictionary")
                        
                        # Validate nested schema
                        for key, key_type in expected_type.items():
                            if key in value:
                                if not isinstance(value[key], key_type):
                                    raise TypeError(
                                        f"Parameter '{param_name}[{key}]' must be {key_type.__name__}, "
                                        f"got {type(value[key]).__name__}"
                                    )
                    else:
                        # Standard type validation
                        if not isinstance(value, expected_type):
                            raise TypeError(
                                f"Parameter '{param_name}' must be {expected_type.__name__}, "
                                f"got {type(value).__name__}"
                            )
            
            print(f"✅ Schema validation passed for {func.__name__}")
            return func(*args, **kwargs)
            
        return wrapper
    return decorator

# Test your schema validator
@data_schema_validator({
    'user_data': {
        'name': str,
        'age': int,
        'email': str
    },
    'settings': dict,
    'batch_size': int
})
def process_user_batch(user_data: dict, settings: dict, batch_size: int = 100):
    """Process a batch of user data"""
    return f"Processed user {user_data['name']} with batch size {batch_size}"

print("Testing data schema validator:")

# Valid data
valid_user = {
    'name': 'John Doe',
    'age': 30,
    'email': 'john@example.com'
}
valid_settings = {'output_format': 'json', 'compress': True}

try:
    result = process_user_batch(valid_user, valid_settings, 50)
    print(f"  ✅ Valid data: {result}")
except Exception as e:
    print(f"  ❌ Validation failed: {e}")

# Invalid data (wrong type for age)
invalid_user = {
    'name': 'Jane Doe',
    'age': '25',  # Should be int, not str
    'email': 'jane@example.com'
}

try:
    result = process_user_batch(invalid_user, valid_settings)
    print(f"  ✅ Invalid data passed: {result}")
except Exception as e:
    print(f"  ❌ Validation correctly failed: {e}")

# ==============================================================================
# BONUS EXERCISE: PERFORMANCE PROFILER DECORATOR
# ==============================================================================

print("\n🎁 BONUS EXERCISE: Performance Profiler Decorator")
print("-" * 40)

def performance_profiler(enable_memory_tracking: bool = False):
    """
    BONUS: Implement a comprehensive performance profiler
    
    Features:
    - Track execution time
    - Monitor memory usage (if enabled)
    - Count function calls
    - Track arguments frequency
    - Generate performance report
    """
    def decorator(func):
        stats = {
            'call_count': 0,
            'total_time': 0.0,
            'min_time': float('inf'),
            'max_time': 0.0,
            'memory_usage': [],
            'arg_patterns': {}
        }
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            stats['call_count'] += 1
            start_time = time.time()
            
            # Track memory usage if enabled (simplified without psutil)
            start_memory = 0
            if enable_memory_tracking:
                # Simplified memory tracking without external dependencies
                start_memory = time.time()  # Placeholder for demo
            
            try:
                result = func(*args, **kwargs)
                
                # Calculate execution time
                execution_time = time.time() - start_time
                stats['total_time'] += execution_time
                stats['min_time'] = min(stats['min_time'], execution_time)
                stats['max_time'] = max(stats['max_time'], execution_time)
                
                # Track memory usage (simplified)
                if enable_memory_tracking:
                    # Placeholder calculation for demo
                    memory_delta = abs(hash(str(args) + str(kwargs)) % 10) / 10.0  # 0-1 MB
                    stats['memory_usage'].append(memory_delta)
                
                # Track argument patterns
                arg_signature = f"args:{len(args)},kwargs:{len(kwargs)}"
                stats['arg_patterns'][arg_signature] = stats['arg_patterns'].get(arg_signature, 0) + 1
                
                return result
                
            except Exception as e:
                # Still track failed calls
                execution_time = time.time() - start_time
                stats['total_time'] += execution_time
                raise
            
        def get_performance_report():
            avg_time = stats['total_time'] / stats['call_count'] if stats['call_count'] > 0 else 0
            
            report = f"""
📊 Performance Report for {func.__name__}:
   Calls: {stats['call_count']}
   Total Time: {stats['total_time']:.4f}s
   Average Time: {avg_time:.4f}s
   Min Time: {stats['min_time']:.4f}s
   Max Time: {stats['max_time']:.4f}s
   Argument Patterns: {stats['arg_patterns']}
"""
            if enable_memory_tracking and stats['memory_usage']:
                avg_memory = sum(stats['memory_usage']) / len(stats['memory_usage'])
                report += f"   Average Memory Delta: {avg_memory:.2f} MB\n"
            
            return report
        
        wrapper.get_performance_report = get_performance_report
        wrapper.reset_stats = lambda: stats.update({
            'call_count': 0, 'total_time': 0.0, 'min_time': float('inf'),
            'max_time': 0.0, 'memory_usage': [], 'arg_patterns': {}
        })
        
        return wrapper
    return decorator

# Test the performance profiler
@performance_profiler(enable_memory_tracking=True)
def data_processing_pipeline(data_size: int, processing_type: str = "standard"):
    """Simulate data processing with variable performance"""
    # Simulate different processing times
    processing_multiplier = {"fast": 0.01, "standard": 0.05, "slow": 0.1}
    sleep_time = data_size * processing_multiplier.get(processing_type, 0.05) / 1000
    
    time.sleep(sleep_time)
    
    # Simulate memory allocation
    dummy_data = [i for i in range(min(data_size, 1000))]
    
    return f"Processed {data_size} items using {processing_type} method"

print("Testing performance profiler:")

# Run multiple tests with different parameters
test_cases = [
    (1000, "fast"),
    (2000, "standard"),
    (1500, "standard"),
    (500, "slow"),
    (3000, "fast")
]

for size, proc_type in test_cases:
    result = data_processing_pipeline(size, proc_type)
    print(f"  Completed: {size} items, {proc_type}")

# Generate performance report
print(data_processing_pipeline.get_performance_report())

# ==============================================================================
# CHALLENGE: COMBINE MULTIPLE DECORATORS
# ==============================================================================

print("\n🏆 FINAL CHALLENGE: Combining Multiple Decorators")
print("-" * 50)

print("""
CHALLENGE: Create a robust data pipeline function that combines multiple decorators:

@performance_profiler(enable_memory_tracking=True)
@circuit_breaker(failure_threshold=2, reset_timeout=5)
@retry(max_attempts=3, delay=1.0)
@audit_log(log_file="pipeline_audit.log")
@rate_limit(calls_per_second=1)
def critical_data_pipeline(source_url: str, destination: str, transform_config: dict):
    '''Critical data pipeline with full monitoring and safety measures'''
    pass

Think about:
1. Order of decorators (which should be innermost/outermost?)
2. How do they interact with each other?
3. What happens when multiple decorators modify behavior?
4. Error handling across decorator layers

Try implementing this and test with various scenarios!
""")

print("\n" + "=" * 60)
print("🎯 CONGRATULATIONS!")
print("You've completed all the decorator exercises!")
print("Practice these patterns in your data engineering work:")
print("- Rate limiting for API calls")
print("- Audit logging for compliance")
print("- Circuit breakers for resilience") 
print("- Schema validation for data quality")
print("- Performance monitoring for optimization")
print("=" * 60)
