"""Local-first question solving for SlantSolver.Sparx.

The engine deliberately prefers transparent, checkable methods over invented answers.
"""
from __future__ import annotations

import ast
import math
import re
import statistics
import time
from typing import Any

try:
    import sympy as sp
    from sympy.parsing.sympy_parser import (
        parse_expr, standard_transformations, implicit_multiplication_application,
        convert_xor,
    )
    SYMPY_AVAILABLE = True
except Exception:
    SYMPY_AVAILABLE = False

TRANSFORMS = standard_transformations + (implicit_multiplication_application, convert_xor)


def result(answer: str, steps: list[str], confidence: str = "Medium", note: str = "Check the working and make sure the question was copied correctly.") -> dict[str, Any]:
    return {"answer": answer, "steps": steps, "confidence": confidence, "note": note}


def _safe_expression(source: str):
    """Parse only numeric arithmetic and the variable x; reject all other names."""
    if not SYMPY_AVAILABLE:
        raise ValueError("The Maths engine is not installed. Run the companion setup again.")
    source = source.replace("×", "*").replace("÷", "/").replace("−", "-").replace("^", "**")
    if not re.fullmatch(r"[0-9xX+*/().,\s%\-]*", source):
        raise ValueError("I can only calculate arithmetic expressions using numbers, x and + − × ÷ brackets or powers.")
    source = source.replace("X", "x").replace("%", "/100")
    x = sp.Symbol("x")
    return parse_expr(source, local_dict={"x": x}, global_dict={
        "Integer": sp.Integer, "Float": sp.Float, "Rational": sp.Rational,
        "Symbol": sp.Symbol, "Add": sp.Add, "Mul": sp.Mul, "Pow": sp.Pow,
    }, transformations=TRANSFORMS, evaluate=True)


