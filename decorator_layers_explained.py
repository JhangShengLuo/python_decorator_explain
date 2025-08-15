"""
Why Do Decorators with Arguments Need Three Layers?
==================================================

This module explains the fundamental difference between simple decorators (2 layers)
and decorators with arguments (3 layers) through clear examples and step-by-step execution.
"""

import functools
import time

print("🔍 UNDERSTANDING DECORATOR LAYERS")
print("=" * 60)

# ==============================================================================
# PART 1: SIMPLE DECORATORS - 2 LAYERS
# ==============================================================================

print("\n📝 SIMPLE DECORATORS (2 LAYERS)")
print("-" * 40)

def simple_timing_decorator(func):
    """Simple decorator - only 2 layers"""
    print(f"🔧 Decorator is being applied to {func.__name__}")
    
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print(f"⏱️ Starting timing for {func.__name__}")
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        print(f"⏱️ {func.__name__} took {end_time - start_time:.4f} seconds")
        return result
    
    print(f"🔧 Decorator application complete, returning wrapper")
    return wrapper

# When you use @simple_timing_decorator, Python does this:
print("\n🐍 What Python does with @simple_timing_decorator:")
print("   my_function = simple_timing_decorator(my_function)")
print("   ↓")
print("   Layer 1: simple_timing_decorator(original_function)")
print("   Layer 2: wrapper function (returned by Layer 1)")

@simple_timing_decorator
def simple_example():
    """A simple function to demonstrate 2-layer decorator"""
    time.sleep(0.1)
    return "Simple example completed"

print(f"\n✅ Decorated function created: {simple_example}")
print("Now let's call it:")
result = simple_example()
print(f"Result: {result}")

# ==============================================================================
# PART 2: DECORATORS WITH ARGUMENTS - 3 LAYERS NEEDED
# ==============================================================================

print("\n\n📝 DECORATORS WITH ARGUMENTS (3 LAYERS)")
print("-" * 40)

def timing_decorator_with_args(unit="seconds", precision=4):
    """Decorator with arguments - needs 3 layers"""
    print(f"🔧 Layer 1: Called with arguments unit='{unit}', precision={precision}")
    
    def actual_decorator(func):
        print(f"🔧 Layer 2: Actual decorator being applied to {func.__name__}")
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            print(f"⏱️ Layer 3: Wrapper executing for {func.__name__}")
            start_time = time.time()
            result = func(*args, **kwargs)
            end_time = time.time()
            
            execution_time = end_time - start_time
            if unit == "milliseconds":
                execution_time *= 1000
                unit_display = "ms"
            else:
                unit_display = "seconds"
            
            print(f"⏱️ {func.__name__} took {execution_time:.{precision}f} {unit_display}")
            return result
        
        print(f"🔧 Layer 2 complete, returning wrapper")
        return wrapper
    
    print(f"🔧 Layer 1 complete, returning actual decorator")
    return actual_decorator

# When you use @timing_decorator_with_args(args), Python does this:
print("\n🐍 What Python does with @timing_decorator_with_args('milliseconds', 2):")
print("   temp_decorator = timing_decorator_with_args('milliseconds', 2)")
print("   my_function = temp_decorator(my_function)")
print("   ↓")
print("   Layer 1: timing_decorator_with_args('milliseconds', 2) → returns actual_decorator")
print("   Layer 2: actual_decorator(original_function) → returns wrapper")
print("   Layer 3: wrapper function (the final decorated function)")

@timing_decorator_with_args(unit="milliseconds", precision=2)
def example_with_args():
    """A function to demonstrate 3-layer decorator"""
    time.sleep(0.1)
    return "Example with args completed"

print(f"\n✅ Decorated function created: {example_with_args}")
print("Now let's call it:")
result = example_with_args()
print(f"Result: {result}")

# ==============================================================================
# PART 3: VISUAL COMPARISON
# ==============================================================================

print("\n\n🎯 VISUAL COMPARISON")
print("=" * 60)

print("""
2-LAYER DECORATOR (Simple):
┌─────────────────────────────────┐
│ @simple_decorator               │
│ def my_function():              │
│     pass                        │
└─────────────────────────────────┘
         ↓
Python interprets as:
my_function = simple_decorator(my_function)

Structure:
simple_decorator(func) ──→ wrapper
    ↑                        ↑
  Layer 1                  Layer 2
(decorator)              (wrapper)


3-LAYER DECORATOR (With Arguments):
┌─────────────────────────────────┐
│ @decorator_with_args(arg1, arg2)│
│ def my_function():              │
│     pass                        │
└─────────────────────────────────┘
         ↓
Python interprets as:
temp = decorator_with_args(arg1, arg2)  # Returns a decorator
my_function = temp(my_function)         # Applies the decorator

Structure:
decorator_with_args(args) ──→ actual_decorator(func) ──→ wrapper
       ↑                           ↑                      ↑
     Layer 1                     Layer 2                Layer 3
  (arg handler)               (decorator)              (wrapper)
""")

# ==============================================================================
# PART 4: STEP-BY-STEP EXECUTION TRACE
# ==============================================================================

print("\n\n🔍 STEP-BY-STEP EXECUTION TRACE")
print("=" * 60)

