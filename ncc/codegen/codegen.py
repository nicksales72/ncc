from ncc.helpers.helpers import write_asm
from ncc.lexer.token import TokenType
from ncc.parser.ast import Program, Function, Statement, Exp, Constant, UOp

def emit_const(constant:Constant) -> str:
    return f"\tmov ${constant.value}, %rax"

def emit_uop(unary_op:UOp) -> str:
    operand = emit_exp(unary_op.operand)

    match unary_op.operator.token_type:
        case TokenType.TOKEN_NEG:
            return f"{operand}\n\tneg %rax"
        case TokenType.TOKEN_COMPLEMENT:
            return f"{operand}\n\tnot %rax"
        case TokenType.TOKEN_LOG_NEG:
            return f"{operand}\n\tcmp $0, %rax\n\tmov $0, %rax\n\tsete %al"
        case _:
            raise RuntimeError("Unsupported unary operator")

def emit_exp(expression:Exp) -> str:
    if isinstance(expression.value, Constant):
        return emit_const(expression.value)

    return emit_uop(expression.value)

def emit_statement(statement:Statement) -> str:
    return f"{emit_exp(statement.return_expression)}\n\tret"

def emit_function(function:Function) -> str:
    return (f".global {function.function_name}\n"
            f"{function.function_name}:\n"
            f"{emit_statement(function.function_statement)}"
    )

def emit_program(program:Program) -> str:
    return f"{emit_function(program.program_function)}\n"

def emit_asm(program:Program, output_name:str) -> str:
    assembly = emit_program(program)
    write_asm(assembly, output_name)
    return assembly