def _maths(question: str) -> dict[str, Any]:
    q = question.strip()
    low = q.lower()
    # Mean, median and range from a clearly listed data set.
    data_match = re.search(r"(?:mean|average|median|range)\s+(?:of\s+)?(?:the\s+)?(?:numbers?\s*)?[:=]?\s*([\d.,\s]+)", low)
    if data_match:
        values = [float(v) for v in re.findall(r"\d+(?:\.\d+)?", data_match.group(1))]
        if values:
            if "median" in low:
                answer = statistics.median(values); label = "Median"
                steps = ["Put the values in order: " + ", ".join(map(str, sorted(values))), "There are " + str(len(values)) + " values.", "The middle value" + ("s are averaged." if len(values) % 2 == 0 else " is the median.")]
            elif "range" in low:
                answer = max(values)-min(values); label = "Range"
                steps = ["Largest value = " + str(max(values)), "Smallest value = " + str(min(values)), "Range = largest − smallest."]
            else:
                answer = statistics.mean(values); label = "Mean"
                steps = ["Add the values: " + " + ".join(map(str, values)) + " = " + str(sum(values)), "Divide the total by " + str(len(values)) + ".", "Mean = total ÷ number of values."]
            return result(f"{label} = {answer:g}", steps, "High")

    # Percentage of an amount.
    m = re.search(r"(\d+(?:\.\d+)?)\s*%\s*(?:of)\s*£?([\d,]+(?:\.\d+)?)", low)
    if not m:
        m = re.search(r"(?:what is|find|calculate)\s+(\d+(?:\.\d+)?)\s*percent\s+of\s+£?([\d,]+(?:\.\d+)?)", low)
    if m:
        pct=float(m.group(1)); amount=float(m.group(2).replace(",","")); answer=pct/100*amount
        return result(f"{pct:g}% of {amount:g} = {answer:g}", [f"Convert the percentage to a decimal: {pct:g} ÷ 100 = {pct/100:g}.", f"Multiply by the amount: {pct/100:g} × {amount:g} = {answer:g}."], "High")

    # Percentage increase/decrease.
    m = re.search(r"(increase|decrease|discount|reduc\w*)\D{0,25}(\d+(?:\.\d+)?)\s*%\D{0,20}(?:from|of|on)?\s*£?([\d,]+(?:\.\d+)?)", low)
    if m:
        kind,pct_s,amount_s=m.groups(); pct=float(pct_s); amount=float(amount_s.replace(",",""))
        change=amount*pct/100; answer=amount-change if kind in ("decrease","discount") or kind.startswith("reduc") else amount+change
        return result(f"New amount = {answer:g}", [f"Find {pct:g}% of {amount:g}: {change:g}.", ("Subtract" if answer<amount else "Add") + f" the change {'from' if answer<amount else 'to'} the original amount.", f"{amount:g} {'−' if answer<amount else '+'} {change:g} = {answer:g}."], "High")

    # Ratio sharing: share  x:y in total amount.
    m = re.search(r"share\s+(?:£)?([\d.]+)\s+(?:in\s+the\s+)?ratio\s+(\d+)\s*[:/]\s*(\d+)", low)
    if m:
        total=float(m.group(1)); a=int(m.group(2)); b=int(m.group(3)); unit=total/(a+b)
        return result(f"Shares = {a*unit:g} and {b*unit:g}", [f"Add the ratio parts: {a} + {b} = {a+b}.", f"One part = {total:g} ÷ {a+b} = {unit:g}.", f"First share = {a} × {unit:g} = {a*unit:g}.", f"Second share = {b} × {unit:g} = {b*unit:g}."], "High")

    # Speed, distance and time.
    m = re.search(r"(?:speed|distance|time)\D{0,40}(\d+(?:\.\d+)?)\s*(km/h|km\s*per\s*hour|m/s|mph|miles? per hour|metres? per second|meters? per second|km|miles?|metres?|meters?|hours?|hrs?|minutes?|mins?|seconds?|secs?)", low)
    if m and any(w in low for w in ("speed","distance","time")):
        value=float(m.group(1)); unit=m.group(2)
        if "speed" in low and ("distance" in low or "time" in low):
            nums=[float(x) for x in re.findall(r"\d+(?:\.\d+)?", low)]
            if len(nums)>=2:
                d,t=nums[-2:]; ans=d/t
                return result(f"Speed = {ans:g} distance-units per time-unit", [f"Use speed = distance ÷ time.", f"Substitute: {d:g} ÷ {t:g} = {ans:g}.", "Check that the distance and time units are compatible."], "Medium")

    # Area/perimeter of common 2D shapes.
    nums=[float(x) for x in re.findall(r"\d+(?:\.\d+)?", low)]
    if len(nums)>=2 and any(w in low for w in ("rectangle","rectangular")) and ("area" in low or "perimeter" in low):
        a,b=nums[-2:]
        if "area" in low:
            return result(f"Area = {a*b:g} square units", [f"Use area = length × width.", f"{a:g} × {b:g} = {a*b:g}."])
        return result(f"Perimeter = {2*(a+b):g} units", [f"Use perimeter = 2 × (length + width).", f"2 × ({a:g} + {b:g}) = {2*(a+b):g}."])
    if nums and "circle" in low and ("area" in low or "circumference" in low):
        r=nums[-1]
        if "area" in low:
            return result(f"Area = {math.pi*r*r:.4g} square units", ["Use area = πr².", f"Substitute the radius: π × {r:g}².", f"Area ≈ {math.pi*r*r:.4g}."])
        return result(f"Circumference = {2*math.pi*r:.4g} units", ["Use circumference = 2πr.", f"2 × π × {r:g} ≈ {2*math.pi*r:.4g}."])

    # Solve a linear equation in x.
    equation = re.search(r"(?:solve\s*)?(?:for\s+x\s*:?\s*)?([0-9xX+*/().\s^\-]+)\s*=\s*([0-9xX+*/().\s^\-]+)", q)
    if equation and "x" in q.lower():
        left_s,right_s=equation.groups()
        try:
            left=_safe_expression(left_s); right=_safe_expression(right_s)
            x=sp.Symbol("x")
            solutions=sp.solve(sp.Eq(left,right),x)
            if not solutions:
                return result("No solution found.", ["The equation was rearranged and checked for values of x.", "This equation may have no solution."], "Medium")
            if len(solutions)==1:
                value=sp.simplify(solutions[0])
                if value.is_real:
                    steps=[f"Start with: {sp.sstr(left)} = {sp.sstr(right)}.", "Collect the x terms on one side and constants on the other.", f"Solve to get x = {sp.sstr(value)}."]
                    return result(f"x = {sp.sstr(value)}",steps,"High")
            return result("Solutions: "+", ".join("x = "+sp.sstr(v) for v in solutions), ["Solve the equation for x.", "The equation has more than one solution."], "Medium")
        except Exception:
            pass

    # Arithmetic expression if it is not an equation.
    expr=q.replace("What is","").replace("what is","").replace("Calculate","").replace("calculate","").replace("Work out","").replace("work out","").strip(" ?=")
    try:
        parsed=_safe_expression(expr)
        if not parsed.free_symbols:
            value=sp.simplify(parsed)
            return result(f"Answer = {sp.sstr(value)}", [f"Expression: {expr}.", f"Evaluate using the order of operations: {sp.sstr(value)}.", f"Decimal form: {float(value):g}" if value.is_number else "Keep the exact form where possible."], "High")
    except Exception:
        pass

    return result("I could not confidently identify the Maths method.", ["Try entering one clear question at a time.", "For an equation, include the equals sign and use x for the unknown.", "For a word problem, include all numbers and units."], "Low", "This local version supports arithmetic, linear equations, percentages, ratio sharing, basic statistics and selected geometry. It will say when it cannot solve a question.")