def trace_decorator_with_args(message="default"):
    """Decorator that traces every step of execution"""
    print(f"STEP 1: trace_decorator_with_args called with message='{message}'")
    
    def actual_decorator(func):
        print(f"STEP 2: actual_decorator called with func={func.__name__}")
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            print(f"STEP 3: wrapper called for {func.__name__} with args={args}, kwargs={kwargs}")
            print(f"STEP 4: About to call original function {func.__name__}")
            result = func(*args, **kwargs)
            print(f"STEP 5: Original function returned: {result}")
            print(f"STEP 6: Wrapper adding message: '{message}'")
            return f"{result} - {message}"
        
        print(f"STEP 2 COMPLETE: actual_decorator returning wrapper")
        return wrapper
    
    print(f"STEP 1 COMPLETE: trace_decorator_with_args returning actual_decorator")
    return actual_decorator

print("\n🚀 Applying decorator with arguments:")

@trace_decorator_with_args(message="Enhanced by decorator!")
def traced_function(name):
    """Function to demonstrate step-by-step execution"""
    return f"Hello, {name}!"

print(f"\n📞 Now calling traced_function('Alice'):")
result = traced_function("Alice")
print(f"\n🎉 Final result: {result}")

# ==============================================================================
# PART 5: WHY NOT 2 LAYERS FOR ARGUMENTS?
# ==============================================================================

print("\n\n❓ WHY CAN'T WE USE 2 LAYERS FOR DECORATORS WITH ARGUMENTS?")
print("=" * 60)

print("""
Let's see what happens if we try to use only 2 layers:

def broken_decorator_attempt(func, message="default"):  # ❌ This won't work
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        return f"{result} - {message}"
    return wrapper

# If we try to use it like this:
# @broken_decorator_attempt(message="test")  # ❌ ERROR!
# def my_function():
#     pass

# Python would try to do:
# my_function = broken_decorator_attempt(message="test")(my_function)
#                                        ^^^^^^^^^^^
# But broken_decorator_attempt expects func as first argument, not message!

The problem:
1. Python expects @decorator to be equivalent to: func = decorator(func)
2. But @decorator(args) needs to be: func = decorator(args)(func)
3. So decorator(args) must RETURN a decorator function
4. That's why we need 3 layers: decorator(args) → actual_decorator → wrapper
""")

# ==============================================================================
# PART 6: PRACTICAL DEMONSTRATION
# ==============================================================================

print("\n\n🛠️ PRACTICAL DEMONSTRATION")
print("=" * 60)

# Let's build the same decorator both ways to show the difference

# Method 1: Using a class (alternative to 3 layers)
class TimingDecoratorClass:
    """Class-based decorator - alternative to 3-layer function approach"""
    
    def __init__(self, unit="seconds"):
        print(f"🏗️ Class decorator init with unit='{unit}'")
        self.unit = unit
    
    def __call__(self, func):
        print(f"🏗️ Class decorator __call__ with func={func.__name__}")
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            result = func(*args, **kwargs)
            end_time = time.time()
            
            execution_time = end_time - start_time
            if self.unit == "milliseconds":
                execution_time *= 1000
                unit_display = "ms"
            else:
                unit_display = "seconds"
            
            print(f"🏗️ Class: {func.__name__} took {execution_time:.4f} {unit_display}")
            return result
        
        return wrapper

# Method 2: Using 3-layer function approach
def timing_decorator_function(unit="seconds"):
    """3-layer function decorator"""
    print(f"🔧 Function decorator layer 1 with unit='{unit}'")
    
    def decorator(func):
        print(f"🔧 Function decorator layer 2 with func={func.__name__}")
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            result = func(*args, **kwargs)
            end_time = time.time()
            
            execution_time = end_time - start_time
            if unit == "milliseconds":
                execution_time *= 1000
                unit_display = "ms"
            else:
                unit_display = "seconds"
            
            print(f"🔧 Function: {func.__name__} took {execution_time:.4f} {unit_display}")
            return result
        
        return wrapper
    return decorator

print("\n🏗️ Class-based approach:")
@TimingDecoratorClass(unit="milliseconds")
def class_decorated_function():
    time.sleep(0.05)
    return "Class approach"

print("\n🔧 Function-based approach:")
@timing_decorator_function(unit="milliseconds")
def function_decorated_function():
    time.sleep(0.05)
    return "Function approach"

print("\n📞 Testing both approaches:")
result1 = class_decorated_function()
result2 = function_decorated_function()

print(f"\nResults: {result1}, {result2}")

# ==============================================================================
# SUMMARY
# ==============================================================================

print("\n\n📋 SUMMARY")
print("=" * 60)

print("""
🎯 KEY INSIGHTS:

1. SIMPLE DECORATORS (2 layers):
   @decorator
   ↓
   func = decorator(func)
   
   Structure: decorator(func) → wrapper

2. DECORATORS WITH ARGUMENTS (3 layers):
   @decorator(args)
   ↓
   temp = decorator(args)  # Returns a decorator
   func = temp(func)       # Applies the decorator
   
   Structure: decorator(args) → actual_decorator(func) → wrapper

3. WHY 3 LAYERS?
   - Layer 1: Captures and processes the arguments
   - Layer 2: Receives the function to be decorated
   - Layer 3: The actual wrapper that gets called

4. EXECUTION ORDER:
   - Layer 1 runs when decorator is DEFINED
   - Layer 2 runs when decorator is APPLIED
   - Layer 3 runs when function is CALLED

5. ALTERNATIVES:
   - Class-based decorators (using __init__ and __call__)
   - functools.partial for simple parameter binding
   - Lambda functions for very simple cases

💡 REMEMBER: The number of layers corresponds to the number of 
   function calls Python needs to make to set up your decorator!
""")

print("=" * 60)
print("🎓 Now you understand why decorators with arguments need 3 layers!")
print("=" * 60)
