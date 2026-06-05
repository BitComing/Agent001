import math
import json


def calculate(expression: str) -> str:
    """
    安全地计算数学表达式。
    支持基本运算符 (+, -, *, /, //, %, **) 和 math 模块中的常用函数。

    :param expression: 数学表达式字符串，如 "2 + 3 * 4" 或 "sqrt(16) + sin(pi/2)"
    :return: JSON 格式的计算结果
    """
    # 构建安全的命名空间，只暴露 math 模块中的安全函数和常量
    safe_namespace = {
        # 数学常量
        "pi": math.pi,
        "e": math.e,
        "tau": math.tau,
        "inf": math.inf,
        "nan": math.nan,
        # 数学函数
        "sqrt": math.sqrt,
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "asin": math.asin,
        "acos": math.acos,
        "atan": math.atan,
        "atan2": math.atan2,
        "sinh": math.sinh,
        "cosh": math.cosh,
        "tanh": math.tanh,
        "degrees": math.degrees,
        "radians": math.radians,
        "abs": abs,
        "round": round,
        "min": min,
        "max": max,
        "sum": sum,
        "pow": pow,
        # 对数和指数
        "log": math.log,
        "log2": math.log2,
        "log10": math.log10,
        "exp": math.exp,
        # 取整
        "floor": math.floor,
        "ceil": math.ceil,
        "trunc": math.trunc,
        # 其他
        "factorial": math.factorial,
        "gcd": math.gcd,
        "lcm": math.lcm,
        "hypot": math.hypot,
    }

    try:
        # 使用受限命名空间执行表达式
        result = eval(expression, {"__builtins__": {}}, safe_namespace)
        return json.dumps({"expression": expression, "result": result}, ensure_ascii=False)
    except SyntaxError as e:
        return json.dumps({"error": f"表达式语法错误: {e}", "expression": expression}, ensure_ascii=False)
    except (ValueError, ZeroDivisionError, TypeError, OverflowError) as e:
        return json.dumps({"error": f"计算错误: {e}", "expression": expression}, ensure_ascii=False)
    except NameError as e:
        return json.dumps({"error": f"不支持的函数或变量: {e}", "expression": expression}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"error": f"未知错误: {e}", "expression": expression}, ensure_ascii=False)


if __name__ == "__main__":
    # 测试用例
    test_expressions = [
        "2 + 3 * 4",
        "(10 - 3) / 2",
        "sqrt(16) + sin(pi / 2)",
        "pow(2, 10)",
        "factorial(5)",
        "log(e ** 3)",
        "round(pi, 4)",
        "1 / 0",                    # 除零错误
        "unknown_func(42)",         # 不支持的函数
        "2 +* 3",                   # 语法错误
    ]

    for expr in test_expressions:
        print(f">>> {expr}")
        print(f"    {calculate(expr)}")
        print()