# Expanded school-maths coverage. Kept separate from the first-pass handlers so
# each feature can be tested and extended independently.
def _expanded_maths(question: str) -> dict[str, Any] | None:
    q=question.strip()
    low=q.lower()
    nums=[float(v) for v in re.findall(r"(?<![a-z])\d+(?:\.\d+)?",low)]

    # HCF and LCM
    m=re.search(r"\b(hcf|gcf|greatest common factor|highest common factor|lcm|lowest common multiple|least common multiple)\b.*?(\d+)\D+(\d+)",low)
    if m:
        kind=m.group(1); a=int(m.group(2)); b=int(m.group(3))
        if "hcf" in kind or "factor" in kind:
            value=math.gcd(a,b); label="HCF"
            steps=[f"Find the greatest integer that divides both {a} and {b}.",f"{label} = {value}."]
        else:
            value=math.lcm(a,b); label="LCM"
            steps=[f"List multiples of {a} and {b} until the first common one.",f"{label} = {value}."]
        return result(f"{label} = {value}",steps,"High")

    # Simplify a fraction
    m=re.search(r"(?:simplif\w*|reduce)\s+(?:the\s+)?fraction\s+(\d+)\s*/\s*(\d+)",low)
    if m:
        a,b=map(int,m.groups())
        if b==0: return result("A fraction cannot have a zero denominator.",["Check the denominator."],"High")
        g=math.gcd(a,b); top=a//g; bottom=b//g
        return result(f"{top}/{bottom}",[f"Find the HCF of {a} and {b}: {g}.",f"Divide the numerator and denominator by {g}.",f"{a} ÷ {g} = {top} and {b} ÷ {g} = {bottom}."],"High")

    # Probability
    m=re.search(r"probability.*?(\d+)\s*(?:out of|from)\s*(\d+)",low)
    if m:
        favourable,total=map(int,m.groups())
        if total==0 or favourable>total: return result("Check the number of favourable outcomes and total outcomes.",["Favourable outcomes cannot exceed the total; total must be positive."],"Low")
        f=sp.Rational(favourable,total) if SYMPY_AVAILABLE else favourable/total
        return result(f"P(event) = {f}",[f"Use probability = favourable outcomes ÷ total outcomes.",f"Substitute: {favourable}/{total}.",f"Decimal probability = {favourable/total:g}."],"High")

    # Pythagoras
    m=re.search(r"pythagor\w*.*?(?:sides?|lengths?)?\s*(\d+(?:\.\d+)?)\s*(?:and|,)\s*(\d+(?:\.\d+)?)",low)
    if m:
        a,b=map(float,m.groups()); hyp=math.hypot(a,b)
        return result(f"Hypotenuse = {hyp:.6g}",[f"Use a² + b² = c² for a right-angled triangle.",f"c² = {a:g}² + {b:g}² = {a*a+b*b:g}.",f"c = √{a*a+b*b:g} = {hyp:.6g}."],"High")

    # Triangle area
    m=re.search(r"(?:area|find).*?triangle.*?base\s*(\d+(?:\.\d+)?)\D+height\s*(\d+(?:\.\d+)?)",low)
    if not m:
        m=re.search(r"triangle.*?base\s*(\d+(?:\.\d+)?)\D+height\s*(\d+(?:\.\d+)?)",low)
    if m:
        b,h=map(float,m.groups()); area=b*h/2
        return result(f"Area = {area:g} square units",[ "Use area of a triangle = ½ × base × perpendicular height.",f"½ × {b:g} × {h:g} = {area:g}."],"High")

    # Direct unit conversions commonly used in school maths.
    m=re.search(r"(?:convert\s+)?(\d+(?:\.\d+)?)\s*(mm|cm|m|km|mg|g|kg|ml|l)\s+(?:to|into)\s+(mm|cm|m|km|mg|g|kg|ml|l)\b",low)
    if m:
        value=float(m.group(1)); source=m.group(2); target=m.group(3)
        groups={"length":{"mm":.001,"cm":.01,"m":1,"km":1000},"mass":{"mg":.001,"g":1,"kg":1000},"volume":{"ml":.001,"l":1}}
        group=next((g for g in groups.values() if source in g and target in g),None)
        if group:
            converted=value*group[source]/group[target]
            return result(f"{value:g} {source} = {converted:g} {target}",[f"Convert {source} to the base unit, then into {target}.",f"{value:g} × {group[source]:g} ÷ {group[target]:g} = {converted:g}."],"High")

    # Speed / distance / time when the question clearly names the target.
    m=re.search(r"(?:travels?|travelled|travels|drives?|driven|runs?|run)\s+(\d+(?:\.\d+)?)\s*(km|m|miles?)\s+in\s+(\d+(?:\.\d+)?)\s*(hours?|hrs?|minutes?|mins?|seconds?|secs?)",low)
    if m and ("speed" in low or "average speed" in low):
        distance=float(m.group(1)); unit=m.group(2); duration=float(m.group(3)); tu=m.group(4)
        if tu.startswith("min"): duration/=60
        elif tu.startswith("sec"): duration/=3600
        speed=distance/duration
        return result(f"Average speed = {speed:g} {unit} per hour",[ "Use speed = distance ÷ time.",f"Convert the time into hours: {duration:g} hours.",f"{distance:g} ÷ {duration:g} = {speed:g} {unit}/h."],"High")

    # nth term of an arithmetic sequence
    m=re.search(r"(?:nth\s+term|term\s+to\s+term).*?(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)",low)
    if not m:
        m=re.search(r"sequence\s+(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+).*?(?:nth\s+term|rule)",low)
    if m:
        a,b,c=map(int,m.groups()); d=b-a
        if c-b==d:
            intercept=a-d
            rule=f"{d}n" + (f" + {intercept}" if intercept>0 else f" - {abs(intercept)}" if intercept<0 else "")
            return result(f"nth term = {rule}",[f"Find the common difference: {b} − {a} = {d}.",f"Start with {d}n.",f"Adjust the constant so the first term is {a}: {d} + ({intercept}) = {a}.",f"nth term = {rule}."],"High")

    # Solve simultaneous linear equations in x and y.
    if "x" in low and "y" in low and "=" in low:
        equations=re.findall(r"([0-9xyXY+\-*/().\s^]+=[0-9xyXY+\-*/().\s^]+)",q)
        if len(equations)>=2 and SYMPY_AVAILABLE:
            x,y=sp.symbols("x y")
            parsed=[]
            try:
                for eq in equations[:2]:
                    lhs,rhs=eq.split("=",1)
                    parsed.append(sp.Eq(_safe_xy_expression(lhs),_safe_xy_expression(rhs)))
                solutions=sp.solve(parsed,(x,y),dict=True)
                if solutions:
                    sol=solutions[0]
                    if x in sol and y in sol:
                        return result(f"x = {sp.sstr(sol[x])}, y = {sp.sstr(sol[y])}",["Write the two equations together.", "Solve them simultaneously by elimination or substitution.",f"Solution: x = {sp.sstr(sol[x])} and y = {sp.sstr(sol[y])}.", "Substitute both values into the original equations to check."],"High")
            except Exception:
                pass

    # General equation solver supports linear and quadratic equations.
    eq=re.search(r"([0-9xX+*/().\s^%-]+)\s*=\s*([0-9xX+*/().\s^%-]+)",q)
    if eq and "x" in low and SYMPY_AVAILABLE:
        try:
            lhs,rhs=eq.groups()
            left=_safe_expression(lhs); right=_safe_expression(rhs)
            x=sp.Symbol("x")
            polynomial=sp.Poly(sp.expand(left-right),x)
            if polynomial.degree()<=2:
                roots=sp.solve(sp.Eq(left,right),x)
                if roots:
                    rendered=[sp.sstr(sp.simplify(v)) for v in roots]
                    if len(roots)==1:
                        answer=f"x = {rendered[0]}"
                    else:
                        answer=" or ".join(f"x = {v}" for v in rendered)
                    return result(answer,["Rearrange the equation so one side is zero.",f"Form the equation: {sp.sstr(sp.expand(left-right))} = 0.", "Factorise or use the quadratic formula.", "Check each solution in the original equation."],"High")
        except Exception:
            pass

    # Generic expression evaluation remains last among numeric handlers.
    if SYMPY_AVAILABLE and not ("=" in q):
        cleaned=re.sub(r"^(?:what is|calculate|work out|evaluate|simplify)\s+", "", q, flags=re.I).strip(" ?")
        try:
            parsed=_safe_expression(cleaned)
            if not parsed.free_symbols:
                value=sp.simplify(parsed)
                return result(f"Answer = {sp.sstr(value)}",[f"Expression: {cleaned}.",f"Apply the order of operations: {sp.sstr(value)}.",f"Decimal form: {float(value):g}."],"High")
        except Exception:
            pass
    return None


