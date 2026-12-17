"""Restricted symbolic/dimensional verification of initial mechanics laws.
SymPy and Pint receive constructed objects, never untrusted expression strings.
No general-purpose formula execution, solver or arbitrary denominator allowed.
"""
import ast
import math
from physics_autopilot.core.contracts import require, text, obj, array, ident, enum, unique_ids

LAWS={
    "uniform_motion.position":("x=x0+v*t",{"x":"m","x0":"m","v":"m/s","t":"s"}),
    "constant_acceleration.position":("x=x0+v0*t+a*t**2/2",
                                     {"x":"m","x0":"m","v0":"m/s","a":"m/s^2","t":"s"}),
    "constant_acceleration.velocity":("v=v0+a*t",
                                     {"v":"m/s","v0":"m/s","a":"m/s^2","t":"s"}),
    "free_fall.height":("y=h-g*t**2/2",{"y":"m","h":"m","g":"m/s^2","t":"s"}),
    "free_fall.velocity":("v=-g*t",{"v":"m/s","g":"m/s^2","t":"s"}),
    "newton2.acceleration":("a=F/m",{"a":"m/s^2","F":"N","m":"kg"}),
    "work_energy.work":("W=F*d",{"W":"J","F":"N","d":"m"}),
}

def verify_formula(law_id,formula):
    """Return True only for exact admitted law and dimensions; errors block."""
    import sympy as sp
    import pint
    require(type(law_id) is str and law_id in LAWS,"unknown law")
    reference,units=LAWS[law_id]
    obj({"expression":text(256),"variables":array(obj({
        "symbol":ident,"unit":enum("m","s","m/s","m/s^2","N","kg","J")}),1,16)})(formula)
    unique_ids(formula["variables"],"symbol")
    require({v["symbol"]:v["unit"] for v in formula["variables"]}==units,
            "variable declarations or units mismatch")
    u=pint.UnitRegistry()
    dimensions={"m":u.meter,"s":u.second,"m/s":u.meter/u.second,
                "m/s^2":u.meter/u.second**2,"N":u.newton,"kg":u.kilogram,"J":u.joule}
    symbols={k:sp.Symbol(k,positive=True) if k=="m" and law_id=="newton2.acceleration"
             else sp.Symbol(k,real=True) for k in units}

    def parse(expression):
        require(expression.count("=")==1,"one explicit equation required")
        lhs,rhs=(part.strip() for part in expression.split("="))
        require(lhs==reference.split("=")[0],"wrong dependent variable")
        try:
            tree=ast.parse(rhs,mode="eval")
        except (SyntaxError,ValueError,RecursionError) as exc:
            raise ValueError("invalid bounded expression") from exc
        require(sum(1 for _ in ast.walk(tree))<=48,"expression too complex")
        seen=set()

        def walk(node,depth=0):
            require(depth<=10,"expression too deep")
            if isinstance(node,ast.Name):
                require(node.id in symbols and node.id!=lhs,"unknown or self-referential symbol")
                seen.add(node.id)
                return symbols[node.id],dimensions[units[node.id]]
            if isinstance(node,ast.Constant):
                v=node.value
                require(type(v) in (int,float) and -1e6<=v<=1e6
                        and math.isfinite(v),"invalid numeric constant")
                return sp.Rational(str(v)),u.dimensionless
            if isinstance(node,ast.UnaryOp) and isinstance(node.op,(ast.UAdd,ast.USub)):
                val,unit=walk(node.operand,depth+1)
                return (-val if isinstance(node.op,ast.USub) else val),unit
            require(isinstance(node,ast.BinOp),"unsupported expression syntax")
            left,lu=walk(node.left,depth+1)
            if isinstance(node.op,ast.Pow):
                exp=node.right
                require(isinstance(node.left,ast.Name),"power base must be an admitted symbol")
                require(isinstance(exp,ast.Constant) and type(exp.value) is int
                        and 1<=exp.value<=3,"bounded integer power required")
                return left**exp.value,lu**exp.value
            right,ru=walk(node.right,depth+1)
            if isinstance(node.op,(ast.Add,ast.Sub)):
                require(lu.dimensionality==ru.dimensionality,"dimension mismatch in sum")
                return (left+right if isinstance(node.op,ast.Add) else left-right),lu
            if isinstance(node.op,ast.Mult):
                return left*right,lu*ru
            if isinstance(node.op,ast.Div):
                denominator=node.right
                # Only a literal constant or the strictly positive admitted mass.
                allowed=(isinstance(denominator,ast.Constant)
                         or (isinstance(denominator,ast.Name) and denominator.id=="m"
                             and law_id=="newton2.acceleration"))
                require(allowed and right!=0,"unsafe or zero denominator")
                return left/right,lu/ru
            raise ValueError("unsupported operator")

        result,unit=walk(tree.body)
        require(seen==set(units)-{lhs},"incomplete variable coverage")
        require(unit.dimensionality==dimensions[units[lhs]].dimensionality,
                "equation dimensions mismatch")
        return result

    candidate=parse(formula["expression"])
    expected=parse(reference)
    require(sp.cancel(candidate-expected)==0,"formula differs from admitted physical law")
    return True