def _safe_xy_expression(source: str):
    source=source.replace("×","*").replace("÷","/").replace("−","-").replace("^","**")
    if not re.fullmatch(r"[0-9xyXY+*/().,\s%\-]*",source):
        raise ValueError("Unsupported symbol in equation.")
    return parse_expr(source.replace("X","x").replace("Y","y").replace("%","/100"),
        local_dict={"x":sp.Symbol("x"),"y":sp.Symbol("y")},
        global_dict={"Integer":sp.Integer,"Float":sp.Float,"Rational":sp.Rational,
        "Symbol":sp.Symbol,"Add":sp.Add,"Mul":sp.Mul,"Pow":sp.Pow},
        transformations=TRANSFORMS,evaluate=True)


_original_maths = _maths
def _maths(question: str) -> dict[str, Any]:
    expanded=_expanded_maths(question)
    if expanded is not None:
        return expanded
    return _original_maths(question)


def _sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.strip()) > 20]


def _reader(question: str, passage: str) -> dict[str, Any]:
    sentences=_sentences(passage)
    if not sentences:
        return result("The passage does not contain enough readable text.", ["Paste the full passage, including the paragraph that relates to the question."], "Low")
    terms=[w for w in re.findall(r"[a-zA-Z']{3,}", question.lower()) if w not in {"what","when","where","which","would","could","does","this","that","from","with","about","explain","describe","passage","text","give","find","name","tell"}]
    scored=[]
    for sentence in sentences:
        words=set(re.findall(r"[a-zA-Z']{3,}",sentence.lower()))
        score=sum(2 if t in words else 0 for t in terms)
        scored.append((score,sentence))
    scored.sort(key=lambda x:x[0],reverse=True)
    selected=[s for score,s in scored[:3] if score>0]
    if not selected:
        selected=sentences[:2]
    evidence=" ".join(selected)
    steps=["I searched the supplied passage for words and ideas related to the question.", "Relevant evidence: “"+evidence+"”", "Use this evidence to form an answer in your own words; the passage may need more context."]
    return result("Possible evidence from the passage: "+evidence,steps,"Medium","This is an evidence finder, not a full literary interpretation. Check the surrounding paragraph and the exact wording of the question.")


SCIENCE = [
    (("photosynthesis",), "Photosynthesis is the process plants use to make glucose using light energy.", ["Chlorophyll in chloroplasts absorbs light energy.", "Plants take in carbon dioxide from the air and water from the soil.", "Glucose is produced and oxygen is released.", "Word equation: carbon dioxide + water → glucose + oxygen."]),
    (("respiration",), "Respiration releases energy from glucose in cells.", ["In aerobic respiration, glucose reacts with oxygen.", "The products are carbon dioxide and water.", "Word equation: glucose + oxygen → carbon dioxide + water.", "The released energy is used for cell processes."]),
    (("osmosis",), "Osmosis is the net movement of water through a partially permeable membrane from a dilute solution to a more concentrated solution.", ["Water moves down its water-potential gradient.", "The membrane allows water through but restricts some dissolved substances.", "The net movement continues until equilibrium is reached."]),
    (("diffusion",), "Diffusion is the net movement of particles from a region of higher concentration to a region of lower concentration.", ["Particles move randomly in all directions.", "There is an overall movement down the concentration gradient.", "Diffusion does not require energy from respiration."]),
    (("natural selection",), "Natural selection is a process through which inherited characteristics that improve survival and reproduction can become more common over generations.", ["Individuals in a population show variation.", "Some variation is inherited.", "Individuals with advantageous inherited features are more likely to reproduce.", "Those alleles can become more common over generations."]),
    (("atom", "atomic structure"), "An atom has a tiny central nucleus containing protons and usually neutrons, with electrons around the nucleus.", ["Protons have a positive charge.", "Neutrons have no charge.", "Electrons have a negative charge.", "In a neutral atom, the number of protons equals the number of electrons."]),
    (("ionic bonding",), "Ionic bonding is the electrostatic attraction between oppositely charged ions.", ["Electrons are transferred from one atom to another.", "This forms positive and negative ions.", "The oppositely charged ions attract strongly in a giant ionic lattice."]),
    (("covalent bonding",), "Covalent bonding involves a shared pair of electrons between atoms.", ["Atoms share electrons to obtain more stable outer electron arrangements.", "A covalent bond is the attraction between the shared pair and both nuclei."]),
    (("density",), "Density is mass per unit volume.", ["Use density = mass ÷ volume.", "Make sure the units are compatible.", "Common units include kg/m³ and g/cm³."]),
    (("force", "newton"), "A resultant force causes an object to accelerate.", ["Use resultant force = mass × acceleration (F = ma).", "Force is measured in newtons (N).", "Mass is measured in kilograms (kg) and acceleration in m/s²."]),
    (("voltage", "potential difference"), "Potential difference is the energy transferred per unit charge.", ["Use V = E ÷ Q.", "Voltage is measured in volts (V).", "In a series circuit, the potential differences across components add to the supply potential difference."]),
    (("current",), "Electric current is the rate of flow of electric charge.", ["Use current = charge ÷ time (I = Q/t).", "Current is measured in amperes (A).", "In a series circuit, the current is the same at every point."]),
    (("energy",), "Energy is transferred between stores and can be dissipated to the surroundings, often by heating.", ["Energy is conserved: it is not created or destroyed.", "Useful energy transfers increase the intended energy store.", "Some energy is often dissipated to less useful stores."]),
    (("ecosystem",), "An ecosystem is the interaction of a community of organisms with the non-living parts of their environment.", ["Producers transfer energy into food chains, usually using light.", "Consumers obtain energy by feeding on other organisms.", "Decomposers break down dead material and recycle nutrients."]),,

    (("mitosis",), "Mitosis is cell division that produces two genetically identical daughter cells.", ["The DNA is copied before the cell divides.", "Chromosomes are separated into two sets.", "The cell divides, producing two genetically identical cells."]),
    (("meiosis",), "Meiosis is cell division that produces gametes with half the usual chromosome number.", ["DNA is copied once.", "The cell divides twice.", "Four genetically different haploid cells are produced."]),
    (("enzymes", "enzyme"), "Enzymes are biological catalysts that speed up reactions without being used up.", ["The substrate binds to the enzyme's active site.", "The reaction occurs and products are released.", "Temperature and pH can affect the enzyme's activity and active-site shape."]),
    (("food chain", "food web"), "A food chain shows how energy is transferred between organisms through feeding.", ["The arrows point in the direction of energy transfer.", "Producers form the start of most food chains.", "Energy is lost between trophic levels, for example through respiration and waste."]),
    (("adaptation",), "An adaptation is an inherited feature that helps an organism survive and reproduce in its environment.", ["Adaptations may be structural, behavioural or functional.", "Individuals with useful inherited features may have greater reproductive success.", "Adaptations become common through natural selection."]),
    (("chromosome", "gene", "allele", "dna"), "DNA carries genetic information. Genes are sections of DNA found on chromosomes, and alleles are different versions of a gene.", ["Chromosomes are found in the nucleus of most human cells.", "A gene influences a characteristic by coding for a protein or functional RNA.", "Different alleles can lead to variation."]),
    (("acids and alkalis", "neutralisation", "neutralisation"), "Neutralisation happens when an acid reacts with an alkali to form a salt and water.", ["Hydrogen ions from the acid react with hydroxide ions from the alkali.", "The ionic equation is H⁺ + OH⁻ → H₂O.", "A suitable indicator can show when neutralisation is complete."]),
    (("periodic table",), "The periodic table arranges elements in order of increasing atomic number.", ["Rows are called periods.", "Columns are called groups; elements in a group often have similar chemical properties.", "Atomic number equals the number of protons."]),
    (("reactivity series",), "The reactivity series ranks metals by how readily they react.", ["More reactive metals lose electrons more readily.", "A more reactive metal can displace a less reactive metal from its compound.", "The series helps predict reactions with water, oxygen and acids."]),
    (("electrolysis",), "Electrolysis uses electricity to break down an ionic substance when molten or dissolved.", ["Positive ions move towards the negative electrode (cathode).", "Negative ions move towards the positive electrode (anode).", "Ions gain or lose electrons at the electrodes."]),
    (("exothermic",), "An exothermic reaction transfers energy to the surroundings, usually causing a temperature increase.", ["Energy released when new bonds form is greater than energy taken in to break bonds.", "The surroundings warm up.", "Examples include combustion and many neutralisation reactions."]),
    (("endothermic",), "An endothermic reaction takes in energy from the surroundings, usually causing a temperature decrease.", ["More energy is taken in to break bonds than is released when new bonds form.", "The surroundings cool down.", "Some thermal decomposition reactions are endothermic."]),
    (("magnetism", "magnetic field"), "A magnetic field is the region where a magnetic material, moving charge or current experiences a magnetic force.", ["Field lines show the direction a north pole would move.", "Outside a bar magnet, field lines go from north to south.", "Like poles repel and unlike poles attract."]),
    (("series circuit",), "In a series circuit, components are connected in one loop.", ["The current is the same through every component.", "The supply potential difference is shared between components.", "If one component breaks, the circuit is open and current stops."]),
    (("parallel circuit",), "In a parallel circuit, components are connected on separate branches.", ["The potential difference across each branch is the same as the supply.", "Current splits between branches.", "If one branch breaks, current can still flow in the other branches."]),
    (("wave", "frequency", "wavelength"), "Waves transfer energy without an overall transfer of matter.", ["Amplitude is the maximum displacement from the rest position.", "Wavelength is the distance between matching points on neighbouring waves.", "Frequency is the number of waves passing a point each second."]),
    (("planet", "solar system"), "The Solar System consists of the Sun and objects held in orbit by its gravity.", ["Planets orbit the Sun.", "Gravity provides the force that changes the direction of a planet's motion.", "The planets follow approximately elliptical orbits."]),
    (("climate change", "greenhouse effect"), "The enhanced greenhouse effect is warming caused by increased concentrations of greenhouse gases in the atmosphere.", ["Greenhouse gases absorb and re-emit some outgoing infrared radiation.", "Human activities such as burning fossil fuels increase carbon dioxide levels.", "This changes Earth's energy balance and raises average global temperatures."]),
    (("rock cycle",), "The rock cycle describes how rocks change between igneous, sedimentary and metamorphic forms.", ["Cooling magma or lava forms igneous rock.", "Weathering, erosion, deposition and compaction can form sedimentary rock.", "Heat and pressure can form metamorphic rock."]),
    (("photosynthesis equation",), "The balanced symbol equation for photosynthesis is 6CO₂ + 6H₂O → C₆H₁₂O₆ + 6O₂.", ["Light energy is absorbed by chlorophyll.", "Carbon dioxide and water are the reactants.", "Glucose and oxygen are the products."]),
]
def _science(question: str) -> dict[str, Any]:
    low=question.lower()
    for keys,answer,steps in SCIENCE:
        if any(k in low for k in keys):
            return result(answer,steps,"Medium","This is a concise local science reference. Check whether your course uses a more specific definition or required wording.")
    return result("I do not have a reliable local reference for that Science topic yet.", ["Try naming the key concept, such as photosynthesis, atoms, forces, electricity or ecosystems.", "Include the exact question and any data or diagram labels.", "I will not guess when the local reference does not cover the topic."], "Low", "The offline Science reference covers selected core topics; unsupported topics need a broader reasoning provider or a trusted textbook.")


def analyse_question(subject: str, question: str, passage: str = "") -> dict[str, Any]:
    started=time.perf_counter()
    if subject=="maths":
        output=_maths(question)
    elif subject=="reader":
        output=_reader(question,passage)
    elif subject=="science":
        output=_science(question)
    else:
        output=result("Unknown subject.",["Choose Maths, Reader or Science."],"Low")
    output["processing_ms"]=round((time.perf_counter()-started)*1000,2)
    return output
